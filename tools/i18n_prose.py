"""UI1 second sweep: the sentence-like texts that find_sites() does not see (texts built in functions and returned,
f-strings, the display tables at module level) → t_('key', …). Uses the same key naming and catalog as i18n_sweep.py.

    python tools/i18n_prose.py --list     # what would change, and what is held back (comparisons), change nothing
    python tools/i18n_prose.py --apply    # rewrite the app (backup in %TEMP%) and add the English texts to the catalog

Never touched: the prompts and anything sent to a service, the AI-notice texts, the language word lists, fonts, model
names, the Log's source prefixes, texts inside a comparison (they are listed), dict keys, print(), regular expressions.
"""
import ast
import importlib.util
import os
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("i18n_sweep", ROOT / "tools" / "i18n_sweep.py")
sw = importlib.util.module_from_spec(_s)
_s.loader.exec_module(sw)

INCLUDE_TABLES = {"APP_TAGLINE", "APP_FEATURES", "REQUIRED_PACKAGES", "CODEPAGE_LABELS", "RTL_METHODS",
                  "OPEN_FILETYPES", "OPEN_ANY_FILETYPES", "SYNC_METHODS", "SYNC_METHOD_NAMES", "SYNC_FACTS",
                  "PROBLEM_LABELS", "PROBLEM_SHORT", "STAT_TILES", "BATCH_OPTIONS", "WORKER_OPTIONS",
                  "OUTPUT_FORMATS", "OUTPUT_ENCODINGS", "ENGINES"}
EXCLUDE_FUNCS = {"build_system_prompt", "claude_translate_batch", "extract_names", "parse_pricing_markdown",
                 "translate_free", "check_latest_release", "log_source", "main", "_reading_profile",
                 "build_shorten_request",                    # v0.10.2 RS4: a prompt (never translated)
                 "live_path_dirs",                           # v0.10.2 AF1: a registry key name
                 "new_exe"}                                  # v0.10.2 AF3: file names
EXCLUDE_VALUE = re.compile(r"^(Segoe UI|Consolas|Claude (Haiku|Sonnet|Opus|Fable)|Claude \(Anthropic\)$|SRT$|"
                           r"SRT Studio$|MyMemory$|FFmpeg$|\*\.|ffmpeg\.exe ffmpeg$)")   # file-dialog patterns stay
NOT_IN_CALLS = {"print", "open", "compile", "search", "match", "sub", "findall", "fullmatch", "split", "startswith",
                "endswith", "encode", "decode", "getenv", "get_source_segment", "Path", "with_suffix", "with_name",
                "glob", "rglob", "strftime", "strptime", "setdefault", "eval"}   # eval: Tcl commands (LX1)


def _parents(tree):
    for node in ast.walk(tree):
        for ch in ast.iter_child_nodes(node):
            ch._parent = node


def _label_like(v: str) -> bool:
    return bool(re.search(r"[A-Za-z]{2,}", v)) and (" " in v.strip() or v[:1].isupper())


def plan(src: str, catalog: dict):
    tree = ast.parse(src)
    _parents(tree)
    funcs = {}
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            for sub in ast.walk(fn):
                funcs.setdefault(id(sub), fn.name)
    docstrings = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)) and node.body and \
                isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
            docstrings.add(id(node.body[0].value))
    table_of = {}
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(isinstance(tg, ast.Name) and tg.id in INCLUDE_TABLES
                                                for tg in node.targets):
            for sub in ast.walk(node.value):
                table_of[id(sub)] = True

    picked, held = {}, []
    for node in ast.walk(tree):
        if not (isinstance(node, ast.Constant) and isinstance(node.value, str)) or id(node) in docstrings:
            continue
        v = node.value
        fn = funcs.get(id(node), "module")
        if fn in EXCLUDE_FUNCS or EXCLUDE_VALUE.match(v.strip()):
            continue
        if LINES is not None:                       # --lines: only the reviewed lines, short texts included
            if node.lineno not in LINES or fn == "module" or not _label_like(v) or re.fullmatch(r"[A-Z_]+", v):
                continue
        elif fn == "module":
            if id(node) not in table_of or not _label_like(v):
                continue
        elif not (re.search(r"[A-Za-z]{3,} [A-Za-z]{2,}", v) and not re.search(r"\\[dws(]|\[\^|\(\?", v)):
            continue
        # climb: the whole f-string; stop at a t_() call, a comparison, a dict key or an excluded call
        target, p, skip = node, getattr(node, "_parent", None), None
        if isinstance(p, ast.FormattedValue):           # a format spec, not text
            continue
        if isinstance(p, ast.JoinedStr):
            target = p
        cur = target
        while cur is not None:
            par = getattr(cur, "_parent", None)
            if par is None:
                break
            if isinstance(par, ast.Call):
                name, owner = sw._callee(par)
                if name in ("t", "tn", "t_", "tn_"):
                    skip = "t"
                    break
                if name in NOT_IN_CALLS or owner == "re":
                    skip = f"call {name}"
                    break
            if isinstance(par, ast.Compare):
                skip = "compare"
                break
            if isinstance(par, ast.Dict) and cur in par.keys:
                skip = "dict key"
                break
            if isinstance(par, ast.Subscript) and cur is par.slice:
                skip = "subscript"
                break
            if isinstance(par, (ast.FunctionDef, ast.Module, ast.ClassDef)):
                break
            cur = par
        if skip == "compare":
            held.append((node.lineno, fn, v))
        if skip:
            continue
        picked[(target.lineno, target.col_offset)] = (target, fn)
    return tree, list(picked.values()), held


PREFIX = ""
LINES = None          # --lines 12,40,…: a reviewed list of lines (short texts); never merged with existing keys


def apply(src: str, catalog: dict):
    tree, picked, held = plan(src, catalog)
    by_text = {} if LINES is not None else {v: k for k, v in catalog.items()}
    lines = src.splitlines(keepends=True)
    starts = [0]
    for ln in lines:
        starts.append(starts[-1] + len(ln))

    def off(lineno, col):
        return starts[lineno - 1] + len(lines[lineno - 1].encode("utf-8")[:col].decode("utf-8"))

    edits, new, skipped = [], {}, []
    for node, fn in picked:
        tpl = sw.template_of(node, src)
        if tpl is None:
            skipped.append((node.lineno, ast.get_source_segment(src, node)))
            continue
        text, args = tpl
        key = by_text.get(text)
        if key is None:
            area = PREFIX + ("tables" if fn == "module" else sw._area(fn))
            base = f"{area}.{sw._slug(text)}"
            key, k = base, 2
            while key in catalog or key in new:
                key, k = f"{base}_{k}", k + 1
            new[key] = text
            by_text[text] = key
        call = "t_(" + repr(key) + "".join(f", {n}={e}" for n, e in args) + ")"
        edits.append((off(node.lineno, node.col_offset), off(node.end_lineno, node.end_col_offset), call))
    # nested picks (an f-string inside another picked f-string) would overlap: keep the outer one
    edits.sort()
    flat, last_end = [], -1
    for a, b, rep in edits:
        if a >= last_end:
            flat.append((a, b, rep))
            last_end = b
    out = src
    for a, b, rep in sorted(flat, reverse=True):
        out = out[:a] + rep + out[b:]
    return out, new, skipped, held


def main(argv):
    global PREFIX, LINES
    app = next(p for p in sorted(ROOT.glob("srt_studio_v*.py")))
    if "--lines" in argv:
        LINES = {int(x) for x in argv[argv.index("--lines") + 1].split(",") if x.strip()}
    if "--file" in argv:                     # another module of the app, e.g. --file srt_sync.py (keys 'sync_…')
        app = ROOT / argv[argv.index("--file") + 1]
        PREFIX = app.stem.replace("srt_", "") + "_"
    src = app.read_bytes().decode("utf-8")
    cs = importlib.util.spec_from_file_location("cat", ROOT / "srt_i18n_catalog.py")
    cat = importlib.util.module_from_spec(cs)
    cs.loader.exec_module(cat)
    out, new, skipped, held = apply(src, dict(cat.EN))
    print(f"{len(new)} new texts, {len(skipped)} skipped (too complex), {len(held)} held back (comparisons)")
    if "--list" in argv:
        for k, v in sorted(new.items()):
            print(f"  {k}: {v[:100]!r}")
        for ln, fn, v in held:
            print(f"  HELD {ln} {fn}: {v[:80]!r}")
        for ln, seg in skipped:
            print(f"  SKIPPED {ln}: {seg[:100]!r}")
        return
    if "--apply" in argv:
        compile(out, str(app), "exec")
        backup = Path(tempfile.gettempdir()) / (app.name + ".before_prose_sweep")
        backup.write_bytes(src.encode("utf-8"))
        app.write_bytes(out.encode("utf-8"))
        en = dict(cat.EN)
        en.update(new)
        sw.write_catalog(ROOT / "srt_i18n_catalog.py", en, cat.PT_BR, cat.ES)
        print("applied; backup:", backup, "; EN keys:", len(en))


if __name__ == "__main__":
    os.chdir(ROOT)
    main(sys.argv[1:])

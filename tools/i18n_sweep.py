"""UI1 sweep: find the user-visible string literals of the app (ast) and replace them with t("key", …) calls; the
English texts go into srt_i18n_catalog.py (EN), merged with what is already there.

    python tools/i18n_sweep.py --list      # show what would change (and the count), change nothing
    python tools/i18n_sweep.py --apply     # rewrite the app and the catalog

The same detection (find_sites) is used by tests/test_i18n.py to prove that nothing is left behind.
Places that reach the screen: keyword text= / title= / label= / message=; the text argument of messagebox.*,
simpledialog.*, Tooltip(), _flat_btn, _link, _heading, _check (text and tip), _choice, _section, _panel_help, _dialog,
_set_verdict (title, sub), _log, _set_ov_card (chip, note, button), status_text.set / _names_status.set, .title();
and the first item of the tuples in rows / buttons lists (finish and failure messages).
"""
import ast
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
KEYWORDS = {"text", "title", "label", "message"}
ARGS = {   # callee name → positions of the user-visible arguments
    "Tooltip": (1,), "_flat_btn": (1,), "_link": (1,), "_heading": (1,), "_check": (1, 3), "_choice": (1,),
    "_section": (1,), "_panel_help": (1,), "_dialog": (0,), "_set_verdict": (0, 1), "_log": (0,),
    "_set_ov_card": (1, 3, 4), "title": (0,),
}
MODULES = {"messagebox": (0, 1), "simpledialog": (0, 1)}
SET_VARS = {"status_text", "_names_status"}
ROW_LISTS = {"rows", "buttons"}


def _letters(node) -> bool:
    if isinstance(node, ast.Constant) and isinstance(node.value, str):
        return bool(re.search(r"[A-Za-z]{2,}", node.value))
    if isinstance(node, ast.JoinedStr):
        return any(isinstance(v, ast.Constant) and re.search(r"[A-Za-z]{2,}", str(v.value)) for v in node.values)
    return False


def _literals(node):
    if isinstance(node, (ast.Constant, ast.JoinedStr)):
        if _letters(node):
            yield node
    elif isinstance(node, ast.IfExp):
        yield from _literals(node.body)
        yield from _literals(node.orelse)
    elif isinstance(node, ast.BinOp) and isinstance(node.op, ast.Add):
        yield from _literals(node.left)
        yield from _literals(node.right)


def _callee(call: ast.Call):
    f = call.func
    if isinstance(f, ast.Name):
        return f.id, None
    if isinstance(f, ast.Attribute):
        owner = f.value.attr if isinstance(f.value, ast.Attribute) else getattr(f.value, "id", None)
        return f.attr, owner
    return None, None


def find_sites(tree):
    """[(node, function name)] for every user-visible literal (not yet a t() call)."""
    sites = []
    funcs = []

    class V(ast.NodeVisitor):
        def visit_FunctionDef(self, node):
            funcs.append(node.name)
            self.generic_visit(node)
            funcs.pop()

        def visit_Call(self, node):
            name, owner = _callee(node)
            if name in ("t", "tn", "t_", "tn_"):
                return                                         # already translated
            fn = funcs[-1] if funcs else "module"
            pos = ()
            if owner in MODULES:
                pos = MODULES[owner]
            elif name in ARGS:
                pos = ARGS[name]
            elif name == "set" and owner in SET_VARS:
                pos = (0,)
            for p in pos:
                if p < len(node.args):
                    for lit in _literals(node.args[p]):
                        sites.append((lit, fn))
            for kw in node.keywords:
                if kw.arg in KEYWORDS:
                    for lit in _literals(kw.value):
                        sites.append((lit, fn))
            if name in ("append", "insert") and owner in ROW_LISTS:
                for a in node.args:
                    if isinstance(a, ast.Tuple) and a.elts:
                        for el in a.elts[:2] if owner == "rows" else a.elts[:1]:
                            for lit in _literals(el):
                                sites.append((lit, fn))
            self.generic_visit(node)

        def visit_Assign(self, node):
            if any(isinstance(tg, ast.Name) and tg.id in ROW_LISTS for tg in node.targets) and \
                    isinstance(node.value, (ast.List, ast.BinOp)):
                lst = node.value if isinstance(node.value, ast.List) else None
                for el in (lst.elts if lst else []):
                    if isinstance(el, ast.Tuple) and el.elts:
                        for sub in el.elts[:2] if any(isinstance(tg, ast.Name) and tg.id == "rows"
                                                      for tg in node.targets) else el.elts[:1]:
                            for lit in _literals(sub):
                                sites.append((lit, funcs[-1] if funcs else "module"))
            self.generic_visit(node)

        def visit_AugAssign(self, node):
            if isinstance(node.target, ast.Name) and node.target.id in ROW_LISTS and isinstance(node.value, ast.List):
                for el in node.value.elts:
                    if isinstance(el, ast.Tuple) and el.elts:
                        for lit in _literals(el.elts[0]):
                            sites.append((lit, funcs[-1] if funcs else "module"))
            self.generic_visit(node)

    V().visit(tree)
    seen, out = set(), []
    for node, fn in sites:
        k = (node.lineno, node.col_offset)
        if k not in seen:
            seen.add(k)
            out.append((node, fn))
    return out


def _slug(text: str, n: int = 6) -> str:
    words = re.findall(r"[A-Za-z0-9]+", text.lower())
    return "_".join(words[:n]) or "text"


def _area(fn: str) -> str:
    fn = fn.strip("_")
    for pre in ("build_", "show_", "update_", "on_"):
        if fn.startswith(pre):
            fn = fn[len(pre):]
    return re.sub(r"[^a-z0-9]+", "_", fn.lower()).strip("_") or "app"


def template_of(node, src: str):
    """(template text, [(name, expression source)]) for a Constant or a simple JoinedStr; None if too complex."""
    if isinstance(node, ast.Constant):
        return node.value.replace("{", "{{").replace("}", "}}"), []
    parts, args, names = [], [], {}
    for v in node.values:
        if isinstance(v, ast.Constant):
            parts.append(str(v.value).replace("{", "{{").replace("}", "}}"))
            continue
        if not isinstance(v, ast.FormattedValue):
            return None
        expr = ast.get_source_segment(src, v.value)
        if expr is None:
            return None
        if v.format_spec is not None and any(not isinstance(x, ast.Constant) for x in v.format_spec.values):
            return None
        spec = "".join(str(x.value) for x in v.format_spec.values) if v.format_spec is not None else ""
        conv = {115: "!s", 114: "!r", 97: "!a"}.get(v.conversion, "")
        if isinstance(v.value, ast.Name) and v.value.id.isidentifier() and v.value.id not in ("t", "tn"):
            name = v.value.id
        else:
            name = names.get(expr) or f"p{len([a for a in args if a[0].startswith('p') and a[0][1:].isdigit()])}"
        if expr not in names:
            names[expr] = name
            args.append((name, expr))
        parts.append("{" + names[expr] + conv + (":" + spec if spec else "") + "}")
    return "".join(parts), args


def sweep(src: str, catalog: dict):
    """(new source, {key: english}, [skipped (line, text)])."""
    tree = ast.parse(src)
    sites = find_sites(tree)
    by_text = {v: k for k, v in catalog.items()}
    lines = src.splitlines(keepends=True)
    starts = [0]
    for ln in lines:
        starts.append(starts[-1] + len(ln))

    def off(lineno, col):
        return starts[lineno - 1] + len(lines[lineno - 1].encode("utf-8")[:col].decode("utf-8"))

    edits, new, skipped = [], {}, []
    for node, fn in sites:
        tpl = template_of(node, src)
        if tpl is None:
            skipped.append((node.lineno, ast.get_source_segment(src, node)))
            continue
        text, args = tpl
        key = by_text.get(text)
        if key is None:
            base = f"{_area(fn)}.{_slug(text)}"
            key, k = base, 2
            while key in catalog or key in new:
                key, k = f"{base}_{k}", k + 1
            new[key] = text
            by_text[text] = key
        call = "t_(" + repr(key) + "".join(f", {n}={e}" for n, e in args) + ")"
        edits.append((off(node.lineno, node.col_offset), off(node.end_lineno, node.end_col_offset), call))
    edits.sort(reverse=True)
    out = src
    for a, b, rep in edits:
        out = out[:a] + rep + out[b:]
    return out, new, skipped


def write_catalog(path: Path, en: dict, pt: dict, es: dict):
    def dump(name, d):
        body = "".join(f"    {k!r}: {v!r},\n" for k, v in sorted(d.items()))
        return f"{name} = {{\n{body}}}\n"
    path.write_text('"""SRT Studio interface texts (v0.10.1 · UI1). Generated by tools/i18n_sweep.py, then translated. '
                    'Keys are stable names; {placeholders} must be the same in the three catalogs."""\n# flake8: noqa\n\n'
                    + dump("EN", en) + "\n" + dump("PT_BR", pt) + "\n" + dump("ES", es), encoding="utf-8", newline="\n")


def prose_left(src: str) -> list:
    """Sentence-like string literals that are not (yet) translated: outside t_() calls, not docstrings, not regular
    expressions or format codes. [(line, function, text)] — the work that remains after the call-site sweep."""
    tree = ast.parse(src)
    inside_t, skip = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            name, owner = _callee(node)
            if name in ("t", "tn", "t_", "tn_") or (owner == "re" and name in ("compile", "search", "match", "sub",
                                                                                   "findall", "fullmatch", "split")):
                for sub in ast.walk(node):
                    inside_t.add(id(sub))
        if isinstance(node, (ast.FunctionDef, ast.ClassDef, ast.Module)) and node.body and \
                isinstance(node.body[0], ast.Expr) and isinstance(node.body[0].value, ast.Constant):
            skip.add(id(node.body[0].value))
        if isinstance(node, ast.Dict):
            for k in node.keys:
                if k is not None:
                    skip.add(id(k))
    funcs = {}
    for fn in ast.walk(tree):
        if isinstance(fn, ast.FunctionDef):
            for sub in ast.walk(fn):
                funcs.setdefault(id(sub), fn.name)
    out = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in inside_t \
                and id(node) not in skip:
            v = node.value
            if re.search(r"[A-Za-z]{3,} [A-Za-z]{2,}", v) and not re.search(r"\\[dws(]|\[\^|\(\?", v):
                out.append((node.lineno, funcs.get(id(node), "module"), v))
    return sorted(out)


def main(argv):
    if "--prose" in argv:
        app = next(p for p in sorted(ROOT.glob("srt_studio_v*.py")))
        left = prose_left(app.read_bytes().decode("utf-8"))
        from collections import Counter
        print(f"{len(left)} sentence-like literals not translated yet")
        for fn, n in Counter(f for _, f, _ in left).most_common(40):
            print(f"  {n:4}  {fn}")
        return
    app = next(p for p in sorted(ROOT.glob("srt_studio_v*.py")))
    cat_path = ROOT / "srt_i18n_catalog.py"
    en, pt, es = {}, {}, {}
    if cat_path.exists():
        ns = {}
        exec(compile(cat_path.read_text(encoding="utf-8"), str(cat_path), "exec"), ns)
        en, pt, es = ns.get("EN", {}), ns.get("PT_BR", {}), ns.get("ES", {})
    raw = app.read_bytes()
    src = raw.decode("utf-8")                            # bytes as they are: CRLF / LF kept (CLAUDE.md section 3)
    print("line endings:", "CRLF" if b"\r\n" in raw else "LF", "| BOM:", raw.startswith(b"\xef\xbb\xbf"))
    out, new, skipped = sweep(src, en)
    print(f"{app.name}: {len(new)} new texts, {len(skipped)} skipped (too complex for the tool)")
    if "--list" in argv:
        for k, v in list(new.items())[:4000]:
            print(f"  {k} = {v!r}")
    for line, text in skipped:
        print(f"  SKIPPED line {line}: {text[:120]}")
    if "--apply" in argv:
        if "from srt_i18n import" not in out:
            out = out.replace("import srt_media  # noqa: E402", "import srt_media  # noqa: E402", 1)
            anchor = out.index("import srt_media  # noqa: E402")
            eol = out.index("\n", anchor) + 1
            out = out[:eol] + "from srt_i18n import t, tn  # noqa: E402  (v0.10.1 · UI1: interface languages)\n" + out[eol:]
        compile(out, str(app), "exec")                       # never write a broken file
        import tempfile
        backup = Path(tempfile.gettempdir()) / (app.name + ".before_i18n_sweep")
        backup.write_bytes(raw)                              # a copy of the file as it was, outside the project
        print("backup:", backup)
        data = out.encode("utf-8")
        assert b"\x00" not in data and b"\x08" not in data
        app.write_bytes(data)
        en.update(new)
        write_catalog(cat_path, en, pt, es)
        print("written:", app.name, cat_path.name, f"(EN {len(en)} keys)")


if __name__ == "__main__":
    main(sys.argv)

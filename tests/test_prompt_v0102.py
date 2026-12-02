"""v0.10.2 · RS2 (length budget), RS5 (idioms rule), RS6 (context window, batch label, notes), QC10 (re-split flag):
the translation prompt and the batch function with a fake client (no network, no key)."""
import importlib.util
import json
import pathlib
import re
import sys
import types

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
pytest.importorskip("tkinter")


def _load():
    repo = ROOT / "srt_studio.py"
    path = repo if repo.exists() else sorted(ROOT.glob("srt_studio_v*.py"))[-1]
    spec = importlib.util.spec_from_file_location("srt_translator", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["srt_translator"] = mod
    spec.loader.exec_module(mod)
    return mod


st = _load()
import srt_quality as Q  # noqa: E402

MODEL = {"id": "claude-haiku-5-5", "max_tokens": 16000, "structured": True}


def blk(i, start_s, end_s, *lines):
    return {"id": str(i), "timestamp": st.make_timestamp(int(start_s * 1000), int(end_s * 1000)),
            "text_lines": list(lines)}


class Fake:
    """Records every request; answers each key with 'PT …' lines (or as told by `reply`)."""

    def __init__(self, reply=None):
        self.requests = []
        self.reply = reply
        self.messages = self

    def create(self, **kw):
        user = kw["messages"][0]["content"]
        self.requests.append({"system": kw["system"][0]["text"], "user": user})
        body = user.split("SUBTITLES:\n\n", 1)[-1]
        out = [{"k": m.group(1), "lines": ["PT " + ln for ln in m.group(2).split("\n")]}
               for m in re.finditer(r"\[([a-z]\d\d)\][^\n]*\n(.*?)(?=\n\n\[|\Z)", body, re.S)]
        stop = "end_turn"
        if self.reply:
            out, stop = self.reply(len(self.requests), out, user)
        usage = types.SimpleNamespace(input_tokens=10, output_tokens=10, cache_read_input_tokens=0,
                                      cache_creation_input_tokens=0)
        return types.SimpleNamespace(stop_reason=stop, usage=usage,
                                     content=[types.SimpleNamespace(type="text", text=json.dumps({"blocks": out}))])


def run(blocks, client, **opts):
    return st.claude_translate_batch(client, blocks, "English", "Portuguese", MODEL, [], "", True, st.UsageTotals(),
                                     opts=opts)


def test_rs2_budget_on_each_label_and_the_rule():
    prof = Q.profile_for("streaming", "pt-BR")
    b = [blk(1, 1, 3.1, "Hello there."), blk(2, 4, 4.5, "Hi.")]
    text, items = st.build_batch_prompt(b, True, prof)
    assert f"[{items[0][3]}] (2.1 s, max 35 chars)" in text            # 2.1 s × 17 cps
    assert f"[{items[1][3]}] (0.5 s, max 8 chars)" in text
    long = [blk(1, 0, 20, "x")]
    assert "max 84 chars" in st.build_batch_prompt(long, True, prof)[0]  # capped by 2 lines × 42
    assert "(" not in st.build_batch_prompt(b, True)[0]                  # no profile: labels as before
    sysp = st.build_system_prompt("English", "Portuguese", [])
    assert "Subtitles are condensed, not transcripts" in sysp and "a negation, a number or the point of a joke" in sysp


def test_rs5_idioms_rule():
    sysp = st.build_system_prompt("English", "Portuguese", [])
    assert "Idioms, proverbs, wordplay and culture-specific references" in sysp
    assert "translate the meaning, never the literal words" in sysp


def test_rs6_notes_in_the_system_prompt_only_when_given():
    assert "Notes from the user" not in st.build_system_prompt("English", "Portuguese", [])
    s = st.build_system_prompt("English", "Portuguese", [], "1950s noir, formal; {the boss} uses slang" + "x" * 600)
    assert "Notes from the user about this film" in s and "{the boss}" in s
    assert len(s.split("follow them:\n", 1)[1].rstrip("\n")) == st.NOTES_MAX     # at the end of the prompt


def test_rs6_window_marked_context_only_with_label_and_count():
    c = Fake()
    batch = [blk(i, i * 3, i * 3 + 2, f"Line {i}") for i in range(10, 13)]
    run(batch, c, window=(["before a", "before b"], ["after a"]))
    u = c.requests[0]["user"]
    assert "CONTEXT ONLY" in u and "do not translate them" in u
    assert u.index("Before this batch:") < u.index("CURRENT INPUT") < u.index("SUBTITLES:")
    keys = re.findall(r"\[([a-z]\d\d)\]", u.split("SUBTITLES:")[1])
    assert f"CURRENT INPUT: return exactly 3 blocks, keys {keys[0]} to {keys[-1]}." in u
    assert "before a" not in u.split("SUBTITLES:")[1]                   # never inside the batch
    assert "Lines marked as context only" in c.requests[0]["system"]


def test_rs6_resend_after_a_bad_reply_has_no_window():
    def reply(n, out, user):
        return ([], "refusal") if n == 1 else (out, "end_turn")
    c = Fake(reply)
    batch = [blk(1, 0, 2, "One"), blk(2, 3, 5, "Two")]
    res = run(batch, c, window=(["ctx before"], ["ctx after"]))
    assert "ctx before" in c.requests[0]["user"]
    assert all("ctx before" not in r["user"] and "CONTEXT ONLY" not in r["user"] for r in c.requests[1:])
    assert [b["text_lines"] for b in res] == [["PT One"], ["PT Two"]]


def test_rs6_context_lines_skip_refused_and_passthrough_blocks():
    blocks = [blk(1, 0, 1, "<i>One</i>"), blk(2, 2, 3, "♪"), blk(3, 4, 5, "Three", "and more"), blk(4, 6, 7, "Four")]
    blocks[3]["_refused"] = True
    assert st.context_lines(blocks, -3, 4) == ["One", "Three and more"]
    assert st.context_lines(blocks, 0, 4, skip={0}) == ["Three and more"]


def test_rs6_window_is_the_5_blocks_before_and_3_after():
    blocks = [blk(i, i * 3, i * 3 + 2, f"Line {i}") for i in range(12)]
    lo = 5
    before = st.context_lines(blocks, lo - st.CONTEXT_BEFORE, lo)
    after = st.context_lines(blocks, lo + 5, lo + 5 + st.CONTEXT_AFTER)
    assert before == [f"Line {i}" for i in range(0, 5)] and after == ["Line 10", "Line 11"]


def test_qc10_resplit_reply_is_flagged_not_retried():
    def reply(n, out, user):
        out[0]["lines"] = ["PT a", "PT b", "PT c"]                        # 3 lines for a 2-line block
        return out, "end_turn"
    res = run([blk(1, 0, 3, "Hello", "there")], Fake(reply))
    assert res[0].get("_resplit") and len(res[0]["text_lines"]) == 2
    ok = run([blk(1, 0, 3, "Hello", "there")], Fake())
    assert not ok[0].get("_resplit")


def test_estimate_counts_the_extra_prompt_text():
    blocks = [blk(i, i * 3, i * 3 + 2, f"Some subtitle text number {i}") for i in range(100)]
    cat = st.Catalog.__new__(st.Catalog)
    cat.price = lambda mid: {"input": 1.0, "output": 5.0, "source": "test"}
    base = st.estimate_cost(blocks, "m", cat, window=False)
    full = st.estimate_cost(blocks, "m", cat, budget=Q.profile_for("streaming", "pt"), notes="noir")
    assert full["input_tokens"] > base["input_tokens"] * 1.15


def test_qc9_qc10_in_the_translation_qc():
    src = [blk(1, 0, 2, "Hello"), blk(2, 3, 5, "World"), blk(3, 6, 8, "Again")]
    out = [blk(1, 0, 2, "שלום عالم"), blk(2, 3, 5, "עולם John"), blk(3, 6, 8, "שוב")]
    out[2]["_resplit"] = True
    kinds = [(i, k) for i, k, _ in st.qc_report(src, out, ["John"], True, "he-IL")]
    assert (0, "wrong_script") in kinds and (1, "wrong_script") not in kinds and (2, "resplit") in kinds
    out[0]["_refused"] = True                                             # RF1 blocks are skipped
    assert (0, "wrong_script") not in [(i, k) for i, k, _ in st.qc_report(src, out, [], True, "he-IL")]
    assert not [k for _, k, _ in st.qc_report(src, out, [], True) if k == "wrong_script"]   # no target: no QC9


# ── RS4 Shorten with AI (fake client) ───────────────────────────────────────

def _item(lines, src=("Hello there, my good old friend",)):
    return {"index": 0, "key": "b78", "src_lines": list(src), "lines": list(lines), "sec": 1.5, "cap": 25,
            "before": ["before line"], "after": ["after line"]}


def test_rs4_request_has_the_bbc_rules_budget_and_context():
    system, user = st.build_shorten_request(_item(["Olá, meu caro e velho amigo"]), "English", "Portuguese",
                                            ["Ashley"], "noir")
    for rule in ("Prefer verbatim", "first and last words", "names used to address people", "Edit evenly",
                 "register, era and dialect", "punchlines and catchphrases"):
        assert rule in system
    assert "Ashley" in system and "noir" in system
    assert "at most 25 characters" in user and "[b78] (1.5 s, max 25 chars)" in user
    assert user.index("CONTEXT ONLY") < user.index("SOURCE (English)") < user.index("SUBTITLES:")


def _fake_shorten(lines_out, stop="end_turn"):
    def reply(n, out, user):
        return ([{"k": "b78", "lines": lines_out}] if lines_out is not None else []), stop
    return Fake(reply)


def test_rs4_line_count_names_and_refusal():
    two = _item(["<i>Olá, meu caro", "e velho amigo Ashley</i>"])
    r = st.claude_shorten_block(_fake_shorten(["Olá, amigo Ashley"]), two, "English", "Portuguese", MODEL, ["Ashley"],
                                st.UsageTotals())
    assert len(r["lines"]) == 2 and r["lines"][0].startswith("<i>") and r["lines"][-1].endswith("</i>")
    lost = st.claude_shorten_block(_fake_shorten(["Olá", "amigo"]), two, "English", "Portuguese", MODEL, ["Ashley"],
                                   st.UsageTotals())
    assert "error" in lost and "Ashley" in lost["error"]                     # a name would be lost: refused
    ref = st.claude_shorten_block(_fake_shorten(None, "refusal"), two, "English", "Portuguese", MODEL, [],
                                  st.UsageTotals())
    assert ref == {"declined": True}


# ── UX1 "Sub from video" ────────────────────────────────────────────────────

def test_ux1_target_track_exact_and_base_code():
    T = lambda lang, lines=100, **k: dict({"text": True, "file": f"{lang}.srt", "language": lang, "lines": lines,  # noqa: E731
                                           "forced": False}, **k)
    tracks = [T("eng"), T("por", 300), T("pt-BR", 200), T("spa", forced=True)]
    tr, exact = st.target_track(tracks, "pt-BR")
    assert tr["language"] in ("por", "pt-BR")
    only_por = [T("eng"), T("por")]
    tr, exact = st.target_track(only_por, "pt-BR")
    assert tr["language"] == "por" and exact is False                     # base-code match: "a Portuguese track"
    tr, exact = st.target_track([T("pt-BR")], "pt-BR")
    assert exact is True
    assert st.target_track([T("spa", forced=True)], "es-ES") == (None, False)   # forced tracks never count
    assert st.target_track([T("eng")], "pt-BR") == (None, False)


def test_ux1_old_names_are_gone():
    import srt_i18n_catalog as cat
    for d in (cat.EN,):
        bad = [k for k, v in d.items() if "Track in a video" in v or re.search(r"(?<!Sub )[Ff]rom video…", v)]
        assert not bad, bad
    readme = ROOT / "README.md"
    if readme.exists():                               # a copy without the README (e.g. a test folder) skips this part
        assert "Track in a video" not in readme.read_text(encoding="utf-8")

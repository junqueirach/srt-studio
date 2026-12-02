"""Unit tests for the pure (non-GUI, non-network) parts of srt_translator.py.

Run:  python -m pytest tests -v
They need neither an API key nor the anthropic/requests packages.
"""
import importlib.util
import json
import pathlib
import re
import os
import sys
import threading

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]


def _version_key(path) -> tuple:
    """Numeric version from a file name: srt_translator_v0.10.0.py → (0, 10, 0)."""
    m = re.search(r"_v(\d+(?:\.\d+)*)\.py$", pathlib.Path(path).name)
    return tuple(int(x) for x in m.group(1).split(".")) if m else ()


def _candidates(root) -> list:
    """The repo file (srt_studio.py, or the older srt_translator.py) first, then the versioned dev files,
    newest version first. All name patterns are accepted: srt_studio_v0.9.0.py (from v0.9.0),
    srt_translator_v0.8.1.py and the older srt_translator_gui_v0.8.0.py."""
    versioned = [p for pat in ("srt_studio_v*.py", "srt_translator_v*.py", "srt_translator_gui_v*.py")
                 for p in root.glob(pat)]
    return ([root / "srt_studio.py", root / "srt_translator.py"]
            + sorted(versioned, key=_version_key, reverse=True))


def _load_module():
    for path in _candidates(ROOT):
        if path.exists():
            spec = importlib.util.spec_from_file_location("srt_translator", path)
            mod = importlib.util.module_from_spec(spec)
            sys.modules["srt_translator"] = mod
            spec.loader.exec_module(mod)
            return mod
    raise FileNotFoundError("srt_studio_v*.py / srt_translator.py not found")


pytest.importorskip("tkinter")
st = _load_module()


# ── SRT parsing / writing ────────────────────────────────────────────

SAMPLE = """\ufeff1
00:00:02,145 --> 00:00:07,185
This programme contains
some strong language

2
00:00:08,225 --> 00:00:12,105
[door slams]

3
00:00:20,225 --> 00:00:23,185

4
00:00:23,185 --> 00:00:25,745
<i>the aircraft I was in,</i>
British Airways,
"""


def test_parse_keeps_empty_blocks_and_strips_bom():
    blocks = st.parse_srt_text(SAMPLE)
    assert [b["id"] for b in blocks] == ["1", "2", "3", "4"]
    assert blocks[0]["text_lines"] == ["This programme contains", "some strong language"]
    assert blocks[2]["text_lines"] == []


def test_write_then_parse_roundtrip(tmp_path):
    blocks = st.parse_srt_text(SAMPLE)
    out = tmp_path / "x.srt"
    st.write_srt(blocks, str(out))
    again, enc = st.parse_srt(str(out))
    assert enc == "utf-8-sig"
    assert [b["timestamp"] for b in again] == [b["timestamp"] for b in blocks]
    assert [b["text_lines"] for b in again] == [b["text_lines"] for b in blocks]


def test_timestamp_ms():
    assert st.timestamp_ms("00:01:02,345 --> 00:01:04,000") == (62345, 64000)
    assert st.timestamp_ms("garbage") == (0, 0)


# ── Output naming ────────────────────────────────────────────────────

@pytest.mark.parametrize("stem,expected", [
    ("Movie.en", "Movie"),
    ("Movie.en-US", "Movie"),
    ("Movie.eng.sdh", "Movie"),
    ("Movie.2023", "Movie.2023"),
    ("Movie (2023) [1080p].en", "Movie (2023) [1080p]"),
    ("Movie", "Movie"),
])
def test_strip_language_tag(stem, expected):
    assert st.strip_language_tag(stem) == expected


def test_default_output_name():
    assert st.default_output_name(str(pathlib.Path("x") / "Movie.en.srt"), "pt-BR") == "Movie.pt-BR.srt"


# ── Cues, tags, passthrough ──────────────────────────────────────────

@pytest.mark.parametrize("line,cue", [
    ("[door slams]", True),
    ("(laughs)", True),
    ("APPLAUSE", True),
    ("CHEERING AND APPLAUSE", True),
    ("MAN ON TV:", True),
    ("Hello there", False),
    ("- OK.", False),
    ("♪", False),
    ("1999", False),
])
def test_is_cue(line, cue):
    assert st.is_cue(line) is cue


def test_passthrough_rules():
    assert st.is_passthrough("") is True
    assert st.is_passthrough("...") is True
    assert st.is_passthrough("♪ ♪") is True
    assert st.is_passthrough("[door slams]", translate_cues=True) is False   # v0.7.0 fix
    assert st.is_passthrough("[door slams]", translate_cues=False) is True
    assert st.is_passthrough("<i>Hello</i>") is False


def test_protect_and_restore_tags():
    core, tags = st.protect_tags("<i>Hello</i> {\\an8}world")
    assert core == "{T1}Hello{T2} {T3}world"
    assert st.restore_tags("{T1}Olá{T2} {T3}mundo", tags) == "<i>Olá</i> {\\an8}mundo"
    # placeholder lost by the model: tags are re-attached, nothing is left behind
    assert st.restore_tags("Olá mundo", tags) == "{\\an8}<i>Olá mundo</i>"
    assert "{T" not in st.restore_tags("Olá {T9} mundo", tags)


# ── Glossary ─────────────────────────────────────────────────────────

def test_parse_glossary_dedup_and_split():
    assert st.parse_glossary("Arif Naqvi\nOxford University, Abraaj\n\narif naqvi\n• Dubai") == \
        ["Arif Naqvi", "Oxford University", "Abraaj", "Dubai"]


def test_glossary_violations():
    terms = ["Arif Naqvi", "Oxford"]
    assert st.glossary_violations("Arif Naqvi went to Oxford.", "Arif Naqvi foi para Oxford.", terms) == []
    assert st.glossary_violations("Arif Naqvi went to Oxford.", "Arif Naqvi foi para Oxônia.", terms) == ["Oxford"]
    assert st.glossary_violations("No names here.", "Sem nomes aqui.", terms) == []


def test_sidecar_path():
    assert st.glossary_sidecar_path(str(pathlib.Path("x") / "Movie.en.srt")).name == "Movie.names.txt"


# ── Models & pricing ─────────────────────────────────────────────────

@pytest.mark.parametrize("s,key", [
    ("claude-haiku-5-5", "haiku 5.5"),
    ("claude-haiku-4-5-20251001", "haiku 4.5"),
    ("claude-sonnet-4-20250514", "sonnet 4"),
    ("claude-opus-5", "opus 5"),
    ("Claude Haiku 5.5 (for prompts up to 100,000 tokens)", "haiku 5.5"),
    ("Claude Opus 4.1 ([retired](x))", "opus 4.1"),
    ("gpt-4", ""),
])
def test_model_family_key(s, key):
    assert st.model_family_key(s) == key


PRICING_MD = """\
## Model pricing

| Model | Base input tokens | 5m cache writes | 1h cache writes | Cache hits and refreshes | Output tokens |
| :--- | :--- | :--- | :--- | :--- | :--- |
| Claude Haiku 5.5 (for prompts up to 100,000 tokens) | $0.10 / MTok | $0.125 / MTok | $0.20 / MTok | $0.01 / MTok | $0.50 / MTok |
| Claude Haiku 5.5 (for prompts over 100,000 tokens) | $0.50 / MTok | $0.625 / MTok | $1 / MTok | $0.05 / MTok | $2.50 / MTok |
| Claude Sonnet 5 | $2 / MTok<sup>3</sup> | $2.50 / MTok | $4 / MTok | $0.20 / MTok | $10 / MTok |

## Other table

| Model | Something | Else |
| --- | --- | --- |
| Claude Opus 5.5 | $8 / MTok | $40 / MTok |
"""


def test_parse_pricing_markdown():
    prices = st.parse_pricing_markdown(PRICING_MD)
    assert prices["haiku 5.5"] == {"input": 0.10, "cache_write": 0.125, "cache_read": 0.01, "output": 0.50}
    assert prices["sonnet 5"]["output"] == 10.0
    assert "opus 5.5" not in prices          # second table has a different header


def test_catalog_price_precedence_and_fallback(tmp_path, monkeypatch):
    cat = st.Catalog({})
    assert cat.price("claude-haiku-5-5")["source"] == "built-in"
    cat.prices = {"haiku 5.5": {"input": 0.2, "output": 1.0}}
    cat.prices_source = "live"
    p = cat.price("claude-haiku-5-5")
    assert (p["input"], p["source"]) == (0.2, "live")
    cat.override = {"haiku 5.5": {"input": 9, "output": 9}}
    assert cat.price("claude-haiku-5-5")["source"] == "override"
    assert cat.price("claude-unknown-9")["input"] is None


def test_catalog_pick_default():
    cat = st.Catalog({})
    assert cat.pick_default("claude-sonnet-4-20250514") == st.DEFAULT_MODEL    # retired id falls back
    assert cat.pick_default("claude-sonnet-5-5") == "claude-sonnet-5-5"


def test_estimate_cost_approx():
    blocks = st.parse_srt_text(SAMPLE)
    est = st.estimate_cost(blocks, "claude-haiku-5-5", st.Catalog({}), batch_size=2)
    assert est["method"] == "approx"
    assert est["total_cost"] > 0
    assert est["n_batches"] == 2


# ── Prompt building & response handling ──────────────────────────────

def test_build_batch_prompt_skips_passthrough_and_protects_tags():
    blocks = st.parse_srt_text(SAMPLE)
    prompt, items = st.build_batch_prompt(blocks, translate_cues=True)
    assert "[b78]\nThis programme contains\nsome strong language" in prompt
    assert "[c15]\n[door slams]" in prompt
    assert "{T1}the aircraft I was in,{T2}" in prompt
    assert [i for i, _, _, _ in items] == [0, 1, 3]       # empty block 3 skipped
    assert [k for _, _, _, k in items] == ["b78", "c15", "d52"]


def test_block_keys_unique_and_non_sequential():
    keys = [st.block_key(n) for n in range(1, 60)]
    assert len(set(keys)) == len(keys)
    assert not any(k[1:] == f"{n:02d}" for n, k in enumerate(keys, 1))


def test_rewrap():
    assert st.rewrap(["one line only"], 1) == ["one line only"]
    out = st.rewrap(["a fairly long sentence that was returned", "as three", "lines"], 2)
    assert len(out) == 2 and " ".join(out).split() == "a fairly long sentence that was returned as three lines".split()
    assert st.rewrap(["only"], 2) == ["only", ""]
    assert st.rewrap(["x y z w"], 4) == ["x", "y", "z", "w"]


def test_parse_json_blocks_tolerant():
    raw = 'Sure:\n{"blocks":[{"k":"b78","lines":["a","b"]},{"k":"[c15]","lines":["c"]}]}'
    assert st._parse_json_blocks(raw) == {"b78": ["a", "b"], "c15": ["c"]}
    assert st._parse_json_blocks("nonsense") == {}


def test_context_window_text():
    ctx = [{"timestamp": "00:00:00,000 --> 00:00:02,000", "text_lines": ["early"]},
           {"timestamp": "00:01:00,000 --> 00:01:02,000", "text_lines": ["middle"]},
           {"timestamp": "00:05:00,000 --> 00:05:02,000", "text_lines": ["late"]}]
    assert st.context_window_text(ctx, 60_000, 61_000) == "middle"
    # no overlap at all → proportional fallback still returns something
    assert st.context_window_text(ctx, 3_000_000, 3_001_000, 0.9, 1.0) != ""


class _FakeUsage:
    input_tokens = 10
    output_tokens = 5
    cache_read_input_tokens = 0
    cache_creation_input_tokens = 0


class _FakeResp:
    def __init__(self, text, stop="end_turn"):
        self.stop_reason = stop
        self.usage = _FakeUsage()
        self.content = [type("B", (), {"type": "text", "text": text})()]


class _FakeClient:
    def __init__(self, responses):
        self._responses = list(responses)
        self.calls = []
        self.messages = self

    def create(self, **kw):
        self.calls.append(kw)
        return self._responses.pop(0)


def test_claude_translate_batch_rewraps_and_flags(monkeypatch):
    blocks = st.parse_srt_text(SAMPLE)
    model = st._BUILTIN_MODELS[0]
    resp = _FakeResp('{"blocks":[{"k":"b78","lines":["Este programa contém linguagem forte"]},'
                     '{"k":"c15","lines":["[porta bate]"]}]}')     # key d52 (3rd item) missing
    client = _FakeClient([resp])
    usage = st.UsageTotals()
    out = st.claude_translate_batch(client, blocks, "English", "Portuguese", model, ["British Airways"],
                                    "", True, usage)
    assert len(out[0]["text_lines"]) == 2                       # one line came back → rewrapped to 2
    assert out[1]["text_lines"] == ["[porta bate]"]
    assert out[3].get("_untranslated") is True                  # missing → flagged for QC
    assert out[3]["text_lines"] == blocks[3]["text_lines"]
    assert usage.calls == 1 and usage.input == 10
    kw = client.calls[0]
    assert kw["thinking"] == {"type": "disabled"}
    assert kw["output_config"]["format"]["type"] == "json_schema"
    assert "British Airways" in kw["system"][0]["text"]


def test_claude_translate_batch_splits_on_max_tokens():
    blocks = st.parse_srt_text(SAMPLE)
    model = st._BUILTIN_MODELS[0]
    client = _FakeClient([
        _FakeResp("", stop="max_tokens"),
        _FakeResp('{"blocks":[{"k":"b78","lines":["A","B"]},{"k":"c15","lines":["[C]"]}]}'),
        _FakeResp('{"blocks":[{"k":"b78","lines":["D","E"]}]}'),
    ])
    out = st.claude_translate_batch(client, blocks, "English", "Portuguese", model, [], "", True, st.UsageTotals())
    assert len(client.calls) == 3
    assert out[0]["text_lines"] == ["A", "B"]
    assert out[3]["text_lines"] == ["<i>D</i>", "E"]


def test_claude_translate_batch_refusal():
    # v0.10.1 (RF1): a refusal no longer raises; every block the model keeps declining stays in the original
    blocks = st.parse_srt_text(SAMPLE)
    client = _FakeClient([_FakeResp("", stop="refusal") for _ in range(60)])
    out = st.claude_translate_batch(client, blocks, "English", "Portuguese", st._BUILTIN_MODELS[0], [], "", True,
                                    st.UsageTotals())
    translatable = [i for i, b in enumerate(blocks) if st.build_batch_prompt([b], True)[1]]
    assert translatable and all(out[i].get("_refused") for i in translatable)
    assert [b["text_lines"] for b in out] == [b["text_lines"] for b in blocks]


# ── Quality control ──────────────────────────────────────────────────

def test_qc_report_flags_unchanged_and_names():
    src = st.parse_srt_text(SAMPLE)
    out = [dict(b, text_lines=b["text_lines"][:]) for b in src]
    out[0]["text_lines"] = ["Este programa contém", "linguagem forte"]
    out[1]["text_lines"] = ["[porta bate]"]
    out[3]["text_lines"] = ["<i>the aircraft I was in,</i>", "British Airways,"]   # unchanged
    report = st.qc_report(src, out, ["British Airways"], True)
    kinds = {(i, k) for i, k, _ in report}
    assert (3, "unchanged") in kinds
    assert (0, "unchanged") not in kinds
    out[3]["text_lines"] = ["<i>o avião em que eu estava,</i>", "Linhas Aéreas Britânicas,"]
    report = st.qc_report(src, out, ["British Airways"], True)
    assert [(i, k) for i, k, _ in report] == [(3, "name")]


def test_qc_flags_missing_year():
    src = [{"id": "1", "timestamp": "t", "text_lines": ["On 10th April 2019, the plane landed."]}]
    out = [{"id": "1", "timestamp": "t", "text_lines": ["Em 10 de abril de 2018, o avião pousou."]}]
    assert [(k, d) for _, k, d in st.qc_report(src, out, [], True)] == [("number", "missing: 2019")]


def test_qc_ignores_short_or_passthrough_blocks():
    src = [{"id": "1", "timestamp": "t", "text_lines": ["OK."]},
           {"id": "2", "timestamp": "t", "text_lines": ["..."]}]
    assert st.qc_report(src, [dict(b) for b in src], [], True) == []


def test_usage_totals_cost():
    u = st.UsageTotals()
    u.add(_FakeUsage())
    price = {"input": 1.0, "output": 2.0, "cache_read": 0.1, "cache_write": 1.25}
    assert u.cost(price) == pytest.approx((10 * 1.0 + 5 * 2.0) / 1e6)
    assert u.cost({"input": None}) is None


# ── v0.8.1 · A2: version-safe loader ────────────────────────────────

def test_loader_sorts_versions_as_numbers(tmp_path):
    for name in ("srt_translator_gui_v0.8.0.py", "srt_studio_v0.9.0.py",
                 "srt_studio_v0.10.0.py", "srt_translator_v0.8.1.py"):
        (tmp_path / name).write_text("", encoding="utf-8")
    order = [p.name for p in _candidates(tmp_path)[2:]]
    assert order == ["srt_studio_v0.10.0.py", "srt_studio_v0.9.0.py",
                     "srt_translator_v0.8.1.py", "srt_translator_gui_v0.8.0.py"]


def test_loader_picks_this_version():
    assert st.APP_VERSION == "v0.10.2"


# ── v0.8.1 · A1: safe writes ────────────────────────────────────────

def test_save_config_threads_keep_every_key(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "CONFIG_PATH", tmp_path / "cfg.json")
    threads = [threading.Thread(target=st.save_config, args=({f"key{i}": i},)) for i in range(20)]
    for th in threads:
        th.start()
    for th in threads:
        th.join()
    data = json.loads((tmp_path / "cfg.json").read_text(encoding="utf-8"))
    assert all(data[f"key{i}"] == i for i in range(20))
    assert data["config_version"] == st.CONFIG_VERSION
    assert not list(tmp_path.glob("*.tmp"))


def test_corrupt_config_is_kept_and_reported(tmp_path, monkeypatch):
    cfg = tmp_path / "cfg.json"
    cfg.write_text('{"api_key": "abc", "glossary": ', encoding="utf-8")     # cut off
    monkeypatch.setattr(st, "CONFIG_PATH", cfg)
    monkeypatch.setattr(st, "CONFIG_WARNINGS", [])
    assert st.load_config() == {}
    copies = list(tmp_path.glob("cfg.json.corrupt-*"))
    assert len(copies) == 1 and copies[0].read_text(encoding="utf-8").startswith('{"api_key"')
    assert st.CONFIG_WARNINGS and "corrupt" in st.CONFIG_WARNINGS[0]
    st.save_config({"x": 1})                                               # repaired on the next save
    assert json.loads(cfg.read_text(encoding="utf-8"))["x"] == 1


def test_write_srt_failure_leaves_target_and_no_tmp(tmp_path):
    target = tmp_path / "out.srt"
    target.write_text("old", encoding="utf-8")
    bad = [{"id": "1", "timestamp": "00:00:01,000 --> 00:00:02,000", "text_lines": None}]   # not iterable
    with pytest.raises(TypeError):
        st.write_srt(bad, str(target))
    assert target.read_text(encoding="utf-8") == "old"
    assert not list(tmp_path.glob("*.tmp"))


def test_write_srt_to_missing_folder_raises(tmp_path):
    with pytest.raises(OSError):
        st.write_srt(st.parse_srt_text(SAMPLE), str(tmp_path / "missing" / "out.srt"))
    assert not list(tmp_path.rglob("*.tmp"))


# ── v0.8.1 · U3: cost and finish message ────────────────────────────

class _Usage:
    def __init__(self, i, o, cr=0, cw=0):
        self.input_tokens, self.output_tokens = i, o
        self.cache_read_input_tokens, self.cache_creation_input_tokens = cr, cw


HAIKU = {"input": 0.10, "output": 0.50, "cache_read": 0.01, "cache_write": 0.125, "source": "live"}


def test_usage_cost_includes_cache_exactly():
    u = st.UsageTotals()
    u.add(_Usage(29_810, 27_087, cr=12_400, cw=1_600))
    expected = (29_810 * 0.10 + 27_087 * 0.50 + 12_400 * 0.01 + 1_600 * 0.125) / 1e6
    assert u.cost(HAIKU) == pytest.approx(expected)
    assert u.calls == 1


def test_format_usd():
    assert st.format_usd(0.0171234) == "$0.0171"
    assert st.format_usd(1.234) == "$1.23"
    assert st.format_usd(1234.5) == "$1,234.50"
    assert st.format_usd(None) == "unknown"


def test_cost_ledger_total_and_breakdown():
    led = st.CostLedger()
    for kind, (i, o) in (("sample", (1000, 1000)), ("names", (2000, 100)), ("translation", (20_000, 18_000))):
        u = st.UsageTotals()
        u.add(_Usage(i, o))
        led.add(kind, "claude-haiku-5-5", u, HAIKU)
    run = (20_000 * 0.10 + 18_000 * 0.50) / 1e6
    smp = (1000 * 0.10 + 1000 * 0.50) / 1e6
    nam = (2000 * 0.10 + 100 * 0.50) / 1e6
    assert led.total() == pytest.approx(run + smp + nam)
    assert led.breakdown() == f"run {st.format_usd(run)} + sample {st.format_usd(smp)} + names {st.format_usd(nam)}"
    led.clear()
    assert led.entries == [] and led.total() == 0


def test_cost_ledger_unknown_price():
    led = st.CostLedger()
    u = st.UsageTotals()
    u.add(_Usage(10, 10))
    led.add("translation", "x", u, {"input": None})
    assert led.total() is None and "unknown" in led.breakdown()


def test_price_source_text():
    class Cat:
        prices_fetched_at = 1_789_000_000
    assert st.price_source_text(Cat, {**HAIKU, "source": "live"})[1] is True
    assert "Anthropic pricing page" in st.price_source_text(Cat, {**HAIKU, "source": "cache"})[0]
    text, ok = st.price_source_text(Cat, {**HAIKU, "source": "built-in"})
    assert not ok and "may be out of date" in text
    assert st.price_source_text(Cat, {**HAIKU, "source": "override"})[1] is True
    assert st.price_source_text(Cat, {"input": None, "source": "unknown"})[1] is False


def _result(**kw):
    base = {"engine": "claude", "sample": False, "cancelled": False, "ok": True, "saved_path": "C:/x/Movie.pt-BR.srt",
            "save_error": "", "flagged": 1, "total": 903, "cost": 0.0171}
    base.update(kw)
    return base


def test_finish_summary_cases():
    d, s = st.finish_summary(_result())
    assert d == "finished" and "Movie.pt-BR.srt" in s and "$0.0171" in s
    d, s = st.finish_summary(_result(sample=True, saved_path="", total=20))
    assert d is None and s.startswith("Sample done — 20 of 20 blocks translated") and "$0.0171" in s
    d, s = st.finish_summary(_result(cancelled=True, ok=False))
    assert d is None and s == "Cancelled — cost so far $0.0171"
    d, s = st.finish_summary(_result(ok=False, save_error="Permission denied", saved_path=""))
    assert d == "save_failed" and s.startswith("Not saved") and "Done" not in s
    d, s = st.finish_summary(_result(ok=False))
    assert d is None and "errors" in s
    d, s = st.finish_summary(_result(engine="free", cost=None))
    assert d == "finished" and "free" in s


def test_builtin_prices_checked():
    assert st._BUILTIN_PRICES["sonnet 5.5"]["cache_read"] == 0.10


# ── v0.8.1 · U4: names belong to one subtitle ───────────────────────

def test_saved_names_for(tmp_path):
    a, b = str(tmp_path / "A.en.srt"), str(tmp_path / "B.en.srt")
    cfg = {"file": a, "names": "Ashley\nJack"}
    assert st.saved_names_for(cfg, a) == "Ashley\nJack"
    assert st.saved_names_for(cfg, b) == ""
    assert st.saved_names_for("Old\nList", a) == ""          # v0.8.0 plain string is not restored
    assert st.saved_names_for(None, a) == ""


def test_names_unsaved():
    assert st.names_unsaved(["Ashley", "Jack"], ["ashley"]) is True
    assert st.names_unsaved(["Ashley"], ["Ashley", "Jack"]) is False
    assert st.names_unsaved([], []) is False


def test_same_file(tmp_path):
    p = tmp_path / "Movie.en.srt"
    assert st.same_file(str(p), str(tmp_path / "." / "Movie.en.srt"))
    assert not st.same_file(str(p), "")
    assert not st.same_file(str(p), str(tmp_path / "Other.srt"))


# ── v0.8.1 · U5: short model labels ─────────────────────────────────

def test_model_labels_short(tmp_path, monkeypatch):
    monkeypatch.setattr(st, "PRICING_OVERRIDE_PATH", tmp_path / "none.json")
    cat = st.Catalog({})
    for m in st._BUILTIN_MODELS:
        lab = cat.label(m["id"])
        assert len(lab) <= 45, lab
        assert m["display_name"] in cat.long_label(m["id"])
    assert cat.label("claude-haiku-5-5") == "Claude Haiku 5.5 · $0.10/$0.50 · 1M ★"
    assert cat.label("claude-sonnet-5-5") == "Claude Sonnet 5.5 · $2/$10 · 1M"


# ── Help is kept up to date (plan rule C) ───────────────────────────

def test_help_mentions_settings_and_tabs():
    # v0.9.0: every tab, every Settings page and option, the divider and the new features are explained
    for text in ("NEW IN v0.9.0", "NEW IN v0.8.1", "Subtitles tab", "Names", "Log", "Settings", "General",
                 "Output format", "Encoding", "AI notice", "Repair", "Remove ad and credit lines", "Files",
                 "Show a message when a translation finishes", "Total for this subtitle", "Divider",
                 "Reset layout", "Recent", "Sample from", "Save log", "Drag and drop", "Ctrl+O", "SRT Studio",
                 "ASS", "WebVTT", "MicroDVD", "OCR", "Save repaired copy", "Batch size", "workers"):
        assert text.lower() in st.HELP_TEXT.lower(), text


# ── v0.8.1 · encodings: UTF-16/UTF-32 files (Notepad "Unicode") ─────

ENC_TEXT = ("1\r\n00:00:12,400 --> 00:00:14,039\r\nPROFESSOR BRIAN COX: Why are we here?\r\n\r\n"
            "2\r\n00:00:14,120 --> 00:00:16,000\r\nVocê está aqui — ação, coração\r\n\r\n")


@pytest.mark.parametrize("data, enc_name", [
    (b"\xff\xfe" + ENC_TEXT.encode("utf-16-le"), "utf-16+bom"),
    (b"\xfe\xff" + ENC_TEXT.encode("utf-16-be"), "utf-16+bom"),
    (ENC_TEXT.encode("utf-16-le"), "utf-16-le"),
    (ENC_TEXT.encode("utf-16-be"), "utf-16-be"),
    (b"\xff\xfe\x00\x00" + ENC_TEXT.encode("utf-32-le"), "utf-32+bom"),
    (b"\xef\xbb\xbf" + ENC_TEXT.encode("utf-8"), "utf-8-sig"),
    (ENC_TEXT.encode("utf-8"), "utf-8-sig"),          # plain UTF-8 decodes with utf-8-sig too
    (ENC_TEXT.encode("cp1252"), "cp1252"),
])
def test_every_unicode_variant_loads(tmp_path, data, enc_name):
    p = tmp_path / "Movie.en.srt"
    p.write_bytes(data)
    blocks, enc = st.parse_srt(str(p))
    assert enc == enc_name
    assert len(blocks) == 2
    assert blocks[0]["timestamp"] == "00:00:12,400 --> 00:00:14,039"
    assert blocks[0]["text_lines"] == ["PROFESSOR BRIAN COX: Why are we here?"]
    assert blocks[1]["text_lines"] == ["Você está aqui — ação, coração"]


def test_decode_never_returns_nul_characters():
    text, _ = st.decode_subtitle_bytes(b"1\x00\r\x00\n\x00x\x00y" + b"\x00" * 3)
    assert "\x00" not in text


def test_utf16_output_roundtrip_is_utf8(tmp_path):
    src = tmp_path / "in.srt"
    src.write_bytes(b"\xff\xfe" + ENC_TEXT.encode("utf-16-le"))
    blocks, _ = st.parse_srt(str(src))
    out = tmp_path / "out.srt"
    st.write_srt(blocks, str(out))
    again, enc = st.parse_srt(str(out))
    assert enc == "utf-8-sig" and again == blocks


# ════════════════════════════════════════════════════════════════════
# v0.9.0
# ════════════════════════════════════════════════════════════════════

def _find_media():
    """The project's 'test media' folder: SRT_STUDIO_MEDIA if set, else the first 'test media' folder above
    this file (SRT Studio\\v.0.10.0\\tests → SRT Studio\\test media; also from archive\\v0.10.0\\tests)."""
    import os
    env = os.environ.get("SRT_STUDIO_MEDIA")
    if env:
        return pathlib.Path(env)
    for up in pathlib.Path(__file__).resolve().parents[1:4]:
        if (up / "test media").is_dir():
            return up / "test media"
    return pathlib.Path(__file__).resolve().parents[2] / "test media"


MEDIA = _find_media()
needs_media = pytest.mark.skipif(not MEDIA.exists(), reason="local test media not available")


def test_app_renamed():
    assert st.APP_NAME == "SRT Studio" and st.APP_VERSION == "v0.10.2"
    assert st.CONFIG_PATH.name == ".srt_studio_config.json"


def test_timestamp_ms_keeps_leading_zero_milliseconds():
    # v0.8.x read ",048" as 480 ms
    assert st.timestamp_ms("00:41:40,084 --> 00:41:45,048") == (2_500_084, 2_505_048)
    assert st.timestamp_ms("00:00:01,5 --> 00:00:02,05") == (1500, 2050)
    assert st.ms_to_srt_time(2_505_048) == "00:41:45,048"


def test_old_config_imported_once(tmp_path, monkeypatch):
    old, new = tmp_path / ".srt_translator_config.json", tmp_path / ".srt_studio_config.json"
    old.write_text(json.dumps({"api_key": "k", "target_lang": "pt-BR"}), encoding="utf-8")
    monkeypatch.setattr(st, "OLD_CONFIG_PATH", old)
    monkeypatch.setattr(st, "CONFIG_PATH", new)
    monkeypatch.setattr(st, "CONFIG_WARNINGS", [])
    cfg = st.load_config()
    assert cfg["api_key"] == "k" and new.exists() and old.exists()
    assert "imported" in st.CONFIG_WARNINGS[0]
    st.save_config({"api_key": "changed"})
    assert json.loads(old.read_text(encoding="utf-8"))["api_key"] == "k"      # old file never changed
    assert st.load_config()["api_key"] == "changed"


# ── L1 languages ─────────────────────────────────────────────────────

def _blocks(*lines):
    return [{"id": str(i + 1), "timestamp": st.make_timestamp(i * 2000, i * 2000 + 1500), "text_lines": [l]}
            for i, l in enumerate(lines)]


@pytest.mark.parametrize("text, code", [
    ("สวัสดีครับ คุณเป็นอย่างไรบ้าง วันนี้อากาศดีมาก", "th-TH"),
    ("Привет, как дела? Что ты здесь делаешь сегодня вечером", "ru-RU"),
    ("Привіт, як справи? Що ти тут робиш сьогодні ввечері, її єнот ґанок", "uk-UA"),
    ("Γεια σου, τι κάνεις σήμερα; Πού πηγαίνεις απόψε", "el-GR"),
    ("שלום, מה שלומך היום? לאן אתה הולך הערב", "he-IL"),
    ("مرحبا كيف حالك اليوم إلى أين أنت ذاهب", "ar-AR"),
    ("नमस्ते आप कैसे हैं आज आप कहाँ जा रहे हैं", "hi-IN"),
    ("안녕하세요 오늘 어떻게 지내세요 어디 가세요", "ko-KR"),
    ("こんにちは、今日はどこに行きますか。わたしはがっこうにいきます", "ja-JP"),
    ("你好，今天你要去哪里？我们这个时候说什么", "zh-CN"),
    ("你好，今天你要去哪裡？我們這個時候說什麼", "zh-TW"),
])
def test_detect_by_script(text, code):
    assert st.detect_language(_blocks(*([text] * 10))) == code


@pytest.mark.parametrize("text, code", [
    ("What is this? I will tell you where and when they would go, but not how.", "en-US"),
    ("Você não está aqui, isso é muito bom, então ele tem uma casa também.", "pt-BR"),
    ("Pero usted tiene los papeles, gracias, ahora estoy aquí con las chicas.", "es-ES"),
    ("Het is niet wat ik dacht, maar hij weet het goed, ook zij zijn hier.", "nl-NL"),
    ("Jag vet inte vad det är, och varför har du det som mig?", "sv-SE"),
    ("Nie wiem, co to jest, ale już tak, czy jestem tutaj, że się boję.", "pl-PL"),
    ("Ben sen ve bir şey için değil ama çok var mı bu?", "tr-TR"),
    ("Saya tidak tahu apa yang kamu mau dengan itu, ada aku untuk ini.", "id-ID"),
])
def test_detect_latin_words(text, code):
    assert st.detect_language(_blocks(*([text] * 6))) == code


def test_detect_unknown_instead_of_wrong():
    assert st.detect_language(_blocks("12:00", "♪ ♪", "OK", "Hmm.")) == ""
    assert st.detect_language([]) == ""


def test_language_list_and_notice_cover_every_language():
    codes = [c for c, _, _ in st.LANGUAGES]
    assert len(codes) == len(set(codes)) >= 32
    for c in codes:
        text = st.notice_text_for(c, "Claude Haiku 5.5")
        assert "Claude Haiku 5.5" in text
        assert c in st._MM_LANG or c.split("-")[0] in ("en",), c


@needs_media
def test_detect_on_test_media():
    want = {"Rick.and.Morty.S07E04.BD.REMUX.DTS-HD.MA.5.1-PB69.th-NO_SYNC.srt": "th-TH",
            "Blade Runner (1982) [1080p] [Sci-Fi].pt.srt": "pt-BR",
            "Blade Runner 1982.Workprint BluRay 1080p.x264_NO_SYNC.srt": "es-ES",
            "Tenet (2020) [1080p] [Sci-Fi].en.srt": "en-US"}
    for name, code in want.items():
        assert st.detect_language(st.load_subtitle(str(MEDIA / name)).blocks) == code, name


# ── F1 formats ───────────────────────────────────────────────────────

ASS_SAMPLE = """[Script Info]
ScriptType: v4.00+
PlayResX: 640
PlayResY: 480

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,28,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,1,2,20,20,20,1
Style: Sign,Arial,20,&H0000FFFF,&H000000FF,&H00000000,&H00000000,1,0,0,0,100,100,0,0,1,2,1,8,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:03.50,Default,,0,0,0,,{\\an4\\pos(100,200)}Hello there,\\Nhow are you?
Comment: 0,0:00:02.00,0:00:04.00,Default,,0,0,0,,Translator note: keep this
Dialogue: 0,0:00:02.00,0:00:05.00,Sign,,0,0,0,,{\\i1}EXIT{\\i0}
Dialogue: 0,0:00:06.00,0:00:07.00,Default,,0,0,0,,{\\p1}m 0 0 l 100 0 100 100{\\p0}
"""


def _fake_translate(blocks):
    return [{**b, "text_lines": ["PT " + l if l else l for l in b["text_lines"]]} for b in blocks]


def test_ass_read_translate_write_keeps_styles_tags_comments(tmp_path):
    p = tmp_path / "Show.en.ass"
    p.write_text(ASS_SAMPLE, encoding="utf-8")
    doc = st.load_subtitle(str(p))
    assert doc.label == "ASS" and len(doc.blocks) == 2               # comment and drawing are not blocks
    assert doc.blocks[0]["text_lines"] == ["{\\an4\\pos(100,200)}Hello there,", "how are you?"]
    out_text = st.render_subtitle(doc, _fake_translate(doc.blocks))
    out = tmp_path / "Show.pt-BR.ass"
    st.write_subtitle_text(out_text, str(out), "utf-8")
    again = st.load_subtitle(str(out))
    assert again.blocks[0]["text_lines"] == ["PT {\\an4\\pos(100,200)}Hello there,", "PT how are you?"]
    assert again.blocks[1]["text_lines"] == ["PT {\\i1}EXIT{\\i0}"]
    assert [b["timestamp"] for b in again.blocks] == [b["timestamp"] for b in doc.blocks]
    assert "Style: Sign,Arial,20" in out_text
    assert "Comment: 0,0:00:02.00,0:00:04.00,Default,,0,0,0,,Translator note: keep this" in out_text
    assert "{\\p1}m 0 0 l 100 0 100 100{\\p0}" in out_text


def test_ass_to_srt_output(tmp_path):
    p = tmp_path / "Show.en.ass"
    p.write_text(ASS_SAMPLE, encoding="utf-8")
    doc = st.load_subtitle(str(p))
    text = st.render_subtitle(doc, _fake_translate(doc.blocks), "srt")
    blocks = st.parse_srt_text(text)
    assert len(blocks) == 2 and blocks[0]["timestamp"] == "00:00:01,000 --> 00:00:03,500"
    assert st.output_extension(doc, "srt") == ".srt" and st.output_extension(doc, "same") == ".ass"


@pytest.mark.parametrize("ext, text", [
    (".vtt", "WEBVTT\n\n00:00:01.000 --> 00:00:02.500 align:start position:10%\n<i>Hello</i> world\n\n"
             "00:00:03.000 --> 00:00:04.000\nSecond line\n"),
    (".sub", "{1}{1}23.976\n{24}{60}Hello|world\n{72}{96}Second\n"),
    (".srt", "1\n00:00:01,000 --> 00:00:02,500\nHello\nworld\n\n2\n00:00:03,000 --> 00:00:04,000\nSecond\n"),
])
def test_round_trip_formats(tmp_path, ext, text):
    p = tmp_path / f"Movie.en{ext}"
    p.write_text(text, encoding="utf-8")
    doc = st.load_subtitle(str(p))
    assert len(doc.blocks) == 2
    out = tmp_path / f"Movie.pt-BR{ext}"
    st.write_subtitle_text(st.render_subtitle(doc, doc.blocks), str(out), "utf-8")
    again = st.load_subtitle(str(out))
    assert [b["text_lines"] for b in again.blocks] == [b["text_lines"] for b in doc.blocks]
    for a, b in zip(again.blocks, doc.blocks):
        sa, ea = st.timestamp_ms(a["timestamp"])
        sb, eb = st.timestamp_ms(b["timestamp"])
        assert abs(sa - sb) <= 50 and abs(ea - eb) <= 50     # MicroDVD is frame-exact only


def test_microdvd_without_frame_rate_asks(tmp_path):
    p = tmp_path / "Movie.sub"
    p.write_text("{24}{60}Hello\n{72}{96}Second\n", encoding="utf-8")
    with pytest.raises(st.NeedsFrameRate):
        st.load_subtitle(str(p))
    doc = st.load_subtitle(str(p), fps=25)
    assert st.timestamp_ms(doc.blocks[0]["timestamp"])[0] == 960       # frame 24 at 25 fps


def test_picture_subtitles_refused(tmp_path):
    for name, data in (("Movie.sup", b"PG\x00\x00"), ("Movie.sub", b"\x00\x00\x01\xba\x44")):
        p = tmp_path / name
        p.write_bytes(data)
        with pytest.raises(st.SubtitleError, match="OCR"):
            st.load_subtitle(str(p))


@needs_media
def test_t7_ass_file_from_test_media(tmp_path):
    src = MEDIA / "Rick and Morty S07E04 That's Amorte.DVD.NonHI.en.SDS-NO_SYNC.ass"
    doc = st.load_subtitle(str(src))
    n_events = len(doc.ssa.events)
    assert len(doc.blocks) > 100
    text = st.render_subtitle(doc, _fake_translate(doc.blocks))
    out = tmp_path / "out.ass"
    st.write_subtitle_text(text, str(out), "utf-8")
    again = st.load_subtitle(str(out))
    assert len(again.ssa.events) == n_events
    assert again.ssa.styles.keys() == doc.ssa.styles.keys()
    tags = lambda d: [re.findall(r"\{[^}]*\}", " ".join(b["text_lines"])) for b in d.blocks]
    assert tags(again) == tags(doc)                                   # {\an4\pos(…)} etc. unchanged


# ── R1 check and repair ──────────────────────────────────────────────

BROKEN = """1
00:00:01,000 --> 00:00:03,000
First line

second part after a blank line

2
00:00:05.500 --> 00:00:04,000
Ends before it starts

2
00:00:10,000 --> 00:00:12,000
Repeated number, overlaps the next

4
00:00:11,000 --> 00:00:13,000
Overlapped

5
00:00:08,000 --> 00:00:09,000
Out of order

6
00:00:20,000 --> 00:00:20,000
Zero

7
00:00:30,00 -> 00:00:31,000
Unreadable timing
"""


def test_parser_keeps_orphan_text():
    blocks, problems = st.parse_srt_text_ex(BROKEN)
    assert blocks[0]["text_lines"] == ["First line", "second part after a blank line"]
    assert problems[0]["kind"] == "orphan_text" and problems[0]["block"] == 0
    assert len(st.parse_srt_text(BROKEN)) == 6     # the unreadable block lacks '-->' and becomes orphan text


def test_check_finds_every_kind():
    text = BROKEN.replace("7\n00:00:30,00 -> 00:00:31,000", "7\n00:00:30 --> 00:00:31")
    blocks, parse_problems = st.parse_srt_text_ex(text)
    kinds = {p["kind"] for p in st.check_subtitle(blocks, parse_problems=parse_problems)}
    assert {"orphan_text", "end_before_start", "zero_duration", "overlap", "out_of_order", "bad_number",
            "odd_format", "bad_timestamp"} <= kinds


def test_repair():
    blocks, pp = st.parse_srt_text_ex(BROKEN)
    probs = st.check_subtitle(blocks, parse_problems=pp)
    fixed, log, removed = st.repair_blocks(blocks, probs)
    times = [st.timestamp_ms(b["timestamp"]) for b in fixed]
    assert [b["id"] for b in fixed] == [str(i + 1) for i in range(len(fixed))]
    assert [s for s, _ in times] == sorted(s for s, _ in times)
    assert all(e > s for s, e in times)
    assert all(times[i][1] < times[i + 1][0] + 101 for i in range(len(times) - 1))
    assert all(st._STRICT_TS_RE.match(b["timestamp"]) for b in fixed)
    assert st.check_subtitle(fixed) == [] and log


def test_clean_sample_has_no_problems():
    blocks, pp = st.parse_srt_text_ex(SAMPLE)
    assert st.check_subtitle(blocks, parse_problems=pp) == []


def test_ad_lines_found_and_removed():
    blocks = _blocks("Hello.", "Subtitles by explosiveskull", "www.OpenSubtitles.org", "Bye.")
    blocks[1]["timestamp"] = st.make_timestamp(60_000, 61_000)
    probs = st.check_subtitle(blocks)
    assert {p["block"] for p in probs if p["kind"] == "ad_line"} == {1, 2}
    fixed, _, removed = st.repair_blocks(blocks, probs, remove_ads=True)
    assert [b["text_lines"][0] for b in fixed] == ["Hello.", "Bye."] and removed == [1, 2]
    kept, _, _ = st.repair_blocks(blocks, probs, remove_ads=False)
    assert len(kept) == 4


def test_credit_phrase_mid_film_is_not_an_ad():
    blocks = _blocks(*["Line."] * 2000)                        # 66 minutes
    blocks[1000]["text_lines"] = ["Corrected by the teacher, he smiled."]
    assert not [p for p in st.check_subtitle(blocks) if p["kind"] == "ad_line"]


@needs_media
def test_good_test_media_files_have_no_problems():
    for name in ("Blade Runner (1982) [1080p] [Sci-Fi].en.srt", "Don't Let Go (2019) [1080p] [Horror].en.srt",
                 "Tenet (2020) [1080p] [Sci-Fi].en.srt", "Dunkirk (2017) [1080p] [Action-Adventure].en.srt"):
        doc = st.load_subtitle(str(MEDIA / name))
        assert st.check_subtitle(doc, parse_problems=doc.problems) == [], name


@needs_media
def test_t4_ad_block_found():
    doc = st.load_subtitle(str(MEDIA / "Dont.Let.Go.2019.HDRip.XviD.AC3-EVO-NO_SYNC.srt"))
    ads = [p for p in st.check_subtitle(doc) if p["kind"] == "ad_line"]
    assert ads and "explosiveskull" in ads[0]["detail"]


# ── N1 notice ────────────────────────────────────────────────────────

def test_notice_at_start_when_there_is_room():
    blocks = st.parse_srt_text(SAMPLE)          # first dialogue at 2.145 s
    out, where = st.add_ai_notice(blocks, st.notice_text_for("pt-BR", "Claude Haiku 5.5"))
    assert where == "start" and out[0]["text_lines"] == ["Legendas traduzidas por IA (Claude Haiku 5.5)"]
    s, e = st.timestamp_ms(out[0]["timestamp"])
    assert s == 500 and e <= 2145 - 200
    assert [b["id"] for b in out] == [str(i + 1) for i in range(len(blocks) + 1)]
    assert blocks[0]["id"] == "1"                               # input not changed


def test_notice_at_end_when_no_room():
    blocks = _blocks("Hi", "There")                            # first block at 0 ms
    out, where = st.add_ai_notice(blocks, "Subtitles translated by AI (x)")
    assert where == "end" and out[-1]["text_lines"] == ["Subtitles translated by AI (x)"]
    assert st.timestamp_ms(out[-1]["timestamp"])[0] > st.timestamp_ms(blocks[-1]["timestamp"])[1]


def test_no_double_notice():
    blocks = st.parse_srt_text(SAMPLE)
    once, _ = st.add_ai_notice(blocks, st.notice_text_for("en-US", "A"))
    twice, where = st.add_ai_notice(once, st.notice_text_for("pt-BR", "B"))
    assert where is None and len(twice) == len(once)


def test_custom_notice_text():
    assert st.notice_text_for("pt-BR", "Haiku", "Tradução automática ({model})") == "Tradução automática (Haiku)"


# ── M1 small improvements ────────────────────────────────────────────

def test_recent_files(tmp_path):
    files = []
    for i in range(10):
        p = tmp_path / f"f{i}.srt"
        p.write_text("x", encoding="utf-8")
        files = st.push_recent(files, str(p))
    assert len(files) == 8 and files[0].endswith("f9.srt")
    files = st.push_recent(files, str(tmp_path / "." / "f5.srt"))
    assert files[0].endswith("f5.srt") and len(files) == 8
    (tmp_path / "f9.srt").unlink()
    assert all(not f.endswith("f9.srt") for f in st.prune_recent(files))


def test_middle_ellipsis():
    name = "Don't Let Go (2019) [1080p] [Horror].en.srt"
    short = st.middle_ellipsis(name, 30)
    assert len(short) == 30 and "…" in short and short.endswith(".en.srt") and short.startswith("Don't")
    assert st.middle_ellipsis("short.srt", 30) == "short.srt"


def test_pick_sample_middle_prefers_dialogue():
    blocks = _blocks(*(["♪ music ♪"] * 50 + ["Hello, how are you doing today my friend?"] * 60))
    assert st.pick_sample(blocks, 20, "start") == 0
    assert st.pick_sample(blocks, 20, "middle") >= 50
    assert st.pick_sample(blocks[:10], 20, "middle") == 0


def test_estimate_vs_actual_and_history():
    u = st.UsageTotals()
    u.add(_Usage(1000, 500))
    line = st.estimate_vs_actual({"total_cost": 0.01, "input_tokens": 900, "output_tokens": 400}, u, 0.015)
    assert "+50 %" in line and "~$0.0100" in line
    hist = []
    for i in range(60):
        hist = st.push_cost_history(hist, st.cost_history_entry("m", i, {}, u, 0.01))
    assert len(hist) == 50 and hist[-1]["blocks"] == 59


def test_output_encoding_choices():
    assert st.output_encoding_for("utf-8-sig", "cp1252", "ação", True) == ("utf-8-sig", "")
    assert st.output_encoding_for("utf-8", "cp1252", "ação", True) == ("utf-8", "")
    assert st.output_encoding_for("same", "cp1252", "ação", True) == ("cp1252", "")
    enc, note = st.output_encoding_for("same", "cp1252", "สวัสดี", True)
    assert enc == "utf-8-sig" and note
    assert st.output_encoding_for("same", "utf-16+bom", "x", True) == ("utf-16", "")


def test_write_srt_encodings_round_trip(tmp_path):
    blocks = st.parse_srt_text(SAMPLE)
    for enc in ("utf-8-sig", "utf-8", "cp1252", "utf-16"):
        p = tmp_path / f"o-{enc}.srt"
        st.write_srt(blocks, str(p), enc)
        raw = p.read_bytes()
        assert raw.startswith(b"\xef\xbb\xbf") == (enc == "utf-8-sig")
        assert not raw.startswith(b"\xef\xbb\xbf\xef\xbb\xbf")
        assert st.parse_srt(str(p))[0] == blocks


def test_no_old_money_format_left():
    src = pathlib.Path(st.__file__).read_text(encoding="utf-8")
    assert "< $0.01" not in src and ":.3f}" not in src


# ══ v0.9.1 ═══════════════════════════════════════════════════════════

class _HTTPErr(Exception):
    def __init__(self, status, msg="error"):
        super().__init__(msg)
        self.status_code = status
        self.message = msg


class APIConnectionError(Exception):       # same class name as the SDK's
    pass


# ── X1: a failed run is reported as failed, nothing is saved ─────────

def test_failure_info_kinds():
    assert st.failure_info(_HTTPErr(401, "invalid x-api-key"))["kind"] == "key"
    assert "rejected" in st.failure_info(_HTTPErr(401))["reason"]
    assert "Settings" in st.failure_info(_HTTPErr(401))["advice"]
    assert st.failure_info(_HTTPErr(403))["kind"] == "key"
    assert st.failure_info(_HTTPErr(404))["kind"] == "model"
    assert st.failure_info(_HTTPErr(400))["kind"] == "request"
    assert st.failure_info(_HTTPErr(529))["kind"] == "server"
    net = st.failure_info(APIConnectionError("Connection error."))
    assert net["kind"] == "network" and "api.anthropic.com" in net["reason"]
    assert "MyMemory" in st.failure_info(APIConnectionError("x"), "free")["reason"]
    assert st.failure_info(st.FreeLimitReached("x"), "free")["kind"] == "limit"
    assert st.failure_info(st.BatchRefused("x"))["kind"] == "refused"
    assert st._is_fatal(_HTTPErr(401)) and st._is_fatal(st.FreeLimitReached("x"))
    assert not st._is_fatal(_HTTPErr(500)) and not st._is_fatal(APIConnectionError("x"))


def test_finish_summary_failed_and_partial():
    d, s = st.finish_summary(_result(ok=False, saved_path="", failed="The API key was rejected (HTTP 401).",
                                     fail_short="API key rejected", cost=0.0))
    assert d == "failed" and s.startswith("Failed — API key rejected") and "Done" not in s
    d, s = st.finish_summary(_result(kept=["5", "6"]))
    assert d == "finished" and s.startswith("Done with problems") and "2 block(s) kept" in s


class _StubCatalog:
    def model(self, _id):
        return dict(st._BUILTIN_MODELS[0])

    def price(self, _id):
        return {"input": 1.0, "output": 5.0, "cache_read": 0.1, "cache_write": 1.25, "source": "built-in"}


def _stub_app(tmp_path):
    ns = type("Stub", (), {})()
    ns.catalog, ns.cancel_flag, ns.posted, ns.logs = _StubCatalog(), False, [], []
    ns._post = ns.posted.append
    ns._log = lambda m, tag="info": ns.logs.append((tag, m))
    return ns


def _run_worker(tmp_path, monkeypatch, client_cls=None, engine="claude", free=None, sample=False, n=12, bsize=4, rtl=None,
                prepare=None):
    text = "".join(f"{i}\n00:00:{10 + 2 * i:02d},000 --> 00:00:{11 + 2 * i:02d},000\nLine number {i} here\n\n"
                   for i in range(1, n + 1))
    blocks = st.parse_srt_text(text)
    src = tmp_path / "Movie.en.srt"
    src.write_text(text, encoding="utf-8")
    doc = st.load_subtitle(str(src))
    if prepare:                           # v0.10.0: e.g. a sync applied before the run
        prepare(doc)
    out = tmp_path / "Movie.pt-BR.srt"
    monkeypatch.setattr(st.time, "sleep", lambda s: None)
    if client_cls:
        monkeypatch.setattr(st, "_anthropic", lambda: type("A", (), {"Anthropic": client_cls}))
    if free:
        monkeypatch.setattr(st, "translate_free", free)
    app = _stub_app(tmp_path)
    run = {"engine": engine, "model_id": "claude-haiku-5-5", "bsize": bsize, "n_workers": 2, "cues": True,
           "src_code": "en-US", "tgt_code": "pt-BR", "api_key": "sk-ant-test", "output_path": str(out), "ctx": [],
           "file": str(src), "offset": 0, "doc": doc, "estimate": None, "output_format": "same",
           "output_encoding": "utf-8-sig", "notice": not sample,
           "notice_text": st.notice_text_for("pt-BR", "MyMemory" if engine == "free" else "Claude Haiku 5.5"),
           "notice_secs": 4, "notice_custom": ""}
    if rtl:
        run["rtl"] = rtl                  # v0.10.1 (RT1)
    st.App._worker(app, doc.blocks if not sample else doc.blocks[:4], sample, [], run)
    done = [f for f in app.posted if getattr(f, "__name__", "") == "<lambda>"]
    result = None
    for f in done:                        # the last posted lambda is _done(result): read result from its closure
        for cell in (f.__closure__ or ()):
            if isinstance(cell.cell_contents, dict) and "engine" in cell.cell_contents:
                result = cell.cell_contents
    return result, out, app, blocks


def _client(fail_for):
    """Fake anthropic client: fail_for(batch_text) → exception to raise or None (then translate)."""
    import types

    class Msgs:
        def create(self, **kw):
            user = kw["messages"][0]["content"]
            err = fail_for(user)
            if err:
                raise err
            out = [{"k": m.group(1), "lines": ["PT " + l for l in m.group(2).split("\n")]}
                   for m in re.finditer(r"\[([a-z]\d\d)\][^\n]*\n(.*?)(?=\n\n\[|\Z)",
                                        user.split("SUBTITLES:\n\n", 1)[-1], re.S)]
            return types.SimpleNamespace(stop_reason="end_turn", usage=_FakeUsage(),
                                         content=[types.SimpleNamespace(type="text",
                                                                        text=json.dumps({"blocks": out}))])

    class Client:
        def __init__(self, **kw):
            self.messages = Msgs()
    return Client


def test_x1_rejected_key_saves_nothing(tmp_path, monkeypatch):
    calls = []
    result, out, app, _ = _run_worker(tmp_path, monkeypatch,
                                      _client(lambda u: calls.append(1) or _HTTPErr(401, "invalid x-api-key")))
    assert result["failed"] and result["fail_kind"] == "key" and not result["ok"]
    assert not out.exists() and result["saved_path"] == ""
    assert not any("AI notice added at the" in m for _, m in app.logs)
    assert any("Nothing was saved" in m for _, m in app.logs)
    assert len(calls) <= 3                       # stopped: no retries, no QC pass, the other batches skipped
    assert st.finish_summary(result)[0] == "failed"


def test_x1_partial_failure_counts_only_changed_blocks(tmp_path, monkeypatch):
    # every call that contains block 6 fails with a server error (also the QC retry) → blocks 5–8 kept
    result, out, app, blocks = _run_worker(
        tmp_path, monkeypatch, _client(lambda u: _HTTPErr(500, "overloaded") if "Line number 6 " in u else None))
    assert result["ok"] and not result["failed"] and out.exists()
    assert result["translated"] == 8 and result["kept"] == ["5", "6", "7", "8"]
    saved = st.parse_srt(str(out))[0]
    assert saved[0]["text_lines"][0].startswith("Legendas traduzidas por IA")      # notice kept: most is translated
    assert saved[6]["text_lines"] == ["Line number 6 here"]
    assert st.finish_summary(result)[1].startswith("Done with problems")


def test_x1_nothing_changed_is_a_failure(tmp_path, monkeypatch):
    result, out, _, _ = _run_worker(tmp_path, monkeypatch, engine="free",
                                    free=lambda lines, s, t, c=True: list(lines))
    assert result["failed"] and result["fail_kind"] == "unchanged" and not out.exists()


def test_x1_mymemory_offline_and_daily_limit(tmp_path, monkeypatch):
    class Req:
        utils = type("U", (), {"quote": staticmethod(lambda s: s)})

        def __init__(self, mode):
            self.mode = mode

        def get(self, url, timeout=10):
            if self.mode == "offline":
                raise APIConnectionError("no route")
            body = {"responseStatus": 200, "responseData": {"translatedText": "MYMEMORY WARNING: YOU USED ALL "
                                                                               "AVAILABLE FREE TRANSLATIONS"}}
            return type("R", (), {"json": lambda self: body})()
    monkeypatch.setattr(st, "_requests", lambda: Req("offline"))
    with pytest.raises(APIConnectionError):
        st.translate_free(["Hello there", "General Kenobi"], "en-US", "pt-BR")
    assert st.translate_free(["♪", "123"], "en-US", "pt-BR") == ["♪", "123"]      # nothing asked → no error
    monkeypatch.setattr(st, "_requests", lambda: Req("limit"))
    with pytest.raises(st.FreeLimitReached):
        st.translate_free(["Hello there"], "en-US", "pt-BR")


def test_x1_sample_failure_reports(tmp_path, monkeypatch):
    result, out, _, _ = _run_worker(tmp_path, monkeypatch, _client(lambda u: _HTTPErr(401)), sample=True)
    assert result["failed"] and result["sample"] and not out.exists()


# ── X2: MyMemory notice fully in the target language ────────────────

def test_x2_mymemory_notice_label():
    assert st.notice_text_for("pt-BR", "MyMemory") == "Legendas traduzidas por IA (MyMemory)"
    for code, _, _ in st.LANGUAGES:
        assert "machine translation" not in st.notice_text_for(code, "MyMemory") or code.startswith("en")
    assert "MyMemory, machine translation" not in pathlib.Path(st.__file__).read_text(encoding="utf-8")


# ── X3: dependency question in front, with the app name ─────────────

def test_x3_probe_root_named_and_on_top(gui_app):
    import tkinter as tk
    root = tk.Toplevel(gui_app)          # one Tk interpreter per test run: a second tk.Tk() is flaky on Windows
    root.withdraw()
    try:
        st._prepare_probe_root(root)
        assert root.title() == "SRT Studio"
        if sys.platform == "win32":                  # LX1: an X11 window manager may ignore -topmost (WSLg does)
            assert bool(root.attributes("-topmost"))
    finally:
        root.destroy()


# ── X4: transparent small icon for the title bar ────────────────────

def test_x4_small_icon_files():
    PIL = pytest.importorskip("PIL.Image")
    assets = ROOT / "assets"
    ico = PIL.open(assets / "icon-small.ico")
    assert {(16, 16), (20, 20), (24, 24), (32, 32)} <= set(ico.info.get("sizes", ico.ico.sizes()))
    for s in (16, 20, 24, 32):
        small = PIL.open(assets / f"icon-small-{s}.png").convert("RGBA")
        tile = PIL.open(assets / f"icon-{s if s != 20 else 20}.png").convert("RGBA")
        assert small.getpixel((s // 2, 0))[3] == 0, s         # above the bubble: transparent
        assert tile.getpixel((s // 2, 0))[3] == 255, s        # the tile's top edge: opaque
        assert small.getpixel((s // 2, s // 2))[3] == 255, s  # the bubble itself is solid


def test_x4_x6_helpers_never_raise():
    class NoFrame:
        def wm_frame(self):
            raise RuntimeError("no window")
    assert st.set_window_icons(NoFrame()) is False
    assert st.set_dark_title_bar(NoFrame()) is False
    assert st._colorref("#1a2331") == 0x0031231A


# ── X5: About ───────────────────────────────────────────────────────

def test_x5_identity_constants():
    assert st.APP_CONTACT == "junqueira.ch@gmail.com"
    assert st.APP_REPO_URL == "https://github.com/junqueirach/srt-studio"
    assert st.APP_REDDIT == "https://www.reddit.com/r/SRTStudio/"
    assert st.APP_LICENCE == "MIT" and len(st.APP_FEATURES) >= 6
    info = st.app_version_info("8.6.13")
    assert info.startswith("SRT Studio 0.10.2 · ") and "Python " in info and "Tk 8.6.13" in info
    assert "srt-translator/" not in pathlib.Path(st.__file__).read_text(encoding="utf-8")


# ── X7: Subtitles table column widths ───────────────────────────────

def test_x7_column_widths():
    assert st.table_column_widths(800, False, 170) == (630, 170)
    assert st.table_column_widths(800, True, 170) == (400, 400)
    assert st.table_column_widths(801, True, 170) == (401, 400)
    assert st.table_column_widths(200, False, 170) == (100, 100)       # narrow table: never more than half
    assert st.table_column_widths(-5, False, 170) == (0, 0)


# ── X11: check for updates ──────────────────────────────────────────

def test_x11_versions():
    assert st.parse_version("v0.10.0") == (0, 10, 0) and st.parse_version("0.9.1") == (0, 9, 1)
    assert st.parse_version("latest") == () and st.parse_version(None) == ()
    assert st.is_newer("v0.10.0", "v0.9.1") and st.is_newer("0.9.10", "0.9.9")
    assert not st.is_newer("v0.9.1", "v0.9.1") and not st.is_newer("v0.9.0", "v0.9.1")
    assert not st.is_newer("nightly", "v0.9.1")


def test_x11_check_latest_release_answers():
    def fake(status=200, body=None, exc=None):
        def get(url, timeout=5, headers=None):
            assert url == st.RELEASES_API and "SRT-Studio/" in headers["User-Agent"]
            if exc:
                raise exc
            return type("R", (), {"status_code": status, "json": lambda self: body})()
        return get
    r = st.check_latest_release(fake(body={"tag_name": "v0.11.0", "html_url": "https://x/rel"}))
    assert r == {"status": "newer", "version": "0.11.0", "url": "https://x/rel", "error": ""}
    assert st.check_latest_release(fake(body={"tag_name": "v0.10.0", "html_url": "u"}))["status"] == "latest"
    assert st.check_latest_release(fake(body={"tag_name": "v0.9.1", "html_url": "u"}))["status"] == "latest"
    assert st.check_latest_release(fake(body={"tag_name": "v0.8.0", "html_url": "u"}))["status"] == "latest"
    assert st.check_latest_release(fake(status=404))["status"] == "none"
    assert st.check_latest_release(fake(status=503))["status"] == "error"
    assert st.check_latest_release(fake(body={"tag_name": "nightly"}))["status"] == "error"
    r = st.check_latest_release(fake(exc=APIConnectionError("offline")))
    assert r["status"] == "error" and "offline" in r["error"]


# ── GUI checks (real Tk window, temporary home, no network) ─────────

@pytest.fixture(scope="module")
def gui_app(tmp_path_factory):
    """One app window for all GUI checks (a second Tk interpreter in one process is flaky on Windows)."""
    home = tmp_path_factory.mktemp("home")
    mp = pytest.MonkeyPatch()
    mp.setattr(st, "CONFIG_PATH", home / ".srt_studio_config.json")
    mp.setattr(st, "OLD_CONFIG_PATH", home / ".srt_translator_config.json")
    mp.setattr(st.App, "_startup_refresh", lambda self: None)          # no catalog / update fetch
    try:
        app = st.App()
    except st.tk.TclError as e:          # no screen (e.g. the GitHub CI runner): skip the window checks
        mp.undo()
        pytest.skip(f"no display for Tk: {e}")
    app.update_idletasks()
    yield app
    try:
        app.destroy()
    except Exception:
        pass
    mp.undo()


def test_x12_sides_have_their_own_cursor(gui_app):
    # the divider shows the double arrow; the two sides must not inherit it
    assert gui_app._paned.cget("sashcursor") == "sb_h_double_arrow"
    assert gui_app._left_frame.cget("cursor") == "arrow" and gui_app._right_frame.cget("cursor") == "arrow"


def test_x5_help_menu_and_about(gui_app, monkeypatch):
    m = gui_app._help_menu
    labels = [m.entrycget(i, "label") for i in range(m.index("end") + 1) if m.type(i) == "command"]
    assert labels == ["Help", "Translation engines", "Check for updates…", "Open logs folder",   # AF4
                      "About SRT Studio"]
    opened = []
    monkeypatch.setattr(st.webbrowser, "open", lambda url: opened.append(url) or False)
    gui_app._show_about()
    assert gui_app._about_rows == ["Created by", "Contact", "GitHub", "Reddit", "Licence"]
    gui_app._open_url(st.APP_REPO_URL)
    assert opened[-1] == st.APP_REPO_URL
    assert gui_app._open_mail(st.APP_CONTACT) is False                    # no mail program → copied instead
    assert opened[-1] == "mailto:junqueira.ch@gmail.com"
    assert gui_app.clipboard_get() == st.APP_CONTACT
    gui_app._about_dlg.destroy()


def test_x6_x11_settings_saved(gui_app):
    snap = gui_app._settings_snapshot()
    assert snap["dark_title_bar"] is True and snap["check_updates"] is False
    assert snap["last_update_check"] == "" and snap["skipped_version"] == ""


def test_x9_sample_box_fits_its_text(gui_app):
    from tkinter import font as tkfont
    f = tkfont.Font(root=gui_app, font=st.FONTS["tiny"])
    chars = int(gui_app._sample_where.cget("width"))
    assert chars * f.measure("0") >= f.measure("from the middle") + 20


def test_x8_detail_strip_font(gui_app):
    assert "Consolas" not in str(gui_app._detail_meta.cget("font"))


def test_help_mentions_v091():
    for text in ("NEW IN v0.9.1", "About", "Check for updates", "Dark title bar", "Translation failed",
                 "Running from source", "Help ▾", "F1", "Open folder", "Reddit"):
        assert text.lower() in st.HELP_TEXT.lower(), text


# ══ v0.10.0 ══════════════════════════════════════════════════════════

ASS_SYNC_SAMPLE = """[Script Info]
ScriptType: v4.00+
PlayResX: 640
PlayResY: 360

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, \
Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, \
MarginV, Encoding
Style: Default,Arial,20,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,2,0,2,10,10,10,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:01.00,0:00:02.00,Default,,0,0,0,,Too early
Comment: 0,0:00:05.00,0:00:06.00,Default,,0,0,0,,a comment
Dialogue: 0,0:00:10.00,0:00:12.00,Default,,0,0,0,,{\\p1}m 0 0 l 10 0 10 10{\\p0}
Dialogue: 0,0:00:20.00,0:00:22.50,Default,,0,0,0,,Hello{\\i1} there{\\i0}
"""


def _ass_doc(tmp_path):
    p = tmp_path / "film.en.ass"
    p.write_text(ASS_SYNC_SAMPLE, encoding="utf-8")
    return st.load_subtitle(str(p))


def test_s1_ass_sync_moves_every_event(tmp_path):
    doc = _ass_doc(tmp_path)
    assert len(doc.blocks) == 2                          # the comment and the drawing are not blocks
    res = st.sync_doc_blocks(doc, doc.blocks, st.srt_sync.map_shift(2_000))
    doc.blocks = res.blocks
    out = st._pysubs2().SSAFile.from_string(st.render_subtitle(doc, res.blocks, "same"), format_="ass")
    assert [(e.start, e.end) for e in out.events] == [(3_000, 4_000), (7_000, 8_000), (12_000, 14_000),
                                                      (22_000, 24_500)]
    assert out.events[1].is_comment and "\\p1" in out.events[2].text and "{\\i1}" in out.events[3].text
    assert st.sync_status_text(doc) == "synced: +2.000 s"


def test_s1_ass_sync_drops_events_before_zero(tmp_path):
    doc = _ass_doc(tmp_path)
    res = st.sync_doc_blocks(doc, doc.blocks, st.srt_sync.map_shift(-3_000))
    assert res.dropped == [0] and doc.sync_dropped == {0}
    out = st._pysubs2().SSAFile.from_string(st.render_subtitle(doc, res.blocks, "same"), format_="ass")
    assert out.events[0].is_comment
    assert [(e.start, e.end) for e in out.events] == [(2_000, 3_000), (7_000, 9_000), (17_000, 19_500)]
    assert st.render_subtitle(doc, res.blocks, "srt").count("-->") == 1     # SRT output: the dialogue block


def test_s1_two_syncs_combine_in_the_writer_and_the_status(tmp_path):
    doc = _ass_doc(tmp_path)
    r1 = st.sync_doc_blocks(doc, doc.blocks, st.srt_sync.map_shift(1_000))
    r2 = st.sync_doc_blocks(doc, r1.blocks, st.srt_sync.map_scale(2.0))
    out = st._pysubs2().SSAFile.from_string(st.render_subtitle(doc, r2.blocks, "same"), format_="ass")
    assert (out.events[1].start, out.events[3].start) == (12_000, 42_000)       # (5+1)×2, (20+1)×2
    assert st.sync_status_text(doc) == "synced: speed ×2.00000, +2.000 s"


def test_s1_srt_drop_renumbers():
    blocks = st.parse_srt_text(SAMPLE)
    doc = st.SubDoc("x.srt", "srt", "SRT", "utf-8", blocks)
    res = st.sync_doc_blocks(doc, blocks, st.srt_sync.map_shift(-7_500))
    assert [b["id"] for b in res.blocks] == [str(i + 1) for i in range(len(res.blocks))]
    assert len(res.blocks) == len(blocks) - 1


def test_s1_backup_names_never_replace_an_older_one(tmp_path):
    f = tmp_path / "a.srt"
    f.write_text("one", encoding="utf-8")
    assert st.write_backup(f).name == "a.srt.bak"
    f.write_text("two", encoding="utf-8")
    assert st.write_backup(f).name == "a.srt.bak2"
    assert (tmp_path / "a.srt.bak").read_text(encoding="utf-8") == "one"


def test_s1_apply_then_translate_keeps_the_new_times(tmp_path, monkeypatch):
    shift = 2_500

    def prepare(doc):
        res = st.sync_doc_blocks(doc, doc.blocks, st.srt_sync.map_shift(shift))
        doc.blocks = res.blocks

    result, out, _, blocks = _run_worker(tmp_path, monkeypatch, engine="free", prepare=prepare,
                                         free=lambda lines, s, t, c=True: ["PT " + l for l in lines])
    assert result["ok"] and result["verified"] is True
    saved = st.parse_srt(str(out))[0]
    got = [st.timestamp_ms(b["timestamp"]) for b in saved if b["text_lines"][0].startswith("PT ")]
    want = [(s + shift, e + shift) for s, e in (st.timestamp_ms(b["timestamp"]) for b in blocks)]
    assert got == want


def test_s1_sync_tab_apply_undo_save(gui_app, tmp_path):
    app = gui_app
    src = tmp_path / "Film.en.srt"
    src.write_text(SAMPLE, encoding="utf-8")
    app._load_source_file(str(src))
    orig = [b["timestamp"] for b in app.source_blocks]
    assert app.notebook.tab(app.TAB_SYNC, "text").strip().endswith("Sync") and app.TAB_LOG == 5
    assert [m[1] for m in st.SYNC_METHODS][:3] == ["auto_sub", "auto_video", "auto_track"]   # decision 24
    assert app._sync_row_chip.cget("text") == "not checked"
    app._select_sync_method("shift")
    assert str(app._sync_apply_btn.cget("state")) == "disabled"        # nothing to change yet
    app._sh_var.set("2.5")
    assert app._sync_pending and app._sync_pending[1].moved == len(orig)
    assert app._sync_tree.get_children()
    app._sync_apply()
    assert app.source_blocks[0]["timestamp"] == "00:00:04,645 --> 00:00:09,685"
    assert app._sync_row_chip.cget("text") == "✓ synced: +2.500 s"
    assert app._filter_btns["synced"].cget("text") == f"Synced {len(orig)}"
    assert "Shift +2.500 s" in app._sync_report_text()
    # a second change goes on top of the first; Undo restores the times of the file
    app._select_sync_method("scale")
    app._fr_from.set("25")
    app._fr_to.set("23.976")
    app._sync_apply()
    assert "synced: 25 → 23.976 fps" in app._sync_row_chip.cget("text")
    app._sync_undo()
    assert [b["timestamp"] for b in app.source_blocks] == orig and not app.doc.time_maps
    assert app._sync_row_chip.cget("text") == "not checked"
    # two points: block 1 → 00:00:03,145 and the last block → its time + 1 s  ⇒ a pure +1 s shift
    app._select_sync_method("two_point")
    app._tp["a"]["block"].set("1")
    app._tp["a"]["correct"].set("00:00:03,145")
    last = app.source_blocks[-1]
    app._tp["b"]["block"].set(last["id"])
    app._tp["b"]["correct"].set(st.srt_sync.fmt_ms(st.timestamp_ms(last["timestamp"])[0] + 1_000))
    assert app._sync_pending and abs(app._sync_pending[0].ratio - 1) < 1e-9
    app._sync_apply()
    # Save synced copy over the original: a .bak first, then the new times in the file
    app._sync_save_copy(out=str(src))
    app._sync_report_dlg.destroy()
    assert (tmp_path / "Film.en.srt.bak").read_text(encoding="utf-8") == SAMPLE
    saved = st.parse_srt(str(src))[0]
    assert saved[0]["timestamp"] == "00:00:03,145 --> 00:00:08,185"
    assert "Backup:" in app._sync_report_text() and str(src) in app._sync_report_text()
    # an impossible value is refused, never applied
    app._select_sync_method("shift")
    app._sh_var.set("abc")
    assert app._sync_pending is None and app._sv_title.cget("text") == "Cannot use these values"
    assert str(app._sync_apply_btn.cget("state")) == "disabled"
    app._sh_var.set("0")


def _synthetic_srt(seed, shift_ms=0, n=400):
    import random
    rnd = random.Random(seed)
    t, parts = 20_000, []
    for i in range(n):
        d = rnd.randint(1_000, 5_000)
        parts.append(f"{i + 1}\n{st.make_timestamp(t + shift_ms, t + d + shift_ms)}\nLine {i + 1} of the film\n")
        t += d + (rnd.randint(30_000, 90_000) if rnd.random() < 0.02 else rnd.randint(100, 6_000))
    return "\n".join(parts) + "\n"


def _pump_until(app, cond, timeout=60):
    import time
    end = time.time() + timeout
    while time.time() < end:
        app.update()
        if cond():
            return True
        time.sleep(0.02)
    return False


def test_s2_check_on_load_fix_it_and_folder(gui_app, tmp_path):
    pytest.importorskip("numpy")
    app = gui_app
    (tmp_path / "Film.pt.srt").write_text(_synthetic_srt(4), encoding="utf-8")            # in sync (reference)
    (tmp_path / "Film.en.srt").write_text(_synthetic_srt(4, 2_500), encoding="utf-8")     # 2.5 s late
    (tmp_path / "Other.en.srt").write_text(_synthetic_srt(77), encoding="utf-8")         # another film
    assert st.reference_candidates(str(tmp_path / "Film.en.srt")) == [str(tmp_path / "Film.pt.srt")]
    app.sync_check_on_load.set(True)
    app._load_source_file(str(tmp_path / "Film.en.srt"))
    assert _pump_until(app, lambda: app._sync_check is not None), "the check on load did not finish"
    res = app._sync_check[0]
    assert res.status == "offset" and abs(res.offset_ms + 2_500) <= 10
    assert app._sync_row_chip.cget("text") == "⚠ +2.5 s vs Film.pt.srt"
    assert app._sync_row_link.cget("text") == "Sync ›"          # v0.10.1 (LY1): the link opens the Sync tab
    orig = [b["timestamp"] for b in app.source_blocks]
    assert [b["timestamp"] for b in app.source_blocks] == orig          # a check never changes anything
    app._open_sync_tab()
    assert app._sync_method == "auto_sub"
    assert app._sv_btn.cget("text") == "Fix it: shift −2.500 s" and app._sv_btn.winfo_manager() == "grid"
    assert app._facts["offset"].cget("text") == "+2.500 s" and app._facts["match"].cget("text").endswith("→ 100.0%")   # PC1: %
    vals = [app._sync_tree.item(i, "values") for i in app._sync_tree.get_children()]
    assert any(v[4] for v in vals if len(v) > 4)                           # the reference line next to each line
    app._sv_btn.invoke()                                                   # Fix it
    assert app._sync_row_chip.cget("text") == "✓ synced: −2.500 s"
    assert "Reference:   Film.pt.srt" in app._sync_report_text()
    assert "To another subtitle" in app._sync_report_text()
    app._sync_undo()
    # Check sync: status only, then Fix it… opens the sync with the result
    app._select_sync_method("check")
    app._set_reference(str(tmp_path / "Other.en.srt"))
    app._sync_analyse()
    assert _pump_until(app, lambda: app._sync_job is None and app._auto_valid() is not None)
    assert app._auto["res"].status == "cannot_tell" and app._sync_row_chip.cget("text").startswith("? cannot tell")
    assert app._sv_btn.winfo_manager() == ""                                # nothing to fix: no button
    # Check a folder: the two other subtitles against the loaded one
    app._check_folder(str(tmp_path))
    assert _pump_until(app, lambda: getattr(app, "_folder_dlg", None) is not None and app._sync_job is None)
    got = {pathlib.Path(r["file"]).name: r["status"] for r in app._folder_rows}
    assert got == {"Film.pt.srt": "offset", "Other.en.srt": "cannot_tell"}
    assert "Film.pt.srt" in st.folder_report_text("Film.en.srt", app._folder_rows)
    app._folder_dlg.destroy()
    app._folder_dlg = None
    app._select_sync_method("shift")


def test_help_mentions_v0100():
    for text in ("NEW IN v0.10.0", "Sync tab", "Ctrl+1 … 6", "Shift", "Frame rate", "Two points", "Hints",
                 "Try it", "Undo sync", "Save synced copy", "Sync report", "To another", "Check sync",
                 "Check on load", "SYNC CHECK", "Check a folder", "Cannot tell", "Different cut", "Fix it",
                 "Confidence", ".bak", "Video tools", "FFmpeg", "LGPL", "VIDEO TOOLS", "To the video",
                 "centre channel", "Reference", "Sub from video", "From video", "OCR", "never changed"):  # UX1 name
        assert text.lower() in st.HELP_TEXT.lower(), text


@pytest.mark.skipif(os.name != "nt", reason="the FFmpeg download is Windows only (LX1); Linux: test_lx1_…")
def test_s3_ensure_ffmpeg_asks_downloads_and_reports(gui_app, tmp_path, monkeypatch):
    app = gui_app
    got = []
    monkeypatch.setattr(st.srt_media, "find_ffmpeg", lambda *a, **k: {"ffmpeg": "f", "ffprobe": "p", "source": "path"})
    app.ensure_ffmpeg("Sync to the video", got.append)
    assert got and got[0]["source"] == "path"                       # found: no question
    monkeypatch.setattr(st.srt_media, "find_ffmpeg", lambda *a, **k: None)
    app.ensure_ffmpeg("Sync to the video", got.append)
    assert app._ff_ask.winfo_exists() and app._ff_ask.title() == "Video tools needed"
    app._ff_ask.destroy()
    done = {"ffmpeg": str(tmp_path / "ffmpeg.exe"), "ffprobe": str(tmp_path / "ffprobe.exe"), "source": "downloaded"}

    def fake_download(progress=None, cancel=None, **kw):
        for k in range(1, 5):
            progress(k * 25, 100)
        return done
    monkeypatch.setattr(st.srt_media, "download_ffmpeg", fake_download)
    app._download_ffmpeg(got.append)
    assert _pump_until(app, lambda: len(got) == 2)
    assert got[1] is done and app._ff_job is None and not app._ff_dlg.winfo_exists()
    assert st.APP_FEATURES[-1].endswith("(video tools: FFmpeg, LGPL, downloaded on demand)")
    assert "ffmpeg_path" in app._settings_snapshot()


def test_lx1_linux_ffmpeg_question_has_no_download(gui_app, monkeypatch):
    """LX1: off Windows the pinned FFmpeg zip is never offered; the question says how to install FFmpeg."""
    app = gui_app
    monkeypatch.setattr(st.srt_media, "CAN_DOWNLOAD", False)
    monkeypatch.setattr(st.srt_media, "find_ffmpeg", lambda *a, **k: None)
    called = []
    monkeypatch.setattr(st.srt_media, "download_ffmpeg", lambda *a, **k: called.append(1))
    app.ensure_ffmpeg("Sync to the video", lambda ff: None)

    def texts(w):
        for c in w.winfo_children():
            try:
                yield str(c.cget("text"))
            except st.tk.TclError:
                pass
            yield from texts(c)
    seen = list(texts(app._ff_ask))
    app._ff_ask.destroy()
    assert any("sudo apt install ffmpeg" in s for s in seen) and "Download" not in seen, seen
    app._download_ffmpeg(lambda ff: None)
    app.update()
    assert not called and getattr(app, "_ff_job", None) is None


def test_s4_to_the_video_with_a_fake_audio(gui_app, tmp_path, monkeypatch):
    np = pytest.importorskip("numpy")
    app = gui_app
    sub = tmp_path / "Clip.en.srt"
    sub.write_text(_synthetic_srt(6, 1_800), encoding="utf-8")                 # 1.8 s late against the speech
    (tmp_path / "Clip.mkv").write_bytes(b"not really a video")
    assert st.video_candidates(str(sub)) == [str(tmp_path / "Clip.mkv")]
    speech = np.array([st.timestamp_ms(b["timestamp"]) for b in st.parse_srt_text(_synthetic_srt(6))], float)
    probe = {"duration_ms": 1_200_000, "format": "matroska", "streams": [
        {"index": 0, "type": "video", "codec": "h264", "language": "", "title": "", "default": True, "forced": False,
         "channels": None, "fps": 23.976},
        {"index": 1, "type": "audio", "codec": "ac3", "language": "por", "title": "", "default": True,
         "forced": False, "channels": 6, "fps": None},
        {"index": 2, "type": "audio", "codec": "aac", "language": "eng", "title": "Original", "default": False,
         "forced": False, "channels": 2, "fps": None}]}
    used = []
    monkeypatch.setattr(st.srt_media, "find_ffmpeg", lambda *a, **k: {"ffmpeg": "f", "ffprobe": "p", "source": "path"})
    monkeypatch.setattr(st.srt_media, "probe", lambda ff, path, timeout=60: probe)
    monkeypatch.setattr(st.srt_media, "load_cached_speech", lambda *a, **k: None)
    monkeypatch.setattr(st.srt_media, "save_cached_speech", lambda *a, **k: None)

    def fake_detect(ff, video, index, duration, progress=None, cancel=None, **kw):
        used.append(index)
        for k in range(5):
            progress(k / 4)
        return {"times": speech, "detector": "webrtcvad", "length_ms": 1_200_000, "elapsed": 1.0}
    monkeypatch.setattr(st.srt_media, "detect_speech", fake_detect)
    app.sync_check_on_load.set(False)
    app._load_source_file(str(sub))
    app.notebook.select(app.TAB_SYNC)
    app._select_sync_method("auto_video")
    assert app._video_path == str(tmp_path / "Clip.mkv")
    app._video_analyse()
    assert _pump_until(app, lambda: app._sync_job is None and app._auto_valid("auto_video") is not None)
    assert used == [2]                                       # the English track for an English subtitle
    res = app._auto["res"]
    assert res.reference == "audio" and res.status == "offset" and abs(res.offset_ms + 1_800) <= 20
    assert app._sv_btn.cget("text") == "Fix it: shift −1.800 s"
    assert app._sync_row_chip.cget("text").startswith("⚠ +1.8 s vs Clip.mkv")
    app._sv_btn.invoke()
    assert app._sync_row_chip.cget("text") == "✓ synced: −1.800 s"
    rep = app._sync_report_text()
    assert "Method:      To the video" in rep and "Track 2:" in rep and "speech: webrtcvad" in rep
    app._sync_undo()
    app._select_sync_method("shift")


def test_s5_track_helpers():
    tracks = [{"n": 1, "index": 2, "language": "eng", "title": "English", "forced": False, "sdh": False,
               "default": True, "text": True, "ext": ".srt", "lines": 400},
              {"n": 2, "index": 3, "language": "eng", "title": "English [SDH]", "forced": False, "sdh": True,
               "default": False, "text": True, "ext": ".srt", "lines": 480},
              {"n": 3, "index": 4, "language": "por", "title": "", "forced": False, "sdh": False,
               "default": False, "text": True, "ext": ".ass", "lines": 390},
              {"n": 4, "index": 5, "language": "por", "title": "", "forced": False, "sdh": False,
               "default": False, "text": False, "ext": "", "lines": 0}]
    assert st.best_track(tracks, "en-US") == 0 and st.best_track(tracks, "pt-BR") == 2
    assert st.best_track(tracks, "th-TH") == 0 and st.best_track([tracks[3]], "pt-BR") == -1
    movie = os.path.join("v", "Movie.mkv")          # LX1: a path of this system (a "D:\\" path is one name on Linux)
    assert st.track_virtual_path(movie, tracks[2]).endswith("Movie.pt.ass")
    assert st.track_display(movie, tracks[0]).startswith("Movie.mkv · track 1 (English")
    # tracks in languages the app does not translate still get a name (not "bul", "hrv", "mac")
    assert [st.language_name(c) for c in ("bul", "hrv", "mac", "nor", "eng")] == \
        ["Bulgarian", "Croatian", "Macedonian", "Norwegian", "English"]
    assert st.language_name("xx") == ""


def test_s5_picker_load_and_reference(gui_app, tmp_path):
    app = gui_app
    video = tmp_path / "Show.mkv"
    video.write_bytes(b"x")
    f1, f2 = tmp_path / "t2.srt", tmp_path / "t3.srt"
    f1.write_text(_synthetic_srt(3), encoding="utf-8")
    f2.write_text(_synthetic_srt(3, 900), encoding="utf-8")
    tracks = [{"n": 1, "index": 2, "codec": "subrip", "language": "eng", "title": "English", "forced": False,
               "sdh": False, "default": True, "text": True, "ext": ".srt", "note": "", "file": str(f1), "lines": 400},
              {"n": 2, "index": 3, "codec": "subrip", "language": "por", "title": "", "forced": False, "sdh": False,
               "default": False, "text": True, "ext": ".srt", "note": "", "file": str(f2), "lines": 400},
              {"n": 3, "index": 4, "codec": "hdmv_pgs_subtitle", "language": "spa", "title": "", "forced": False,
               "sdh": False, "default": False, "text": False, "ext": "", "note": "PGS needs OCR", "file": ""}]
    app.sync_check_on_load.set(False)
    app.source_lang.set("en-US")
    app._show_track_picker(str(video), tracks, "source")
    assert app._track_tree.selection() == ("0",)
    assert "pic" in app._track_tree.item("2", "tags")
    load = [w for w in app._track_dlg.winfo_children()[1].winfo_children()
            if isinstance(w, st.tk.Button) and w.cget("text") == "Load and translate"][0]
    load.invoke()
    assert app.input_path == str(tmp_path / "Show.en.srt") and app._origin["track"]["n"] == 1
    assert app._chip_texts[0] == "from MKV · track 1"           # v0.10.1 (LY1): chips wrap, order kept here
    app._chips_width = None
    app._flow_chips(object())                                    # a re-wrap keeps the order on screen
    rows = [r for r in app._chip_rows]
    shown = [w.cget("text") for r in rows for w in r.pack_slaves()]
    assert shown == app._chip_texts, shown
    assert app._output_name().startswith("Show.") and str(video) in app._recent
    app._show_track_picker(str(video), tracks, "reference")
    app._track_tree.selection_set("1")
    ref = [w for w in app._track_dlg.winfo_children()[1].winfo_children()
           if isinstance(w, st.tk.Button) and w.cget("text") == "Use as sync reference"][0]
    ref.invoke()
    assert app._ref_path == str(f2) and app._ref_label.cget("text").startswith("Show.mkv · track 2")
    assert app._sync_method == "auto_sub"
    app._select_sync_method("shift")


# ── v0.10.1 · LY1: "At a glance" statistics ─────────────────────────

def _blk(s, e, *lines):
    return {"id": "1", "timestamp": st.make_timestamp(s, e), "text_lines": list(lines)}


def test_ly1_stats_counts():
    blocks = [
        _blk(1000, 3000, "<i>Hello there.</i>", "- Who is it?"),      # 24 visible chars in 2 s: 12 cps
        _blk(3050, 4000, "(DOOR SLAMS) Run, now, run fast!"),         # 32 chars in 0.95 s: too fast; gap 50 ms
        _blk(3900, 6000, "♪ la la ♪"),                                 # starts before the previous end: overlap
        _blk(9000, 9500, ""),                                          # empty: no reading speed
    ]
    s = st.subtitle_stats(blocks)
    assert s["blocks"] == 4 and s["length_ms"] == 8500
    assert s["words"] == 2 + 4 + 6 + 4
    assert s["too_fast"] == 1 and s["overlaps"] == 1 and s["short_gaps"] == 1
    assert s["longest_line"] == len("(DOOR SLAMS) Run, now, run fast!")
    assert s["italic"] == 1 and s["sound_labels"] == 2 and s["speakers"] == 1
    assert s["avg_cps"] == round((24 + 32 + 9) * 1000 / (2000 + 950 + 2100), 1)


def test_ly1_stats_empty_and_untimed():
    assert st.subtitle_stats([])["blocks"] == 0 and st.subtitle_stats([])["avg_cps"] == 0.0
    s = st.subtitle_stats([{"id": "1", "timestamp": "nonsense", "text_lines": ["Hi"]}])
    assert s["length_ms"] == 0 and s["words"] == 1 and s["too_fast"] == 0


def test_ly1_stats_display_texts():
    assert st.format_length(5_532_000) == "1 h 32 min" and st.format_length(1_306_000) == "21 min 46 s"
    assert st.format_length(45_000) == "45 s"
    s = st.subtitle_stats([_blk(1000, 3000, "Hello."), _blk(2500, 4000, "(SIGH)")])
    d = st.stats_display(s)
    assert set(d) == {k for k, _, _ in st.STAT_TILES}
    assert d["overlaps"] == "1 · 0" and d["italic"] == "0 · 1" and d["longest_line"] == "6 chars"
    assert st.stats_display(st.subtitle_stats([]))["length"] == "—"


def test_ly1_help_describes_the_new_layout():
    for text in ("NEW IN v0.10.1", "AT A GLANCE", "Overview", "Convert / Extract", "Fix tab", "■ Stop",
                 "Sub from video…", "Edit list…", "Ctrl+1 … 6"):
        assert text.lower() in st.HELP_TEXT.lower(), text
    assert "Ctrl+1/2/3/4" not in st.HELP_TEXT and "Names tab:" not in st.HELP_TEXT


def test_sb1_status_line_larger(gui_app):
    app = gui_app
    app.update()
    assert app._status_bar.winfo_reqheight() == app.px(34) and st.STATUS_BAR_PX == 34
    size = abs(int(app.tk.call("font", "actual", app._status_label.cget("font"), "-size")))
    assert size == 10 and size > st.FONTS["tiny"][1], size              # was "tiny" (9 pt)
    assert app._status_label.cget("fg") == st.COLORS["text_bright"]


def test_pg1_progress_line_state():
    now = 100.0
    assert st.progress_line_state({}, None, now) == ("idle", None)
    jobs = {"translate": {"pct": 40.0, "t": 1}, "sync": {"pct": None, "t": 2}}
    assert st.progress_line_state(jobs, None, now) == ("slide", None)          # the newest job wins
    assert st.progress_line_state({"translate": {"pct": 40.0, "t": 1}}, None, now) == ("bar", 40.0)
    assert st.progress_line_state({}, ("done", now + 1), now) == ("done", None)
    assert st.progress_line_state({}, ("done", now - 1), now) == ("idle", None)  # green fades after 2 s
    assert st.progress_line_state({}, ("fail", None), now + 999) == ("fail", None)  # red stays


def test_pg1_tab_dots():
    jobs = {"translate": {"tab": 1, "pct": 5.0, "t": 1}, "tracks": {"tab": None, "pct": None, "t": 2}}
    assert st.tab_dots(jobs, None, 5) == {1: "blue"}
    assert st.tab_dots(jobs, "info", 5) == {1: "blue", 5: "blue"}
    assert st.tab_dots({}, "info", 5) == {}                                     # no job: no blue dot on Log
    assert st.tab_dots({}, "warn", 5) == {5: "amber"} and st.tab_dots(jobs, "error", 5)[5] == "red"


def test_pg1_jobs_line_and_dots_in_the_window(gui_app):
    app = gui_app
    app.notebook.select(app.TAB_OVERVIEW)
    app._log_unread = None
    app._job_start("translate", app.TAB_TRANSLATE, determinate=True)
    app._job_progress("translate", 50)
    app.update()
    assert st.progress_line_state(app._jobs, app._pl_flash, 0)[0] == "bar"
    assert app._pl.find_all(), "the line draws a bar"
    app._log("a line while running")
    assert _pump_until(app, lambda: app._log_unread == "info")
    app._log("something went wrong", "error")
    assert _pump_until(app, lambda: app._log_unread == "error")
    assert app._dots_shown.get(app.TAB_LOG) == "red"
    app._job_end("translate", ok=False)
    assert app._pl_flash == ("fail", None)
    app.notebook.select(app.TAB_LOG)
    app.update()
    assert app._log_unread is None and app._pl_flash is None                  # opening the Log reads it
    if app._pl_after:                                                          # cancelled in Tcl, as on close
        app.tk.call("after", "cancel", app._pl_after)
        app._pl_after = None
    app.notebook.select(app.TAB_OVERVIEW)


def test_lg1_log_source_and_secrets():
    assert st.log_source("Repair done: 2 change(s)", {}) == "FIX"
    assert st.log_source("Sync applied: Shift −1.000 s", {}) == "SYNC"
    assert st.log_source("Batch 3/9 done", {"translate": {"t": 2}, "sync": {"t": 1}}) == "TRANSLATE"
    assert st.log_source("Models: 14", {}) == "APP"
    s = st.scrub_secrets("key sk-ant-api03-AbCdEfGhIjKlMnOpQrStUv_wxyz-123 rejected")
    assert "AbCdEfGh" not in s and "sk-ant-api03" in s and s.endswith("… rejected")
    assert st.scrub_secrets("no secret here") == "no secret here"
    rec_w, rec_i = {"tag": "warn", "run": 1}, {"tag": "info", "run": 2}
    assert st.log_line_passes(rec_w, "warn", 2) and not st.log_line_passes(rec_i, "warn", 2)
    assert st.log_line_passes(rec_i, "run", 2) and not st.log_line_passes(rec_w, "run", 2)
    assert not st.log_line_passes(rec_w, "error", 2) and st.log_line_passes(rec_w, "all", 2)


def test_lg1_log_tab_filters_cap_and_save(gui_app, tmp_path, monkeypatch):
    app = gui_app
    n0 = len(app._log_records)
    app._log("Loaded: film.srt", "accent")
    app._log("Something odd", "warn")
    app._log("sk-ant-api03-SECRETSECRETSECRET leaked?", "error")
    assert _pump_until(app, lambda: len(app._log_records) == n0 + 3)
    recs = app._log_records[-3:]
    assert recs[0]["src"] == "FILE" and "SECRETSECRET" not in recs[2]["msg"]
    app._set_log_mode("error")
    shown = app.log_text.get("1.0", "end")
    assert "leaked?" in shown and "Something odd" not in shown and "Loaded" not in shown
    assert app._log_pills["error"].cget("text").startswith("Errors ")
    out = tmp_path / "log.txt"
    monkeypatch.setattr(st.filedialog, "asksaveasfilename", lambda *a, **k: str(out))
    app._save_log()
    saved = out.read_text(encoding="utf-8")
    assert "leaked?" in saved and "Something odd" not in saved and "SECRETSECRET" not in saved
    app._set_log_mode("all")
    monkeypatch.setattr(st, "LOG_CAP", n0 + 5)
    for i in range(6):
        app._log(f"line {i}")
    assert _pump_until(app, lambda: app._log_records[-1]["msg"] == "line 5")
    assert len(app._log_records) == n0 + 5                       # the oldest lines were dropped


# ── v0.10.1 · CV1: Convert / Extract ────────────────────────────────

CV_SAMPLE = ("1\n00:00:01,000 --> 00:00:03,500\n<i>Hello there.</i>\n\n"
             "2\n00:00:04,000 --> 00:00:06,000\n{\\an8}Top line\nsecond line\n\n"
             "3\n00:00:07,250 --> 00:00:09,000\nGoodbye.\n\n")


def _cv_doc(tmp_path, text=CV_SAMPLE, name="Film.en.srt"):
    p = tmp_path / name
    p.write_text(text, encoding="utf-8")
    return p, st.load_for_convert(str(p))


def test_cv1_round_trip_every_writable_format(tmp_path):
    pysubs2 = pytest.importorskip("pysubs2")
    src, doc = _cv_doc(tmp_path)
    before = src.read_bytes()
    for fmt, _label, ext in st.WRITE_FORMATS:
        text, _changes = st.convert_doc(doc, fmt)
        back = pysubs2.SSAFile.from_string(text, format_=fmt)       # MicroDVD declares its frame rate ({1}{1})
        evs = [e for e in back.events if not e.is_comment]
        assert len(evs) == 3, fmt
        assert "Goodbye." in evs[2].plaintext and "Hello there." in evs[0].plaintext, fmt
        tol = {"microdvd": 50, "mpl2": 100, "tmp": 1000}.get(fmt, 15)
        assert abs(evs[2].start - 7250) <= tol, (fmt, evs[2].start)
        out = st.converted_path(str(src), ext)
        st.write_converted(text, out, fmt, "utf-8-sig", doc.encoding)
        assert pathlib.Path(out).exists() and out != str(src)
    assert src.read_bytes() == before                              # the source is never changed


def test_cv1_lost_or_changed_list(tmp_path):
    _src, doc = _cv_doc(tmp_path)
    text, changes = st.convert_doc(doc, "srt")
    assert "{\\an8}" not in text and "<i>Hello there.</i>" in text
    assert [c[0] for c in changes] == [2] and "\\an8" in changes[0][3]
    plain, ch2 = st.convert_doc(doc, "srt", keep_basic=False)
    assert "<i>" not in plain and any("removed" in c[3] for c in ch2)
    ass_text, ch3 = st.convert_doc(doc, "ass")
    assert "\\an8" in ass_text and ch3 == []                        # ASS keeps everything


@needs_media
def test_cv1_ass_to_srt_on_test_media(tmp_path):
    doc = st.load_for_convert(str(MEDIA / "Rick and Morty S07E04 That's Amorte.DVD.NonHI.en.SDS-NO_SYNC.ass"))
    text, changes = st.convert_doc(doc, "srt")
    assert changes and "{\\" not in text and "\\pos(" not in text
    plain = lambda s: re.sub(r"\{[^}]*\}|<[^>]+>|\\N|\s", "", s)            # noqa: E731
    for n, before, _after, why in changes:                       # every row points at its own block
        if n:
            assert plain(" ".join(doc.blocks[n - 1]["text_lines"])) == plain(before), (n, before, why)
    assert len(st.parse_srt_text_ex(text)[0]) + sum(1 for c in changes if c[2] == "") >= len(doc.blocks) - 2


def test_cv1_small_readers_and_names(tmp_path):
    blocks = st.parse_sbv("0:00:01.000,0:00:03.500\nHello\n\n0:00:04.000,0:00:05.000\nBye\nnow\n")
    assert [b["text_lines"] for b in blocks] == [["Hello"], ["Bye", "now"]]
    assert st.timestamp_ms(blocks[0]["timestamp"]) == (1000, 3500)
    assert st.sub_flavour(b"{1}{50}Hello") == "microdvd" and st.sub_flavour(b"\x00\x00\x01\xba...") == "vobsub"
    assert st.sub_flavour(b"[INFORMATION]\n[TITLE]x\n") == "subviewer"
    src = tmp_path / "Film.en.srt"
    assert st.converted_path(str(src), ".vtt").endswith("Film.en.vtt")
    assert st.converted_path(str(src), ".srt").endswith("Film.en.converted.srt")
    taken = set()
    v = str(tmp_path / "Movie.mkv")
    t = {"n": 3, "language": "eng", "forced": False, "sdh": False}
    assert st.extract_name(v, t, ".srt", taken).endswith("Movie.en.srt")
    assert st.extract_name(v, t, ".srt", taken).endswith("Movie.en.2.srt")
    assert st.extract_name(v, dict(t, forced=True), ".vtt", taken).endswith("Movie.en.forced.vtt")
    (tmp_path / "x.stl").write_bytes(b"850STL25.01\x00\x00\x00" + b"\x00" * 100)
    with pytest.raises(st.SubtitleError):
        st.load_for_convert(str(tmp_path / "x.stl"))


def test_cv1_ffmpeg_formats(tmp_path):
    ff = st.srt_media.find_ffmpeg()
    if not ff:
        pytest.skip("FFmpeg not available")
    (tmp_path / "song.lrc").write_text("[00:01.00]First line\n[00:03.50]Second line\n[00:06.00]\n", encoding="utf-8")
    doc = st.load_for_convert(str(tmp_path / "song.lrc"), ff=ff, tmp_dir=tmp_path / "tmp")
    assert len(doc.blocks) >= 2 and "First line" in doc.blocks[0]["text_lines"][0] and "FFmpeg" in doc.label
    (tmp_path / "old.sub").write_text("[INFORMATION]\n[TITLE]Test\n[END INFORMATION]\n\n"
                                      "00:00:01.00,00:00:03.00\nHello there\n\n"
                                      "00:00:04.00,00:00:06.00\nGoodbye\n", encoding="utf-8")
    doc2 = st.load_for_convert(str(tmp_path / "old.sub"), ff=ff, tmp_dir=tmp_path / "tmp2")
    assert [b["text_lines"][0] for b in doc2.blocks] == ["Hello there", "Goodbye"]
    with pytest.raises(st.SubtitleError):
        st.load_for_convert(str(tmp_path / "song.lrc"), ff=None)


def test_cv1_tab_one_and_many(gui_app, tmp_path, monkeypatch):
    app = gui_app
    src = tmp_path / "Conv.en.srt"
    src.write_text(CV_SAMPLE, encoding="utf-8")
    before = src.read_bytes()
    app._load_source_file(str(src))
    app.notebook.select(app.TAB_CONVERT)
    app._cv_set_mode("one")
    app._cv_fmt.set("WebVTT")
    assert app._cv_view_pills["lost"].cget("text") == "Lost or changed 1"
    assert len(app._cv_tree.get_children()) == 3
    app._cv_view = "lost"
    app._cv_refresh()
    assert app._cv_tree.get_children() == ("b2",)
    app._cv_view = "output"
    app._cv_go.invoke()
    out = tmp_path / "Conv.en.vtt"
    assert out.exists() and out.read_text(encoding="utf-8").startswith("WEBVTT") and src.read_bytes() == before
    # several files: one good, one bad; nothing is overwritten
    (tmp_path / "b.srt").write_text(CV_SAMPLE, encoding="utf-8")
    (tmp_path / "bad.srt").write_text("no subtitle here", encoding="utf-8")
    app._cv_set_mode("many")
    app._cv_files = [str(tmp_path / "b.srt"), str(tmp_path / "bad.srt"), str(src)]
    app._cv_refresh()
    assert app._cv_go.cget("text") == "Convert 3 files"
    app._cv_go.invoke()
    assert _pump_until(app, lambda: app._cv_job is None and len(app._cv_rows) == 3, timeout=30)
    res = {pathlib.Path(p).name: r for p, r in app._cv_rows.items()}
    assert res["b.srt"][2] == "ok" and res["bad.srt"][2] == "bad"
    assert (tmp_path / "b.vtt").exists() and (tmp_path / "Conv.en.converted.vtt").exists()   # .vtt existed
    app._cv_fmt.set("SRT (SubRip)")
    app._cv_set_mode("one")
    app.notebook.select(app.TAB_OVERVIEW)


def test_ui1_interface_language_setting_and_restart(gui_app, monkeypatch):
    """Settings → General → Interface language: saved at once, Restart now only when the language changes,
    no restart while a job runs, a restart closes the app and starts it again (process start mocked)."""
    import json
    app = gui_app
    labels = [lbl for _, lbl in st.ui_language_choices()]
    assert labels[0].startswith("Same as Windows (") and labels[1:] == ["English", "Português (Brasil)", "Español"]
    app._show_settings()
    app.update()
    try:
        cb = app._ui_lang_combo
        assert cb.get() == labels[0] and not app._ui_restart.winfo_ismapped()
        cb.current(2)
        cb.event_generate("<<ComboboxSelected>>")
        app.update()
        assert app.ui_language.get() == "pt-BR" and app._ui_restart.winfo_ismapped()
        assert json.loads(st.CONFIG_PATH.read_text(encoding="utf-8"))["ui_language"] == "pt-BR"
        started, closed = [], []
        monkeypatch.setattr(st.subprocess, "Popen", lambda cmd, **kw: started.append(cmd))
        monkeypatch.setattr(app, "_on_close", lambda: closed.append(1))
        monkeypatch.setattr(st.messagebox, "showinfo", lambda *a, **k: closed.append("refused"))
        app._jobs["sync"] = {"tab": None, "pct": None, "t": 0}
        app._restart_app()
        assert closed == ["refused"] and not started
        del app._jobs["sync"]
        app._restart_app()
        assert closed == ["refused", 1] and started and started[0][0] == st.sys.executable
        cb.current(1)                                          # back to English: no restart needed
        cb.event_generate("<<ComboboxSelected>>")
        app.update()
        assert not app._ui_restart.winfo_ismapped()
    finally:
        app.ui_language.set("auto")
        st.save_config({"ui_language": "auto"})
        app._settings_dlg.destroy()
        app.update()


def test_cv1_converts_the_blocks_as_they_are_now(gui_app, tmp_path):
    """Convert after a sync (and after Fix all) writes the synced / repaired subtitle, not the file as loaded."""
    app = gui_app
    src = tmp_path / "Now.en.srt"
    src.write_text(AD_SAMPLE, encoding="utf-8")
    app._load_source_file(str(src))
    app._select_sync_method("shift")
    app._sh_var.set("2.0")
    app.update()
    app._sync_apply_btn.invoke()
    app.notebook.select(app.TAB_CONVERT)
    app._cv_set_mode("one")
    app._cv_fmt.set("WebVTT")
    app._cv_go.invoke()
    vtt = (tmp_path / "Now.en.vtt").read_text(encoding="utf-8")
    assert "00:00:06.000 -->" in vtt and "00:00:04.000 -->" not in vtt     # block 2 moved from 4 s to 6 s
    app._sync_undo()
    app._fix_all_btn.invoke()
    (tmp_path / "Now.en.vtt").unlink()
    app._cv_go.invoke()
    assert "explosiveskull" not in (tmp_path / "Now.en.vtt").read_text(encoding="utf-8")
    app._cv_fmt.set("SRT (SubRip)")
    app.notebook.select(app.TAB_OVERVIEW)


def test_cv1_extract_from_a_video(gui_app, tmp_path):
    ff = st.srt_media.find_ffmpeg()
    if not ff:
        pytest.skip("FFmpeg not available")
    a, b = tmp_path / "a.srt", tmp_path / "b.srt"
    a.write_text(CV_SAMPLE, encoding="utf-8")
    b.write_text("1\n00:00:02,000 --> 00:00:03,000\nOlá.\n\n", encoding="utf-8")
    video = tmp_path / "Movie.mkv"
    cmd = [ff["ffmpeg"], "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i", "color=black:s=64x64:d=10",
           "-i", str(a), "-i", str(b), "-map", "0", "-map", "1", "-map", "2", "-c:v", "mpeg4", "-c:s", "srt",
           "-metadata:s:s:0", "language=eng", "-metadata:s:s:1", "language=por", "-disposition:s:1", "forced",
           str(video)]
    rc, _o, err = st.srt_media.run(cmd, timeout=60)
    if rc != 0:
        pytest.skip(f"could not make a test MKV: {err[:200]}")
    app = gui_app
    st.srt_media.TRACK_CACHE = tmp_path / "track_cache"
    app.notebook.select(app.TAB_CONVERT)
    app._cv_set_mode("extract")
    app._cv_fmt.set("WebVTT")
    app._cv_read_video(ff, str(video))
    assert _pump_until(app, lambda: app._cv_job is None, timeout=60)
    assert len(app._cv_tracks) == 2
    eng = next(t for t in app._cv_tracks if t["language"] == "eng")
    por = next(t for t in app._cv_tracks if t["language"] == "por")
    assert eng["_pick"] and not por["_pick"]                     # the forced track is not ticked by default
    por["_pick"] = True
    app._cv_refresh()
    assert app._cv_go.cget("text") == "Extract 2 tracks"
    app._cv_go.invoke()
    assert (tmp_path / "Movie.en.vtt").exists() and (tmp_path / "Movie.pt.forced.vtt").exists()
    assert eng["_result"].startswith("✓ saved")
    app._cv_fmt.set("SRT (SubRip)")
    app._cv_set_mode("one")
    app.notebook.select(app.TAB_OVERVIEW)


# ── v0.10.1 · EN1: old code pages ───────────────────────────────────

EN1_SAMPLES = {
    "cp1250": "Nie wiem, co się stało. To jest już za późno, ale czy jestem gotowy? Tak, mnie to nie obchodzi.",
    "cp1251": "Я не знаю, что это было. Ты был там, но он не сказал мне, как все это было, да?",
    "cp1252": "Não sei o que você está fazendo. Isso é muito estranho, mas ele também não tem tempo agora.",
    "cp1253": "Δεν ξέρω τι είναι αυτό. Εσύ και εγώ θα πάμε για να δούμε που είναι, ναι ή όχι;",
    "cp1254": "Şimdi değil, Ayşe. Bırak beni! Bu çok önemli ama ben ne için burada değil miyim? Sen var mısın?",
    "cp1255": "אני לא יודע מה זה. "
              "אתה של זה על הוא כן "
              "היא אם לא",
    "cp1256": "أنا لا أعرف ما هذا. "
              "هل هو في من على هذا "
              "هي نعم إلى",
}


def _en1_srt(sentence: str, n: int) -> str:
    return "".join(f"{i}\n00:00:{i:02d},000 --> 00:00:{i:02d},900\n{sentence}\n\n" for i in range(1, n + 1))


def test_en1_each_code_page_is_read_right():
    for cp, sentence in EN1_SAMPLES.items():
        text = _en1_srt(sentence, 40)                       # a few hundred words
        info = st.read_encoding(text.encode(cp))
        assert info["enc"] == cp and info["text"] == text and info["certain"], (cp, info["enc"], info["certain"])


def test_en1_unsure_hint_and_utf8():
    short = _en1_srt("Café, résumé!", 2).encode("cp1252")
    assert not st.read_encoding(short)["certain"]                          # too few words to be sure
    tr_short = _en1_srt(EN1_SAMPLES["cp1254"], 1).encode("cp1254")
    info = st.read_encoding(tr_short, hint="Film.tr.srt")
    assert info["enc"] == "cp1254" and info["certain"]                     # the hint settles a close case
    pt_short = _en1_srt(EN1_SAMPLES["cp1252"], 1).encode("cp1252")
    bad = st.read_encoding(pt_short, hint="Film.ru.srt")
    assert bad["enc"] != "cp1251"                                          # a hint never picks a bad reading
    utf = _en1_srt(EN1_SAMPLES["cp1251"], 3).encode("utf-8")
    assert st.read_encoding(utf) == {"text": utf.decode("utf-8"), "enc": "utf-8-sig", "certain": True,
                                     "candidates": []}                    # valid UTF-8 never goes to code pages
    assert st.read_encoding(b"1\n00:00:01,000 --> 00:00:02,000\nOK 123\n")["certain"]   # ASCII: all the same
    rows = st.encoding_choices_differ(st.read_encoding(short)["candidates"])
    assert len(rows) >= 2 and all(r.get("preview") for r in rows)
    assert st.encoding_display("cp1254", True) == "Windows-1254 (chosen)"
    assert st.encoding_display("utf-8-sig") == "UTF-8+BOM"


@needs_media
def test_en1_every_test_media_file_is_certain():
    """No file of the test set may open the EN1 question (it would stop the harness and the user)."""
    exts = set(st.TEXT_FORMATS)
    files = [p for p in MEDIA.rglob("*") if p.is_file() and p.suffix.lower() in exts]
    assert len(files) >= 20
    unsure = [p.name for p in files if not st.read_encoding(p.read_bytes(), hint=p.name)["certain"]]
    assert not unsure, unsure


@needs_media
def test_en1_test_media_western_files_stay_certain_cp1252():
    for name in ("Blade Runner (1982) [1080p] [Sci-Fi].pt.srt", "Tenet (2020) [1080p] [Sci-Fi].pt.srt",
                 "Dunkirk (2017) [1080p] [Action-Adventure].pt.srt", "Naked Lunch (1991) [1080p] [Drama].pt-NO_SYNC.srt"):
        info = st.read_encoding((MEDIA / name).read_bytes(), hint=name)
        assert info["enc"] == "cp1252" and info["certain"], name


def test_en1_source_asks_once_others_never(gui_app, tmp_path, monkeypatch):
    app = gui_app
    asked = []
    monkeypatch.setattr(app, "_ask_encoding", lambda path, doc: asked.append(path) or "cp1254")
    monkeypatch.setattr(st, "save_config", lambda d: None)
    f = tmp_path / "Kisa.srt"
    f.write_bytes(_en1_srt("Ayşe, değil mi?", 2).encode("cp1254"))
    assert not st.load_subtitle(str(f)).enc_certain
    app._load_source_file(str(f))
    assert asked == [str(f)] and app.doc.encoding == "cp1254" and "Ayşe" in app.source_blocks[0]["text_lines"][0]
    assert app._enc_short == "Windows-1254 (chosen)"
    app._load_source_file(str(f))                                   # the same bytes: the choice is reused
    assert len(asked) == 1
    rows = st.folder_check_rows(app.source_blocks, [str(f)])        # Check a folder never asks
    assert "encoding uncertain" in rows[0]["text"] and len(asked) == 1


# ── v0.10.1 · RF1: a refused line no longer stops the run ───────────

def _refusing(refuse):
    """A fake client class: refuse(user_text, call_no) → True gives stop_reason 'refusal'; else 'PT ' + line."""
    import types
    calls = []

    class Msgs:
        def create(self, **kw):
            user = kw["messages"][0]["content"]
            calls.append(user)
            if refuse(user, len(calls)):
                return types.SimpleNamespace(stop_reason="refusal", usage=_FakeUsage(), content=[])
            out = [{"k": m.group(1), "lines": ["PT " + l for l in m.group(2).split("\n")]}
                   for m in re.finditer(r"\[([a-z]\d\d)\][^\n]*\n(.*?)(?=\n\n\[|\Z)",
                                        user.split("SUBTITLES:\n\n", 1)[-1], re.S)]
            return types.SimpleNamespace(stop_reason="end_turn", usage=_FakeUsage(),
                                         content=[types.SimpleNamespace(type="text", text=json.dumps({"blocks": out}))])

    class Client:
        def __init__(self, **kw):
            self.messages = Msgs()
    Client.calls = calls
    return Client


def _rf1_blocks(n):
    return st.parse_srt_text("".join(f"{i}\n00:00:{i % 60:02d},000 --> 00:00:{i % 60:02d},900\nLine number {i} here\n\n"
                                     for i in range(1, n + 1)))


def test_rf1_batch_of_60_reaches_the_refused_block():
    cls = _refusing(lambda u, k: "Line number 37 here" in u)
    usage = st.UsageTotals()
    out = st.claude_translate_batch(cls(), _rf1_blocks(60), "English", "Portuguese", st._BUILTIN_MODELS[0], [],
                                    "", True, usage)
    assert [i for i, b in enumerate(out) if b.get("_refused")] == [36]
    assert out[36]["text_lines"] == ["Line number 37 here"]
    assert all(b["text_lines"][0].startswith("PT ") for i, b in enumerate(out) if i != 36)
    assert usage.calls == len(cls.calls)                         # every attempt is counted in the cost


def test_rf1_context_only_refusal_and_resend_that_passes():
    blocks = _rf1_blocks(4)
    cls = _refusing(lambda u, k: "Line number 2 here" in u and "REFERENCE" in u)
    out = st.claude_translate_batch(cls(), blocks, "English", "Portuguese", st._BUILTIN_MODELS[0], [],
                                    "some context lines", True, st.UsageTotals())
    assert not any(b.get("_refused") for b in out) and out[1]["text_lines"] == ["PT Line number 2 here"]
    once = _refusing(lambda u, k: k == 1)                        # refused once, fine on the resend
    out2 = st.claude_translate_batch(once(), blocks, "English", "Portuguese", st._BUILTIN_MODELS[0], [], "", True,
                                     st.UsageTotals())
    assert not any(b.get("_refused") for b in out2) and len(once.calls) == 2


def test_rf1_worker_keeps_the_block_and_goes_on(tmp_path, monkeypatch):
    cls = _refusing(lambda u, k: "Line number 6 here" in u)
    result, out, app, blocks = _run_worker(tmp_path, monkeypatch, cls, bsize=4)
    assert result["ok"] and out.exists() and not result.get("failed")
    assert [r["id"] for r in result["refused"]] == ["6"] and result["refused"][0]["text"] == "Line number 6 here"
    assert result["kept"] == []                                   # refused ≠ failed batch
    # first + resend + half + single; no QC resend (v0.10.2 RS6: a neighbour batch may show it as context only)
    assert sum("Line number 6 here" in u.split("SUBTITLES:")[-1] for u in cls.calls) == 4
    assert not any("attempt" in m for _, m in app.logs)           # do_batch never retried it
    assert "kept in the original" in st.finish_summary(result)[1]
    assert "Line number 6 here" in out.read_text(encoding="utf-8-sig")


def test_rf1_everything_refused_is_a_failure(tmp_path, monkeypatch):
    cls = _refusing(lambda u, k: True)
    result, out, app, blocks = _run_worker(tmp_path, monkeypatch, cls, bsize=4)
    assert result["failed"] and not out.exists()


def test_rf1_refused_name_extraction():
    import types

    class C:
        class messages:
            @staticmethod
            def create(**kw):
                return types.SimpleNamespace(stop_reason="refusal", usage=_FakeUsage(), content=[])
    names, usage = st.extract_names(C(), _rf1_blocks(3), st._BUILTIN_MODELS[0], "English")
    assert names == [] and getattr(usage, "declined", False)


# ── v0.10.1 · RT1: right-to-left output ─────────────────────────────

HE = "שלום"                # "shalom" (Hebrew), as escapes (CLAUDE.md section 3)


def test_rt1_line_methods_and_tags():
    R, P = st.RLE, st.PDF
    assert st.rtl_line(f"{HE}!", "smart") == f"{R}{HE}!{P}"
    assert st.rtl_line(f"<i>{HE}, Jack?</i>", "smart") == f"<i>{R}{HE}, Jack?{P}</i>"     # tags outside the marks
    assert st.rtl_line(f"{{\\an8}}{HE}.", "smart") == f"{{\\an8}}{R}{HE}.{P}"
    assert st.rtl_line(f"{HE} Jack 42.", "smart")[1:-1] == f"{HE} Jack 42."              # words keep their order
    assert st.rtl_line(f"<i>{HE}?!</i>", "basic") == f"<i>?!{HE}</i>"
    assert st.rtl_line(f"{HE}!", "off") == f"{HE}!" and st.rtl_line("", "smart") == ""
    blocks = [{"id": "1", "timestamp": "00:00:01,000 --> 00:00:02,000", "text_lines": [f"{HE}."]}]
    assert st.apply_rtl(blocks, "off") is blocks


def test_rt1_load_strips_and_save_restores(tmp_path):
    R, P = st.RLE, st.PDF
    marked = [{"id": "1", "timestamp": "00:00:01,000 --> 00:00:02,000", "text_lines": [f"<i>{R}{HE}.{P}</i>", "plain"]},
              {"id": "2", "timestamp": "00:00:03,000 --> 00:00:04,000", "text_lines": [f"{R}{HE}?"]}]  # not a pair
    f = tmp_path / "Film.he.srt"
    raw = st.srt_text(marked).encode("utf-8")
    f.write_bytes(raw)
    doc = st.load_subtitle(str(f))
    assert doc.blocks[0]["text_lines"] == [f"<i>{HE}.</i>", "plain"]           # the table reads plain text
    assert doc.blocks[1]["text_lines"] == [f"{R}{HE}?"]                        # other marks stay as they are
    assert st.srt_text(doc.blocks).encode("utf-8") == raw                      # a Save writes them back unchanged
    # a sync moves only the times
    doc.blocks[0]["timestamp"] = "00:00:02,000 --> 00:00:03,000"
    again = st.srt_text(doc.blocks)
    assert again.replace("00:00:02,000 --> 00:00:03,000", "00:00:01,000 --> 00:00:02,000").encode("utf-8") == raw


def test_rt1_marks_survive_sync_and_repair_saves(gui_app, tmp_path, monkeypatch):
    app = gui_app
    R, P = st.RLE, st.PDF
    blocks = [{"id": "1", "timestamp": "00:00:01,000 --> 00:00:02,000",
               "text_lines": ["Subtitles by explosiveskull www.OpenSubtitles.org"]}] + [
        {"id": str(i), "timestamp": f"00:00:{2 * i:02d},000 --> 00:00:{2 * i:02d},900", "text_lines": [f"{R}{HE} {i}.{P}"]}
        for i in range(2, 8)]
    src = tmp_path / "Marks.he.srt"
    src.write_bytes(st.srt_text(blocks).encode("utf-8"))
    app._load_source_file(str(src))
    app._select_sync_method("shift")
    app._sh_var.set("1.0")
    app.update()
    app._sync_apply_btn.invoke()
    out = tmp_path / "synced.srt"
    app._sync_save_copy(str(out))
    for w in list(app.winfo_children()):
        if isinstance(w, st.tk.Toplevel):
            w.destroy()
    text = out.read_text(encoding="utf-8-sig")
    assert text.count(R) == 6 and text.count(P) == 6                 # Apply + Save kept every mark
    app._sync_undo()
    monkeypatch.setattr(st.filedialog, "asksaveasfilename", lambda *a, **k: str(tmp_path / "repaired.srt"))
    app._fix_all_btn.invoke()
    app._fix_save_btn.invoke()
    rep = (tmp_path / "repaired.srt").read_text(encoding="utf-8-sig")
    assert rep.count(R) == 6 and "explosiveskull" not in rep          # Fix all + Save kept them too


def test_rt1_old_code_page_falls_back_to_utf8():
    text = st.srt_text(st.apply_rtl([{"id": "1", "timestamp": "00:00:01,000 --> 00:00:02,000",
                                      "text_lines": [f"{HE}."]}], "smart"))
    enc, note = st.output_encoding_for("same", "cp1255", text, True)
    assert enc == "utf-8-sig" and note


def test_rt1_worker_marks_only_right_to_left_targets(tmp_path, monkeypatch):
    cls = _refusing(lambda u, k: False)
    result, out, app, blocks = _run_worker(tmp_path, monkeypatch, cls)
    assert st.RLE not in out.read_text(encoding="utf-8-sig")                   # no "rtl" in the run: as today
    (tmp_path / "rtl").mkdir()
    result2, out2, app2, _ = _run_worker(tmp_path / "rtl", monkeypatch, cls, rtl="smart")
    text = out2.read_text(encoding="utf-8-sig")
    lines = [l for l in text.splitlines() if l.startswith(st.RLE)]
    assert result2["ok"] and len(lines) >= 12 and all(l.endswith(st.PDF) for l in lines)   # incl. the AI notice
    back = st.load_subtitle(str(out2))
    assert not any(st.RLE in l for b in back.blocks for l in b["text_lines"])          # reopened: plain text


# ── v0.10.1 · SY1: sync to a video, its text track first ────────────

def test_sy1_pick_sync_track():
    tr = [{"n": 1, "text": True, "file": "a", "forced": True, "lines": 900},
          {"n": 2, "text": True, "file": "b", "forced": False, "lines": 700, "default": False},
          {"n": 3, "text": True, "file": "c", "forced": False, "lines": 812, "default": False},
          {"n": 4, "text": False, "file": "", "forced": False, "lines": 0}]
    assert st.pick_sync_track(tr)["n"] == 3                       # not forced, then the most lines
    assert st.pick_sync_track([tr[0], tr[3]]) is None


def _sy1_srt(shift_ms=0, n=90):
    import random
    rnd = random.Random(7)
    t, out = 5000, []
    for i in range(1, n + 1):
        d = rnd.randint(900, 3200)
        out.append(f"{i}\n{st.make_timestamp(t + shift_ms, t + d + shift_ms)}\nLine {i} of the film\n\n")
        t += d + rnd.randint(200, 2600)
    return "".join(out), t


def _sy1_video(ff, tmp_path, name, track_srt, seconds, forced=False):
    sub = tmp_path / (name + ".track.srt")
    sub.write_text(track_srt, encoding="utf-8")
    video = tmp_path / (name + ".mkv")
    cmd = [ff["ffmpeg"], "-hide_banner", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
           f"color=black:s=32x32:d={seconds}", "-f", "lavfi", "-i", f"sine=frequency=300:duration={seconds}",
           "-i", str(sub), "-map", "0", "-map", "1", "-map", "2", "-c:v", "mpeg4", "-c:a", "aac", "-c:s", "srt",
           "-metadata:s:s:0", "language=eng"] + (["-disposition:s:0", "forced"] if forced else []) + [str(video)]
    rc, _o, err = st.srt_media.run(cmd, timeout=120)
    if rc != 0:
        pytest.skip(f"could not make a test MKV: {err[:200]}")
    return video


def test_sy1_syncs_to_the_videos_track_then_audio(gui_app, tmp_path):
    ff = st.srt_media.find_ffmpeg()
    if not ff or not st._has_numpy():
        pytest.skip("FFmpeg or numpy not available")
    st.srt_media.TRACK_CACHE = tmp_path / "track_cache"
    st.srt_media.CACHE_DIR = tmp_path / "speech_cache"
    ref_text, end = _sy1_srt(0)
    late_text, _ = _sy1_srt(2000)                                 # the subtitle is 2.0 s late
    video = _sy1_video(ff, tmp_path, "Film", ref_text, end // 1000 + 5)
    src = tmp_path / "Film.en.srt"
    src.write_text(late_text, encoding="utf-8")
    app = gui_app
    app._load_source_file(str(src))
    app._set_video(str(video), probe=False)
    app._video_analyse_with(ff, app.source_blocks)
    assert _pump_until(app, lambda: app._sync_job is None, timeout=120)
    a = app._auto
    assert a and a["kind"] == "video_track", a and a.get("kind")
    assert abs(a["res"].offset_ms + 2000) <= 60, a["res"].offset_ms
    assert "English subtitle track" in a["track_label"]
    app._select_sync_method("auto_video")
    app.update()
    assert app._sv_btn.winfo_exists() and app._sv_btn.cget("text").startswith("Fix it")
    app._sv_btn.invoke()                                          # applies the shift in the app
    rep = app._sync_report_text()
    assert "To the video (its English subtitle track" in rep, rep[:400]
    app._sync_undo()
    # a video with only a forced track: the audio is used (as in v0.10.0)
    v2 = _sy1_video(ff, tmp_path, "Forced", ref_text, end // 1000 + 5, forced=True)
    app._auto = None
    app._set_video(str(v2), probe=False)
    app._video_analyse_with(ff, app.source_blocks)
    assert _pump_until(app, lambda: app._sync_job is None, timeout=180)
    assert app._auto is None or app._auto.get("kind") == "video"
    assert any("no text subtitle track" in m or "using the audio" in m for m in
               [r["msg"] for r in app._log_records])


# ── v0.10.1 · AF2: drag and drop through WM_DROPFILES ───────────────

def _send_hdrop(hwnd, paths):
    """A synthetic drop (CLAUDE.md section 4: no real mouse drag): a DROPFILES block in global memory, sent as
    WM_DROPFILES to the window; the window procedure reads it with DragQueryFileW and frees it with DragFinish."""
    import ctypes
    from ctypes import wintypes
    k, u = ctypes.windll.kernel32, ctypes.windll.user32
    k.GlobalAlloc.restype = ctypes.c_void_p
    k.GlobalLock.argtypes = [ctypes.c_void_p]
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalUnlock.argtypes = [ctypes.c_void_p]
    u.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
    data = ("\0".join(paths) + "\0\0").encode("utf-16-le")
    header = (20).to_bytes(4, "little") + bytes(8) + bytes(4) + (1).to_bytes(4, "little")   # pFiles, pt, fNC, fWide
    blob = header + data
    h = k.GlobalAlloc(0x0042, len(blob))                         # GMEM_MOVEABLE | GMEM_ZEROINIT
    ptr = k.GlobalLock(h)
    ctypes.memmove(ptr, blob, len(blob))
    k.GlobalUnlock(h)
    u.SendMessageW(hwnd, 0x0233, h, None)


@pytest.mark.skipif(sys.platform != "win32", reason="WM_DROPFILES is Windows only")
def test_af2_drop_opens_the_file_and_no_tkinterdnd2(gui_app, tmp_path):
    app = gui_app
    assert _pump_until(app, lambda: app._file_drop is not None, timeout=10)
    assert app._dnd_ok and app._file_drop.active
    f = tmp_path / "Dropped Film.en.srt"
    f.write_text(CV_SAMPLE, encoding="utf-8")
    _send_hdrop(app._file_drop.hwnd, [str(f)])
    assert _pump_until(app, lambda: app.input_path == str(f))       # opened just after the drop message
    src = pathlib.Path(st.__file__).read_text(encoding="utf-8")
    assert "import tkinterdnd2" not in src and "drop_target_register" not in src
    assert all(name != "tkinterdnd2" for name, *_ in st.REQUIRED_PACKAGES)
    req = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    assert "tkinterdnd2" not in req


_DROP_CHILD = r'''
import ctypes, importlib.util, os, sys, time
from ctypes import wintypes
spec = importlib.util.spec_from_file_location("srt_drop_child", sys.argv[1])
st = importlib.util.module_from_spec(spec)
spec.loader.exec_module(st)
home, f = sys.argv[2], sys.argv[3]
st.CONFIG_PATH = st.Path(home) / ".srt_studio_config.json"
st.OLD_CONFIG_PATH = st.Path(home) / ".srt_translator_config.json"
st.App._startup_refresh = lambda self: None
k, u = ctypes.windll.kernel32, ctypes.windll.user32
k.GlobalAlloc.restype = ctypes.c_void_p
k.GlobalLock.argtypes = [ctypes.c_void_p]
k.GlobalLock.restype = ctypes.c_void_p
k.GlobalUnlock.argtypes = [ctypes.c_void_p]
u.PostMessageW.argtypes = [wintypes.HWND, wintypes.UINT, ctypes.c_void_p, ctypes.c_void_p]
app = st.App()
t0, state = time.time(), {"posted": False, "seen": 0}
def tick():
    if not state["posted"] and app._file_drop is not None:
        data = (f + "\0\0").encode("utf-16-le")
        blob = (20).to_bytes(4, "little") + bytes(8) + bytes(4) + (1).to_bytes(4, "little") + data
        h = k.GlobalAlloc(0x0042, len(blob))
        ctypes.memmove(k.GlobalLock(h), blob, len(blob))
        k.GlobalUnlock(h)
        u.PostMessageW(app._file_drop.hwnd, 0x0233, h, None)
        state["posted"] = True
    if app.input_path == f:
        state["seen"] += 1
        if state["seen"] >= 3:                    # a few more Tk timer callbacks after the open: the crash came there
            print("OPENED", flush=True)
            os._exit(0)
    if time.time() - t0 > 40:
        print("TIMEOUT", app.input_path, flush=True)
        os._exit(2)
    app.after(150, tick)
app.after(1000, tick)
app.mainloop()
'''


@pytest.mark.skipif(sys.platform != "win32", reason="WM_DROPFILES is Windows only")
def test_af2_real_drop_through_the_tk_event_loop(tmp_path):
    """v0.10.2 (DR1): Explorer POSTS WM_DROPFILES, so Tk's event loop (inside mainloop) runs the FileDrop window
    procedure. In 0.10.1 the drop handler called tkinter (after_idle) from there; tkinter lost its saved thread state
    and the next Tk callback aborted Python ("PyEval_RestoreThread ... thread state is NULL"; the exe: 0xc0000409).
    The SendMessageW test above never ran inside mainloop, so it passed. Here the child process must open the file and
    keep running; a crash ends it with a non-zero code."""
    import subprocess
    home = tmp_path / "home"
    home.mkdir()
    f = tmp_path / "Dropped Film.en.srt"
    f.write_text(CV_SAMPLE, encoding="utf-8")
    child = tmp_path / "drop_child.py"
    child.write_text(_DROP_CHILD, encoding="utf-8")
    env = {k: v for k, v in os.environ.items() if k != "ANTHROPIC_API_KEY"}
    env.update(USERPROFILE=str(home), HOME=str(home), PYTHONFAULTHANDLER="1")
    r = subprocess.run([sys.executable, str(child), st.__file__, str(home), str(f)], env=env, capture_output=True,
                       text=True, timeout=90)
    assert r.returncode == 0 and "OPENED" in r.stdout, (r.returncode, r.stdout[-500:], r.stderr[-1500:])


def test_ly1_problem_summary_plurals():
    ps = [{"kind": "ad_line"}, {"kind": "overlap"}, {"kind": "ad_line"}]
    assert st.problem_summary(ps) == "2 ad lines, 1 overlap"
    assert st.problem_summary([]) == ""
    assert set(st.PROBLEM_SHORT) == set(st.PROBLEM_LABELS)


AD_SAMPLE = ("1\n00:00:01,000 --> 00:00:03,000\nSubtitles by explosiveskull www.OpenSubtitles.org\n\n"
             "2\n00:00:04,000 --> 00:00:06,000\nHello there.\n\n"
             "3\n00:00:07,000 --> 00:00:09,000\nGoodbye.\n\n")


def test_ly1_fix_tab_fix_all_undo(gui_app, tmp_path):
    app = gui_app
    src = tmp_path / "Ads.en.srt"
    src.write_text(AD_SAMPLE, encoding="utf-8")
    app._load_source_file(str(src))
    before = [dict(b) for b in app.source_blocks]
    assert app.problems and app._fix_tree.get_children()
    assert app._fix_all_btn.cget("text") == f"Fix all ({len(app.problems)})"
    assert str(app._fix_undo_btn.cget("state")) == "disabled" and str(app._fix_save_btn.cget("state")) == "disabled"
    app._fix_all_btn.invoke()
    assert app._repair_log and not app.problems and len(app.source_blocks) == 2
    assert str(app._fix_undo_btn.cget("state")) == "normal" and str(app._fix_save_btn.cget("state")) == "normal"
    app._fix_undo_btn.invoke()
    assert [b["text_lines"] for b in app.source_blocks] == [b["text_lines"] for b in before]
    assert app.problems and not app._repair_log and str(app._fix_undo_btn.cget("state")) == "disabled"


def test_ly1_opening_a_file_keeps_the_service_tab(gui_app, tmp_path):
    app = gui_app
    src = tmp_path / "Ads.en.srt"
    src.write_text(AD_SAMPLE, encoding="utf-8")
    app.notebook.select(app.TAB_SYNC)
    app._load_source_file(str(src))
    assert app._current_tab_name() == "sync"         # someone who syncs stays on Sync
    app.notebook.select(app.TAB_OVERVIEW)


def test_ly1_fix_undo_blocked_after_sync_or_translation(gui_app, tmp_path):
    app = gui_app
    src = tmp_path / "Ads2.en.srt"
    src.write_text(AD_SAMPLE, encoding="utf-8")
    app._load_source_file(str(src))
    app._fix_all_btn.invoke()
    assert str(app._fix_undo_btn.cget("state")) == "normal"
    app._select_sync_method("shift")                 # fix → shift: the times moved, Undo would undo the sync too
    app._sh_var.set("1.0")
    app.update()
    app._sync_apply()
    assert app.doc.time_maps and str(app._fix_undo_btn.cget("state")) == "disabled"
    synced = [b["timestamp"] for b in app.source_blocks]
    app._repair_undo()                               # refused: nothing changes
    assert [b["timestamp"] for b in app.source_blocks] == synced and app._repair_log
    app._sync_undo()
    assert str(app._fix_undo_btn.cget("state")) == "normal"
    app._tr_lines = {0: ["PT Hello there."]}         # fix → sample: the table rows point into the repaired list
    app._update_fix_tab()
    assert str(app._fix_undo_btn.cget("state")) == "disabled"
    app._tr_lines = {}
    app._select_sync_method("shift")
    app._sh_var.set("0")


def test_ly1_overview_cards_and_tabs(gui_app, tmp_path):
    app = gui_app
    src = tmp_path / "Ads.en.srt"
    src.write_text(AD_SAMPLE, encoding="utf-8")
    app._load_source_file(str(src))
    cards = app._ov_cards
    assert cards["fix"]["btn"].cget("text").startswith("Fix all (") and "ad line" in cards["fix"]["note"].cget("text")
    assert cards["translate"]["btn"].cget("text").endswith("Start")
    assert cards["sync"]["btn"].cget("text") == "Check sync"
    assert [app.notebook.tab(i, "text").strip().split(" ", 1)[1] for i in range(6)] == \
        ["Overview", "Translate", "Sync", "Fix", "Convert / Extract", "Log"]
    for tab in (app.TAB_OVERVIEW, app.TAB_TRANSLATE):           # one table, shown in both tabs
        app.notebook.select(tab)
        app.update()
        assert app._subs_frame.winfo_manager() == "pack"
    app.notebook.select(app.TAB_SYNC)
    app.update()
    assert app._subs_frame.winfo_manager() == ""
    assert app._current_tab_name() == "sync"
    app._set_names("Ashley\nJack")
    assert app._glossary_terms() == ["Ashley", "Jack"] and app._names_line.cget("text") == "2 names for this subtitle"
    app._set_names("")
    app.notebook.select(app.TAB_OVERVIEW)


def test_ly1_stats_ass_tags_not_counted():
    s = st.subtitle_stats([_blk(0, 2000, r"{\an8}{\i1}Top line{\i0}")])
    assert s["longest_line"] == len("Top line") and s["italic"] == 1


@needs_media
def test_ly1_stats_on_test_media_are_plausible():
    doc = st.load_subtitle(str(MEDIA / "Don't Let Go (2019) [1080p] [Horror].en.srt"))
    s = st.subtitle_stats(doc.blocks)
    assert s["blocks"] == len(doc.blocks) == 1316
    assert 90 * 60_000 < s["length_ms"] < 110 * 60_000
    assert 8 < s["avg_cps"] < 20 and 0 < s["longest_line"] <= 60 and s["words"] > 5000


def test_af4_run_log_has_no_subtitle_text_and_no_key(tmp_path, monkeypatch):
    """v0.10.2 (AF4): a fake-client run writes a run log as it goes; a failed run still leaves one."""
    monkeypatch.setenv(st.ENV_LOGS, str(tmp_path / "logs"))
    real = st.App._worker

    def with_log(app, blocks, sample, glossary, run):
        run["run_log"] = (True, False)
        return real(app, blocks, sample, glossary, run)
    monkeypatch.setattr(st.App, "_worker", with_log)
    result, out, app, _ = _run_worker(tmp_path, monkeypatch, _client(lambda u: None))
    assert result["ok"] and out.exists()
    logs = sorted((tmp_path / "logs" / "runs").glob("*.log"))
    text = logs[-1].read_text(encoding="utf-8")
    assert "start " in text and "batch n=1" in text and "qc " in text and "end status=ok" in text
    assert "Line number" not in text and "PT " not in text and "sk-ant-test" not in text
    result, out2, app, _ = _run_worker(tmp_path, monkeypatch, _client(lambda u: _HTTPErr(401, "invalid x-api-key")))
    logs = sorted((tmp_path / "logs" / "runs").glob("*.log"))
    assert len(logs) == 2 and any("end status=failed reason=key" in p.read_text(encoding="utf-8") for p in logs)

"""v0.10.1 · UI1: interface languages — the machinery, the catalogs and the 'nothing left behind' scan."""
import ast
import importlib.util
import pathlib
import re
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import srt_i18n as i18n  # noqa: E402

_spec = importlib.util.spec_from_file_location("i18n_sweep", ROOT / "tools" / "i18n_sweep.py")
sweep = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(sweep)


@pytest.fixture(autouse=True)
def _english():
    i18n.set_language("en")
    yield
    i18n.set_language("en")


def test_t_fallback_values_and_key():
    i18n.EN["test.hello"] = "Hello {name}"
    i18n.PT_BR["test.hello"] = "Olá {name}"
    try:
        assert i18n.t("test.hello", name="Ana") == "Hello Ana" and i18n.t("test.hello").key == "test.hello"
        i18n.set_language("pt-BR")
        assert i18n.t("test.hello", name="Ana") == "Olá Ana"
        i18n.set_language("es")
        assert i18n.t("test.hello", name="Ana") == "Hello Ana"              # missing in Spanish → English
        assert i18n.t("test.no_such_key") == "test.no_such_key" and "test.no_such_key" in i18n.MISSING
    finally:
        for c in (i18n.EN, i18n.PT_BR):
            c.pop("test.hello", None)


def test_plural_rules():
    assert [i18n.plural_form(n, "en") for n in (0, 1, 2)] == ["other", "one", "other"]
    assert [i18n.plural_form(n, "es") for n in (0, 1, 2)] == ["other", "one", "other"]
    assert [i18n.plural_form(n, "pt-BR") for n in (0, 1, 2)] == ["one", "one", "other"]   # "0 bloco", "1 bloco"


def test_language_choice_follows_windows():
    r = i18n.resolve_language
    assert r(None, "pt_BR") == "pt-BR" and r(None, "pt_PT") == "pt-BR"
    assert r(None, "es_ES") == "es" and r(None, "es_MX") == "es"
    assert r(None, "en_US") == "en" and r(None, "de_DE") == "en" and r(None, "ja_JP") == "en"
    assert r("es", "pt_BR") == "es" and r("broken!", "pt_BR") == "en" and r("", "pt_BR") == "pt-BR"


def test_numbers_typed_either_way():
    p = i18n.parse_number
    assert p("1.5") == 1.5 and p("1,5") == 1.5 and p("-2,350") == -2.35 and p("−1.25") == -1.25
    assert p("1.234,5") == 1234.5 and p("1,234.5") == 1234.5 and p(" 25 ") == 25.0
    with pytest.raises(ValueError):
        p("abc")


def _app_path() -> pathlib.Path:
    """The app file: srt_studio.py in the GitHub repository, srt_studio_v<version>.py in a version folder."""
    repo = ROOT / "srt_studio.py"
    return repo if repo.exists() else next(p for p in sorted(ROOT.glob("srt_studio_v*.py")))


def _app_source() -> str:
    return _app_path().read_bytes().decode("utf-8")


def test_nothing_left_at_the_call_sites():
    """Every literal at a place that reaches the screen goes through t_() (UI1 point 9, call-site part)."""
    left = sweep.find_sites(ast.parse(_app_source()))
    assert not left, [(n.lineno, ast.get_source_segment(_app_source(), n)[:80]) for n, _ in left[:20]]


def test_every_t_call_has_an_english_text():
    src = _app_source() + "".join((ROOT / m).read_bytes().decode("utf-8") for m in ("srt_sync.py", "srt_media.py",
                                                                                         "srt_quality.py", "srt_update.py"))
    keys = set(re.findall(r"\bt_\('([^']+)'", src))
    keys |= {f"sync_status.{s}" for s in ("in_sync", "offset", "drift", "offset_drift", "uneven", "cut",
                                           "cannot_tell")}                      # built as t_(f"sync_status.{…}")
    assert keys and not (keys - set(i18n.EN)), sorted(keys - set(i18n.EN))[:20]


def test_catalogs_match_where_filled():
    """PT and ES may be empty (not translated yet); where filled: same keys, same {placeholders}, same line breaks."""
    ph = lambda s: sorted(re.findall(r"(?<!\{)\{[^{}]*\}(?!\})", s))      # noqa: E731
    for name, cat in (("pt-BR", i18n.PT_BR), ("es", i18n.ES)):
        if not cat:
            continue
        assert set(cat) == set(i18n.EN), (name, sorted(set(i18n.EN) ^ set(cat))[:20])
        help_keys = ("help.text", "help.engines")        # re-wrapped: their line count may differ
        bad = [k for k in i18n.EN if ph(i18n.EN[k]) != ph(cat[k]) or not cat[k].strip()
               or (k not in help_keys and i18n.EN[k].count("\n") != cat[k].count("\n"))]
        assert not bad, (name, bad[:20])


REJECTED = {"pt-BR": ["subtítulo", "quadro", "trilha", "painel", "reparar", "log", "alvo", "rodada", "trabalhadores",
                      "glossário", "atraso", "offset", "preferências", "gravar", "fazer download"],
            "es": ["fichero", "directorio", "ordenador", "vídeo", "segmento", "arreglar", "log", "objetivo", "llave",
                   "coste", "fotogramas", "ajustes", "parar"]}


def test_rejected_terms_not_used():
    """The approved term list (decision 34): the rejected words never appear unless the English has them too."""
    for name, cat in (("pt-BR", i18n.PT_BR), ("es", i18n.ES)):
        bad = []
        for k, v in cat.items():
            for w in REJECTED[name]:
                pat = rf"(?<!\w){re.escape(w)}(?!\w)"
                if re.search(pat, v, re.I) and not re.search(pat, i18n.EN.get(k, ""), re.I):
                    bad.append((k, w))
        assert not bad, (name, bad[:20])


def test_help_headings_have_matching_underlines():
    for name, cat in (("en", i18n.EN), ("pt-BR", i18n.PT_BR), ("es", i18n.ES)):
        for key in ("help.text", "help.engines"):
            lines = cat[key].split("\n")
            bad = [lines[i] for i in range(len(lines) - 1)
                   if re.fullmatch(r"-{3,}", lines[i + 1]) and len(lines[i + 1]) != len(lines[i])]
            assert not bad, (name, key, bad)


def test_english_helper_and_boot(tmp_path, monkeypatch):
    s = i18n.t("settings.restart_now")
    assert i18n.english(s) == "Restart now" and i18n.english("plain") == "plain"
    cfg = tmp_path / "c.json"
    cfg.write_text('{"ui_language": "es", "api_key": "x"}', encoding="utf-8")
    monkeypatch.delenv(i18n.ENV_LANG, raising=False)
    assert i18n.boot_language(cfg) == "es"
    cfg.write_text('{"ui_language": "nonsense"}', encoding="utf-8")
    assert i18n.boot_language(cfg) == "en"
    monkeypatch.setenv(i18n.ENV_LANG, "pt-BR")
    assert i18n.boot_language(cfg) == "pt-BR"
    assert i18n.boot_language(tmp_path / "missing.json") == "pt-BR"


def test_number_marks_only_in_number_fields(monkeypatch):
    i18n.EN["test.n"] = "{n:,} blocks at 00:01:02,350 · {c:.2f} · {name}"
    try:
        monkeypatch.setattr(i18n, "_MARKS", [(",", ".")])
        assert i18n.t("test.n", n=1462, c=0.59, name="a.b,c") == "1.462 blocks at 00:01:02,350 · 0,59 · a.b,c"
        monkeypatch.setattr(i18n, "_MARKS", [(".", ",")])
        assert i18n.t("test.n", n=1462, c=0.59, name="x") == "1,462 blocks at 00:01:02,350 · 0.59 · x"
    finally:
        i18n.EN.pop("test.n", None)


@pytest.mark.parametrize("module", ["srt_studio", "srt_sync.py", "srt_media.py", "srt_quality.py",
                                    "srt_update.py"])
def test_nothing_left_for_the_second_sweep(module):
    """No sentence-like text left outside t_() apart from the deliberate exclusions (prompts, notices, data)."""
    _p = importlib.util.spec_from_file_location("i18n_prose", ROOT / "tools" / "i18n_prose.py")
    pr = importlib.util.module_from_spec(_p)
    _p.loader.exec_module(pr)
    path = _app_path() if module == "srt_studio" else ROOT / module
    pr.PREFIX = "" if module == "srt_studio" else path.stem.replace("srt_", "") + "_"
    _out, new, _skipped, held = pr.apply(path.read_bytes().decode("utf-8"), dict(i18n.EN))
    assert not new and not held, (sorted(new.items())[:10], held[:5])

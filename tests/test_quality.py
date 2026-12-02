"""v0.10.2 · RS1, RS3, QC1–QC10, QS1: the pure quality module (srt_quality.py)."""
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import srt_i18n as i18n  # noqa: E402
import srt_quality as Q  # noqa: E402


@pytest.fixture(autouse=True)
def _english():
    i18n.set_language("en")
    yield
    i18n.set_language("en")


def B(start, end, *lines, **kw):
    d = {"start": start, "end": end, "lines": list(lines)}
    d.update(kw)
    return d


def kinds(rep):
    return [(f.index, f.kind) for f in rep.flags]


STREAM_PT = Q.profile_for("streaming", "pt-BR")


# ── profiles (section F) ────────────────────────────────────────────────────

def test_profiles_follow_the_netflix_guides_per_language():
    assert (Q.profile_for("streaming", "en-US").cps, Q.profile_for("streaming", "pt-BR").cps,
            Q.profile_for("streaming", "es-LATAM").cps) == (20, 17, 17)
    assert Q.profile_for("streaming", "hi-IN").cps == 22 and Q.profile_for("streaming", "ar-AR").cps == 20
    ja, zh, ko, th = (Q.profile_for("streaming", x) for x in ("ja-JP", "zh-CN", "ko-KR", "th-TH"))
    assert (ja.cps, ja.max_chars, zh.cps, zh.max_chars, ko.cps, ko.max_chars, th.max_chars) == (4, 13, 9, 16, 12, 16, 35)
    p = Q.profile_for("streaming", "de-DE")
    assert (p.cps, p.max_chars, p.max_lines, p.min_ms, p.max_ms, p.min_gap_ms) == (17, 42, 2, 833, 7000, 83)
    bbc = Q.profile_for("bbc", "en-GB")
    assert (bbc.wpm, bbc.sec_per_word, bbc.max_chars, bbc.gap_ok_ms) == (180, 0.3, 37, 1000)
    assert Q.profile_for("bbc", "pt-BR").wpm == 0                    # WPM only for English (QC1)
    c = Q.profile_for("custom", "pt-BR", {"cps": 15, "max_chars": 40, "max_lines": "x", "max_ms": -1})
    assert (c.name, c.cps, c.max_chars, c.max_lines, c.max_ms) == ("custom", 15, 40, 2, 7000)


# ── RS1 measuring ───────────────────────────────────────────────────────────

def test_cps_and_wpm_on_tagged_multiline_text():
    b = B(0, 2000, "<i>Hello there,</i>", "{\\an8}my friend.")
    m = Q.measure(b)
    assert m["chars"] == len("Hello there,") + len("my friend.") and m["cps"] == 11.0
    assert m["words"] == 4 and m["wpm"] == 120 and m["lines"] == 2 and m["longest"] == 12
    assert Q.chars(["{T1}abc{T2}"]) == 3


def test_direction_marks_do_not_change_cps_or_line_length():
    plain = B(0, 1000, "שלום עולם")
    marked = B(0, 1000, "‫שלום עולם‬‏")
    assert Q.measure(plain) == Q.measure(marked)


def test_cjk_line_length_counts_half_width_as_half():
    assert Q.line_length("こんにちはabc", "ja") == 6.5
    assert Q.line_length("안녕 하세요", "ko") == 5.5
    assert Q.line_length("สวัสดี", "th") == 4                   # tone marks and upper vowels not counted


@pytest.mark.parametrize("block,kind", [
    (B(0, 1000, "This line is far too long to be read in one second"), "too_fast"),
    (B(0, 500, "Hi."), "too_short"),
    (B(0, 4000, "A" * 50), "line_too_long"),
    (B(0, 4000, "One", "two", "three"), "too_many_lines"),
    (B(0, 9000, "A long time on screen."), "too_long_on_screen"),
])
def test_rs1_flags_one_bad_one_good(block, kind):
    assert kind in [k for _, k in kinds(Q.check([block], STREAM_PT))]
    good = B(0, 3000, "Fine.")
    assert not Q.check([good], STREAM_PT).flags


def test_slightly_over_counts_half():
    p = Q.profile_for("streaming", "pt")
    f = [x for x in Q.check([B(0, 1000, "x" * 18)], p).flags if x.kind == "too_fast"][0]
    assert f.weight == 0.5
    f = [x for x in Q.check([B(0, 1000, "x" * 30)], p).flags if x.kind == "too_fast"][0]
    assert f.weight == 1.0
    f = [x for x in Q.check([B(0, 3000, "x" * 43)], p).flags if x.kind == "line_too_long"][0]
    assert f.weight == 0.5


def test_bbc_english_uses_words_per_minute_and_seconds_per_word():
    bbc = Q.profile_for("bbc", "en")
    fast = B(0, 2000, "one two three four five six seven")         # 210 wpm
    assert [k for _, k in kinds(Q.check([fast], bbc))].count("too_fast") == 1
    ok = B(0, 2400, "one two three four five six")                  # 150 wpm
    assert not [f for f in Q.check([ok], bbc).flags if f.kind in ("too_fast", "too_short")]
    assert "too_short" in [k for _, k in kinds(Q.check([B(0, 900, "one two three four")], bbc))]   # < 1.2 s


# ── QC3 line breaks + re-break ──────────────────────────────────────────────

@pytest.mark.parametrize("lines,why", [
    (["I put the book on the", "table near the window."], "article"),
    (["We talked about", "his life for hours."], "preposition"),
    (["She bought apples and", "those books yesterday."], "conjunction"),
    (["Tomorrow morning they", "will come back home."], "pronoun"),
    (["By now we will have", "eaten everything here."], "verb"),
    (["This is some-", "thing else entirely."], "word"),
])
def test_qc3_bad_breaks(lines, why):
    assert Q.bad_break(lines, "en") == why


@pytest.mark.parametrize("lines", [
    ["We are aiming to get", "a better television service."],      # BBC 3.4: after a verb is allowed
    ["I went home,", "and then I slept."],
    ["- Found anything?", "- If this is the weapon."],
    ["Just one line."],
])
def test_qc3_good_breaks(lines):
    assert Q.bad_break(lines, "en") == ""


def test_qc3_other_languages_short_lists():
    assert Q.bad_break(["Eu coloquei o livro na", "mesa perto da janela."], "pt") == "preposition"
    assert Q.bad_break(["Puse el libro en la", "mesa junto a la ventana."], "es") == "article"


def test_rebreak_keeps_words_and_limit():
    p = Q.profile_for("streaming", "en")
    lines = ["I put the book on the", "table, and then I left."]
    new = Q.rebreak_block(lines, p)
    assert new != lines and " ".join(new).split() == " ".join(lines).split()
    assert all(len(x) <= p.max_chars for x in new) and not Q.bad_break(new, "en")
    assert new[0].endswith(",")                                      # punctuation first
    tagged = ["<i>I put the book on the", "table near the window.</i>"]
    nt = Q.rebreak_block(tagged, p)
    assert Q.visible(" ".join(nt)).split() == Q.visible(" ".join(tagged)).split()
    assert Q.rebreak_block(["- Yes.", "- No."], p) == ["- Yes.", "- No."]


def test_rebreak_never_exceeds_the_limit_on_many_cases():
    import random
    rnd = random.Random(5)
    vocab = "the a of and to in he she they is was have been going home table night door".split()
    p = Q.profile_for("streaming", "en")
    for _ in range(300):
        ws = [rnd.choice(vocab) for _ in range(rnd.randint(3, 14))]
        cut = rnd.randint(1, len(ws) - 1)
        lines = [" ".join(ws[:cut]), " ".join(ws[cut:])]
        new = Q.rebreak_block(lines, p)
        assert " ".join(new).split() == ws
        if new != lines:
            assert all(len(x) <= p.max_chars for x in new) and len(new) == 2


# ── RS3 / QC4 timing fixes ──────────────────────────────────────────────────

def test_rs3_extends_ends_only_into_free_time():
    p = Q.profile_for("streaming", "pt")
    blocks = [B(0, 1000, "x" * 40), B(1500, 2500, "y" * 40), B(10000, 11000, "z" * 40), B(30000, 30900, "w" * 200)]
    ends, fixed, still = Q.fix_reading_time(blocks, p)
    new = Q.apply_changes(blocks, ends=ends)
    assert [b["start"] for b in new] == [0, 1500, 10000, 30000]
    assert new[0]["end"] == 1500 - p.min_gap_ms                    # stops at the next block minus the gap
    assert new[2]["end"] == 10000 + 2353                           # 40 chars / 17 cps
    assert new[3]["end"] == 30000 + 7000                           # never past the profile's maximum
    for x, y in zip(new, new[1:]):
        assert y["start"] - x["end"] >= p.min_gap_ms
    assert fixed == 2 and still == 2


def test_rs3_respects_the_speech_map():
    p = Q.profile_for("streaming", "pt")
    blocks = [B(0, 1000, "x" * 60), B(20000, 21000, "ok")]
    ends, _, _ = Q.fix_reading_time(blocks, p, speech=[(0, 900)])
    assert ends[0] == 900 + 1500                                   # BBC 5.2: not more than 1.5 s after speech


def test_rs3_skips_an_overlapping_block():
    p = Q.profile_for("streaming", "pt")
    blocks = [B(0, 1000, "x" * 60), B(900, 3000, "ok")]
    ends, fixed, still = Q.fix_reading_time(blocks, p)
    assert 0 not in ends and still == 1


def test_qc4_gaps_flagged_and_closed():
    p = Q.profile_for("streaming", "pt")
    blocks = [B(0, 2000, "One."), B(2300, 4000, "Two."), B(4083, 6000, "Three."), B(7000, 9000, "Four.")]
    assert [(i, k) for i, k in kinds(Q.check(blocks, p)) if k == "short_gap"] == [(0, "short_gap")]
    g = Q.close_gaps(blocks, p)
    assert g == {0: 2300 - p.min_gap_ms}
    bbc = Q.profile_for("bbc", "en")
    assert sorted(i for i, k in kinds(Q.check(blocks, bbc)) if k == "short_gap") == [0]      # a 1 s gap is fine (BBC 4.5); 83 ms is closed


# ── QC5 / QC6 / QC7 ─────────────────────────────────────────────────────────

def test_qc5_dots_and_dashes():
    blocks = [B(0, 2000, "I think.."), B(3000, 5000, "Wait...."), B(6000, 8000, "..a piece of cake"),
              B(9000, 11000, "Yes. - No."), B(12000, 14000, "Where?", "- Here."), B(15000, 17000, "Fine…"),
              B(18000, 20000, "Well..."), B(21000, 23000, "And..."), B(24000, 26000, "Ok.")]
    k = kinds(Q.check(blocks, STREAM_PT))
    assert (0, "dots") in k and (1, "dots") in k and (2, "dots") not in k      # two dots at the start are BBC style
    assert (3, "speaker_dash") in k and (4, "speaker_dash") in k
    assert (5, "dots") in k                                                     # the minority ellipsis style
    fixed = Q.fix_dots(blocks)
    assert fixed[0] == ["I think..."] and fixed[5] == ["Fine..."] and 2 not in fixed


def test_qc6_numbers_kept_and_english_style():
    src = [B(0, 2000, "It costs 1,500 dollars."), B(3000, 5000, "Room 42."), B(6000, 8000, "In 3 days.")]
    out = [B(0, 2000, "Custa 1.500 dólares."), B(3000, 5000, "Quarto quarenta e dois."), B(6000, 8000, "Em três dias.")]
    rep = Q.check(out, STREAM_PT, source_blocks=src)
    assert [(i, k) for i, k in kinds(rep) if k == "numbers_lost"] == [(1, "numbers_lost")]   # 1 digit not checked
    en = Q.profile_for("streaming", "en")
    k = kinds(Q.check([B(0, 2000, "3 days from now."), B(3000, 5000, "There are 15000 cats."),
                       B(6000, 8000, "At 10:30 we go.")], en))
    assert (0, "number_style") in k and (1, "number_style") in k and (2, "number_style") not in k
    assert not [x for x in kinds(Q.check([B(0, 2000, "3 dias.")], STREAM_PT)) if x[1] == "number_style"]


def test_qc7_labels_and_lyrics():
    blocks = [B(0, 2000, "[door slams]"), B(3000, 5000, "[phone rings]"), B(6000, 8000, "(laughs)"),
              B(9000, 11000, "# These foolish things"), B(11500, 13000, "# remind me of you"),
              B(20000, 22000, "Hello.")]
    k = kinds(Q.check(blocks, STREAM_PT))
    assert (2, "label_style") in k and (0, "label_style") not in k
    assert (4, "lyrics") in k
    closed = blocks[:3] + [B(9000, 11000, "# These foolish things"), B(11500, 13000, "# remind me of you #")]
    assert "lyrics" not in [x for _, x in kinds(Q.check(closed, STREAM_PT))]


# ── QC8 speech ──────────────────────────────────────────────────────────────

def test_qc8_with_a_synthetic_speech_map():
    speech = [(1000, 3000), (10000, 12000), (20000, 21000), (30000, 34000), (40000, 41000)]
    blocks = [B(1000, 3000, "In sync."),                 # fine
              B(7000, 8000, "Early."),                   # its speech starts 3 s later
              B(20000, 24000, "Hangs."),                 # 3 s after the speech stops
              B(32500, 34000, "Late."),                  # speech began 2.5 s before, nothing covered it
              ]
    k = kinds(Q.check(blocks, STREAM_PT, speech=speech))
    assert (0, "speech_early") not in k and (1, "speech_early") in k
    assert (2, "speech_hang") in k and (3, "speech_late") in k
    unsub = kinds(Q.check([B(0, 1000, "a")], STREAM_PT, speech=[(5000, 9000)]))
    assert "speech_unsubtitled" in [x for _, x in unsub]
    assert not [f for f in Q.check(blocks, STREAM_PT).flags if f.kind.startswith("speech")]   # never without video


# ── QC9 / QC10 ──────────────────────────────────────────────────────────────

def test_qc9_wrong_alphabet():
    assert Q.wrong_script(["שלום عالم"], "he-IL") == "Arabic"
    assert Q.wrong_script(["שלום John"], "he-IL") == ""
    assert Q.wrong_script(["東京へ行きます。カメラ"], "ja-JP") == ""
    assert Q.wrong_script(["Olá, mundо"], "pt-BR") == "Cyrillic"                # a Cyrillic look-alike о
    assert Q.wrong_script(["Привет, Иван"], "ru-RU", names=["Иван"]) == ""
    assert Q.wrong_script(["Ivan Иван"], "pt-BR", names=["Иван"]) == ""
    src = [B(0, 2000, "Hello"), B(3000, 5000, "World")]
    out = [B(0, 2000, "Olá"), B(3000, 5000, "Mundо", _refused=True)]
    assert "wrong_script" not in [k for _, k in kinds(Q.check(out, STREAM_PT, source_blocks=src))]   # RF1 skipped


def test_qc10_resplit_flag_half_weight():
    rep = Q.check([B(0, 3000, "Uma linha", "outra", _resplit=True)], STREAM_PT, source_blocks=[B(0, 3000, "a", "b")])
    f = [x for x in rep.flags if x.kind == "resplit"][0]
    assert f.weight == 0.5 and f.group == "layout"


# ── QS1 score ───────────────────────────────────────────────────────────────

def _film(n, fast=0, half=False):
    out = []
    for i in range(n):
        txt = ("x" * (18 if half else 40)) if i < fast else "Fine."
        out.append(B(i * 3000, i * 3000 + 1000 if i < fast else i * 3000 + 2000, txt))
    return out


def test_score_clean_file_is_100_and_grace():
    p = Q.profile_for("streaming", "pt")
    assert Q.check(_film(100), p).score == 100
    assert Q.check(_film(100, fast=2), p).score == 100                    # 2 % → grace
    assert Q.check(_film(100, fast=int(Q.SCORE_GRACE * 100)), p).score == 100


def test_score_reading_group_fully_off_at_full_at_on_a_translation():
    p = Q.profile_for("streaming", "pt")
    film = _film(100, fast=int(Q.SCORE_FULL_AT * 100))            # 50 % after calibration (plan start: 30 %)
    rep = Q.check(film, p, source_blocks=[dict(b) for b in film])
    assert rep.groups_ran == ("reading", "layout", "timing", "style", "integrity")
    assert rep.score == 65 and rep.label == "fair"


def test_score_half_weight_and_groups_that_did_not_run():
    p = Q.profile_for("streaming", "pt")
    full = Q.check(_film(100, fast=20), p).score
    half = Q.check(_film(100, fast=20, half=True), p).score
    assert half > full
    # without the integrity group the reading group weighs 35/85 of 100
    rep = Q.check(_film(100, fast=int(Q.SCORE_FULL_AT * 100)), p)
    assert rep.score == round(100 - 35 * 100 / 85)


def test_score_labels_at_band_edges():
    assert [Q.score_label(s) for s in (100, 90, 89, 75, 74, 60, 59, 0)] == [
        "excellent", "excellent", "good", "good", "fair", "fair", "needs_look", "needs_look"]
    assert Q.score_text(86) == "Quality 86 · Good"


def test_a_fix_raises_the_score_by_the_promised_gain():
    p = Q.profile_for("streaming", "pt")
    film = []
    for i in range(40):                                                  # 10 fast blocks with free time after
        film.append(B(i * 5000, i * 5000 + (1000 if i < 10 else 2000), "x" * 30 if i < 10 else "Fine."))
    rep = Q.check(film, p)
    tips = Q.score_tips(film, p, rep)
    assert tips and tips[0][0] == "reading"
    new, counts = Q.safe_fixes(film, p)
    assert Q.check(new, p).score == rep.score + tips[0][2] and counts["reading"] == 10


def test_report_names_its_basis():
    p = Q.profile_for("bbc", "en")
    blocks = [B(0, 1000, "I put the book on the", "table near the window.")]
    rep = Q.check(blocks, p)
    text = Q.report_text(rep, blocks, "film.srt")
    assert Q.BBC_URL in text and "not an official BBC score" in text
    assert "BBC 3.4 Break at natural points" in text and "BBC 4 Timing" in text
    for f in rep.flags:
        if f.kind in Q.BBC_SECTIONS:
            assert Q.rule_text(f.kind, p).startswith("BBC ")
    s = Q.report_text(Q.check(blocks, STREAM_PT), blocks)
    assert Q.NETFLIX_URL in s and Q.BBC_URL in s


def test_every_built_key_has_a_text_in_three_languages():
    """Keys built with f-strings (kinds, details, labels, styles) exist in EN, PT-BR and ES."""
    keys = [f"quality.kind.{k}" for k in Q.KIND_GROUP] + [f"quality.label.{k}" for _, k in Q.SCORE_LABELS]
    keys += [f"quality.d.break_{w}" for w in ("article", "preposition", "conjunction", "pronoun", "verb", "word")]
    keys += [f"quality.d.dots_{w}" for w in ("two_end", "four", "mixed")]
    keys += [f"quality.d.speaker_dash_{w}" for w in ("two_on_line", "one_line", "mixed")]
    keys += [f"quality.d.number_style_{w}" for w in ("starts", "separator")]
    keys += [f"quality.style.{w}" for w in ("bracket", "paren", "caps")] + [f"quality.profile.{p}" for p in Q.QUALITY_SOURCES]
    keys += [f"quality.d.{k}" for k in ("speech_late", "speech_hang", "speech_early")]
    for cat in (i18n.EN, i18n.PT_BR, i18n.ES):
        assert not [k for k in keys if k not in cat]


def test_the_basis_is_named_in_the_help_in_three_languages():
    """The BBC link and the 'not an official BBC score' wording are in the Help of every interface language."""
    for cat, official in ((i18n.EN, "not an\nofficial BBC score"), (i18n.PT_BR, "não uma nota\noficial da BBC"),
                          (i18n.ES, "no una puntuación oficial de la BBC")):
        h = cat["help.text"]
        assert Q.BBC_URL in h and "BBC Subtitle Guidelines" in h.replace("\n", " ")
        assert official.replace("\n", " ") in h.replace("\n", " ")

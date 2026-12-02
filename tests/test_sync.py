"""Unit tests for srt_sync.py (v0.10.0 · S1): the timing core. No Tk, no network.

Run:  python -m pytest tests -v
"""
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import srt_sync as ss  # noqa: E402


def _blocks(*times):
    """_blocks((1000, 2000), (3000, 4500)) → app blocks with those times."""
    return [{"id": str(i + 1), "timestamp": ss.make_timestamp(s, e), "text_lines": [f"line {i + 1}"]}
            for i, (s, e) in enumerate(times)]


SAMPLE = _blocks((2_145, 7_185), (8_225, 12_105), (60_000, 61_500), (3_599_999, 3_601_000))


# ── times ────────────────────────────────────────────────────────────

@pytest.mark.parametrize("text, ms", [
    ("01:02:03,450", 3_723_450), ("1:02:03.45", 3_723_450), ("00:00:00,048", 48), ("02:03", 123_000),
    ("+2.35", 2_350), ("-0,5 s", -500), ("2", 2_000), (".25", 250), ("-1:00", -60_000), (2.35, 2_350),
    ("123:00:00,000", 442_800_000), ("-00:00:01,000", -1_000),
])
def test_to_ms(text, ms):
    assert ss.to_ms(text) == ms


@pytest.mark.parametrize("bad", ["", "abc", "1:2:3:4", "00:61:00", "1,2,3", None])
def test_to_ms_rejects(bad):
    with pytest.raises(ValueError):
        ss.to_ms(bad)


def test_fmt_ms_hours_above_99_and_negative():
    assert ss.fmt_ms(0) == "00:00:00,000"
    assert ss.fmt_ms(3_723_450) == "01:02:03,450"
    assert ss.fmt_ms(100 * 3_600_000 + 1) == "100:00:00,001"
    assert ss.fmt_ms(-5_000) == "00:00:00,000"
    assert ss.parse_timestamp(ss.make_timestamp(100 * 3_600_000, 100 * 3_600_000 + 500)) == (360_000_000,
                                                                                               360_000_500)


def test_fmt_offset():
    assert ss.fmt_offset(2350) == "+2.350 s"
    assert ss.fmt_offset(-1000) == "−1.000 s"
    assert ss.fmt_offset(0) == "0.000 s"


# ── shift / scale / two points / piecewise ───────────────────────────

def test_shift_exact_times_and_flags():
    out = ss.shift(SAMPLE, 2_350)
    assert [ss.parse_timestamp(b["timestamp"]) for b in out] == [
        (4_495, 9_535), (10_575, 14_455), (62_350, 63_850), (3_602_349, 3_603_350)]
    assert all(b["_synced"] for b in out)
    assert [b["text_lines"] for b in out] == [b["text_lines"] for b in SAMPLE]
    assert SAMPLE[0]["timestamp"] == "00:00:02,145 --> 00:00:07,185"      # the old blocks are untouched
    assert "_synced" not in SAMPLE[0]


def test_shift_round_trip_is_identity():
    back = ss.shift(ss.shift(SAMPLE, 1_234), -1_234)
    assert [b["timestamp"] for b in back] == [b["timestamp"] for b in SAMPLE]


def test_negative_times_clamped_and_dropped():
    res = ss.apply_map(SAMPLE, ss.map_shift(-8_000))
    assert res.dropped == [0]                     # 2.145–7.185 ends before 0 → dropped
    assert res.clamped == []                      # 8.225 → 0.225: still after 0
    assert ss.parse_timestamp(res.blocks[0]["timestamp"]) == (225, 4_105)
    res = ss.apply_map(SAMPLE, ss.map_shift(-9_000))
    assert res.clamped == [1] and ss.parse_timestamp(res.blocks[0]["timestamp"]) == (0, 3_105)
    assert len(res.blocks) == 3


def test_clamped_start_counts():
    res = ss.apply_map(_blocks((1_000, 5_000)), ss.map_shift(-2_000))
    assert res.clamped == [0] and res.dropped == []
    assert ss.parse_timestamp(res.blocks[0]["timestamp"]) == (0, 3_000)


def test_scale_frame_rate_25_to_23976():
    ratio = ss.fps_ratio(25, 23.976)
    out = ss.scale(SAMPLE, ratio)
    assert ss.parse_timestamp(out[2]["timestamp"]) == (round(60_000 * 25 / 23.976), round(61_500 * 25 / 23.976))
    back = ss.scale(out, 1 / ratio)
    for a, b in zip(back, SAMPLE):
        sa, sb = ss.parse_timestamp(a["timestamp"]), ss.parse_timestamp(b["timestamp"])
        assert abs(sa[0] - sb[0]) <= 1 and abs(sa[1] - sb[1]) <= 1


def test_scale_with_anchor_keeps_the_anchor():
    out = {b["id"]: b for b in ss.scale(SAMPLE, 1.5, anchor_ms=60_000)}
    assert ss.parse_timestamp(out["3"]["timestamp"]) == (60_000, 62_250)
    assert "1" not in out                          # 2.145 s → before 0 → dropped


def test_two_point_fixes_offset_and_speed():
    # the true map: new = old × 1.04271 + 1500
    r = ss.fps_ratio(25, 23.976)
    a = (2_145, round(2_145 * r + 1_500))
    b = (3_599_999, round(3_599_999 * r + 1_500))
    tmap = ss.map_two_point(a, b)
    assert abs(tmap.ratio - r) < 1e-6
    for blk in SAMPLE:
        s, _ = ss.parse_timestamp(blk["timestamp"])
        assert abs(tmap(s) - (s * r + 1_500)) <= 1
    assert ss.describe_ratio(tmap.ratio) == "25 → 23.976 fps"


def test_two_point_rejects_nonsense():
    with pytest.raises(ValueError):
        ss.map_two_point((1_000, 2_000), (1_000, 5_000))
    with pytest.raises(ValueError):
        ss.map_two_point((1_000, 2_000), (60_000, 1_000))     # backwards
    with pytest.raises(ValueError):
        ss.map_scale(3.0)


def test_piecewise_cut():
    # a cut at 60 s: everything from there on is 5 s later
    out = ss.piecewise(SAMPLE, [(0, 0), (60_000, 5_000)])
    assert [ss.parse_timestamp(b["timestamp"])[0] for b in out] == [2_145, 8_225, 65_000, 3_604_999]
    assert "_synced" not in out[0] and out[2]["_synced"]


def test_identity_moves_nothing():
    res = ss.apply_map(SAMPLE, ss.map_shift(0))
    assert res.moved == 0 and ss.map_shift(0).is_identity
    assert not any(b.get("_synced") for b in res.blocks)


def test_block_without_timing_is_kept():
    blocks = SAMPLE + [{"id": "9", "timestamp": "garbage", "text_lines": ["x"]}]
    out = ss.shift(blocks, 1000)
    assert out[-1]["timestamp"] == "garbage"


def test_describe_ratio():
    assert ss.describe_ratio(1.0) == "same speed"
    assert ss.describe_ratio(ss.fps_ratio(23.976, 25)) == "23.976 → 25 fps"
    assert ss.describe_ratio(1.01).startswith("speed ×1.01")


# ── preview, hints, report ───────────────────────────────────────────

def test_preview_indexes():
    assert ss.preview_indexes(10) == list(range(10))
    idx = ss.preview_indexes(100)
    assert idx[:5] == [0, 1, 2, 3, 4] and idx[-5:] == [95, 96, 97, 98, 99] and len(idx) == 15
    assert 50 in idx


def test_preview_rows_mark_dropped():
    res = ss.apply_map(SAMPLE, ss.map_shift(-8_000))
    rows = ss.preview_rows(SAMPLE, res)
    assert rows[0][2] == "(dropped)" and rows[1][1] == "00:00:08,225" and rows[1][2] == "00:00:00,225"


def test_hints_late_and_video_length():
    late = _blocks(*[(700_000 + i * 3_000, 701_000 + i * 3_000) for i in range(30)])
    kinds = [h["kind"] for h in ss.hints(late)]
    assert "late_start" in kinds
    # a subtitle made for 23.976 fps on a 25 fps video runs 4.3 % too long and ends after the video
    r = ss.fps_ratio(23.976, 25)
    blocks = _blocks(*[(5_000 + i * 60_000, 7_000 + i * 60_000) for i in range(100)])
    video_ms = round(ss.block_times(blocks)[-1][1] * r) + 2_000
    h = [x for x in ss.hints(blocks, video_ms=video_ms) if x["kind"] == "frame_rate"]
    assert h and (h[0]["fill"]["from"], h[0]["fill"]["to"]) == (23.976, 25)
    assert ss.hints(blocks, video_ms=ss.block_times(blocks)[-1][1] + 60_000) == []
    assert ss.hints([]) == []


def test_hints_early_start():
    blocks = _blocks((0, 900), (0, 1_200), (5_000, 6_000))
    assert [h["kind"] for h in ss.hints(blocks)] == ["early_start"]


def test_dialogue_indexes_skip_credits():
    blocks = _blocks((1_000, 2_000), (3_000, 4_000), (5_000, 6_000))
    blocks[0]["text_lines"] = ["Subtitles by SomeGroup"]
    blocks[2]["text_lines"] = ["www.example.com"]
    assert ss.dialogue_indexes(blocks) == [1]


def test_report_contains_the_facts():
    res = ss.apply_map(SAMPLE, ss.map_shift(-8_000))
    text = ss.build_report({"file": "film.en.srt", "format": "SRT", "encoding": "UTF-8", "language": "English",
                            "blocks": len(SAMPLE), "method": "Shift", "result": ["Offset −8.000 s"],
                            "moved": res.moved, "dropped": [(2_145, "line 1")], "clamped": [],
                            "sample": ss.sample_for_report(SAMPLE, res), "output": "", "app_version": "v0.10.0"})
    for part in ("film.en.srt", "Method:      Shift", "Offset −8.000 s", "Dropped (ended before 0:00): 1",
                 "00:00:02,145  line 1", "not saved", "SRT Studio v0.10.0", "Before → after"):
        assert part in text
    assert "already in sync" in ss.build_report({"file": "x", "method": "Check", "already_in_sync": True})


def test_fmt_seconds_round_trips():
    for ms in (0, 1_250, -1_250, -50, 3_600_001):
        assert ss.to_ms(ss.fmt_seconds(ms)) == ms
    assert ss.fmt_seconds(-50) == "-0.050"


def test_hint_prefers_23976_and_names_24_as_nearly_the_same():
    r = ss.fps_ratio(23.976, 25)
    blocks = _blocks(*[(5_000 + i * 60_000, 7_000 + i * 60_000) for i in range(95)])
    last = ss.block_times(blocks)[-1][1]
    for extra in (0, 3_000, 20_000):           # the video a little longer than "just fits" (credits)
        h = [x for x in ss.hints(blocks, video_ms=round(last * r) + extra, video_fps=25) if x["kind"] == "frame_rate"]
        assert h and (h[0]["fill"]["from"], h[0]["fill"]["to"]) == (23.976, 25), extra
        assert "24 fps is nearly the same" in h[0]["text"]


def test_hint_too_long_but_no_frame_rate_fits():
    blocks = _blocks(*[(5_000 + i * 60_000, 7_000 + i * 60_000) for i in range(95)])
    last = ss.block_times(blocks)[-1][1]
    kinds = [x["kind"] for x in ss.hints(blocks, video_ms=last - 30_000, video_fps=25)]   # 0.5 % too long
    assert kinds == ["too_long"]


# ── S2: sync to another subtitle (synthetic films; no media, no network) ──

np = pytest.importorskip("numpy")


def _film(seed, n=900):
    """A plausible subtitle: 900 lines of 1–6 s, short gaps and now and then a long pause (music, action)."""
    import random
    rnd = random.Random(seed)
    t, out = 20_000, []
    for i in range(n):
        d = rnd.randint(1_000, 6_000)
        out.append((t, t + d))
        t += d + (rnd.randint(30_000, 120_000) if rnd.random() < 0.02 else rnd.randint(100, 8_000))
    return _blocks(*out)


def _accuracy(res, blocks, truth):
    """Share of lines whose synced start is within 100 ms of the true one (truth: list of true starts)."""
    ok = sum(1 for b, t in zip(blocks, truth) if t is not None
             and abs(res.tmap(ss.parse_timestamp(b["timestamp"])[0]) - t) <= 100)
    return ok / sum(1 for t in truth if t is not None)


REF = _film(1)
TRUE = [ss.parse_timestamp(b["timestamp"])[0] for b in REF]


def test_s2_identical_is_in_sync():
    res = ss.match_blocks(REF, REF)
    assert res.status == "in_sync" and res.confidence > 0.95 and res.offset_ms == 0


def test_s2_shift_3_2_s():
    sub = ss.shift(REF, 3_200)
    res = ss.match_blocks(REF, sub)
    assert res.status == "offset" and abs(res.offset_ms + 3_200) <= 10
    assert res.confidence >= 0.7 and _accuracy(res, sub, TRUE) >= 0.95
    assert "appear 3.2 s late" in res.status_text() and res.fix_label() == "Fix it: shift −3.200 s"


def test_s2_frame_rate_25_to_23976():
    sub = ss.scale(REF, 25 / 23.976)
    res = ss.match_blocks(REF, sub)
    assert res.status == "drift" and abs(res.ratio - 23.976 / 25) < 1e-6
    assert res.confidence >= 0.7 and _accuracy(res, sub, TRUE) >= 0.95


def test_s2_shift_and_a_40_s_cut():
    # the subtitle is 1.5 s early, and from 30 min on 40 s of the film are missing in its version
    x = []
    for b, t in zip(REF, TRUE):
        s, e = ss.parse_timestamp(b["timestamp"])
        if 1_800_000 <= s < 1_840_000:
            x.append(None)
            continue
        d = -1_500 - (40_000 if s >= 1_840_000 else 0)
        x.append({**b, "timestamp": ss.make_timestamp(s + d, e + d)})
    sub = [b for b in x if b is not None]
    truth = [t for b, t in zip(x, TRUE) if b is not None]
    res = ss.match_blocks(REF, sub)
    assert res.status == "cut" and len(res.segments) == 2
    assert [round(g["offset_ms"] / 100) for g in res.segments] == [15, 415]
    assert res.confidence >= 0.7 and _accuracy(res, sub, truth) >= 0.95


def test_s2_dropped_lines_and_joined_pairs():
    import random
    rnd = random.Random(5)
    keep = [(b, t) for b, t in zip(ss.shift(REF, -2_000), TRUE) if rnd.random() > 0.2]   # another language: fewer lines
    sub, truth = [b for b, _ in keep], [t for _, t in keep]
    res = ss.match_blocks(REF, sub)
    assert res.status == "offset" and abs(res.offset_ms - 2_000) <= 20 and _accuracy(res, sub, truth) >= 0.95
    joined, jt, k = [], [], 0          # pairs of lines close together joined into one block (another splitting)
    while k < len(REF):
        a = ss.parse_timestamp(REF[k]["timestamp"])
        b = ss.parse_timestamp(REF[k + 1]["timestamp"]) if k + 1 < len(REF) else None
        if b and b[0] - a[1] < 1_500:
            joined.append({"id": str(k), "timestamp": ss.make_timestamp(a[0], b[1]), "text_lines": ["x", "y"]})
            k += 2
        else:
            joined.append({"id": str(k), "timestamp": ss.make_timestamp(*a), "text_lines": ["x"]})
            k += 1
        jt.append(a[0])
    res = ss.match_blocks(REF, joined)
    assert res.status in ("in_sync", "uneven") and _accuracy(res, joined, jt) >= 0.95


def test_s2_unrelated_reference_cannot_tell():
    res = ss.match_blocks(REF, _film(99))
    assert res.status == "cannot_tell" and res.confidence < 0.5
    assert res.status_text().startswith("? Cannot tell")


def test_s2_too_few_lines_and_cancel():
    assert ss.match_blocks(REF, REF[:2]).status == "cannot_tell"
    with pytest.raises(ss.Cancelled):
        ss.match_blocks(REF, ss.shift(REF, 500), cancel=lambda: True)
    seen = []
    ss.match_blocks(REF, ss.shift(REF, 500), progress=lambda f, t: seen.append(f))
    assert seen and seen[-1] == 1.0 and seen == sorted(seen)


def test_s2_reference_gap_is_listed():
    # the reference has 4 minutes of dialogue that the subtitle lacks entirely (a scene not in its version)
    sub = [b for b, t in zip(REF, TRUE) if not 2_400_000 <= t < 2_640_000]
    sub = [{**b, "timestamp": ss.make_timestamp(*(x - (240_000 if x >= 2_640_000 else 0)
                                                  for x in ss.parse_timestamp(b["timestamp"])))} for b in sub]
    res = ss.match_blocks(REF, sub)
    assert res.status == "cut"
    assert any(a >= 2_390_000 and b <= 2_650_000 for a, b in res.ref_gaps), res.ref_gaps


def test_s2_jitter_against_the_same_timing_is_aligned_line_by_line():
    import random
    rnd = random.Random(8)
    sub, truth = [], []
    for b, t in zip(REF, TRUE):
        j = rnd.randint(-300, 300)
        s, e = ss.parse_timestamp(b["timestamp"])
        sub.append({**b, "timestamp": ss.make_timestamp(s + j, e + j)})
        truth.append(t)
    res = ss.match_blocks(REF, sub)
    assert res.shared_timing and res.status == "uneven" and res.lines_aligned > 0.5 * len(REF)
    assert _accuracy(res, sub, truth) >= 0.95
    assert "aligned line by line" in res.status_text()


def test_s2_different_intro_is_a_part_of_its_own():
    first = TRUE[0]
    sub = [{**b, "timestamp": ss.make_timestamp(*(x + (45_000 if t >= first + 180_000 else 0)
                                                  for x in ss.parse_timestamp(b["timestamp"])))}
           for b, t in zip(REF, TRUE)]
    res = ss.match_blocks(REF, sub)
    assert res.status == "cut" and [g["offset_ms"] for g in res.segments] == [0, -45_000]
    assert _accuracy(res, sub, TRUE) >= 0.95


def _media_dir():
    import os
    env = os.environ.get("SRT_STUDIO_MEDIA")
    if env:
        return pathlib.Path(env)
    for up in pathlib.Path(__file__).resolve().parents:
        if (up / "test media").is_dir():
            return up / "test media"
    return None


def _srt_times_only(path):
    """Blocks with only their timestamp (enough for the matcher), read from an .srt; the text is not used."""
    import re
    text = path.read_bytes().decode("utf-8", errors="replace")
    return [{"id": str(i + 1), "timestamp": m.group(0), "text_lines": ["-"]} for i, m in
            enumerate(re.finditer(r"\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}", text))]


@pytest.mark.parametrize("shift_ms", [1_000, -30_000])
def test_sr1_a_shifted_film_is_not_read_as_a_cut(shift_ms):
    """SR1 (v0.10.2): with the NCC proof, Dunkirk pt shifted by +1 s got a 2-part "cut" (3 end-credit lines matched
    17 s away by chance) and −30 s a first part 98 min away. Needs test media (its stress speech cache); read only."""
    media = _media_dir()
    srt = media and media / "Dunkirk (2017) [1080p] [Action-Adventure].pt.srt"
    npz = media and media / "stress" / "speech" / "d1875e09acfe78149562.npz"
    if not (srt and srt.is_file() and npz.is_file()):
        pytest.skip("needs test media (Dunkirk pt subtitle and its speech cache)")
    import numpy as np
    times = np.load(npz)["times"]
    sub = ss.shift(_srt_times_only(srt), shift_ms)
    res = ss.match_speech(times, sub)
    assert res.status == "offset" and len(res.segments) == 1, (res.status, res.segments)
    assert abs(res.offset_ms + shift_ms) <= 200        # the film's own detector bias is about 60 ms


def test_sr1_uneven_sections_with_dense_lines_are_found():
    """SR1 (v0.10.2): FAQ's lines follow each other so closely that a real 0.5 s step barely changes the overlap
    (1-4 %), so v0.10.1 read the T12 pattern (an offset that changes every few minutes) as one constant offset with
    15 % of the lines more than 0.5 s off. Three sections in a row pointing to the same step now count. FAQ en, its
    offset changed every 6 minutes, synced to FAQ pt. Needs test media; read only."""
    import numpy as np
    media = _media_dir()
    name = "Frequently Asked Questions About Time Travel (2009) [1080p] [Comedy-Sci-Fi].{}.srt"
    if not (media and (media / name.format("en")).is_file() and (media / name.format("pt")).is_file()):
        pytest.skip("needs test media (FAQ en and pt subtitles)")
    en, pt = _srt_times_only(media / name.format("en")), _srt_times_only(media / name.format("pt"))
    offs = [-1000, -1600, -900, -1500, -700, -1400, -800, -1700, -1000, -1500, -600, -1300, -900, -1600, -1000]
    truth = ss.match_blocks(pt, en).tmap            # the two in-sync files differ by a small constant (0.15 s)
    sub, true = [], []
    for b in en:
        s, e = ss.parse_timestamp(b["timestamp"])
        o = offs[min(int(s // 360_000), len(offs) - 1)]
        sub.append({**b, "timestamp": ss.make_timestamp(s + o, e + o)})
        true.append(truth(s))
    res = ss.match_blocks(pt, sub)
    assert res.status == "uneven", (res.status, len(res.segments))
    new = np.array([res.tmap(ss.parse_timestamp(b["timestamp"])[0]) for b in sub])
    off = float(np.mean(np.abs(new - np.array(true)) > 500))
    assert off < 0.05, f"{off:.1%} of the lines more than 0.5 s off (v0.10.1: 15 %)"


# SR1 (v0.10.2): per-line error after the sync, recorded 2026-12-01 (Workbench\Plan Assets\SR1\sr1_sec9full.json):
# (median, 90th percentile) of |start after the sync − true start| in ms, seed 7. Audio: against the film's speech
# (stress speech caches), so the film's own detector bias is in the numbers. Subtitle: against the other language's
# file, relative to where the untouched file lands on it. Cases with a known false "in sync" (DLG pt cut, Tenet cut
# "cannot tell") are left out: they are open items, not a level to keep.
_SR1_SPEECH = {"BR": "bb677f2207c44d44c6bb", "DLG": "158194422cb8f249fbd5", "Dun": "d1875e09acfe78149562",
               "Ten": "8bb5cc43b88ddd8a1e0d"}
_SR1_RECORDED = {
    ("audio", "BR", "en", "offset +2.5 s"): (40, 40), ("audio", "BR", "en", "cut 1×5 min"): (10, 80),
    ("audio", "BR", "pt", "offset +2.5 s"): (140, 140), ("audio", "BR", "pt", "cut 1×5 min"): (100, 190),
    ("audio", "DLG", "en", "offset +2.5 s"): (20, 20), ("audio", "DLG", "en", "cut 1×5 min"): (20, 30),
    ("audio", "DLG", "pt", "offset +2.5 s"): (70, 70),
    ("audio", "Dun", "en", "offset +2.5 s"): (60, 60), ("audio", "Dun", "en", "cut 1×5 min"): (70, 80),
    ("audio", "Dun", "pt", "offset +2.5 s"): (60, 60), ("audio", "Dun", "pt", "cut 1×5 min"): (10, 200),
    ("audio", "Ten", "en", "offset +2.5 s"): (20, 20), ("audio", "Ten", "pt", "offset +2.5 s"): (70, 70),
    ("subtitle", "BR", "en", "cut 1×5 min"): (10, 10), ("subtitle", "BR", "pt", "cut 1×5 min"): (10, 10),
    ("subtitle", "DLG", "en", "cut 1×5 min"): (0, 0), ("subtitle", "DLG", "pt", "cut 1×5 min"): (0, 0),
    ("subtitle", "Ten", "en", "cut 1×5 min"): (0, 0), ("subtitle", "Ten", "pt", "cut 1×5 min"): (10, 10),
}


@pytest.mark.parametrize("key", list(_SR1_RECORDED), ids=lambda k: " ".join(k))
def test_sr1_per_line_error_is_not_worse_than_recorded(key):
    """SR1 (v0.10.2), plan: the measurement as a test that fails when the median or the 90th percentile of the
    per-line error gets worse than the recorded numbers (10 ms slack: one step of the fine grid). Uses the stress
    set's own distortions (tests/stress_sync.py). Needs test media; read only."""
    import numpy as np
    try:
        import stress_sync as S
    except Exception as e:                       # no test media (CI): stress_sync finds its folder on import
        pytest.skip(f"needs test media ({e})")
    path, film, lang, case = key
    media = S.MEDIA
    npz = media / "stress" / "speech" / f"{_SR1_SPEECH[film]}.npz"
    if not npz.is_file():
        pytest.skip("needs the stress speech cache")
    blocks = S._blocks_from(S.SRC[f"{film}.{lang}"])
    d = {x[0]: x for x in S.distortions()}[case]
    x = S.distort(blocks, d[1], d[2], 7)
    if path == "audio":
        res, truth = ss.match_speech(np.load(npz)["times"], x), None
    else:
        ref = S._blocks_from(S.SRC[f"{film}.{'pt' if lang == 'en' else 'en'}"])
        base = ss.match_blocks(ref, blocks)
        truth = base.tmap if base.tmap is not None else ss.map_shift(0)
        res = ss.match_blocks(ref, x)
    applied = res.tmap is not None and res.status not in ("in_sync", "cannot_tell")
    tm = res.tmap if applied else ss.map_shift(0)
    err = sorted(abs(tm(S._times(b)[0]) - (truth(b["_true"][0]) if truth else b["_true"][0]))
                 for b in x if b.get("_true"))
    n = len(err)
    med, p90 = err[min(n - 1, int(0.5 * (n - 1) + 0.5))], err[min(n - 1, int(0.9 * (n - 1) + 0.5))]
    want_med, want_p90 = _SR1_RECORDED[key]
    assert med <= want_med + 10 and p90 <= want_p90 + 10, \
        f"{res.status}: median {med:.0f} ms (recorded {want_med}), p90 {p90:.0f} ms (recorded {want_p90})"


@pytest.mark.parametrize("seed", [7, 47])
def test_sr1_random_line_errors_against_the_audio_are_not_uneven(seed):
    """SR1 (v0.10.2): the weak-run rule for uneven timing (above) also ran against a video, where speech-detection
    noise formed runs on random ±0.3 s line errors: Tenet pt came back "uneven" and moved 4 % of its lines more than
    0.5 s. Weak runs are now used only against a subtitle. Needs test media (its stress speech cache); read only."""
    import random
    import numpy as np
    media = _media_dir()
    srt = media and media / "Tenet (2020) [1080p] [Sci-Fi].pt.srt"
    npz = media and media / "stress" / "speech" / "8bb5cc43b88ddd8a1e0d.npz"
    if not (srt and srt.is_file() and npz.is_file()):
        pytest.skip("needs test media (Tenet pt subtitle and its speech cache)")
    times = np.load(npz)["times"]
    blocks = _srt_times_only(srt)
    rnd = random.Random(seed)
    sub, true = [], []
    for b in blocks:
        s, e = ss.parse_timestamp(b["timestamp"])
        j = rnd.randint(-300, 300)
        sub.append({**b, "timestamp": ss.make_timestamp(max(0, s + j), max(1, e + j))})
        true.append(s)
    base = ss.match_speech(times, blocks).tmap          # where the untouched file lands (the film's own bias)
    res = ss.match_speech(times, sub)
    assert res.status != "uneven", (res.status, len(res.segments))
    new = np.array([res.tmap(ss.parse_timestamp(b["timestamp"])[0]) for b in sub])
    off = float(np.mean(np.abs(new - np.array([base(t) for t in true])) > 500))
    assert off < 0.01, f"{off:.1%} of the lines more than 0.5 s off"

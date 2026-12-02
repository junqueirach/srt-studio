"""SRT Studio — subtitle quality checks (v0.10.2: RS1, RS3, QC1–QC10, QS1). Pure module: no Tk, no app import.

Blocks are plain dicts: {"start": ms, "end": ms, "lines": [str, …]} and optional flags set by the translation
("_resplit" QC10, "_refused" RF1). The app converts its own blocks with to_quality_blocks().

What it gives:
  profile_for(name, lang, custom)   the limits (BBC / Streaming / Custom; Streaming per language, section F)
  check(blocks, profile, …)         a Report: flags (block, kind, group, weight, section), counts, score, label
  rebreak_block / fix_reading_time / close_gaps / fix_dots     the safe fixes (starts never move, words never move)
  score_tips(…)                     up to 3 fixes that raise the score most, with their gain
The basis of every check is named: QUALITY_SOURCES (one text for the report, Settings, Help and README).
"""
import math
import re
import unicodedata
from dataclasses import dataclass, field

from srt_i18n import t as t_

BBC_URL = "https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles"
NETFLIX_URL = "https://partnerhelp.netflixstudios.com/hc/en-us/sections/22463232153235-Timed-Text-Style-Guides"
NETFLIX_TIMING_URL = ("https://partnerhelp.netflixstudios.com/hc/en-us/articles/"
                      "360051554394-Timed-Text-Style-Guide-Subtitle-Timing-Guidelines")
QUALITY_SOURCES = {
    "bbc": ("BBC Subtitle Guidelines", BBC_URL),
    "streaming": ("Netflix Timed Text Style Guides", NETFLIX_URL),
    "custom": ("", ""),
}

FRAME_MS = 1000 / 24                     # the Netflix timing guide is written for 24 fps
MIN_GAP_MS = round(2 * FRAME_MS)         # 2 frames (83 ms): a "closed" gap
CLOSED_GAP_MS = round(2 * FRAME_MS) + 25  # up to here a gap counts as closed (players round to frames)

# Netflix adult limits per language (read 2026-12-01, plan section F). Base code → value.
NETFLIX_CPS = {"en": 20, "ar": 20, "hi": 22, "ko": 12, "zh": 9, "ja": 4}
NETFLIX_CPL = {"zh": 16, "ko": 16, "ja": 13, "th": 35}
DEFAULT_CPS = 17
DEFAULT_CPL = 42

# QS1 (lenient on purpose; starting values, written in the Help; not settings)
SCORE_WEIGHTS = {"reading": 35, "layout": 20, "timing": 20, "style": 10, "integrity": 15}
SCORE_GRACE = 0.10              # calibrated on test media (plan: 0.03 / 0.30 at the start; see QS1 "As built")
SCORE_FULL_AT = 0.50
SCORE_LABELS = ((90, "excellent"), (75, "good"), (60, "fair"), (0, "needs_look"))

KIND_GROUP = {
    "too_fast": "reading", "too_short": "reading",
    "line_too_long": "layout", "too_many_lines": "layout", "bad_break": "layout", "resplit": "layout",
    "short_gap": "timing", "too_long_on_screen": "timing",
    "speech_early": "timing", "speech_hang": "timing", "speech_late": "timing", "speech_unsubtitled": "timing",
    "dots": "style", "speaker_dash": "style", "number_style": "style", "label_style": "style", "lyrics": "style",
    "untranslated": "integrity", "refused": "integrity", "wrong_script": "integrity", "line_count": "integrity",
    "names": "integrity", "numbers_lost": "integrity", "placeholder": "integrity", "empty": "integrity",
    "unchanged": "integrity", "year": "integrity",
}
STYLE_KINDS = {k for k, g in KIND_GROUP.items() if g == "style"}

# The rule behind each kind: (source, section, English title). Titles are the sources' own words (not translated).
BBC_SECTIONS = {
    "too_fast": ("4", "Timing"), "too_short": ("4.1", "Target minimum timing"),
    "line_too_long": ("3.1", "Line length"), "too_many_lines": ("3.3", "Number of lines"),
    "bad_break": ("3.4", "Break at natural points"), "short_gap": ("4.5", "Gaps"),
    "speech_early": ("5.2", "Match subtitle to pace of speaking"),
    "speech_hang": ("5.2", "Match subtitle to pace of speaking"),
    "speech_late": ("5.4", "Keep lag behind speech to a minimum"),
    "speech_unsubtitled": ("5.1", "Match subtitle to speech onset"),
    "dots": ("14.2", "Within a single subtitle"), "speaker_dash": ("7.3", "Use dashes"),
    "number_style": ("18.1", "Spelling out"), "label_style": ("17.3", "Format"),
    "lyrics": ("16.5", "Indicate song lyrics with #"),
}
PROFILE_KINDS = {"too_fast", "too_short", "line_too_long", "too_many_lines", "too_long_on_screen", "short_gap"}

_TAG_RE = re.compile(r"(</?[A-Za-z][^<>]*>|\{\\[^{}]*\}|\{T\d+\})")
_INVISIBLE_RE = re.compile("[​-‏‪-‮⁦-⁩﻿]")


def base_lang(code) -> str:
    return (code or "").split("-")[0].split("_")[0].lower()


# ── profiles ────────────────────────────────────────────────────────────────

@dataclass
class Profile:
    name: str                       # "bbc" | "streaming" | "custom"
    lang: str = ""                  # base code of the subtitle's language
    cps: float = DEFAULT_CPS        # characters per second (all profiles; BBC uses WPM for English instead)
    wpm: float = 0                  # > 0: words-per-minute limit (BBC, English)
    sec_per_word: float = 0         # > 0: minimum seconds per word (BBC 4.1)
    max_chars: int = DEFAULT_CPL
    max_lines: int = 2
    min_ms: int = 833               # 5/6 s (Netflix General Requirements; 20 frames at 24 fps)
    max_ms: int = 7000              # 0 = no maximum
    min_gap_ms: int = MIN_GAP_MS
    gap_ok_ms: int = 500            # a gap from here up is fine; between closed and this it is "jerky"
    extras: dict = field(default_factory=dict)

    def limits(self) -> dict:
        return {"cps": self.cps, "wpm": self.wpm, "chars": self.max_chars, "lines": self.max_lines,
                "min_s": self.min_ms / 1000, "max_s": self.max_ms / 1000, "gap_s": self.gap_ok_ms / 1000}


CUSTOM_KEYS = ("cps", "max_chars", "max_lines", "min_ms", "max_ms", "gap_ok_ms")


def profile_for(name: str, lang: str = "", custom: dict = None) -> Profile:
    """The limits of a profile for a subtitle in `lang`. Streaming follows that language's Netflix guide."""
    b = base_lang(lang)
    cps = NETFLIX_CPS.get(b, DEFAULT_CPS)
    cpl = NETFLIX_CPL.get(b, DEFAULT_CPL)
    if name == "bbc":
        p = Profile("bbc", b, cps=cps, max_chars=min(37, cpl), max_lines=2, min_ms=0, max_ms=0,
                    gap_ok_ms=1000)
        if b in ("en", ""):
            p.wpm, p.sec_per_word, p.lang = 180, 0.3, "en"
        return p
    p = Profile("streaming", b, cps=cps, max_chars=cpl)
    if name == "custom":
        p.name = "custom"
        for k in CUSTOM_KEYS:
            v = (custom or {}).get(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and v >= 0:
                setattr(p, k, type(getattr(p, k))(v))
    return p


def profile_source(p: Profile) -> str:
    """One line on where the numbers come from (report, Settings, saved report)."""
    if p.name == "bbc":
        return t_('quality.source_bbc', url=BBC_URL)
    if p.name == "streaming":
        return t_('quality.source_streaming', url=NETFLIX_URL)
    return t_('quality.source_custom')


def profile_summary(p: Profile) -> str:
    if p.wpm:
        return t_('quality.limits_wpm', wpm=int(p.wpm), chars=p.max_chars, lines=p.max_lines)
    s = t_('quality.limits_cps', cps=p.cps, chars=p.max_chars, lines=p.max_lines)
    if p.min_ms or p.max_ms:
        s += " · " + t_('quality.limits_time', min_s=round(p.min_ms / 1000, 2), max_s=round(p.max_ms / 1000, 1))
    return s


# ── measuring ───────────────────────────────────────────────────────────────

def visible(line: str) -> str:
    """The text a viewer sees: no tags, no {T1} placeholders, no direction marks or zero-width characters."""
    return _INVISIBLE_RE.sub("", _TAG_RE.sub("", line or ""))


def _half_width(ch: str) -> bool:
    return unicodedata.east_asian_width(ch) in ("Na", "H") or ch == " "


def line_length(line: str, lang: str = "") -> float:
    """Characters in one line. Japanese and Korean count half-width characters (Latin, spaces, punctuation) as
    0.5; Thai does not count tone marks and upper / lower vowels (their Netflix guides)."""
    s = visible(line).strip()
    b = base_lang(lang)
    if b in ("ja", "ko"):
        return sum(0.5 if _half_width(c) else 1 for c in s)
    if b == "th":
        return sum(1 for c in s if unicodedata.category(c) != "Mn")
    return float(len(s))


def chars(lines) -> int:
    """Characters for the reading speed: visible letters, digits, punctuation and spaces inside a line; line
    breaks, tags and placeholders are not counted."""
    return sum(len(visible(ln).strip()) for ln in lines or [])


def words(lines) -> int:
    return sum(len(re.findall(r"[^\W_]+(?:['’][^\W_]+)*", visible(ln))) for ln in lines or [])


def measure(block: dict, lang: str = "") -> dict:
    lines = [ln for ln in block.get("lines") or [] if visible(ln).strip()]
    dur = max(0, int(block.get("end", 0)) - int(block.get("start", 0)))
    c, w = chars(lines), words(lines)
    return {"chars": c, "words": w, "lines": len(lines), "dur_ms": dur,
            "cps": round(c * 1000 / dur, 1) if dur else 0.0,
            "wpm": round(w * 60000 / dur) if dur else 0,
            "longest": max([line_length(ln, lang) for ln in lines] or [0]),
            "sec_per_word": round(dur / 1000 / w, 2) if w else 0.0}


# ── flags ───────────────────────────────────────────────────────────────────

@dataclass
class Flag:
    index: int                   # block position (0-based) in the list checked
    kind: str
    weight: float = 1.0          # 1 = clearly over, 0.5 = slightly over (QS1 severity) or a style kind
    detail: dict = field(default_factory=dict)

    @property
    def group(self) -> str:
        return KIND_GROUP.get(self.kind, "integrity")


def _over(value, limit) -> float:
    """1 when clearly over, 0.5 when at most 10 % over."""
    return 0.5 if value <= limit * 1.10 else 1.0


def _reading_flags(i, m, p: Profile) -> list:
    out = []
    if not m["chars"] or not m["dur_ms"]:
        return out
    if p.wpm and m["words"] >= 3:
        if m["wpm"] > p.wpm:
            out.append(Flag(i, "too_fast", _over(m["wpm"], p.wpm), {"wpm": m["wpm"], "limit": int(p.wpm)}))
    elif p.cps and m["cps"] > p.cps:
        out.append(Flag(i, "too_fast", _over(m["cps"], p.cps), {"cps": m["cps"], "limit": p.cps}))
    need = max(p.min_ms, p.sec_per_word * 1000 * m["words"]) if p.sec_per_word else p.min_ms
    if need and m["dur_ms"] < need:
        out.append(Flag(i, "too_short", 0.5 if m["dur_ms"] >= need / 1.10 else 1.0,
                        {"s": round(m["dur_ms"] / 1000, 2), "need": round(need / 1000, 2)}))
    return out


def _layout_flags(i, block, m, p: Profile) -> list:
    out = []
    if m["longest"] > p.max_chars:
        out.append(Flag(i, "line_too_long", 0.5 if m["longest"] <= p.max_chars + 1 else 1.0,
                        {"n": int(math.ceil(m["longest"])), "limit": p.max_chars}))
    if m["lines"] > p.max_lines:
        out.append(Flag(i, "too_many_lines", 1.0, {"n": m["lines"], "limit": p.max_lines}))
    bad = bad_break(block.get("lines") or [], p.lang)
    if bad:
        out.append(Flag(i, "bad_break", 1.0, {"why": bad}))
    if block.get("_resplit"):
        out.append(Flag(i, "resplit", 0.5, {}))
    return out


# QC3: words that should not end the first line of two (BBC 3.4). English first; short lists for PT, ES, FR, DE.
_BREAK_WORDS = {
    "en": {
        "article": "a an the",
        "preposition": "about above across after against along among around at before behind below beneath beside "
                       "between beyond by down during except for from in inside into like near of off on onto out "
                       "over past since through to toward towards under until up upon with within without",
        "conjunction": "and but or nor so yet because although though unless whereas if than that",
        "pronoun": "i he she we they",
        "auxiliary": "have has had will would shall should can could may might must do does did am is are was "
                     "were be been being",
    },
    "pt": {"article": "o a os as um uma uns umas",
           "preposition": "de do da dos das em no na nos nas por pelo pela para pra com sem sob sobre até",
           "conjunction": "e ou mas que porque se"},
    "es": {"article": "el la los las un una unos unas",
           "preposition": "a al de del en con por para sin sobre entre hasta desde hacia",
           "conjunction": "y e o u pero que porque si"},
    "fr": {"article": "le la les un une des l'",
           "preposition": "à au aux de du en dans par pour avec sans sur sous chez vers",
           "conjunction": "et ou mais que qui parce si"},
    "de": {"article": "der die das den dem des ein eine einen einem einer eines",
           "preposition": "an auf aus bei mit nach von zu zum zur in im über unter vor für gegen ohne um durch",
           "conjunction": "und oder aber dass weil wenn als ob"},
}
_BREAK_SETS = {lg: {k: set(v.split()) for k, v in d.items()} for lg, d in _BREAK_WORDS.items()}
_WORD_RE = re.compile(r"[^\W\d_]+(?:['’][^\W\d_]+)*", re.UNICODE)
_DASH_START_RE = re.compile(r"^\s*[-–—]")


def _last_word(s):
    m = re.search(r"([^\W\d_]+(?:['’][^\W\d_]+)*)\s*$", s)
    return m.group(1) if m else ""


def _first_word(s):
    m = _WORD_RE.search(s)
    return m.group(0) if m else ""


def bad_break(lines: list, lang: str = "") -> str:
    """Why the break between the two lines of a block is not at a natural point (BBC 3.4), or ''. Only two-line
    blocks are checked; a speaker-dash block, or a break at punctuation, is always fine."""
    vis = [visible(ln).strip() for ln in lines if visible(ln).strip()]
    if len(vis) != 2 or all(_DASH_START_RE.match(v) for v in vis) or _DASH_START_RE.match(vis[1]):
        return ""
    a, b = vis
    if re.search(r"[^\W\d_]-$", a) and re.match(r"[^\W\d_]", b) and b[:1].islower():
        return "word"
    if re.search(r"[.,;:!?…—–\-)\]\"»”]$", a):
        return ""
    w = _last_word(a).lower()
    nxt = _first_word(b).lower()
    sets = _BREAK_SETS.get(base_lang(lang) or "en", {})
    for kind in ("article", "preposition", "conjunction"):
        if w in sets.get(kind, ()):
            return kind
    if w in sets.get("pronoun", ()) and nxt and nxt not in sets.get("conjunction", ()):
        return "pronoun"
    if w in sets.get("auxiliary", ()) and (nxt in sets.get("auxiliary", ()) or nxt in ("not", "never")
                                          or re.search(r"(ed|en|ing)$", nxt)):
        return "verb"
    return ""


def _timing_flags(blocks, p: Profile) -> list:
    out = []
    order = sorted(range(len(blocks)), key=lambda k: (blocks[k]["start"], blocks[k]["end"]))
    for k in order:
        b = blocks[k]
        if p.max_ms and b["end"] - b["start"] > p.max_ms and chars(b.get("lines")):
            out.append(Flag(k, "too_long_on_screen", 1.0, {"s": round((b["end"] - b["start"]) / 1000, 1),
                                                            "limit": round(p.max_ms / 1000, 1)}))
    for k0, k1 in zip(order, order[1:]):
        gap = blocks[k1]["start"] - blocks[k0]["end"]
        if CLOSED_GAP_MS < gap < p.gap_ok_ms:
            out.append(Flag(k0, "short_gap", 0.5, {"ms": int(gap), "limit": p.gap_ok_ms}))   # half: never hides text
    return out


# QC5 dots and speaker dashes
_ELLIPSIS3_RE = re.compile(r"(?<!\.)\.\.\.(?!\.)")


def _style_flags(blocks) -> list:
    out = []
    n3 = sum(len(_ELLIPSIS3_RE.findall(visible(" ".join(b.get("lines") or [])))) for b in blocks)
    n1 = sum(visible(" ".join(b.get("lines") or [])).count("…") for b in blocks)
    minority = "…" if 0 < n1 < n3 else ("..." if 0 < n3 <= n1 else "")
    hy = sum(1 for b in blocks for ln in b.get("lines") or [] if re.match(r"^\s*-\s", visible(ln)))
    da = sum(1 for b in blocks for ln in b.get("lines") or [] if re.match(r"^\s*[–—]\s?", visible(ln)))
    dash_minority = "–" if 0 < da < hy else ("-" if 0 < hy <= da else "")
    for i, b in enumerate(blocks):
        vis = [visible(ln).strip() for ln in b.get("lines") or [] if visible(ln).strip()]
        if not vis:
            continue
        text = " ".join(vis)
        why = ""
        if re.search(r"(?<!\.)\.\.$", text):
            why = "two_end"
        elif re.search(r"\.{4,}", text):
            why = "four"
        elif minority == "…" and "…" in text or minority == "..." and _ELLIPSIS3_RE.search(text):
            why = "mixed"
        if why:
            out.append(Flag(i, "dots", 0.5, {"why": why}))
        dash_lines = [v for v in vis if _DASH_START_RE.match(v)]
        dwhy = ""
        if any(re.search(r"[.!?]\s+[-–—]\s+\S", v) for v in vis):
            dwhy = "two_on_line"
        elif len(vis) == 2 and len(dash_lines) == 1 and _DASH_START_RE.match(vis[1]):
            dwhy = "one_line"
        elif dash_minority and any((dash_minority == "-" and re.match(r"^\s*-\s", v))
                                   or (dash_minority == "–" and re.match(r"^\s*[–—]", v)) for v in vis):
            dwhy = "mixed"
        if dwhy:
            out.append(Flag(i, "speaker_dash", 0.5, {"why": dwhy}))
    return out


_NUM_RE = re.compile(r"\d[\d.,   ]*\d|\d")


def _norm_number(s: str) -> str:
    return re.sub(r"[.,   ]", "", s)


def numbers_in(lines) -> list:
    return [_norm_number(m.group(0)) for m in _NUM_RE.finditer(visible(" ".join(lines or [])))]


def _number_flags(blocks, lang, source_blocks) -> list:
    out = []
    english = base_lang(lang) == "en"
    for i, b in enumerate(blocks):
        vis = visible(" ".join(b.get("lines") or [])).strip()
        if english and vis:
            if re.match(r"^[-–—\s]*\d", vis) and not re.match(r"^[-–—\s]*\d{1,2}[:.]\d{2}", vis):
                out.append(Flag(i, "number_style", 0.5, {"why": "starts"}))
            elif re.search(r"(?<![\d.,])\d{5,}(?![\d.,])", vis):
                out.append(Flag(i, "number_style", 0.5, {"why": "separator"}))
        if source_blocks is not None and i < len(source_blocks) and not b.get("_refused"):
            src = [n for n in numbers_in(source_blocks[i].get("lines")) if len(n) >= 2]
            have = numbers_in(b.get("lines"))
            lost = [n for n in src if n not in have]
            if lost:
                out.append(Flag(i, "numbers_lost", 1.0, {"n": ", ".join(lost[:3])}))
    return out


_LABEL_BRACKET = re.compile(r"^\s*\[[^\]]+\]\s*$")
_LABEL_PAREN = re.compile(r"^\s*\([^)]+\)\s*$")
_LYRIC_START = re.compile(r"^\s*[#♪♫]")
_LYRIC_END = re.compile(r"[#♪♫]\s*$")


def _label_style(v: str) -> str:
    if _LABEL_BRACKET.match(v):
        return "bracket"
    if _LABEL_PAREN.match(v):
        return "paren"
    letters = re.sub(r"[^A-Za-z]", "", v)
    if len(letters) >= 4 and v.upper() == v and not _LYRIC_START.match(v) and len(v.split()) <= 4:
        return "caps"
    return ""


def _label_flags(blocks) -> list:
    out = []
    styles = {}
    for i, b in enumerate(blocks):
        for ln in b.get("lines") or []:
            st = _label_style(visible(ln).strip())
            if st:
                styles.setdefault(st, []).append(i)
    if len(styles) > 1:
        main = max(styles, key=lambda s: len(styles[s]))
        for st, idx in styles.items():
            if st != main:
                for i in sorted(set(idx)):
                    out.append(Flag(i, "label_style", 0.5, {"style": st, "main": main}))
    # a run of lyric blocks whose last block has no closing mark
    run = []
    for i, b in enumerate(blocks + [{"lines": []}]):
        vis = [visible(ln).strip() for ln in b.get("lines") or [] if visible(ln).strip()]
        if vis and _LYRIC_START.match(vis[0]):
            run.append((i, vis))
            continue
        if len(run) >= 2:
            closes_any = any(_LYRIC_END.search(v[-1]) and len(v[-1]) > 1 for _, v in run[:-1])
            last_i, last_v = run[-1]
            if not closes_any and not (_LYRIC_END.search(last_v[-1]) and len(last_v[-1].strip()) > 1):
                out.append(Flag(last_i, "lyrics", 0.5, {}))
        run = []
    return out


# QC9 wrong alphabet: the scripts a target language may use (Latin letters are always allowed: names, brands)
_LANG_SCRIPTS = {
    "ar": {"ARABIC"}, "fa": {"ARABIC"}, "he": {"HEBREW"}, "ru": {"CYRILLIC"}, "uk": {"CYRILLIC"},
    "bg": {"CYRILLIC"}, "sr": {"CYRILLIC"}, "el": {"GREEK"}, "th": {"THAI"}, "hi": {"DEVANAGARI"},
    "ja": {"CJK", "HIRAGANA", "KATAKANA"}, "zh": {"CJK"}, "ko": {"HANGUL", "CJK"},
}


def script_of(ch: str) -> str:
    if not ch.isalpha():
        return ""
    try:
        name = unicodedata.name(ch)
    except ValueError:
        return ""
    for s in ("LATIN", "CYRILLIC", "GREEK", "ARABIC", "HEBREW", "HIRAGANA", "KATAKANA", "HANGUL", "THAI",
              "DEVANAGARI"):
        if name.startswith(s):
            return s
    if name.startswith("CJK") or "IDEOGRAPH" in name:
        return "CJK"
    return name.split(" ")[0]


def wrong_script(lines, lang: str, names=()) -> str:
    """The first foreign script found in a translated block, or ''. Words of the names list are allowed."""
    allowed = _LANG_SCRIPTS.get(base_lang(lang), set()) | {"LATIN"}
    text = visible(" ".join(lines or []))
    for n in names or ():
        if n:
            text = text.replace(n, " ")
    for ch in text:
        s = script_of(ch)
        if s and s not in allowed and s not in ("HALFWIDTH", "FULLWIDTH", "MODIFIER"):
            return s.title()
    return ""


# QC8 sync with speech (only with the video's speech map: [(start_ms, end_ms), …] in the subtitle's timing)

def _speech_flags(blocks, speech) -> list:
    out = []
    segs = sorted((int(a), int(b)) for a, b in speech if b > a)
    if not segs:
        return out
    starts = [a for a, _ in segs]
    import bisect
    timed = sorted(range(len(blocks)), key=lambda k: blocks[k]["start"])
    for pos, k in enumerate(timed):
        b = blocks[k]
        if not chars(b.get("lines")):
            continue
        s, e = b["start"], b["end"]
        j = bisect.bisect_right(starts, e) - 1
        over = [segs[x] for x in range(max(0, j - 50), j + 1) if segs[x][1] > s - 1500 and segs[x][0] < e]
        if not any(a < e and z > s for a, z in over):
            n = bisect.bisect_left(starts, e)            # no speech under the block: is its speech just after it?
            if n < len(segs) and segs[n][0] - s > 1500 and segs[n][0] - e <= 3000:
                out.append(Flag(k, "speech_early", 1.0, {"s": round((segs[n][0] - s) / 1000, 1)}))
            continue
        inside = [seg for seg in over if seg[0] <= s < seg[1]]
        if inside and s - inside[0][0] > 2000:
            prev = blocks[timed[pos - 1]] if pos else None
            if not prev or prev["end"] < inside[0][0]:
                out.append(Flag(k, "speech_late", 1.0, {"s": round((s - inside[0][0]) / 1000, 1)}))
        last_end = max(z for a, z in over if a < e)
        if e - last_end > 1500 and not any(a < e and z > e for a, z in over):
            out.append(Flag(k, "speech_hang", 1.0, {"s": round((e - last_end) / 1000, 1)}))
    spans = sorted((blocks[k]["start"], blocks[k]["end"]) for k in timed if chars(blocks[k].get("lines")))
    bstarts = [a for a, _ in spans]
    for a, z in segs:
        if z - a <= 2000:
            continue
        j = bisect.bisect_left(bstarts, z)
        if not any(bs < z and be > a for bs, be in spans[max(0, j - 30):j]):
            near = bisect.bisect_left(bstarts, a)
            k = timed[min(near, len(timed) - 1)] if timed else 0
            out.append(Flag(k, "speech_unsubtitled", 1.0, {"at": a, "s": round((z - a) / 1000, 1)}))
    return out


# ── the check ───────────────────────────────────────────────────────────────

@dataclass
class Report:
    profile: Profile
    n_blocks: int
    flags: list
    groups_ran: tuple
    translation: bool = False
    speech: bool = False
    score: int = 100
    label: str = "excellent"
    metrics: list = field(default_factory=list)

    def counts(self) -> dict:
        c = {}
        for f in self.flags:
            c[f.kind] = c.get(f.kind, 0) + 1
        return c

    def flagged_blocks(self) -> set:
        return {f.index for f in self.flags}


def check(blocks: list, profile: Profile, *, source_blocks=None, names=(), speech=None, target_lang: str = "",
          extra_flags=()) -> Report:
    """Run every check that applies. source_blocks: the source of a translation (turns on the integrity group,
    QC6 numbers and QC9); speech: the video's speech map (turns on QC8); extra_flags: Flags from the app's own
    translation QC (untranslated, refused, names, …)."""
    translation = source_blocks is not None
    flags, metrics = [], []
    for i, b in enumerate(blocks):
        m = measure(b, profile.lang)
        metrics.append(m)
        flags += _reading_flags(i, m, profile)
        flags += _layout_flags(i, b, m, profile)
    flags += _timing_flags(blocks, profile)
    flags += _style_flags(blocks)
    flags += _label_flags(blocks)
    flags += _number_flags(blocks, profile.lang, source_blocks)
    if translation:
        for i, b in enumerate(blocks):
            if b.get("_refused"):
                continue
            w = wrong_script(b.get("lines"), target_lang or profile.lang, names)
            if w:
                flags.append(Flag(i, "wrong_script", 1.0, {"script": w}))
    if speech:
        flags += _speech_flags(blocks, speech)
    flags += list(extra_flags or ())
    flags.sort(key=lambda f: (f.index, f.kind))
    groups = ["reading", "layout", "timing", "style"] + (["integrity"] if translation else [])
    rep = Report(profile, len(blocks), flags, tuple(groups), translation, bool(speech), metrics=metrics)
    rep.score = score(rep)
    rep.label = score_label(rep.score)
    return rep


# ── QS1 score ───────────────────────────────────────────────────────────────

def group_penalty(share: float) -> float:
    """0 up to the grace share, 1 from the full-at share, square root in between (lenient on purpose)."""
    if share <= SCORE_GRACE:
        return 0.0
    if share >= SCORE_FULL_AT:
        return 1.0
    return math.sqrt((share - SCORE_GRACE) / (SCORE_FULL_AT - SCORE_GRACE))


def score(rep: Report) -> int:
    if not rep.n_blocks:
        return 100
    total_w = sum(SCORE_WEIGHTS[g] for g in rep.groups_ran)
    off = 0.0
    for g in rep.groups_ran:
        per_block = {}
        for f in rep.flags:
            if f.group == g:
                w = 0.5 if f.kind in STYLE_KINDS else f.weight
                per_block[f.index] = max(per_block.get(f.index, 0), w)
        share = sum(per_block.values()) / rep.n_blocks
        off += SCORE_WEIGHTS[g] * 100 / total_w * group_penalty(share)
    return max(0, min(100, int(round(100 - off))))


def score_label(s: int) -> str:
    for edge, key in SCORE_LABELS:
        if s >= edge:
            return key
    return "needs_look"


def label_text(key: str) -> str:
    return t_(f'quality.label.{key}')


def score_text(s: int) -> str:
    """'Quality 86 · Good' (report, end-of-run message, file chip)."""
    return t_('quality.score_text', score=s, label=label_text(score_label(s)))


# ── safe fixes (starts never move; words never move between blocks) ────────

def rebreak_block(lines: list, p: Profile) -> list:
    """QC3 Re-break lines: the same words in the same order, broken at punctuation first, else at the best
    allowed point, both lines within the limit. Returns the lines unchanged when no better break exists."""
    vis = [ln for ln in lines if visible(ln).strip()]
    if len(vis) != 2 or all(_DASH_START_RE.match(visible(v).strip()) for v in vis):
        return list(lines)
    joined = vis[0].rstrip() + " " + vis[1].lstrip()
    tokens = joined.split(" ")
    best, best_cost = None, None
    for cut in range(1, len(tokens)):
        a, b = " ".join(tokens[:cut]), " ".join(tokens[cut:])
        la, lb = line_length(a, p.lang), line_length(b, p.lang)
        if la > p.max_chars or lb > p.max_chars or not visible(a).strip() or not visible(b).strip():
            continue
        why = bad_break([a, b], p.lang)
        cost = abs(la - lb) + (0 if not why else 1000)
        if re.search(r"[.,;:!?…]$", visible(a).rstrip()):
            cost -= 500
        if lb < la:
            cost += 2                                     # slight preference for a bottom-heavy pair
        if best_cost is None or cost < best_cost:
            best, best_cost = [a, b], cost
    if not best or best_cost >= 1000 or [visible(x).strip() for x in best] == [visible(x).strip() for x in vis]:
        return list(lines)
    return best


def rebreak_all(blocks: list, p: Profile, only=None) -> dict:
    """QC3 for a whole file: index → new lines for every block whose break is bad or whose line is too long and
    that can be re-broken (the same words, both lines within the limit)."""
    out = {}
    for i, b in enumerate(blocks):
        if only is not None and i not in only:
            continue
        lines = list(b.get("lines") or [])
        if bad_break(lines, p.lang) or measure(b, p.lang)["longest"] > p.max_chars:
            nl = rebreak_block(lines, p)
            if nl != lines:
                out[i] = nl
    return out


def needed_ms(block: dict, p: Profile) -> int:
    """The time a block needs on screen under the profile."""
    m = measure(block, p.lang)
    need = m["chars"] * 1000 / p.cps if p.cps and not p.wpm else 0
    if p.wpm:
        need = max(need, m["words"] * 60000 / p.wpm, p.sec_per_word * 1000 * m["words"])
    return int(math.ceil(max(need, p.min_ms)))


def fix_reading_time(blocks: list, p: Profile, only=None, speech=None) -> tuple:
    """RS3: extend the END of each too-fast or too-short block into the free time before the next block, keeping
    the minimum gap, never past the profile's maximum, and (with a speech map) never more than 1.5 s after the
    speech ends (BBC 5.2). Returns (new_ends, fixed, still) — new_ends maps index → end ms."""
    order = sorted(range(len(blocks)), key=lambda k: (blocks[k]["start"], blocks[k]["end"]))
    nxt = {k0: blocks[k1]["start"] for k0, k1 in zip(order, order[1:])}
    segs = sorted(speech or [])
    new_ends, fixed, still = {}, 0, 0
    for k in order:
        b = blocks[k]
        if only is not None and k not in only:
            continue
        fl = _reading_flags(k, measure(b, p.lang), p)
        if not fl:
            continue
        need_end = b["start"] + needed_ms(b, p)
        limit = nxt.get(k, b["start"] + 10 ** 9) - p.min_gap_ms
        if p.max_ms:
            limit = min(limit, b["start"] + p.max_ms)
        if segs:
            ends = [z for a, z in segs if a < b["end"] and z > b["start"] - 1500]
            if ends:
                limit = min(limit, max(max(ends) + 1500, b["end"]))
        target = min(need_end, limit)
        if target > b["end"] and (k not in nxt or nxt[k] >= b["end"]):
            new_ends[k] = int(target)
            done = dict(b, end=int(target))
            if _reading_flags(k, measure(done, p.lang), p):
                still += 1
            else:
                fixed += 1
        else:
            still += 1
    return new_ends, fixed, still


def close_gaps(blocks: list, p: Profile, only=None) -> dict:
    """QC4: close a 'jerky' gap by extending the earlier block's end to the next start minus the minimum gap
    (never past the profile's maximum). Returns index → new end."""
    out = {}
    for f in _timing_flags(blocks, p):
        if f.kind != "short_gap" or (only is not None and f.index not in only):
            continue
        b = blocks[f.index]
        nstart = b["end"] + f.detail["ms"]
        new_end = nstart - p.min_gap_ms
        if p.max_ms and new_end - b["start"] > p.max_ms:
            continue
        if new_end > b["end"]:
            out[f.index] = int(new_end)
    return out


def fix_dots(blocks: list) -> dict:
    """QC5 safe part: '..' at the end of a block → '...'; one ellipsis style per file (the more common one).
    Returns index → new lines."""
    out = {}
    n3 = sum(len(_ELLIPSIS3_RE.findall(" ".join(b.get("lines") or []))) for b in blocks)
    n1 = sum(" ".join(b.get("lines") or []).count("…") for b in blocks)
    to3 = n3 > n1 and n1 > 0
    to1 = n1 >= n3 and n3 > 0 and n1 > 0
    for i, b in enumerate(blocks):
        lines = list(b.get("lines") or [])
        new = list(lines)
        if new:
            new[-1] = re.sub(r"(?<!\.)\.\.(\s*(?:</[^>]+>)?\s*)$", r"...\1", new[-1])
        if to3:
            new = [ln.replace("…", "...") for ln in new]
        elif to1:
            new = [_ELLIPSIS3_RE.sub("…", ln) for ln in new]
        if new != lines:
            out[i] = new
    return out


def apply_changes(blocks: list, ends: dict = None, texts: dict = None) -> list:
    out = []
    for i, b in enumerate(blocks):
        nb = dict(b)
        if ends and i in ends:
            nb["end"] = ends[i]
        if texts and i in texts:
            nb["lines"] = list(texts[i])
        out.append(nb)
    return out


def safe_fixes(blocks: list, p: Profile, speech=None, only=None) -> tuple:
    """Fix safe ones (QC3 re-break, QC5 dots, QC4 gaps, RS3 reading time). Returns (new_blocks, counts)."""
    texts = rebreak_all(blocks, p, only)
    dots = {i: v for i, v in fix_dots(blocks).items() if only is None or i in only}
    for i, v in dots.items():
        texts[i] = v if i not in texts else fix_dots([dict(blocks[i], lines=texts[i])]).get(0, texts[i])
    step = apply_changes(blocks, texts=texts)
    ends, fixed, still = fix_reading_time(step, p, only=only, speech=speech)
    step = apply_changes(step, ends=ends)
    gaps = close_gaps(step, p, only=only)
    step = apply_changes(step, ends=gaps)
    return step, {"rebreak": len([i for i in texts if i not in dots]), "dots": len(dots),
                  "reading": fixed, "reading_still": still, "gaps": len(gaps)}


def score_tips(blocks: list, p: Profile, rep: Report, speech=None, **kw) -> list:
    """Up to 3 tips [(action, n, gain)], biggest gain first. action: rebreak, dots, gaps, reading, shorten."""
    tips = []

    def rescore(new_blocks):
        return check(new_blocks, p, speech=speech, **kw).score

    texts = rebreak_all(blocks, p)
    n_re = len(texts)
    if n_re:
        tips.append(("rebreak", n_re, rescore(apply_changes(blocks, texts=texts)) - rep.score))
    d = fix_dots(blocks)
    if d:
        tips.append(("dots", len(d), rescore(apply_changes(blocks, texts=d)) - rep.score))
    ends, fixed, still = fix_reading_time(blocks, p, speech=speech)
    if ends:
        tips.append(("reading", len(ends), rescore(apply_changes(blocks, ends=ends)) - rep.score))
    g = close_gaps(blocks, p)
    if g:
        tips.append(("gaps", len(g), rescore(apply_changes(blocks, ends=g)) - rep.score))
    after = apply_changes(blocks, ends=ends)
    fast_left = {f.index for f in check(after, p, speech=speech, **kw).flags if f.kind == "too_fast"}
    if fast_left and rep.translation:
        cleared = [dict(b, lines=[]) if i in fast_left else b for i, b in enumerate(after)]
        # an estimate: as if every remaining fast block fitted after shortening
        tips.append(("shorten", len(fast_left), max(0, rescore(cleared) - rescore(after))))
    tips = [x for x in tips if x[2] > 0]
    tips.sort(key=lambda x: -x[2])
    return tips[:3]


# ── texts ───────────────────────────────────────────────────────────────────

def kind_name(kind: str) -> str:
    return t_(f'quality.kind.{kind}')


def rule_text(kind: str, p: Profile) -> str:
    """The basis of a flag: 'BBC 3.4 Break at natural points', 'Netflix guide (Portuguese)', 'SRT Studio'."""
    if kind in ("wrong_script", "resplit") or KIND_GROUP.get(kind) == "integrity":
        return t_('quality.rule_app')
    if p.name == "custom" and kind in PROFILE_KINDS:
        return t_('quality.rule_custom')
    if p.name == "streaming" and kind in PROFILE_KINDS:
        return t_('quality.rule_netflix')
    if kind in BBC_SECTIONS:
        num, title = BBC_SECTIONS[kind]
        return f"BBC {num} {title}"
    return t_('quality.rule_profile')


def flag_detail(f: Flag) -> str:
    d = f.detail
    k = f.kind
    if k == "too_fast":
        return (t_('quality.d.wpm', wpm=d["wpm"], limit=d["limit"]) if "wpm" in d
                else t_('quality.d.cps', cps=d["cps"], limit=d["limit"]))
    if k == "too_short":
        return t_('quality.d.short', s=d["s"], need=d["need"])
    if k == "line_too_long":
        return t_('quality.d.chars', n=d["n"], limit=d["limit"])
    if k == "too_many_lines":
        return t_('quality.d.lines', n=d["n"], limit=d["limit"])
    if k == "bad_break":
        return t_(f'quality.d.break_{d.get("why", "article")}')
    if k == "short_gap":
        return t_('quality.d.gap', ms=d["ms"], limit=round(d["limit"] / 1000, 1))
    if k == "too_long_on_screen":
        return t_('quality.d.long', s=d["s"], limit=d["limit"])
    if k in ("speech_late", "speech_hang", "speech_early"):
        return t_(f'quality.d.{k}', s=d["s"])
    if k == "speech_unsubtitled":
        return t_('quality.d.unsubtitled', s=d["s"])
    if k in ("dots", "speaker_dash", "number_style"):
        return t_(f'quality.d.{k}_{d.get("why", "")}')
    if k == "label_style":
        return t_('quality.d.label', style=t_(f'quality.style.{d["style"]}'), main=t_(f'quality.style.{d["main"]}'))
    if k == "wrong_script":
        return t_('quality.d.script', script=d["script"])
    if k == "numbers_lost":
        return t_('quality.d.numbers', n=d["n"])
    return d.get("text", "") if isinstance(d.get("text"), str) else ""


def fmt_time(ms: int) -> str:
    ms = max(0, int(ms))
    h, r = divmod(ms // 1000, 3600)
    m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def report_text(rep: Report, blocks: list, file_name: str = "", source_score=None) -> str:
    """The saved report (Save report…): source line and link, profile, score, counts, every flag with its rule."""
    p = rep.profile
    out = [t_('quality.report_title', name=file_name), "",
           t_('quality.based_on', url=BBC_URL), profile_source(p),
           t_('quality.profile_line', profile=t_(f'quality.profile.{p.name}'), limits=profile_summary(p)), "",
           score_text(rep.score) + ("" if source_score is None else
                                    "  ·  " + t_('quality.source_score', score=source_score)),
           t_('quality.not_official'), ""]
    counts = rep.counts()
    out.append(t_('quality.counts_title', flags=len(rep.flags), blocks=rep.n_blocks))
    for kind in KIND_GROUP:
        if counts.get(kind):
            out.append(f"  {kind_name(kind)}: {counts[kind]}  ({rule_text(kind, p)})")
    if not rep.speech:
        out.append("  " + t_('quality.qc8_not_run'))
    out.append("")
    for f in rep.flags:
        b = blocks[f.index] if f.index < len(blocks) else {}
        out.append(f"#{f.index + 1}  {fmt_time(b.get('start', 0))}  {kind_name(f.kind)} — {flag_detail(f)}"
                   f"  [{rule_text(f.kind, p)}]")
    return "\n".join(out) + "\n"

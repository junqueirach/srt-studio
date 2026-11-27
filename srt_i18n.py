"""SRT Studio — interface languages (v0.10.1 · UI1): English, Portuguese (Brazil), Spanish (neutral Latin American).

t(key, **values)       the text for a stable key in the interface language (English when a key is missing)
tn(key, n, **values)   plurals: '<key>.one' / '<key>.other' (PT-BR uses the singular for 0 and 1, EN and ES for 1)
The catalogs live in srt_i18n_catalog.py (plain dicts, no data files: the exe needs only a hidden import).
What is never translated: the subtitle text, the prompts sent to the model, the AI notice (it follows the target
language), config keys, file names and the CHANGELOG.
"""
import os
import string

try:
    from srt_i18n_catalog import EN, PT_BR, ES          # noqa: F401  (generated, then translated)
except ImportError:                                     # the catalog is not there yet: English keys only
    EN, PT_BR, ES = {}, {}, {}

LANGS = ("en", "pt-BR", "es")
LANG_NAMES = {"en": "English", "pt-BR": "Português (Brasil)", "es": "Español"}
CATALOGS = {"en": EN, "pt-BR": PT_BR, "es": ES}
_current = ["en"]
_missing_logged = set()
MISSING = []                                            # keys asked for but absent in English (a programming error)


class TStr(str):
    """A translated text that still knows its key (the Log uses it to tag the source of a line)."""
    key = ""


def set_language(code: str) -> str:
    _current[0] = code if code in CATALOGS else "en"
    return _current[0]


def language() -> str:
    return _current[0]


def _lookup(key: str) -> str:
    cat = CATALOGS.get(_current[0], EN)
    s = cat.get(key)
    if s is None:
        s = EN.get(key)
        if s is None:
            if key not in _missing_logged:
                _missing_logged.add(key)
                MISSING.append(key)
            return key
    return s


ENV_MARKS = "SRT_STUDIO_NUMBER_MARKS"                  # tests and tools: "." + "," (decimal, thousands)
_MARKS = []
_SWAP = ""


def number_marks() -> tuple:
    """(decimal, thousands) used for the numbers in the interface texts (Q19: the Windows region setting)."""
    if not _MARKS:
        env = os.environ.get(ENV_MARKS, "")
        _MARKS.append((env[0], env[1]) if len(env) == 2 else region_marks())
    return _MARKS[0]


class _RegionFormatter(string.Formatter):
    """str.format, except that numbers get the region's decimal and thousands marks (only the number fields:
    a time such as 00:01:02,350 written in the text itself is not touched)."""

    def format_field(self, value, spec):
        s = super().format_field(value, spec)
        if isinstance(value, (int, float)) and not isinstance(value, bool):
            dec, th = number_marks()
            if (dec, th) != (".", ","):
                s = s.replace(".", _SWAP).replace(",", th).replace(_SWAP, dec)
        return s


_FMT = _RegionFormatter()


MONTHS = {"en": "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(),
          "pt-BR": "jan fev mar abr mai jun jul ago set out nov dez".split(),
          "es": "ene feb mar abr may jun jul ago sep oct nov dic".split()}


def date_ui(dt, fmt: str) -> str:
    """dt.strftime(fmt) with the month name (%b) in the interface language ('27 Nov' / '27 nov')."""
    return dt.strftime(fmt.replace("%b", MONTHS.get(_current[0], MONTHS["en"])[dt.month - 1]))


def num(value, spec: str = "") -> str:
    """One number with the region's marks: num(1462, ',') → '1.462' on a Brazilian Windows, '1,462' in English."""
    return _FMT.format_field(value, spec)


def t(key: str, **values) -> str:
    s = _lookup(key)
    try:                                   # always formatted: '{{' in a catalog text becomes '{' even without values
        s = _FMT.vformat(s, (), values)
    except (KeyError, IndexError, ValueError, AttributeError):
        try:
            s = _FMT.vformat(EN.get(key, s), (), values)
        except (KeyError, IndexError, ValueError, AttributeError):
            pass
    out = TStr(s)
    out.key = key
    return out


def english(s) -> str:
    """The English template behind a translated text (its key's EN text), or s itself. For code that must look at
    what a text says (the Log's source tag, counting ad lines): it then works the same in every language."""
    key = getattr(s, "key", "")
    return EN.get(key, s) if key else s


ENV_LANG = "SRT_STUDIO_UI_LANG"                         # tests and tools force a language with this


def boot_language(config_path) -> str:
    """Set the interface language once at start (before the app builds its tables): the environment override, else
    the config's 'ui_language' (missing or 'auto' → the Windows language). Only that one key is looked at."""
    setting = os.environ.get(ENV_LANG)
    if setting is None:
        try:
            import json
            with open(config_path, encoding="utf-8") as f:
                setting = json.load(f).get("ui_language")
        except Exception:
            setting = None
    return set_language(resolve_language(setting))


def plural_form(n, lang: str = None) -> str:
    lang = lang or _current[0]
    try:
        n = abs(int(n))
    except (TypeError, ValueError):
        return "other"
    if lang == "pt-BR":
        return "one" if n in (0, 1) else "other"
    return "one" if n == 1 else "other"


def tn(key: str, n, **values) -> str:
    return t(f"{key}.{plural_form(n)}", n=n, **values)


# ── the Windows language (default when the user has not chosen) ─────────
def windows_ui_language() -> str:
    """The Windows display language as a locale name ('pt_BR', 'en_US'…), '' when unknown."""
    if os.name != "nt":                    # LX1: Linux / macOS, the usual order of the locale variables
        for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
            v = os.environ.get(var, "").split(".")[0]
            if v and v not in ("C", "POSIX"):
                return v
        return ""
    try:
        import ctypes
        import locale
        langid = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return locale.windows_locale.get(langid, "")
    except Exception:
        return ""


def resolve_language(setting, windows_lang: str = None) -> str:
    """The language to use: the user's choice if it is one of ours; else the Windows language (any Portuguese →
    pt-BR, any Spanish → es); else English. A broken value in the config also gives English."""
    if setting in CATALOGS:
        return setting
    if setting not in (None, "", "auto"):
        return "en"
    w = (windows_lang if windows_lang is not None else windows_ui_language()).lower().replace("-", "_")
    if w.startswith("pt"):
        return "pt-BR"
    if w.startswith("es"):
        return "es"
    return "en"


# ── numbers (Q19: the marks come from the Windows region setting) ─────────
def region_marks() -> tuple:
    """(decimal mark, thousands mark) of the Windows region setting; ('.', ',') when unknown."""
    if os.name != "nt":                    # LX1: the user's locale (LC_NUMERIC), read and put back
        try:
            import locale
            old = locale.setlocale(locale.LC_NUMERIC)
            try:
                locale.setlocale(locale.LC_NUMERIC, "")
                conv = locale.localeconv()
            finally:
                locale.setlocale(locale.LC_NUMERIC, old)
            dec, th = conv.get("decimal_point") or ".", conv.get("thousands_sep") or ""
            return (dec, th if th and th != dec else ("." if dec == "," else ","))
        except Exception:
            return ".", ","
    try:
        import ctypes
        buf = ctypes.create_unicode_buffer(8)
        get = ctypes.windll.kernel32.GetLocaleInfoEx
        dec = buf.value if get(None, 0x0E, buf, 8) else "."
        buf2 = ctypes.create_unicode_buffer(8)
        th = buf2.value if get(None, 0x0F, buf2, 8) else ","
        return dec or ".", th or ","
    except Exception:
        return ".", ","


def parse_number(text) -> float:
    """A number the user typed: '1.5', '1,5', '-2,350', ' 25 ' → float. ValueError when it is not a number.
    A single ',' or '.' is the decimal mark; '1.234,5' and '1,234.5' are read as well."""
    s = str(text).strip().replace("−", "-").replace(" ", "")
    if not s:
        raise ValueError("empty")
    if "," in s and "." in s:
        if s.rfind(",") > s.rfind("."):
            s = s.replace(".", "").replace(",", ".")
        else:
            s = s.replace(",", "")
    elif "," in s:
        s = s.replace(",", ".")
    return float(s)

#!/usr/bin/env python3
"""
╔═══════════════════════════════════════════════════════════╗
║          SRT Studio  v0.10.2 — Desktop GUI                ║
║     (formerly SRT Subtitle Translator, renamed in 0.9.0)  ║
║  Subtitle translation and repair, structure preserved:    ║
║  SRT · ASS/SSA · WebVTT · MicroDVD · SAMI · TTML          ║
║  Engines: Claude API · MyMemory (free)                    ║
║  Author:  Luiz Junqueira & Claude AI                      ║
╚═══════════════════════════════════════════════════════════╝

v0.10.2 change (fix):
  • DR1 dragging a file onto the window no longer crashes the app: the drop
    handler only stores the paths (no tkinter call inside WM_DROPFILES) and a
    timer opens them

v0.10.1 changes (layout, Convert / Extract, fixes, interface languages):
  • LY1 new layout: the left side shows the subtitle, its numbers (At a glance),
    its status and linked files; one tab per service on the right (Overview
    with a card per service, Translate, Sync, Fix, Convert / Extract, Log);
    one Subtitles table shown in Overview and Translate; Names in a window;
    Fix tab with Undo; Start becomes Stop (no Cancel button); Ctrl+1…6
  • SB1 larger status line · PG1 progress line under the toolbar + activity dots
    on the tabs · LG1 Log tab with sources, filters, Copy, Save (keys masked)
  • CV1 Convert / Extract: every text format pysubs2 writes, more read through
    FFmpeg, many files at once, subtitle tracks out of a video
  • EN1 old Windows code pages scored per language, a question when unsure
  • RF1 a line the model declines no longer stops the run
  • RT1 right-to-left output (direction marks) for Hebrew and Arabic
  • SY1 sync to a video tries its text subtitle track before the audio
  • AF2 drag and drop through WM_DROPFILES (tkinterdnd2 removed)
  • UI1 interface in English, Portuguese (Brazil) and Spanish: Settings → General
    → Interface language (Same as Windows by default; Restart now), the Help too;
    numbers and month names follow Windows; prompts, files and the AI notice are
    never affected (srt_i18n.py + srt_i18n_catalog.py)

v0.10.0 changes (sync):
  • Sync tab (between Names and Log): Automatic, Check and Fine-tune
    methods on the left; verdict, key numbers, preview and timeline
  • Fine-tune: Shift, Frame rate (presets + custom), Two points;
    hints from the subtitle alone with Try it
  • Apply / Undo sync / Save synced copy (.bak first), sync report
    (Copy, Save as .txt); ASS comments and drawings move too
  • Timing core in srt_sync.py (pure, unit-tested)

v0.9.1 changes (fixes and polish):
  • A run that fails (e.g. the API key is rejected) saves no file and adds no
    AI notice; a "Translation failed" message says why and what to do.
    Partial failures count only blocks that really changed as translated
  • MyMemory notice fully in the target language: "… por IA (MyMemory)"
  • "Install dependencies" question with the app icon, in front
  • Title-bar icon without the dark square (transparent small icon)
  • About window (author, contact, GitHub, licence) and a Help ▾ menu
  • Dark title bar (Settings → General, on by default)
  • Subtitles table: Source uses the width until translations arrive
  • Detail strip in the normal font; "from the middle" box not clipped
  • Settings → General: price file status, short path, Open folder
  • Check for updates (Help menu, About; optional daily check at start)
  • Fixed: the double-arrow cursor of the divider stayed on over the
    whole window after the mouse crossed the divider

v0.9.0 changes:
  • Renamed to SRT Studio; settings imported once from the old file
  • New layout: toolbar, adjustable left/right divider (proportional on
    resize), fixed left column with Options summary, one Subtitles table
    (filters, search, detail strip), status bar, app icon, DPI awareness
  • Every text subtitle format through pysubs2 (ASS styles/tags kept);
    output in the same format or always SRT; picture subtitles refused
  • Source check and repair (orphan text kept, timings, order, numbering,
    ad and credit lines) with Review / Repair / Save repaired copy
  • "Translated by AI" notice block in the target language
  • 32 languages, detection by script then by words ("unknown" not wrong)
  • Recent files, sample from the middle, estimate vs actual log + history,
    output encoding option, Save log, Open folder link, one cost format
  • Fixed: ",048" milliseconds read as 480 ms; text after a blank line
    inside a block was dropped

v0.8.1 changes (fixes):
  • Settings and subtitles are saved safely: locked, written to a temp file
    and then replaced; an unreadable settings file is kept as a .corrupt copy
  • "Translation finished" message with the full real cost (this run, the
    estimate, the total for this subtitle incl. sample and name detection)
    and where the prices came from; cost also shown after a failed save or a
    cancel; a failed save is no longer reported as "Done" (Save as… offered)
  • Names belong to one subtitle: loading a different file clears the list
    (asks to save unsaved names first); a run never clears it
  • Subtitles saved as UTF-16/UTF-32 ("Unicode" in Notepad) load; they
    were rejected with "No subtitle blocks found"
  • Shorter model labels (full details in the tooltip)
  • Built-in prices re-checked (Sonnet 5.5 cache read $0.10)

v0.8.0 changes (GUI redesign, translation engine unchanged):
  • One-screen layout: FILE, LANGUAGES, ENGINE and a collapsible
    Advanced section; nothing scrolls at 1000×700
  • Fixed action bar with the cost estimate right above Start / Sample /
    Cancel and the progress bar
  • Languages side by side with a swap button; engine as a two-way
    toggle with the model drop-down beside it
  • Settings dialog (⚙) for the API key, catalog refresh and file paths
  • Names tab in the right panel (full height, auto-detect, load/save)
  • Tooltips instead of hint paragraphs; status line says the next step
  • Window size and position remembered; Advanced state remembered
  • Mouse wheel no longer changes drop-downs while scrolling

v0.7.0 changes:
  • Live model list from the Anthropic API (newest first, cached offline)
  • Live pricing from Anthropic's published pricing page, refreshed daily,
    with a pricing.json override and a built-in fallback table
  • Exact input-token count (count_tokens endpoint) for the estimate and
    real cost reported after each run from the API usage figures
  • Hearing-impaired cues ([brackets], (parentheses), ALL CAPS) are now
    translated; a checkbox turns this off
  • Structured JSON protocol: one entry per line, enforced by the API's
    JSON-schema output, so lines can no longer be merged, split or lost
  • Quality control pass: unchanged blocks are detected and retranslated,
    cut-off batches are split and retried, a QC report is logged
  • "Preserve names" list (UI + optional <file>.names.txt sidecar) and
    an auto-detect button that extracts people/places/institutions
  • Context file sent by time window (only the lines around each batch)
    with prompt caching on the fixed prompt
  • Formatting tags (<i>, <b>, {\\an8}) protected with placeholders
  • Sample run: translate the first 20 blocks to judge quality and cost
  • Output name without the source language tag (Movie.pt-BR.srt)
  • Fast cancel, local mouse wheel, empty blocks kept, invalid saved
    model falls back, dependencies installed on demand with a dialog
  • Claude calls use the official anthropic SDK (auto-retry, typed errors)
"""

import collections
import concurrent.futures
import json
import os
import queue
import re
import subprocess
import sys
import tempfile
import threading
import time
import webbrowser
from datetime import datetime
from pathlib import Path

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog


# ═══════════════════════════════════════════════════════════════════════
# VERSION
# ═══════════════════════════════════════════════════════════════════════

APP_VERSION = "v0.10.2"
APP_NAME    = "SRT Studio"          # formerly "SRT Subtitle Translator" (renamed in v0.9.0)
APP_TITLE   = f"{APP_NAME}  {APP_VERSION}"
APP_ID      = "SRTStudio.App"       # Windows taskbar identity (icon grouping)
APP_AUTHORS  = "Luiz Junqueira & Claude AI"
APP_CONTACT  = "junqueira.ch@gmail.com"
APP_REPO_URL = "https://github.com/junqueirach/srt-studio"
APP_REDDIT   = "https://www.reddit.com/r/SRTStudio/"
APP_LICENCE  = "MIT"
IS_COMPILED = "__compiled__" in globals()   # v0.10.1 (NB1): Nuitka sets no sys.frozen; it defines __compiled__
IS_FROZEN   = bool(getattr(sys, "frozen", False)) or IS_COMPILED
APP_DIR    = Path(sys.executable).parent if IS_FROZEN else Path(__file__).resolve().parent

if not IS_FROZEN and str(Path(__file__).resolve().parent) not in sys.path:
    sys.path.insert(0, str(Path(__file__).resolve().parent))      # srt_sync.py sits next to this file
import srt_sync  # noqa: E402  (v0.10.0: the timing core for sync, pure functions)
import srt_media  # noqa: E402  (v0.10.0: FFmpeg on demand, ffprobe, audio for sync to the video)
import srt_i18n  # noqa: E402  (v0.10.1 · UI1: interface languages)
import srt_quality  # noqa: E402  (v0.10.2 · RS1/QC/QS1: quality checks, pure functions)
import srt_update  # noqa: E402  (v0.10.2 · AF3: download and install an update)
from srt_i18n import t as t_, english, num, date_ui  # noqa: E402

# v0.10.1 (LX1, as MediaClinic v0.20.2 LX2) — Linux start-up crash with colour emoji fonts.
# Tk before 8.6.13 on X11 (Ubuntu 22.04: Tk 8.6.12 + Xft) crashes (segmentation fault in XSync, under
# Tk_AllocFontFromObj) when a colour font (Noto Color Emoji) was loaded and the next font is loaded before the window
# is drawn; the tab and card glyphs (⏱ 文 ⚠ ■) can load one. Before the first Tk window, fontconfig is told to skip
# colour fonts for this process. SRT_STUDIO_COLOR_EMOJI=1 keeps colour fonts, =0 skips them on any Tk; an own
# FONTCONFIG_FILE is never replaced. Windows and macOS: nothing changes.
_FC_NO_COLOUR_XML = """<?xml version="1.0"?>
<!DOCTYPE fontconfig SYSTEM "fonts.dtd">
<fontconfig>
  <include ignore_missing="yes">{conf}</include>
  <selectfont><rejectfont>
    <pattern><patelt name="color"><bool>true</bool></patelt></pattern>
  </rejectfont></selectfont>
</fontconfig>
"""


def _tk_version_tuple(text) -> tuple:
    """'8.6.12' → (8, 6, 12); missing or odd parts are 0."""
    out = []
    for part in str(text).split(".")[:3]:
        digits = ""
        for ch in part:
            if not ch.isdigit():
                break
            digits += ch
        out.append(int(digits) if digits else 0)
    return tuple(out + [0] * (3 - len(out)))


def x11_skip_colour_fonts(environ=None, platform=None, patchlevel=None, system_conf="/etc/fonts/fonts.conf",
                          folder=None):
    """Point FONTCONFIG_FILE at a config that includes the system one and rejects colour fonts, when Tk would crash
    on them. Returns the file written, or None (nothing changed). Call it before the first tk.Tk()."""
    environ = os.environ if environ is None else environ
    platform = sys.platform if platform is None else platform
    if platform.startswith(("win", "cygwin", "darwin")):
        return None
    if environ.get("FONTCONFIG_FILE"):
        return None                                          # the user's own font config is left alone
    choice = environ.get("SRT_STUDIO_COLOR_EMOJI", "").strip()
    if choice == "1":
        return None
    if choice != "0":
        if patchlevel is None:
            try:
                patchlevel = tk.Tcl().eval("info patchlevel")  # Tcl only: no display, no fonts loaded yet
            except Exception:
                return None
        if _tk_version_tuple(patchlevel) >= (8, 6, 13):
            return None
    if not os.path.isfile(system_conf):
        return None                                          # without the system config there would be no fonts
    try:
        from xml.sax.saxutils import escape
        fd, path = tempfile.mkstemp(prefix="srt-studio-fonts-", suffix=".conf", dir=folder)
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(_FC_NO_COLOUR_XML.format(conf=escape(system_conf)))
    except OSError:
        return None
    environ["FONTCONFIG_FILE"] = path
    return path


_FC_SKIP_COLOUR_FILE = x11_skip_colour_fonts()               # before any Tk window (the tests import first)

# UI1: the interface language is set once, here, before the texts below and the tables further down are built
# (a change in Settings applies after a restart). Same file as CONFIG_PATH; only 'ui_language' is read.
srt_i18n.boot_language(Path.home() / ".srt_studio_config.json")

APP_TAGLINE  =t_('tables.translate_and_repair_subtitle_files_while')
APP_FEATURES = [   # About window (X5); keep in line with the README "What it does"
    t_('tables.opens_srt_ass_ssa_webvtt_microdvd'),
    t_('tables.translates_into_32_languages_with_claude'),
    t_('tables.keeps_timings_line_counts_and_ass'),
    t_('tables.finds_and_repairs_timing_numbering_and'),
    t_('tables.shows_the_estimated_cost_before_a'),
    t_('tables.keeps_character_names_and_hearing_impaired'),
    t_('tables.adds_a_short_translated_by_ai'),
    t_('tables.syncs_subtitles_to_another_subtitle_or'),
]


# ═══════════════════════════════════════════════════════════════════════
# DEPENDENCIES  —  imported lazily, installed on demand (never at import)
# ═══════════════════════════════════════════════════════════════════════

REQUIRED_PACKAGES = [
    # (import name, pip name, why)
    ("requests",    "requests",    t_('tables.mymemory_engine_and_pricing_download')),
    ("anthropic",   "anthropic",   t_('tables.claude_api_engine')),
    ("pysubs2",     "pysubs2",     t_('tables.subtitle_formats_other_than_srt_ass')),
    ("numpy",       "numpy",       t_('tables.sync_to_another_subtitle_or_to')),
    ("webrtcvad",   "webrtcvad-wheels", t_('tables.speech_detection_for_sync_to_the')),
]


def _try_import(name):
    try:
        return __import__(name)
    except ImportError:
        return None


def _pip_install(pip_name: str) -> tuple[bool, str]:
    """Install a package with the running interpreter's pip. Returns (ok, output)."""
    cmd = [sys.executable, "-m", "pip", "install", "--upgrade", pip_name]
    try:
        flags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        proc = subprocess.run(cmd, capture_output=True, text=True, timeout=600,
                              creationflags=flags)
        return proc.returncode == 0, (proc.stdout + proc.stderr)[-2000:]
    except Exception as e:  # pragma: no cover - environment specific
        return False, str(e)


def ensure_dependencies(parent=None) -> list:
    """
    Check the optional packages. Ask the user before installing anything.
    Returns the list of import names that are still missing afterwards.
    Inside a frozen .exe nothing can be installed; the exe bundles them.
    """
    missing = [(imp, pip, why) for imp, pip, why in REQUIRED_PACKAGES if _try_import(imp) is None]
    if not missing or IS_FROZEN:
        return [m[0] for m in missing]
    names = ", ".join(pip for _, pip, _ in missing)
    ok = messagebox.askyesno(
        t_('ensure_dependencies.install_dependencies'),
        t_('ensure_dependencies.app_title_needs_these_python_packages', APP_TITLE=APP_TITLE)
        + "\n".join(f"  • {pip}  ({why})" for _, pip, why in missing)
        + t_('ensure_dependencies.install_now_with_pip_python_m', names=names),
        parent=parent)
    if not ok:
        return [m[0] for m in missing]
    still = []
    for imp, pip, _ in missing:
        done, out = _pip_install(pip)
        if not done or _try_import(imp) is None:
            still.append(imp)
            messagebox.showerror(t_('ensure_dependencies.install_failed'),
                                 t_('ensure_dependencies.could_not_install_pip_out_try', pip=pip, out=out), parent=parent)
    return still


def _has_numpy() -> bool:
    import importlib.util
    return importlib.util.find_spec("numpy") is not None


def _anthropic():
    import anthropic  # noqa: F401  (lazy so the module imports without it)
    return anthropic


def _requests():
    import requests  # noqa: F401
    return requests


# ═══════════════════════════════════════════════════════════════════════
# PERSISTENT CONFIG
# ═══════════════════════════════════════════════════════════════════════

CONFIG_PATH = Path.home() / ".srt_studio_config.json"
OLD_CONFIG_PATH = Path.home() / ".srt_translator_config.json"     # SRT Translator ≤ v0.8.1
CONFIG_VERSION = 3
_CONFIG_LOCK = threading.RLock()     # save_config runs on the main thread and on catalog threads
CONFIG_WARNINGS: list = []           # shown in the Activity Log at start


def _atomic_write_text(path: Path, text: str, encoding: str = "utf-8"):
    """Write to <path>.tmp, then replace the target: a failure never leaves a cut-off file."""
    path = Path(path)
    tmp = path.with_name(path.name + ".tmp")
    try:
        with open(tmp, "w", encoding=encoding, newline="") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    except BaseException as e:
        try:
            tmp.unlink()
        except OSError:
            pass
        if isinstance(e, OSError) and e.filename and str(e.filename).endswith(".tmp"):
            raise OSError(e.errno, e.strerror, str(path)) from e     # name the real file, not the temp one
        raise


def _atomic_write_bytes(path: Path, data: bytes):
    """Write bytes to a temp file next to the target, then replace it (never half a file)."""
    import tempfile
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=path.name + ".", suffix=".tmp", dir=str(path.parent))
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def load_config() -> dict:
    """The saved settings. A file that is not valid JSON is copied to
    .srt_translator_config.json.corrupt-<date-time> (once) and {} is returned."""
    with _CONFIG_LOCK:
        if not CONFIG_PATH.exists():
            _import_old_config()
        if not CONFIG_PATH.exists():
            return {}
        try:
            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            return data if isinstance(data, dict) else {}
        except Exception as e:
            backup = CONFIG_PATH.with_name(f"{CONFIG_PATH.name}.corrupt-{datetime.now():%Y%m%d-%H%M%S}")
            try:
                if not backup.exists():
                    backup.write_bytes(CONFIG_PATH.read_bytes())
                CONFIG_WARNINGS.append(t_('load_config.settings_file_could_not_be_read', e=e, p0=backup.name))
            except OSError:
                CONFIG_WARNINGS.append(t_('load_config.settings_file_could_not_be_read_2', e=e))
            return {}


def _import_old_config():
    """First start after the rename: copy the SRT Translator settings (API key, glossary, catalog…) into the
    new settings file. The old file is left untouched as a backup."""
    old = OLD_CONFIG_PATH
    if CONFIG_PATH.exists() or not old.exists() or old == CONFIG_PATH:
        return
    try:
        data = json.loads(old.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return
        data["config_version"] = CONFIG_VERSION
        data["imported_from"] = str(old)
        _atomic_write_text(CONFIG_PATH, json.dumps(data, indent=2))
        CONFIG_WARNINGS.append(t_('import_old_config.settings_imported_from_p0_srt_translator', p0=old.name))
    except Exception as e:
        CONFIG_WARNINGS.append(t_('import_old_config.could_not_import_the_settings_of', p0=old.name, e=e))


def save_config(data: dict):
    """Merge data into the saved settings (locked, written atomically)."""
    with _CONFIG_LOCK:
        try:
            existing = load_config()
            existing.update(data)
            existing["config_version"] = CONFIG_VERSION
            _atomic_write_text(CONFIG_PATH, json.dumps(existing, indent=2))
        except Exception as e:
            CONFIG_WARNINGS.append(t_('save_config.settings_could_not_be_saved_e', e=e))


# ═══════════════════════════════════════════════════════════════════════
# THEME & COLORS
# ═══════════════════════════════════════════════════════════════════════

COLORS = {   # v0.9.0 palette (approved mockup)
    "bg_dark":      "#121924",     # window and right side
    "bg_mid":       "#0f151f",     # status bar
    "bg_card":      "#1a2331",     # left column, tabs, dialogs
    "bg_input":     "#222d3e",     # fields, buttons
    "border":       "#2c384b",
    "text":         "#dfe6ef",
    "text_dim":     "#8d9aac",
    "text_bright":  "#f3f6fa",
    "accent":       "#3d8bfd",
    "accent_soft":  "#8ab8ff",
    "accent2":      "#bc8cff",
    "success":      "#5cc97a",
    "warning":      "#f2b33d",
    "error":        "#ff8b84",
    "yellow":       "#ffd166",
    "translated":   "#a8e0b6",
    "btn_primary":  "#2ea043",
    "btn_hover":    "#3fb950",
    "btn_danger":   "#b93a33",
    "key_bg":       "#172030",     # action card
    "drop_active":  "#1c3355",
    "drop_border":  "#34445b",
    "select":       "#1f3250",
    "head":         "#1d2737",
    "detail_bg":    "#182130",
    "chip_ok_fg":   "#6fd08a", "chip_ok_bg":   "#15281b", "chip_ok_bd":   "#1f5a2c",
    "chip_warn_bg": "#2d2716", "chip_warn_bd": "#6b5420",
    "chip_bad_bg":  "#2c1817", "chip_bad_bd":  "#6d2b28",
    "chip_sel_fg":  "#cfe0ff", "chip_sel_bg":  "#1c3355", "chip_sel_bd":  "#2f5ea8",
    "timeline_bg":  "#151d2a", "lane_bg":      "#1c2635", "verdict_warn_sub": "#cdbf9a",   # v0.10.0 Sync tab
}

# LX1: "Consolas" is not on Linux and fontconfig would give a proportional font; "Monospace" is its fixed-width alias.
# "Segoe UI" needs no mapping: fontconfig gives the desktop's sans-serif font for it.
MONO = "Consolas" if os.name == "nt" else "Monospace"
FONTS = {
    "title":   ("Segoe UI", 16, "bold"),
    "heading": ("Segoe UI", 12, "bold"),
    "body":    ("Segoe UI", 11),
    "small":   ("Segoe UI", 10),
    "tiny":    ("Segoe UI", 9),
    "mono":    (MONO, 10),
    "mono_sm": (MONO, 9),
    "badge":   ("Segoe UI", 8, "bold"),
    "status":  ("Segoe UI", 10),          # v0.10.1 (SB1): the status line, ≈ 13.5 px at 100 % (was "tiny", 12 px)
    "status_mono": (MONO, 10),
}
STATUS_BAR_PX = 34                        # v0.10.1 (SB1): was 30
PROGRESS_LINE_PX = 3                      # v0.10.1 (PG1): the line under the toolbar
DONE_FLASH_S = 2.0                        # green "done" shows this long, then the line is empty again
BLINK_MS = 550                            # the activity dot on a tab


def progress_line_state(jobs: dict, flash, now: float) -> tuple:
    """v0.10.1 (PG1): what the line under the toolbar shows. jobs: key → {"pct": float|None, "t": started};
    flash: None, ("done", until) or ("fail", None). → ("bar", pct) | ("slide", None) | ("done"|"fail"|"idle", None).
    The newest running job wins; a failure stays red until the Log is opened or a new job starts."""
    if jobs:
        newest = max(jobs.values(), key=lambda j: j["t"])
        return ("bar", newest["pct"]) if newest["pct"] is not None else ("slide", None)
    if flash:
        kind, until = flash
        if kind == "done" and until is not None and now >= until:
            return ("idle", None)
        return (kind, None)
    return ("idle", None)


def tab_dots(jobs: dict, log_unread, log_tab: int) -> dict:
    """v0.10.1 (PG1): tab index → "blue" (blinks), "amber" or "red". The running service's tab is blue; the Log tab is
    blue while lines arrive during a job, amber after a warning, red after an error (until the Log is opened)."""
    dots = {j["tab"]: "blue" for j in jobs.values() if j.get("tab") is not None}
    if log_unread == "error":
        dots[log_tab] = "red"
    elif log_unread == "warn":
        dots[log_tab] = "amber"
    elif log_unread == "info" and jobs:
        dots[log_tab] = "blue"
    return dots


LOG_CAP = 20_000                          # v0.10.1 (LG1): lines kept in the Log tab (oldest dropped)
DROP_POLL_MS = 150                        # v0.10.2 (DR1): how often waiting drops are opened (outside WM_DROPFILES)
LOG_JOB_SOURCE = {"translate": "TRANSLATE", "sync": "SYNC", "tracks": "VIDEO", "ffmpeg": "FFMPEG", "names": "NAMES",
                  "convert": "CONVERT", "shorten": "TRANSLATE"}
_LOG_PREFIX_SOURCE = (("Repair", "FIX"), ("Source check", "FIX"), ("Backup written", "FILE"), ("Sync", "SYNC"),
                      ("Synced", "SYNC"), ("Check a folder", "SYNC"), ("FFmpeg", "FFMPEG"), ("Auto-detect names", "NAMES"),
                      ("Names", "NAMES"), ("Loaded", "FILE"), ("Detected", "FILE"), ("Repaired copy", "FIX"),
                      ("Track", "VIDEO"), ("Video", "VIDEO"), ("Convert", "CONVERT"), ("Extract", "CONVERT"))
_SECRET_RE = re.compile(r"\b(sk-ant-[A-Za-z0-9]{0,6})[A-Za-z0-9_\-]{6,}")


def log_source(message: str, jobs: dict) -> str:
    """v0.10.1 (LG1): the source tag of a log line: from its first words, else from the newest running job."""
    m = english(message).lstrip()                     # UI1: the English text decides, whatever the language
    for prefix, src in _LOG_PREFIX_SOURCE:
        if m.startswith(prefix):
            return src
    if jobs:
        key = max(jobs, key=lambda k: jobs[k]["t"])
        return LOG_JOB_SOURCE.get(key, "APP")
    return "APP"


def scrub_secrets(text: str) -> str:
    """API keys never reach the Log, a saved log or a copy (LG1): 'sk-ant-api03-…' keeps only its first letters."""
    return _SECRET_RE.sub(lambda mm: mm.group(1) + "…", text)


def log_line_passes(rec: dict, mode: str, run: int) -> bool:
    """Filters of the Log tab: all | warn (warnings and errors) | error | run (this run only)."""
    if mode == "warn":
        return rec["tag"] in ("warn", "error")
    if mode == "error":
        return rec["tag"] == "error"
    if mode == "run":
        return rec["run"] == run
    return True


def windows_animations_on() -> bool:
    """Windows 'Show animations' (SPI_GETCLIENTAREAANIMATION). Off → the dot stays still and nothing slides."""
    if os.name != "nt":
        return True
    try:
        import ctypes
        val = ctypes.c_int(1)
        if ctypes.windll.user32.SystemParametersInfoW(0x1042, 0, ctypes.byref(val), 0):
            return bool(val.value)
    except Exception:
        pass
    return True


# ═══════════════════════════════════════════════════════════════════════
# SRT PARSER & WRITER
# ═══════════════════════════════════════════════════════════════════════

_ENCODINGS = ["utf-8-sig", "utf-8", "cp1252", "latin-1", "cp1250"]
_TS_RE = re.compile(r"(\d+):(\d\d):(\d\d)[,.](\d{1,3})\s*-->\s*(\d+):(\d\d):(\d\d)[,.](\d{1,3})")


_BOMS = [  # longest first: the UTF-32 LE mark starts with the UTF-16 LE mark
    (b"\xff\xfe\x00\x00", "utf-32"), (b"\x00\x00\xfe\xff", "utf-32"),
    (b"\xef\xbb\xbf", "utf-8-sig"), (b"\xff\xfe", "utf-16"), (b"\xfe\xff", "utf-16"),
]


def _sniff_utf16(raw: bytes):
    """UTF-16 without a byte-order mark: most ASCII characters leave a zero byte in every other position."""
    head = raw[:4096]
    if len(head) < 8:
        return None
    even, odd = head[0::2], head[1::2]
    if odd.count(0) > 0.3 * len(odd) and even.count(0) < 0.05 * len(even):
        return "utf-16-le"
    if even.count(0) > 0.3 * len(even) and odd.count(0) < 0.05 * len(odd):
        return "utf-16-be"
    return None


def decode_subtitle_bytes(raw: bytes) -> tuple:
    """(text, encoding_name). Byte-order marks first (UTF-8, UTF-16 and UTF-32, as Windows Notepad's
    "Unicode" saves), then UTF-16 without a mark, then UTF-8, then the best of the Windows code pages 1250–1256
    (v0.10.1 · EN1: scored per language instead of 'the first that decodes')."""
    info = read_encoding(raw)
    return info["text"], info["enc"]


# ── v0.10.1 · EN1: old code pages scored per language ────────────────
CODEPAGES = ["cp1252", "cp1250", "cp1251", "cp1253", "cp1254", "cp1255", "cp1256"]   # ties: the order wins
CODEPAGE_LABELS = {"cp1250": t_('tables.central_european_windows_1250'), "cp1251": t_('tables.cyrillic_windows_1251'),
                   "cp1252": t_('tables.western_windows_1252'), "cp1253": t_('tables.greek_windows_1253'),
                   "cp1254": t_('tables.turkish_windows_1254'), "cp1255": t_('tables.hebrew_windows_1255'),
                   "cp1256": t_('tables.arabic_windows_1256')}
ENC_CERTAIN_WORDS = 40          # enough common words to be sure (as NG)
ENC_CERTAIN_MARGIN = 1.4        # … and this far ahead of the best reading that gives other text
ENC_SCRIPT_PURITY = 0.6         # a non-Latin script this pure decides by itself (Greek, Hebrew, Arabic, Cyrillic)
_ENC_SCRIPTS = [("latin", r"[a-zÀ-ɏ]"), ("cyrillic", r"[Ѐ-ӿ]"), ("greek", r"[Ͱ-Ͽ]"),
                ("hebrew", r"[֐-׿]"), ("arabic", r"[؀-ۿ]")]
_NONLATIN_WORDS = {
    "cyrillic": ("ru-RU", "не что это как ты я он она мы вы они так но да нет все его меня тебя был была"),
    "greek": ("el-GR", "και το να δεν τι είναι θα με για που αυτό εσύ εγώ ναι όχι"),
    "hebrew": ("he-IL", "את לא של זה אני מה על הוא אתה כן היא אם"),
    "arabic": ("ar-AR", "في من على لا ما أن هذا أنا هل إلى هو هي نعم"),
}
_NONLATIN_RE = {s: (code, re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, w.split())) + r")(?!\w)"))
                for s, (code, w) in _NONLATIN_WORDS.items()}
_MOJIBAKE_RE = re.compile(r"[\u0080-\u009f]|[ÐÞÝðþý]")      # C1 controls; letters typical of a wrong Western reading
# A symbol right after a letter ('ju¿', 'pó¼no', 'siê' is fine, 'cz³owiek' is not): typical of a wrong code page.
# Only after a letter, so Spanish '¿Qué' and French '« oui »' are not counted; ’ (apostrophe) is never counted.
_GLUED_SYMBOL_RE = re.compile(r"(?<=[^\W\d_])[¡-¿†-•…‰‹›™ˆ˜"
                              r"‚„]")


# The accented letters each Latin-script language uses; a reading full of other ones (Spanish with 'ń', 'ż' from a
# Central European reading, Turkish with 'ý', 'ð', 'þ' from a Western one) is the wrong code page.
_LATIN_ALPHABET = {
    "en-US": "", "pt-BR": "áâãàçéêíóôõúü", "es-ES": "áéíñóúü", "fr-FR": "àâæçéèêëîïôœùûüÿ", "de-DE": "äöüß",
    "it-IT": "àèéìíîòóùú", "nl-NL": "éëïöüè", "sv-SE": "åäöé", "nb-NO": "æøåéò", "da-DK": "æøåé", "fi-FI": "äöå",
    "pl-PL": "ąćęłńóśźż", "cs-CZ": "áčďéěíňóřšťúůýž", "hu-HU": "áéíóöőúüű", "ro-RO": "ăâîșşțţ",
    "tr-TR": "çğıöşüîâû", "id-ID": "é",
    "vi-VN": "àáảãạăằắẳẵặâầấẩẫậèéẻẽẹêềếểễệìíỉĩịòóỏõọôồốổỗộơờớởỡợùúủũụưừứửữựỳýỷỹỵđ",
}


def _reading_profile(text: str) -> dict:
    """How much a decoded text looks like a real language: script purity, common words, typical mis-reading marks."""
    sample = _TAG_RE.sub(" ", text[:30000]).lower()
    n_letters = len(re.findall(r"[^\W\d_]", sample))
    if not n_letters:
        return {"lang": "", "words": 0, "purity": 0.0, "script": "", "score": 0.0}
    counts = {name: len(re.findall(rx, sample)) for name, rx in _ENC_SCRIPTS}
    script, n = max(counts.items(), key=lambda kv: kv[1])
    purity = n / n_letters
    if script == "latin":
        words, lang = max(((len(rx.findall(sample)), code) for code, rx in _LATIN_RE), default=(0, ""))
    else:
        lang, rx = _NONLATIN_RE[script]
        words = len(rx.findall(sample))
        if script == "cyrillic" and len(re.findall(r"[іїєґ]", sample)) >= 5:
            lang = "uk-UA"
    head = sample[:20000]
    mixed = sum(1 for w in re.findall(r"[^\W\d_]{2,}", head)            # 'siк', 'juї': letters of two scripts
                if re.search(r"[a-zÀ-ɏ]", w) and re.search(r"[Ͱ-ϿЀ-ӿ֐-ۿ]", w))
    foreign = 0
    if script == "latin" and lang in _LATIN_ALPHABET:
        allowed = set(_LATIN_ALPHABET[lang])
        foreign = sum(1 for ch in re.findall(r"[À-ɏ]", head) if ch not in allowed)
    penalty = (0.5 * len(_MOJIBAKE_RE.findall(head)) + 2 * len(_GLUED_SYMBOL_RE.findall(head)) + 2 * mixed
               + foreign)
    score = max(0.0, words * purity * purity - penalty)
    return {"lang": lang, "words": words, "purity": round(purity, 3), "script": script, "score": round(score, 2)}


def _hint_lang(hint: str) -> str:
    """'Film.tr.srt' / 'Film.pt-BR.srt' / a track tag 'tur' → 'tr' (just the two letters)."""
    if not hint:
        return ""
    m = re.search(r"\.([a-zA-Z]{2,3})(?:[-_][A-Za-z]{2,4})?\.[^.\\/]+$", hint)
    tag = (m.group(1) if m else hint).lower()
    three = {"tur": "tr", "rus": "ru", "gre": "el", "ell": "el", "heb": "he", "ara": "ar", "pol": "pl", "ces": "cs",
             "cze": "cs", "hun": "hu", "ron": "ro", "rum": "ro", "ukr": "uk", "por": "pt", "eng": "en", "spa": "es"}
    return three.get(tag, tag[:2])


def read_encoding(raw: bytes, hint: str = "") -> dict:
    """{"text", "enc", "certain", "candidates"}. UTF marks, UTF-16 and valid UTF-8 are certain and unchanged
    from v0.10.0. Other bytes: every code page 1250–1256 is scored; certain when one reading clearly wins, when a
    non-Latin script decides, or when every reading gives the same text. A hint (file-name or track language) may
    settle a close case, never a reading that scores badly. candidates: the readings, best first."""
    for bom, enc in _BOMS:
        if raw.startswith(bom):
            try:
                return {"text": raw.decode(enc).lstrip("﻿"), "enc": enc if enc == "utf-8-sig" else f"{enc}+bom",
                        "certain": True, "candidates": []}
            except UnicodeDecodeError:
                break
    enc = _sniff_utf16(raw)
    if enc:
        try:
            return {"text": raw.decode(enc), "enc": enc, "certain": True, "candidates": []}
        except UnicodeDecodeError:
            pass
    try:
        text = raw.decode("utf-8-sig")         # named "utf-8-sig" even without a mark, exactly as v0.10.0 did
        if "\x00" not in text:
            return {"text": text, "enc": "utf-8-sig", "certain": True, "candidates": []}
    except UnicodeDecodeError:
        pass
    cands = []
    for order, cp in enumerate(CODEPAGES):
        try:
            text = raw.decode(cp)
        except UnicodeDecodeError:
            continue
        if "\x00" in text:                    # binary or a UTF-16/32 variant: not this encoding
            continue
        prof = _reading_profile(text)
        cands.append(dict(prof, enc=cp, label=CODEPAGE_LABELS[cp], text=text, order=order))
    if not cands:
        return {"text": raw.decode("latin-1", errors="replace").replace("\x00", ""), "enc": "latin-1 (lossy)",
                "certain": True, "candidates": []}
    cands.sort(key=lambda c: (-c["score"], c["order"]))
    best = cands[0]
    rivals = [c for c in cands[1:] if c["text"] != best["text"]]
    if not rivals:
        certain = True
    elif best["script"] in ("greek", "hebrew", "arabic", "cyrillic") and best["purity"] >= ENC_SCRIPT_PURITY \
            and best["words"] >= 3:
        certain = True
    else:
        certain = best["words"] >= ENC_CERTAIN_WORDS and best["score"] >= ENC_CERTAIN_MARGIN * max(rivals[0]["score"],
                                                                                                0.01)
    hl = _hint_lang(hint)
    if not certain and hl:
        pick = next((c for c in cands if c["lang"][:2].lower() == hl and c["score"] >= 0.7 * best["score"]
                     and c["words"] >= 3), None)
        if pick is not None:
            best, certain = pick, True
            cands.remove(pick)
            cands.insert(0, pick)
    return {"text": best["text"], "enc": best["enc"], "certain": certain, "candidates": cands}


def encoding_display(enc: str, chosen: bool = False) -> str:
    """'UTF-8+BOM', 'Windows-1252', 'Windows-1254 (chosen)' for the file chip and the Log (EN1)."""
    m = re.fullmatch(r"cp(125\d)", enc or "")
    if m:
        return f"Windows-{m.group(1)}" + (" (chosen)" if chosen else "")
    return (enc or "").upper().replace("-SIG", "+BOM")


def encoding_choices_differ(cands: list, max_rows: int = 3) -> list:
    """For the question: the best readings that give different text, each with a line where they differ."""
    out, seen = [], set()
    for c in cands:
        if c["text"] in seen:
            continue
        seen.add(c["text"])
        out.append(c)
        if len(out) == max_rows:
            break
    if len(out) < 2:
        return out
    lines = [c["text"].splitlines() for c in out]
    preview = ""
    for i, line in enumerate(lines[0]):
        if any(i >= len(ls) or ls[i] != line for ls in lines[1:]) and re.search(r"[^\W\d_]", line):
            preview = i
            break
    for c, ls in zip(out, lines):
        c["preview"] = ls[preview].strip() if isinstance(preview, int) and preview < len(ls) else ""
    return out


def _read_text(filepath: str) -> tuple:
    """Read a subtitle file in whatever encoding it uses. Returns (text, encoding_name_used)."""
    with open(filepath, "rb") as f:
        return decode_subtitle_bytes(f.read())


def parse_srt_text(content: str) -> list:
    """Parse SRT text into blocks. Blocks with no text are kept (empty list). Text without a timing line is
    attached to the previous block (v0.9.0: it used to be dropped silently)."""
    blocks, _ = parse_srt_text_ex(content)
    for b in blocks:
        b.pop("_no_number", None)
    return blocks


def parse_srt(filepath: str) -> tuple:
    """Returns (blocks, encoding_used)."""
    content, enc = _read_text(filepath)
    return parse_srt_text(content), enc


def srt_text(blocks: list) -> str:
    parts = ["﻿"]
    for block in blocks:
        parts.append(f"{block['id']}\r\n{block['timestamp']}\r\n")
        for line in restore_rtl_lines(block):        # v0.10.1 (RT1): marks read on load go back unchanged
            parts.append(f"{line}\r\n")
        parts.append("\r\n")
    return "".join(parts)


# ── v0.10.1 · RT1: right-to-left output ─────────────────────────────
RTL_LANGS = {"he-IL", "ar-AR"}
RLE, PDF = "‫", "‬"
RTL_METHODS = [("smart", t_('tables.smart_recommended')), ("basic", t_('tables.basic_players')), ("off", t_('tables.off'))]
_LEAD_TAGS_RE = re.compile(r"^((?:\s*(?:<[^<>]+>|\{[^{}]*\}))*)")
_TRAIL_TAGS_RE = re.compile(r"((?:</[^<>]+>\s*)*)$")
_END_PUNCT_RE = re.compile(r"([.!?,…:;]+)$")


def _split_tags(line: str) -> tuple:
    """(leading tags, text, trailing closing tags): the marks go around the text only, never inside a tag."""
    lead = _LEAD_TAGS_RE.match(line).group(1)
    rest = line[len(lead):]
    trail = _TRAIL_TAGS_RE.search(rest).group(1)
    core = rest[:len(rest) - len(trail)] if trail else rest
    return lead, core, trail


def rtl_line(line: str, method: str) -> str:
    """smart: RLE … PDF around the text (tags outside); basic: punctuation at the end moved to the start; off."""
    if method not in ("smart", "basic") or not line.strip():
        return line
    lead, core, trail = _split_tags(line)
    if method == "smart":
        if core.startswith(RLE) and core.endswith(PDF):
            return line
        return lead + RLE + core + PDF + trail
    stripped = core.rstrip()
    m = _END_PUNCT_RE.search(stripped)
    if m:
        core = m.group(1) + stripped[:m.start()]
    return lead + core + trail


def apply_rtl(blocks: list, method: str) -> list:
    """The saved translation only (the table, checks and sync keep the plain text)."""
    if method not in ("smart", "basic"):
        return blocks
    return [{**b, "text_lines": [rtl_line(l, method) for l in b["text_lines"]]} for b in blocks]


def _strip_rtl_line(line: str) -> tuple:
    lead, core, trail = _split_tags(line)
    if len(core) >= 2 and core.startswith(RLE) and core.endswith(PDF):
        return lead + core[1:-1] + trail, True
    return line, False


def strip_rtl_marks(blocks: list) -> list:
    """On load: only an exact RLE … PDF pair around a whole line is removed (other marks stay); the block remembers
    which lines had it, so a sync or repair Save writes them back unchanged."""
    for b in blocks:
        marked = []
        for i, line in enumerate(b.get("text_lines") or []):
            plain, had = _strip_rtl_line(line)
            if had:
                b["text_lines"][i] = plain
                marked.append(i)
        if marked:
            b["_rtl_lines"] = marked
    return blocks


def restore_rtl_lines(block: dict) -> list:
    marked = block.get("_rtl_lines")
    if not marked:
        return block["text_lines"]
    return [rtl_line(l, "smart") if i in marked else l for i, l in enumerate(block["text_lines"])]


def write_srt(blocks: list, filepath: str, encoding: str = "utf-8-sig"):
    """UTF-8 with BOM (default), CRLF. Written to a temp file first, so a failure never leaves half a subtitle."""
    write_subtitle_text(srt_text(blocks), filepath, encoding)


def timestamp_ms(timestamp: str) -> tuple:
    """'00:01:02,345 --> 00:01:04,000' → (62345, 64000). (0, 0) if unparsable."""
    m = _TS_RE.search(timestamp)
    if not m:
        return 0, 0
    g = m.groups()
    # Milliseconds from the digits as written: ",048" is 48 ms, ",5" is 500 ms (v0.9.0 fix: ",048" read as 480)
    start = ((int(g[0]) * 60 + int(g[1])) * 60 + int(g[2])) * 1000 + int(g[3].ljust(3, "0"))
    end   = ((int(g[4]) * 60 + int(g[5])) * 60 + int(g[6])) * 1000 + int(g[7].ljust(3, "0"))
    return start, end


def ms_to_srt_time(ms: int) -> str:
    ms = max(0, int(round(ms)))
    h, rem = divmod(ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, rem = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{rem:03d}"


def make_timestamp(start_ms: int, end_ms: int) -> str:
    return f"{ms_to_srt_time(start_ms)} --> {ms_to_srt_time(end_ms)}"


# ═══════════════════════════════════════════════════════════════════════
# SUBTITLE FORMATS  (v0.9.0 · F1)  —  SRT by the app's own parser, the rest by pysubs2
# ═══════════════════════════════════════════════════════════════════════

TEXT_FORMATS = {   # extension → (pysubs2 format id, label)
    ".srt":  ("srt", "SRT"),
    ".ass":  ("ass", "ASS"),
    ".ssa":  ("ssa", "SSA"),
    ".vtt":  ("vtt", "WebVTT"),
    ".sub":  ("microdvd", "MicroDVD"),
    ".smi":  ("sami", "SAMI"),
    ".sami": ("sami", "SAMI"),
    ".ttml": ("ttml", "TTML"),
    ".txt":  (None, "TXT (MPL2/TMP)"),
}
PICTURE_EXTS = {".sup": "PGS (Blu-ray)", ".idx": "VobSub (DVD)"}
OPEN_FILETYPES = [(t_('tables.subtitles'), " ".join(f"*{e}" for e in TEXT_FORMATS)), ("SRT", "*.srt"),
                  (t_('tables.ass_ssa'), "*.ass *.ssa"), (t_('tables.webvtt'), "*.vtt"), (t_('tables.all_files'), "*.*")]
OPEN_VIDEO_EXTS = (".mkv", ".mp4", ".m4v", ".mov", ".webm", ".avi")         # v0.10.0 (S5, decision 25)
OPEN_ANY_FILETYPES = [(t_('tables.subtitles_and_videos'), " ".join(f"*{e}" for e in list(TEXT_FORMATS) + list(OPEN_VIDEO_EXTS))),
                      (t_('tables.subtitles'), " ".join(f"*{e}" for e in TEXT_FORMATS)),
                      (t_('tables.videos_subtitles_inside'), " ".join(f"*{e}" for e in OPEN_VIDEO_EXTS)), (t_('tables.all_files'), "*.*")]
DEFAULT_FPS = 23.976
_ASS_DRAWING_RE = re.compile(r"\{[^}]*\\p[1-9]")


class SubtitleError(Exception):
    pass


class NeedsFrameRate(SubtitleError):
    """A frame-based file (MicroDVD) without a frame-rate line: ask the user."""


def _pysubs2():
    import pysubs2  # noqa: F401  (lazy: only needed for formats other than SRT)
    return pysubs2


def picture_subtitle_reason(path: str, raw: bytes = b""):
    """Text for a picture-based subtitle (needs OCR), None for a text subtitle."""
    ext = Path(path).suffix.lower()
    if ext in PICTURE_EXTS:
        return t_('picture_subtitle_reason.p0_is_a_picture_subtitle', p0=PICTURE_EXTS[ext])
    if ext == ".sub" and (raw[:4] == b"\x00\x00\x01\xba" or Path(path).with_suffix(".idx").exists()):
        return t_('picture_subtitle_reason.vobsub_dvd_sub_idx_is_a')
    return None


class SubDoc:
    """A loaded subtitle: the app's block list plus what is needed to write it back in its own format."""

    def __init__(self, path, fmt, label, encoding, blocks, ssa=None, fps=None, problems=None):
        self.path, self.fmt, self.label, self.encoding = path, fmt, label, encoding
        self.blocks, self.ssa, self.fps = blocks, ssa, fps
        self.problems = problems or []
        self.removed_events = set()      # ASS/VTT event indexes removed by the repair (ad lines)
        self.time_maps = []              # v0.10.0 (S1): sync maps applied in the app, oldest first
        self.sync_dropped = set()        # ASS/VTT event indexes dropped by a sync (ended before 0:00)
        self.enc_certain = True          # v0.10.1 (EN1): False when the code page could not be told for sure
        self.enc_candidates = []
        self.raw_sha = ""

    def retime(self, ms: int) -> int:
        """An original event time after every applied sync (for ASS comments and drawings, which are not blocks)."""
        for tmap in self.time_maps:
            ms = tmap(ms)
        return ms

    @property
    def is_srt(self) -> bool:
        return self.fmt == "srt"

    @property
    def ext(self) -> str:
        return Path(self.path).suffix.lower() or ".srt"


def _blocks_from_ssa(ssa) -> list:
    blocks = []
    for i, ev in enumerate(ssa.events):
        if ev.is_comment or _ASS_DRAWING_RE.search(ev.text or ""):
            continue              # comments and drawings are kept in the file, never translated
        lines = (ev.text or "").replace("\\n", "\\N").split("\\N")
        blocks.append({"id": str(len(blocks) + 1), "timestamp": make_timestamp(ev.start, ev.end),
                       "text_lines": [l.strip() for l in lines], "_ev": i})
    return blocks


def load_subtitle(path: str, fps: float = None, encoding: str = None) -> SubDoc:
    """Read any supported text subtitle. Raises SubtitleError (or NeedsFrameRate) with a clear message."""
    path = str(path).strip()
    ext = Path(path).suffix.lower()
    with open(path, "rb") as f:
        raw = f.read()
    reason = picture_subtitle_reason(path, raw)
    if reason:
        raise SubtitleError(t_('load_subtitle.reason_it_needs_text_recognition_ocr', reason=reason))
    if ext not in TEXT_FORMATS:
        raise SubtitleError(t_('load_subtitle.p0_is_not_a_subtitle_format', p0=ext or t_('load_subtitle.no_extension'),p1=', '.join(TEXT_FORMATS)))
    if encoding:                                   # v0.10.1 (EN1): the user's choice for an uncertain file
        text, enc, info = raw.decode(encoding), encoding, {"certain": True, "candidates": []}
    else:
        info = read_encoding(raw, hint=path)
        text, enc = info["text"], info["enc"]
    fmt, label = TEXT_FORMATS[ext]
    if fmt == "srt":
        blocks, problems = parse_srt_text_ex(text)
        strip_rtl_marks(blocks)                    # v0.10.1 (RT1)
        doc = SubDoc(path, "srt", "SRT", enc, blocks, problems=problems)
        doc.enc_certain, doc.enc_candidates, doc.raw_sha = info["certain"], info["candidates"], _sha(raw)
        return doc
    pysubs2 = _pysubs2()
    declared = fmt == "microdvd" and re.match(r"\s*\{1\}\{1\}\s*[\d.]+", text)
    if fmt == "microdvd" and fps is None and not declared:
        raise NeedsFrameRate(t_('load_subtitle.this_microdvd_file_has_no_frame'))
    try:
        # A declared frame rate ({1}{1}23.976) is read by pysubs2 itself; passing one would turn that line into text
        ssa = pysubs2.SSAFile.from_string(text, format_=fmt, fps=None if declared else fps)
    except Exception as e:
        raise SubtitleError(t_('load_subtitle.could_not_read_the_label_file', label=label, e=e)) from e
    if fmt == "microdvd":
        fps = getattr(ssa, "fps", None) or fps
    fmt = fmt or ssa.format or "srt"
    label = {"mpl2": "MPL2", "tmp": "TMP"}.get(fmt, label)
    doc = SubDoc(path, fmt, label, enc, strip_rtl_marks(_blocks_from_ssa(ssa)), ssa=ssa, fps=fps)
    doc.enc_certain, doc.enc_candidates, doc.raw_sha = info["certain"], info["candidates"], _sha(raw)
    return doc


def _sha(raw: bytes) -> str:
    import hashlib
    return hashlib.sha256(raw).hexdigest()


def output_extension(doc: SubDoc, output_format: str) -> str:
    if output_format == "srt" or doc is None:
        return ".srt"
    return doc.ext


def render_subtitle(doc: SubDoc, blocks: list, output_format: str = "same") -> str:
    """The text of the translated file. SRT sources (or 'always SRT' from an SRT source) use the app's own
    writer; other formats are rebuilt from the source file so styles, comments and drawings stay as they were."""
    if doc is None or doc.is_srt:
        return srt_text(blocks)
    pysubs2 = _pysubs2()
    ssa = _copy_ssa(doc.ssa)
    by_ev = {b["_ev"]: b for b in blocks if "_ev" in b}
    for i, ev in enumerate(ssa.events):
        b = by_ev.get(i)
        if b is not None:
            ev.text = "\\N".join(restore_rtl_lines(b))      # v0.10.1 (RT1)
            if b.get("_repaired") or b.get("_synced") or b.get("_qfixed") or doc.time_maps:
                ev.start, ev.end = timestamp_ms(b["timestamp"])
        elif doc.time_maps:              # v0.10.0 (S1): comments, drawings and signs move with the sync
            ev.start, ev.end = max(0, doc.retime(ev.start)), max(0, doc.retime(ev.end))
    for i in sorted(doc.removed_events | doc.sync_dropped, reverse=True):
        del ssa.events[i]
    notices = [b for b in blocks if b.get("_notice")]
    for b in notices:
        s, e = timestamp_ms(b["timestamp"])
        style = "Default" if "Default" in ssa.styles else (next(iter(ssa.styles), "Default"))
        ev = pysubs2.SSAEvent(start=s, end=e, text="\\N".join(b["text_lines"]), style=style)
        if b.get("_notice") == "end":
            ssa.events.append(ev)
        else:
            ssa.events.insert(0, ev)
    fmt = "srt" if output_format == "srt" else doc.fmt
    kwargs = {"fps": doc.fps} if fmt == "microdvd" else {}
    out = ssa.to_string(fmt, **kwargs)
    if fmt == "microdvd":   # pysubs2 < 1.9 writes the frame-rate line as {0}{0}, which it cannot read back
        out = re.sub(r"\A\{0\}\{0\}", "{1}{1}", out)
    return out


def _copy_ssa(ssa):
    import copy
    return copy.deepcopy(ssa)


# ═══════════════════════════════════════════════════════════════════════
# CONVERT / EXTRACT  (v0.10.1 · CV1)  —  pysubs2 writes, the app's readers + FFmpeg read more
# ═══════════════════════════════════════════════════════════════════════

WRITE_FORMATS = [   # pysubs2 id, label, extension (checked 2026-11-26: pysubs2 1.9 writes all of these)
    ("srt", "SRT (SubRip)", ".srt"), ("ass", "ASS (Advanced SubStation)", ".ass"), ("ssa", "SSA", ".ssa"),
    ("vtt", "WebVTT", ".vtt"), ("microdvd", "MicroDVD", ".sub"), ("mpl2", "MPL2", ".txt"), ("tmp", "TMP", ".txt"),
    ("ttml", "TTML", ".ttml"), ("json", "JSON (pysubs2)", ".json"),
]
CONVERT_EXTRA_EXTS = {".json": ("json", "JSON"), ".dfxp": ("ttml", "TTML (DFXP)"), ".xml": ("ttml", "TTML (XML)"),
                      ".sbv": ("sbv", "SBV (YouTube)")}
FFMPEG_READ_EXTS = {".lrc": "LRC", ".rt": "RealText", ".jss": "JACOsub", ".pjs": "PJS", ".aqt": "AQTitle",
                    ".scc": "SCC", ".stl": "Spruce STL", ".ssf": "SubViewer"}
_SIMPLE_TAGS = {"i", "i0", "i1", "b", "b0", "b1", "u", "u0", "u1", "s", "s0", "s1"}
_SIGN_RE = re.compile(r"\\(pos|move)\(")
_SBV_TIME_RE = re.compile(r"^\s*(\d+):(\d\d):(\d\d)\.(\d{1,3})\s*,\s*(\d+):(\d\d):(\d\d)\.(\d{1,3})\s*$")


def convert_input_exts() -> list:
    return list(TEXT_FORMATS) + list(CONVERT_EXTRA_EXTS) + list(FFMPEG_READ_EXTS)


def parse_sbv(text: str) -> list:
    """YouTube SBV: '0:00:01.000,0:00:03.500' then the text lines, blocks split by blank lines."""
    blocks = []
    for chunk in re.split(r"\n\s*\n", text.replace("\r\n", "\n").strip()):
        lines = chunk.split("\n")
        m = _SBV_TIME_RE.match(lines[0]) if lines else None
        if not m:
            continue
        g = [int(x) for x in m.groups()]
        s = ((g[0] * 60 + g[1]) * 60 + g[2]) * 1000 + int(str(m.group(4)).ljust(3, "0"))
        e = ((g[4] * 60 + g[5]) * 60 + g[6]) * 1000 + int(str(m.group(8)).ljust(3, "0"))
        blocks.append({"id": str(len(blocks) + 1), "timestamp": make_timestamp(s, e),
                       "text_lines": [l.strip() for l in lines[1:]] or [""]})
    return blocks


def sub_flavour(raw: bytes) -> str:
    """A .sub file is MicroDVD, SubViewer, MPSub or VobSub (pictures)."""
    if raw[:4] == b"\x00\x00\x01\xba":
        return "vobsub"
    head = raw[:4000].decode("latin-1", "replace")
    if re.search(r"^\s*\{\d+\}\{\d*\}", head, re.M):
        return "microdvd"
    if "[INFORMATION]" in head.upper() or re.search(r"^\d\d:\d\d:\d\d\.\d\d,\d\d:\d\d:\d\d\.\d\d", head, re.M):
        return "subviewer"
    if re.search(r"^\s*FORMAT\s*=", head, re.M | re.I):
        return "mpsub"
    return "microdvd"


def ffmpeg_to_srt(ff: dict, path: str, out_dir: Path, timeout: float = 60) -> str:
    """Turn a subtitle FFmpeg reads (LRC, SubViewer, SCC…) into an SRT in out_dir; MediaError when it cannot."""
    out = Path(out_dir) / (Path(path).stem + ".ffmpeg.srt")
    cmd = [ff["ffmpeg"], "-hide_banner", "-loglevel", "error", "-y", "-i", str(path), "-f", "srt", str(out)]
    rc, _o, err = srt_media.run(cmd, timeout=timeout)
    if rc != 0 or not out.exists() or out.stat().st_size == 0:
        raise SubtitleError(t_('ffmpeg_to_srt.ffmpeg_could_not_read_p0_p1', p0=Path(path).name, p1=(err or '').strip()[:200] or f'exit code {rc}'))
    return str(out)


def load_for_convert(path: str, ff: dict = None, tmp_dir: Path = None, fps: float = None) -> SubDoc:
    """Every input Convert accepts: the app's formats, plus JSON, DFXP/XML (TTML), SBV, and through FFmpeg LRC,
    SubViewer, SCC, Spruce STL, RealText, JACOsub, PJS, AQTitle (and .sub files that are SubViewer or MPSub).
    A file without a single subtitle block is an error (the X1 rule: no misleading empty output)."""
    doc = _load_for_convert(path, ff, tmp_dir, fps)
    if not doc.blocks:
        raise SubtitleError(t_('load_for_convert.no_subtitle_blocks_found_in_p0', p0=Path(path).name))
    return doc


def _load_for_convert(path: str, ff: dict = None, tmp_dir: Path = None, fps: float = None) -> SubDoc:
    p = Path(path)
    ext = p.suffix.lower()
    raw = p.read_bytes()
    via_ffmpeg = ext in FFMPEG_READ_EXTS
    if ext == ".sub":
        flav = sub_flavour(raw)
        if flav == "vobsub":
            raise SubtitleError(picture_subtitle_reason(str(p), raw) or t_('load_for_convert.vobsub_is_a_picture_subtitle'))
        via_ffmpeg = flav in ("subviewer", "mpsub")
    if ext == ".stl" and b"\x00" in raw[:1024]:
        raise SubtitleError(t_('load_for_convert.ebu_stl_binary_broadcast_format_is'))
    if via_ffmpeg:
        if not ff:
            raise SubtitleError(t_('load_for_convert.p0_is_read_through_ffmpeg_which', p0=FFMPEG_READ_EXTS.get(ext, t_('load_for_convert.this_format'))))
        tmp = Path(tmp_dir or tempfile.mkdtemp(prefix="srtstudio_conv_"))
        tmp.mkdir(parents=True, exist_ok=True)
        doc = load_subtitle(ffmpeg_to_srt(ff, str(p), tmp))
        doc.label = t_('load_for_convert.p0_via_ffmpeg', p0=FFMPEG_READ_EXTS.get(ext, 'SubViewer / MPSub'))
        doc.path = str(p)
        return doc
    if ext in CONVERT_EXTRA_EXTS:
        fmt, label = CONVERT_EXTRA_EXTS[ext]
        text, enc = decode_subtitle_bytes(raw)
        if fmt == "sbv":
            blocks = parse_sbv(text)
            if not blocks:
                raise SubtitleError(t_('load_for_convert.no_sbv_blocks_found'))
            doc = SubDoc(str(p), "srt", label, enc, blocks)
            return doc
        try:
            ssa = _pysubs2().SSAFile.from_string(text, format_=fmt)
        except Exception as e:
            raise SubtitleError(t_('load_subtitle.could_not_read_the_label_file', label=label, e=e)) from e
        return SubDoc(str(p), fmt, label, enc, _blocks_from_ssa(ssa), ssa=ssa)
    return load_subtitle(str(p), fps=fps)


def _lost_tags(text: str) -> list:
    """Override tags SRT-like formats cannot hold ({\\pos…}, {\\c…}, {\\fad…}, {\\k…}, {\\an8}…)."""
    out = []
    for block in re.findall(r"\{([^}]*)\}", text or ""):
        for tag in [t for t in block.split("\\") if t.strip()]:
            name = re.match(r"[a-zA-Z]+\d?", tag.strip())
            if name and name.group(0) not in _SIMPLE_TAGS:
                out.append("\\" + tag.strip())
    return out


def _keep_simple_tags(text: str) -> str:
    """Keep only {\\i1}, {\\b1}, {\\u1}, {\\s1} (and their 0 forms) in the override blocks; drop the rest."""
    def fix(m):
        kept = []
        for t in m.group(1).split("\\"):
            t = t.strip()
            name = re.match(r"[a-zA-Z]+\d?", t)
            if t and name and name.group(0) in _SIMPLE_TAGS:
                kept.append("\\" + t)
        return "{" + "".join(kept) + "}" if kept else ""
    return re.sub(r"\{([^}]*)\}", fix, text or "")


def convert_doc(doc: SubDoc, fmt: str, keep_basic: bool = True, leave_out_signs: bool = True,
                fps: float = None, blocks: list = None) -> tuple:
    """(text, changes) for doc in format fmt. changes: [(n, before, after, why)] for every line where something is
    dropped or changed, so nothing is lost silently (CV1). The doc itself is never changed. blocks: the blocks as they
    are now in the app (after a sync or a repair); the doc's own blocks when not given."""
    pysubs2 = _pysubs2()
    blocks = doc.blocks if blocks is None else blocks
    src_text = render_subtitle(doc, blocks, "same") if doc.ssa is not None else srt_text(blocks)
    if doc.ssa is not None:
        src_fps = doc.fps if doc.fmt == "microdvd" else None
        if doc.fmt == "microdvd":
            src_text = re.sub(r"\A\{1\}\{1\}[^\n]*\n", "", src_text)     # the frame-rate line, read via fps
        ssa = pysubs2.SSAFile.from_string(src_text, format_=doc.fmt, fps=src_fps or DEFAULT_FPS)
    else:
        ssa = pysubs2.SSAFile.from_string(src_text, format_="srt")
    rich = fmt in ("ass", "ssa", "json")
    changes, drop, n = [], [], 0
    for i, ev in enumerate(ssa.events):
        if ev.is_comment:
            if not rich:
                drop.append(i)
            continue
        before = ev.text
        drawing = bool(_ASS_DRAWING_RE.search(before or ""))
        if not drawing:
            n += 1          # numbered like the app's blocks (drawings are not blocks): the preview rows line up
        if rich:
            continue
        if drawing:
            changes.append((0, "(drawing)", "", t_('convert_doc.left_out_drawing')))
            drop.append(i)
            continue
        if leave_out_signs and _SIGN_RE.search(before):
            changes.append((n, ev.plaintext, "", t_('convert_doc.left_out_sign')))
            drop.append(i)
            continue
        lost = _lost_tags(before)
        if not keep_basic and (re.search(r"<[^>]+>", before) or re.search(r"\{[^}]*\}", before)):
            ev.text = ev.plaintext.replace("\n", "\\N")
            changes.append((n, before, ev.plaintext, t_('convert_doc.italic_bold_underline_removed_option')))
        elif lost:
            ev.text = _keep_simple_tags(before)
            changes.append((n, before, ev.plaintext, "dropped: " + " ".join(sorted(set(lost)))))
    for i in reversed(drop):
        del ssa.events[i]
    kwargs = {}
    if fmt == "microdvd":
        kwargs["fps"] = fps or doc.fps or DEFAULT_FPS
    out = ssa.to_string(fmt, **kwargs)
    if fmt == "microdvd":
        out = re.sub(r"\A\{0\}\{0\}", "{1}{1}", out)
    return out, changes


def converted_path(src: str, ext: str, out_dir: str = None) -> str:
    """Next to the source, same name, new extension; never the source itself (then '.converted' is added)."""
    p = Path(src)
    out = Path(out_dir or p.parent) / (p.stem + ext)
    if same_file(str(out), str(p)):
        out = out.with_name(p.stem + ".converted" + ext)
    return str(out)


def write_converted(text: str, out: str, fmt: str, choice: str, source_encoding: str) -> str:
    """Write a converted subtitle; returns a note when the encoding had to fall back (as for translations)."""
    enc, note = output_encoding_for(choice, source_encoding, text, fmt == "srt")
    if fmt != "srt" and enc == "utf-8-sig":
        enc = "utf-8"                     # a BOM only for SRT, as for synced copies
    write_subtitle_text(text, out, enc)
    return note


def extract_name(video: str, track: dict, ext: str, taken: set) -> str:
    """'<video>.<lang>[.forced|.sdh].<ext>' next to the video; a second track of the same name gets '.2'."""
    v = Path(video)
    tag = track_lang2(track) or f"track{track['n']}"
    if track.get("forced"):
        tag += ".forced"
    elif track.get("sdh"):
        tag += ".sdh"
    name, k = f"{v.stem}.{tag}{ext}", 2
    while name.lower() in taken:
        name, k = f"{v.stem}.{tag}.{k}{ext}", k + 1
    taken.add(name.lower())
    return str(v.with_name(name))


def output_encoding_for(choice: str, source_encoding: str, text: str, is_srt: bool) -> tuple:
    """(python encoding, note). choice: 'utf-8-sig' | 'utf-8' | 'same'. Falls back to UTF-8 with BOM when the
    source encoding cannot hold the translated text."""
    if choice == "utf-8":
        return "utf-8", ""
    if choice == "same":
        src = (source_encoding or "").lower().replace("+bom", "")
        if src.startswith("latin-1 ("):
            src = ""
        if src in ("utf-16", "utf-32"):
            return src, ""
        if src:
            try:
                text.encode(src)
                return src, ""
            except (UnicodeEncodeError, LookupError):
                return "utf-8-sig", (t_('output_encoding_for.the_translation_has_characters_that_source', source_encoding=source_encoding))
    return "utf-8-sig", ""


def write_subtitle_text(text: str, path: str, encoding: str = "utf-8-sig"):
    """Atomic write; the SRT writer already starts with a BOM character, so it is not doubled."""
    _atomic_write_text(Path(path), text.lstrip("\ufeff"), encoding=encoding)   # the codec writes any BOM


def backup_path_for(path) -> Path:
    """<name>.bak, or .bak2, .bak3\u2026 when older backups exist: an older backup is never replaced (Q1)."""
    src = Path(path)
    for k in range(1, 10_000):
        bak = src.with_name(src.name + (".bak" if k == 1 else f".bak{k}"))
        if not bak.exists():
            return bak
    raise OSError(t_('backup_path_for.too_many_backups_of_p0', p0=src.name))


def write_backup(path) -> Path:
    """Copy the file to its next free .bak name before it is overwritten. Returns the backup path."""
    bak = backup_path_for(path)
    bak.write_bytes(Path(path).read_bytes())
    return bak


# \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550
# SYNC  (v0.10.0 \u00b7 S1)  \u2014  the maths is in srt_sync.py; this applies it to a loaded subtitle
# \u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550\u2550

def sync_doc_blocks(doc, blocks: list, tmap) -> "srt_sync.SyncResult":
    """Retime the loaded blocks with tmap and record the map on the document, so the writer also moves ASS
    comments and drawings. Blocks that end before 0:00 are dropped (and their events removed); SRT blocks are
    then renumbered so the numbers stay 1, 2, 3\u2026"""
    res = srt_sync.apply_map(blocks, tmap)
    if doc is not None:
        doc.time_maps.append(tmap)
        if not doc.is_srt:
            doc.sync_dropped |= {blocks[i]["_ev"] for i in res.dropped if "_ev" in blocks[i]}
    if res.dropped and all(str(b.get("id", "")).isdigit() for b in res.blocks):
        res.blocks = [{**b, "id": str(k + 1)} for k, b in enumerate(res.blocks)]
    return res


def sync_status_text(doc) -> str:
    """'synced: +2.350 s' / 'synced: 25 \u2192 23.976 fps' / 'synced: 2 changes' for the SOURCE card; '' if not synced."""
    maps = getattr(doc, "time_maps", None) or []
    if not maps:
        return ""
    if all(m.is_linear for m in maps):
        ratio, off = 1.0, 0.0
        for m in maps:          # r·t + o, then mr·t + mo  →  (r·mr)·t + (o·mr + mo)
            _, mr, mo = m.segments[0]
            ratio, off = ratio * mr, off * mr + mo
        if abs(ratio - 1) < 1e-9:
            return f"synced: {srt_sync.fmt_offset(off)}"
        desc = srt_sync.describe_ratio(ratio)
        return f"synced: {desc}" if abs(off) < 0.5 else f"synced: {desc}, {srt_sync.fmt_offset(off)}"
    return f"synced: {maps[0].label}" if len(maps) == 1 else f"synced: {len(maps)} changes"


SYNC_METHODS = [   # (group, key, label, note, ready) — decision 24: Automatic first, Fine-tune last
    (t_('tables.automatic'), "auto_sub",   t_('tables.to_another_subtitle'), t_('tables.any_lang'),    True),
    (t_('tables.automatic'), "auto_video", t_('tables.to_the_video'),        t_('tables.track_audio'), True),     # v0.10.1 (SY1)
    (t_('tables.automatic'), "auto_track", t_('sync_verdict.track_in_a_video'),    t_('tables.mkv_mp4'),    True),
    (t_('tables.check'),     "check",      t_('overview.check_sync'),          t_('tables.status_only'),  True),
    (t_('tables.check'),     "folder",     t_('tables.check_a_folder'),     "report",       True),
    (t_('tables.fine_tune'), "shift",      t_('tables.shift'),               "offset",       True),
    (t_('tables.fine_tune'), "scale",      t_('convert_tab.frame_rate'),          "speed",        True),
    (t_('tables.fine_tune'), "two_point",  t_('tables.two_points'),          t_('tables.offset_speed'), True),
]
SYNC_METHOD_NAMES = {"shift": t_('tables.shift'), "scale": t_('convert_tab.frame_rate'), "two_point": t_('tables.two_points'),
                     "piecewise": t_('tables.piecewise'), "auto_sub": t_('tables.to_another_subtitle'), "auto_video": t_('tables.to_the_video')}
SYNC_FACTS = [("offset", t_('shift_panel.offset')), ("speed", t_('tables.speed')), ("cuts", t_('tables.cuts')), ("match", t_('tables.match_after')),
              ("unmatched", t_('tables.unmatched'))]
TIMELINE_SPAN_MS = 120_000


def reference_candidates(path) -> list:
    """Other subtitles of the same film next to this one: the same name once the language tag is removed
    (Movie.pt.srt for Movie.en.srt). Used as the reference for the check on load."""
    p = Path(path)
    base = strip_language_tag(p.stem).lower()
    try:
        files = sorted(p.parent.iterdir())
    except OSError:
        return []
    return [str(q) for q in files if q.is_file() and q.suffix.lower() in TEXT_FORMATS
            and not same_file(str(q), str(p)) and strip_language_tag(q.stem).lower() == base]


VIDEO_EXTS = (".mkv", ".mp4", ".m4v", ".avi", ".mov", ".webm", ".ts", ".m2ts", ".wmv", ".mpg", ".mpeg")


def video_candidates(path) -> list:
    """Videos next to a subtitle with the same name once the language tag is removed (Movie.mkv for
    Movie.en.srt), then any other video in the folder when there is exactly one."""
    p = Path(path)
    base = strip_language_tag(p.stem).lower()
    try:
        vids = [q for q in sorted(p.parent.iterdir()) if q.is_file() and q.suffix.lower() in VIDEO_EXTS]
    except OSError:
        return []
    same = [str(q) for q in vids if q.stem.lower() == base]
    return same or ([str(vids[0])] if len(vids) == 1 else [])


def audio_track_label(stream: dict, k: int) -> str:
    lang = language_name_ui(stream.get("language") or "") or (stream.get("language") or t_('track_display.no_language_tag'))
    ch = f", {stream['channels']} ch" if stream.get("channels") else ""
    title = f" — {stream['title']}" if stream.get("title") else ""
    return t_('audio_track_label.track_p0_lang_p1_ch_title', p0=k + 1, lang=lang, p1=stream.get('codec') or '?', ch=ch, title=title)


_LANG3 = {"eng": "en", "por": "pt", "spa": "es", "fre": "fr", "fra": "fr", "ger": "de", "deu": "de", "ita": "it",
          "jpn": "ja", "chi": "zh", "zho": "zh", "kor": "ko", "rus": "ru", "tha": "th", "ara": "ar", "heb": "he",
          "pol": "pl", "tur": "tr", "dut": "nl", "nld": "nl", "swe": "sv", "dan": "da", "nor": "no", "fin": "fi",
          "cze": "cs", "ces": "cs", "gre": "el", "ell": "el", "hun": "hu", "rum": "ro", "ron": "ro", "ukr": "uk",
          "vie": "vi", "ind": "id", "hin": "hi", "bul": "bg", "hrv": "hr", "srp": "sr", "slv": "sl", "slk": "sk",
          "slo": "sk", "est": "et", "lav": "lv", "lit": "lt", "may": "ms", "msa": "ms", "fil": "tl",
          "mac": "mk", "mkd": "mk", "nob": "nb", "nno": "nn", "ice": "is", "isl": "is", "cat": "ca", "baq": "eu",
          "eus": "eu", "glg": "gl", "per": "fa", "fas": "fa", "alb": "sq", "sqi": "sq", "bos": "bs", "geo": "ka",
          "kat": "ka", "arm": "hy", "hye": "hy", "ben": "bn", "tam": "ta", "tel": "te", "urd": "ur", "wel": "cy",
          "cym": "cy", "gle": "ga", "lat": "la", "bel": "be", "kaz": "kk", "aze": "az", "uzb": "uz", "mon": "mn",
          "khm": "km", "lao": "lo", "mya": "my", "bur": "my", "swa": "sw", "afr": "af", "amh": "am", "tgl": "tl",
          "mal": "ml", "kan": "kn", "mar": "mr", "guj": "gu", "pan": "pa", "nep": "ne", "sin": "si"}
# names of languages that are not in the app's translation list (subtitle tracks may be in any of them)
_LANG_EXTRA = {"bg": "Bulgarian", "hr": "Croatian", "sr": "Serbian", "sl": "Slovenian", "sk": "Slovak",
               "et": "Estonian", "lv": "Latvian", "lt": "Lithuanian", "ms": "Malay", "tl": "Filipino",
               "mk": "Macedonian", "no": "Norwegian", "nn": "Norwegian", "is": "Icelandic", "ca": "Catalan",
               "eu": "Basque", "gl": "Galician", "fa": "Persian", "sq": "Albanian", "bs": "Bosnian",
               "ka": "Georgian", "hy": "Armenian", "bn": "Bengali", "ta": "Tamil", "te": "Telugu", "ur": "Urdu",
               "cy": "Welsh", "ga": "Irish", "la": "Latin", "be": "Belarusian", "kk": "Kazakh", "az": "Azerbaijani",
               "uz": "Uzbek", "mn": "Mongolian", "km": "Khmer", "lo": "Lao", "my": "Burmese", "sw": "Swahili",
               "af": "Afrikaans", "am": "Amharic", "ml": "Malayalam", "kn": "Kannada", "mr": "Marathi",
               "gu": "Gujarati", "pa": "Punjabi", "ne": "Nepali", "si": "Sinhala"}


def default_audio_track(streams: list, lang_code: str) -> int:
    """Index (into the audio list) of the track in the subtitle's language, else the default one, else the first."""
    want = (lang_code or "").split("-")[0].lower()
    for k, st_ in enumerate(streams):
        if want and _LANG3.get(st_.get("language", ""), st_.get("language", "")[:2]) == want:
            return k
    for k, st_ in enumerate(streams):
        if st_.get("default"):
            return k
    return 0


def language_name(code: str) -> str:
    """'en' / 'eng' / 'en-US' → 'English'; '' when unknown."""
    c = (code or "").lower()
    c = _LANG3.get(c, c)
    for full, label in _LANG_LABEL.items():
        if full.lower() == c or full.split("-")[0].lower() == c:
            return label.split(" — ")[0].split(" (")[0]
    return _LANG_EXTRA.get(c.split("-")[0], "")


def lang_ui(code: str) -> str:
    """UI1: a translation language's name in the interface language — for the screen only. The prompts, the sync
    report's language for the model and everything sent out keep the English _LANG_LABEL / language_name()."""
    key = f"lang.{code}"
    return t_(key) if key in srt_i18n.EN else _LANG_LABEL.get(code, code)


UI_LANGUAGE_SETTINGS = ("auto", "en", "pt-BR", "es")     # v0.10.1 (UI1): config 'ui_language'


def ui_language_choices() -> list:
    """(setting, label) for Settings → General → Interface language. Each language is named in its own language."""
    win = srt_i18n.resolve_language(None)
    return [("auto", t_('settings.same_as_windows_name', name=srt_i18n.LANG_NAMES[win]))] + \
        [(code, srt_i18n.LANG_NAMES[code]) for code in ("en", "pt-BR", "es")]


def _sort_key(text: str) -> str:
    """Alphabetical order that ignores accents and case ('Árabe' sorts with 'A')."""
    import unicodedata
    return "".join(c for c in unicodedata.normalize("NFD", text) if not unicodedata.combining(c)).casefold()


def language_name_ui(code: str) -> str:
    """language_name() in the interface language (track lists, the left side, the Log)."""
    c = (code or "").lower()
    c = _LANG3.get(c, c)
    for full in _LANG_LABEL:
        if full.lower() == c or full.split("-")[0].lower() == c:
            return lang_ui(full).split(" — ")[0].split(" (")[0]
    base = c.split("-")[0]
    return t_(f"lang.{base}") if f"lang.{base}" in srt_i18n.EN else _LANG_EXTRA.get(base, "")


def track_lang2(track: dict) -> str:
    code = track.get("language") or ""
    return _LANG3.get(code, code[:2] if len(code) == 2 else "")


def target_track(tracks: list, target_code: str):
    """v0.10.2 (UX1): (track, exact) for a text track of the video in the target language, matched by the base
    code (a pt-BR target also matches a track tagged only 'por'); exact = the tag names the same region. Forced
    tracks are skipped; the track with the most lines wins. (None, False) when there is none."""
    want = (target_code or "").split("-")[0].lower()
    if not want:
        return None, False
    def base(t):               # 'por' (ISO 639-2) or a BCP 47 tag such as 'pt-BR'
        code = (t.get("language") or "").replace("_", "-")
        return track_lang2(t) or code.split("-")[0].lower()[:3] if "-" in code else track_lang2(t)
    hits = [t for t in tracks or [] if t.get("text") and t.get("file") and not t.get("forced")
            and base(t) == want]
    if not hits:
        return None, False
    best = max(hits, key=lambda t: t.get("lines", 0))
    tag = (best.get("language") or "").replace("_", "-").lower()
    return best, "-" in (target_code or "") and tag == target_code.lower()


def best_track(tracks: list, lang_code: str) -> int:
    """Position (in tracks) of the text track to preselect: the subtitle language first (not forced, not SDH, most
    lines), then the default track, then the first text track; -1 if there is none."""
    text = [k for k, t in enumerate(tracks) if t["text"]]
    if not text:
        return -1
    want = (lang_code or "").split("-")[0].lower()
    same = [k for k in text if want and track_lang2(tracks[k]) == want]
    if same:
        return max(same, key=lambda k: (not tracks[k]["forced"], not tracks[k]["sdh"], tracks[k].get("lines", 0)))
    dflt = [k for k in text if tracks[k]["default"] and not tracks[k]["forced"]]
    return dflt[0] if dflt else text[0]


def track_display(video: str, track: dict) -> str:
    lang = language_name_ui(track.get("language", "")) or track.get("language") or t_('track_display.no_language_tag')
    return t_('track_display.p0_track_p1_lang', p0=Path(video).name, p1=track['n'], lang=lang)


def pick_sync_track(tracks: list):
    """v0.10.1 (SY1): the video's text track to sync to: never a forced track (few lines, foreign dialogue only),
    then the one with the most lines (the default track wins a tie). None when there is no usable text track."""
    usable = [t for t in tracks if t.get("text") and t.get("file") and not t.get("forced") and t.get("lines", 0) > 0]
    if not usable:
        return None
    return max(usable, key=lambda t: (t.get("lines", 0), bool(t.get("default")), -t.get("n", 0)))


def track_virtual_path(video: str, track: dict) -> str:
    """Where the track 'lives' for naming: next to the video as Movie.en.srt (Movie.en.ass for ASS)."""
    v = Path(video)
    tag = track_lang2(track) or f"track{track['n']}"
    return str(v.with_name(f"{v.stem}.{tag}{track['ext'] or '.srt'}"))


def sync_check_chip(res, ref_name: str) -> tuple:
    """(chip text, chip kind) for the SOURCE card: '⚠ −1.0 s vs Movie.pt.srt' (how far off it is now)."""
    short = middle_ellipsis(ref_name, 26 if srt_i18n.language() == "en" else 18)   # UI1: longer link texts
    s = res.status
    if s == "in_sync":
        return t_('sync_check_chip.in_sync_with_short', short=short), "ok"
    if s == "cannot_tell":
        return t_('sync_check_chip.cannot_tell_vs_short', short=short), ""
    if s == "cut":
        return t_('sync_check_chip.different_cut_vs_short', short=short), "bad"
    if s == "uneven":
        return t_('sync_check_chip.uneven_vs_short', short=short), "warn"
    if s in ("drift", "offset_drift"):
        return f"⚠ {srt_sync.describe_ratio(res.ratio)} vs {short}", "warn"
    off = -res.offset_ms / 1000
    return t_('sync_check_chip.p0_p1_1f_s_vs_short', p0='+' if off > 0 else '−', p1=abs(off), short=short), "warn"


def folder_check_rows(reference_blocks, paths, progress=None, cancel=None) -> list:
    """Check a folder: every subtitle against one reference. [{file, status, text, res, error}]"""
    rows = []
    for k, path in enumerate(paths):
        if progress:
            progress(k, len(paths), Path(path).name)
        if cancel and cancel():
            raise srt_sync.Cancelled()
        try:
            doc = load_subtitle(path)
            res = srt_sync.match_blocks(reference_blocks, doc.blocks, cancel=cancel)
            note = "" if doc.enc_certain else t_('folder_check_rows.encoding_uncertain')       # v0.10.1 (EN1): never asks here
            rows.append({"file": path, "status": res.status, "text": res.status_text() + note, "res": res, "error": ""})
        except srt_sync.Cancelled:
            raise
        except Exception as e:      # one unreadable file must not stop the folder
            rows.append({"file": path, "status": "error", "text": str(e)[:120], "res": None, "error": str(e)})
    return rows


def folder_report_text(reference: str, rows: list) -> str:
    L = [t_('folder_report_text.srt_studio_sync_check_of_a'), "=" * 40, t_('folder_report_text.reference_reference', reference=reference),
         t_('folder_report_text.date_p0_app_title', p0=datetime.now().strftime('%Y-%m-%d %H:%M'), APP_TITLE=APP_TITLE), "",
         t_('folder_report_text.file_status_offset_speed_parts_confidence'),
         "|---|---|---|---|---|---|---|"]
    for r in rows:
        res = r["res"]
        if res is None:
            L.append(t_('folder_report_text.p0_cannot_read_p1', p0=Path(r['file']).name, p1=r['text']))
            continue
        L.append(f"| {Path(r['file']).name} | {res.status_text()} | {srt_sync.fmt_offset(res.offset_ms)} | "
                 f"{srt_sync.describe_ratio(res.ratio)} | {len(res.segments)} | {num(res.confidence, '.1%')} | "
                 f"{num(res.overlap_before, '.1%')} → {num(res.overlap_after, '.1%')} |")
    L += ["", t_('folder_report_text.offset_the_shift_that_fixes_the')]
    return "\n".join(L) + "\n"


# ═══════════════════════════════════════════════════════════════════════
# SOURCE CHECK & REPAIR  (v0.9.0 · R1)
# ═══════════════════════════════════════════════════════════════════════

_STRICT_TS_RE = re.compile(r"^\d\d:\d\d:\d\d,\d{3} --> \d\d:\d\d:\d\d,\d{3}$")
PROBLEM_LABELS = {
    "orphan_text":      t_('tables.text_without_a_timing_line'),
    "bad_timestamp":    t_('tables.timing_line_cannot_be_read'),
    "end_before_start": t_('tables.ends_before_it_starts'),
    "zero_duration":    t_('tables.zero_duration'),
    "overlap":          t_('tables.overlaps_the_next_block'),
    "out_of_order":     t_('tables.out_of_time_order'),
    "bad_number":       t_('tables.block_number_missing_repeated_or_out'),
    "odd_format":       t_('tables.timing_written_in_a_non_standard'),
    "ad_line":          t_('tables.advertising_or_credit_line'),
}
PROBLEM_SHORT = {   # v0.10.1 (LY1): singular, plural — for counts such as "2 ad lines, 1 overlap"
    "orphan_text": (t_('tables.text_without_timing'), t_('tables.texts_without_timing')),
    "bad_timestamp": (t_('tables.unreadable_timing'), t_('tables.unreadable_timings')),
    "end_before_start": (t_('tables.end_before_start'), t_('tables.ends_before_start')),
    "zero_duration": (t_('tables.zero_duration_2'), t_('tables.zero_durations')),
    "overlap": ("overlap", "overlaps"),
    "out_of_order": (t_('tables.block_out_of_order'), t_('tables.blocks_out_of_order')),
    "bad_number": (t_('tables.numbering_problem'), t_('tables.numbering_problems')),
    "odd_format": (t_('tables.odd_timing_format'), t_('tables.odd_timing_formats')),
    "ad_line": (t_('tables.ad_line'), t_('tables.ad_lines')),
}


def problem_summary(problems: list) -> str:
    """'2 ad lines, 1 overlap' (kinds in the order first found)."""
    kinds = {}
    for p in problems:
        kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
    out = []
    for k, n in kinds.items():
        one, many = PROBLEM_SHORT.get(k, (k.replace("_", " "), k.replace("_", " ")))
        out.append(f"{n} {one if n == 1 else many}")
    return ", ".join(out)
AD_PATTERNS = [
    r"opensubtitles", r"\baddic7ed\b", r"\bpodnapisi\b", r"\bsubscene\b", r"\byifysubtitles\b",
    r"\bexplosiveskull\b", r"\bsubdl\b",
    r"advertise your product", r"support us and become vip", r"(?:^|\s)www\.[\w-]+\.\w{2,}",
    r"https?://",
    r"\bsubtitles?\s+(?:by|downloaded|ripped|synced|corrected|edited|provided|created)\b",
    r"\bsync(?:ed|hronized)?\s*(?:and|&)\s*correct", r"\bcorrected by\b", r"\bripped by\b",
    r"\bsubtitulad[oa]s?\s+por\b", r"\btraducci[oó]n(?:\s+y\s+sincronizaci[oó]n)?\s+(?:por|de)\b",
    r"\blegendas?\s+(?:por|by|feitas|sincronizadas)\b", r"^\s*tradu[cç][aã]o\s*:", r"\bsincroniza[cç][aã]o\s*:",
    r"\bsous-titres?\s+(?:par|réalisés)\b", r"\buntertitel\s+(?:von|by)\b", r"\bsottotitoli\s+(?:a cura|di|by)\b",
]
_AD_STRONG = re.compile("|".join(AD_PATTERNS[:11]), re.I)     # sites and URLs: anywhere in the film
_AD_CREDIT = re.compile("|".join(AD_PATTERNS[11:]), re.I)     # credit phrases: near the start or the end only
AD_EDGE_MS = (5 * 60_000, 10 * 60_000)                         # first 5 min, last 10 min


def parse_srt_text_ex(content: str) -> tuple:
    """(blocks, problems). Text without a timing line is attached to the previous block (never dropped)
    and reported as 'orphan_text'."""
    blocks, problems = [], []
    content = content.replace("\r\n", "\n").replace("\r", "\n").lstrip("\ufeff")
    chunks, cur, cur_start = [], [], 0          # blank (or whitespace-only) lines separate blocks
    for no, raw_line in enumerate(content.split("\n"), 1):
        if raw_line.strip():
            if not cur:
                cur_start = no
            cur.append(raw_line.strip())
        elif cur:
            chunks.append((cur_start, cur))
            cur = []
    if cur:
        chunks.append((cur_start, cur))
    for start_line, lines in chunks:
        if len(lines) >= 2 and "-->" in lines[1]:
            blocks.append({"id": lines[0], "timestamp": lines[1], "text_lines": list(lines[2:])})
        elif len(lines) >= 1 and "-->" in lines[0]:
            # Missing index line: synthesise one so structure stays valid
            blocks.append({"id": str(len(blocks) + 1), "timestamp": lines[0], "text_lines": lines[1:],
                           "_no_number": True})
        elif blocks:
            blocks[-1]["text_lines"].extend(lines)
            problems.append({"kind": "orphan_text", "block": len(blocks) - 1, "line": start_line,
                             "detail": t_('parse_srt_text_ex.line_start_line_p0_added_to', start_line=start_line, p0=' / '.join(lines)[:60], p1=blocks[-1]['id'])})
        else:
            problems.append({"kind": "orphan_text", "block": None, "line": start_line,
                             "detail": t_('parse_srt_text_ex.line_start_line_text_before_the', start_line=start_line, p0=' / '.join(lines)[:60])})
    return blocks, problems


def is_ad_block(block: dict, start_ms: int, film_end_ms: int, extra_patterns=()) -> bool:
    text = " ".join(block.get("text_lines", []))
    if not text.strip() or len(block.get("text_lines", [])) > 4:
        return False
    if _AD_STRONG.search(text):
        return True
    for p in extra_patterns:
        try:
            if p.strip() and re.search(p, text, re.I):
                return True
        except re.error:
            if p.strip().lower() in text.lower():
                return True
    near_edge = start_ms <= AD_EDGE_MS[0] or start_ms >= film_end_ms - AD_EDGE_MS[1]
    return near_edge and bool(_AD_CREDIT.search(text))


def check_subtitle(doc_or_blocks, extra_ad_patterns=(), is_srt=True, parse_problems=()) -> list:
    """Problems in the loaded source: [{'kind','block','detail'}]. Non-SRT formats (ASS…) are checked for
    ad lines and impossible durations only: their events may overlap and are not sorted by design."""
    blocks = doc_or_blocks.blocks if isinstance(doc_or_blocks, SubDoc) else doc_or_blocks
    problems = [dict(p) for p in parse_problems]
    times = []
    for b in blocks:
        m = _TS_RE.search(b["timestamp"])
        times.append(timestamp_ms(b["timestamp"]) if m else None)
    film_end = max((t[1] for t in times if t), default=0)
    seen_ids, prev_num = set(), 0
    for i, b in enumerate(blocks):
        t = times[i]
        if t is None:
            problems.append({"kind": "bad_timestamp", "block": i, "detail": f"\u201c{b['timestamp'][:60]}\u201d"})
            continue
        s, e = t
        if is_ad_block(b, s, film_end, extra_ad_patterns):
            problems.append({"kind": "ad_line", "block": i, "detail": " / ".join(b["text_lines"])[:80]})
        if e < s:
            problems.append({"kind": "end_before_start", "block": i, "detail": b["timestamp"]})
        elif e == s:
            problems.append({"kind": "zero_duration", "block": i, "detail": b["timestamp"]})
        if not is_srt:
            continue
        if not _STRICT_TS_RE.match(b["timestamp"].strip()):
            problems.append({"kind": "odd_format", "block": i, "detail": b["timestamp"]})
        num = b["id"].strip()
        if b.get("_no_number") or not num.isdigit():
            problems.append({"kind": "bad_number", "block": i, "detail": t_('check_subtitle.number_num', num=num)})
        else:
            n = int(num)
            if n in seen_ids:
                problems.append({"kind": "bad_number", "block": i, "detail": f"number {n} repeated"})
            elif n != prev_num + 1:
                problems.append({"kind": "bad_number", "block": i,
                                 "detail": (t_('check_subtitle.numbering_starts_at_n_not_1', n=n) if prev_num == 0
                                            else f"number {n} follows {prev_num}")})
            seen_ids.add(n)
            prev_num = n
        j = i + 1
        while j < len(blocks) and times[j] is None:
            j += 1
        if j < len(blocks):
            ns, _ = times[j]
            if ns < s:
                problems.append({"kind": "out_of_order", "block": j,
                                 "detail": t_('check_subtitle.block_p0_starts_before_block_p1', p0=blocks[j]['id'], p1=b['id'])})
            elif e - ns > 100:
                problems.append({"kind": "overlap", "block": i,
                                 "detail": t_('check_subtitle.p0_ms_into_block_p1', p0=e - ns, p1=blocks[j]['id'])})
    return problems


def repair_blocks(blocks: list, problems: list, remove_ads: bool = True, is_srt: bool = True) -> tuple:
    """(repaired_blocks, log_lines, removed_indexes). In memory only; the source file is not touched.
    SRT: drop ad blocks (optional), sort by start, renumber, standard timing, fix end<=start, trim overlaps.
    Other formats: drop ad lines and fix impossible durations only (no sorting, overlaps are allowed).
    Blocks whose timing cannot be read are kept exactly as they are."""
    log, removed = [], []
    ad_idx = {p["block"] for p in problems if p["kind"] == "ad_line"} if remove_ads else set()
    work = []
    for i, b in enumerate(blocks):
        if i in ad_idx:
            removed.append(i)
            log.append(t_('repair_blocks.removed_ad_credit_line_p0', p0=' / '.join(b['text_lines'])[:70]))
            continue
        nb = {**b, "text_lines": list(b["text_lines"])}
        nb.pop("_no_number", None)
        work.append((i, nb))
    if is_srt:
        def key(item):
            i, b = item
            return timestamp_ms(b["timestamp"])[0] if _TS_RE.search(b["timestamp"]) else None
        last, keyed = 0, []
        for item in work:                 # unreadable timings keep their place after the previous block
            k = key(item)
            last = k if k is not None else last
            keyed.append((last, item[0], item))
        ordered = [it for _, _, it in sorted(keyed, key=lambda x: (x[0], x[1]))]
        if [i for i, _ in ordered] != [i for i, _ in work]:
            log.append(t_('repair_blocks.blocks_sorted_by_start_time'))
        work = ordered
    out = [b for _, b in work]
    for k, b in enumerate(out):
        if not _TS_RE.search(b["timestamp"]):
            continue
        s, e = timestamp_ms(b["timestamp"])
        nxt = next((timestamp_ms(x["timestamp"])[0] for x in out[k + 1:] if _TS_RE.search(x["timestamp"])), None)
        if e <= s:
            e2 = s + 1000
            if nxt is not None and nxt > s:
                e2 = min(e2, nxt - 1)
            log.append(t_('repair_blocks.block_p0_end_set_to_p1', p0=b['id'], p1=ms_to_srt_time(e2), p2=ms_to_srt_time(e)))
            e = e2
        if is_srt and nxt is not None and e - nxt > 100 and nxt > s:
            log.append(t_('repair_blocks.block_p0_overlap_of_p1_ms', p0=b['id'], p1=e - nxt))
            e = nxt - 1
        new_ts = make_timestamp(s, e)
        if is_srt and new_ts != b["timestamp"].strip():
            if timestamp_ms(b["timestamp"]) == (s, e):
                log.append(t_('repair_blocks.block_p0_timing_rewritten_in_the', p0=b['id']))
            b["timestamp"] = new_ts
            b["_repaired"] = True
        elif not is_srt and (s, e) != timestamp_ms(b["timestamp"]):
            b["timestamp"] = new_ts
            b["_repaired"] = True
    if is_srt:
        renum = sum(1 for k, b in enumerate(out) if b["id"].strip() != str(k + 1))
        for k, b in enumerate(out):
            b["id"] = str(k + 1)
        if renum:
            log.append(t_('repair_blocks.renum_block_number_s_corrected_1', renum=renum, p0=len(out)))
    return out, log, removed


# ═══════════════════════════════════════════════════════════════════════
# "TRANSLATED BY AI" NOTICE  (v0.9.0 · N1)
# ═══════════════════════════════════════════════════════════════════════

NOTICE_TEXTS = {
    "en": "Subtitles translated by AI ({model})",
    "pt": "Legendas traduzidas por IA ({model})",
    "es": "Subtítulos traducidos por IA ({model})",
    "fr": "Sous-titres traduits par IA ({model})",
    "de": "Untertitel von KI übersetzt ({model})",
    "it": "Sottotitoli tradotti con IA ({model})",
    "nl": "Ondertiteling vertaald door AI ({model})",
    "sv": "Undertexter översatta av AI ({model})",
    "nb": "Undertekster oversatt av KI ({model})",
    "da": "Undertekster oversat af AI ({model})",
    "fi": "Tekstitys käännetty tekoälyllä ({model})",
    "pl": "Napisy przetłumaczone przez AI ({model})",
    "cs": "Titulky přeložila AI ({model})",
    "hu": "A feliratot MI fordította ({model})",
    "ro": "Subtitrare tradusă de IA ({model})",
    "tr": "Altyazılar yapay zekâ ile çevrildi ({model})",
    "el": "Υπότιτλοι μεταφρασμένοι από ΤΝ ({model})",
    "ru": "Субтитры переведены ИИ ({model})",
    "uk": "Субтитри перекладено ШІ ({model})",
    "he": "כתוביות תורגמו בבינה מלאכותית ({model})",
    "ar": "ترجمة الحوار بالذكاء الاصطناعي ({model})",
    "hi": "उपशीर्षक का अनुवाद एआई द्वारा ({model})",
    "th": "คำบรรยายแปลโดย AI ({model})",
    "vi": "Phụ đề được dịch bởi AI ({model})",
    "id": "Subtitle diterjemahkan oleh AI ({model})",
    "ja": "AIによる翻訳字幕（{model}）",
    "ko": "AI 번역 자막 ({model})",
    "zh-CN": "字幕由AI翻译（{model}）",
    "zh-TW": "字幕由AI翻譯（{model}）",
}
NOTICE_START_MS = 500
NOTICE_MIN_GAP_MS = 1500
NOTICE_CLEARANCE_MS = 200


def notice_text_for(target_code: str, model_label: str, custom: str = "") -> str:
    if custom.strip():
        return custom.strip().replace("{model}", model_label)
    t = NOTICE_TEXTS.get(target_code) or NOTICE_TEXTS.get(target_code.split("-")[0].lower()) or NOTICE_TEXTS["en"]
    return t.format(model=model_label)


def _notice_prefixes(custom: str = "") -> list:
    out = [t.split("{model}")[0].rstrip(" (（") for t in NOTICE_TEXTS.values()]
    if custom.strip():
        out.append(custom.split("{model}")[0].strip())
    return [p for p in out if p]


def has_ai_notice(blocks: list, custom: str = "") -> bool:
    prefixes = _notice_prefixes(custom)
    for b in blocks[:1] + blocks[-1:]:
        text = " ".join(b["text_lines"]).strip()
        if any(text.startswith(p) for p in prefixes):
            return True
    return False


def add_ai_notice(blocks: list, text: str, seconds: float = 4, custom: str = "") -> tuple:
    """(new_blocks, where): where = 'start' | 'end' | None (already present or empty input). Renumbers 1..N+1.
    The notice ends at least 200 ms before the first dialogue; with less than 1.5 s of room it goes at the end."""
    if not blocks or has_ai_notice(blocks, custom):
        return blocks, None
    dur = int(seconds * 1000)
    starts = [timestamp_ms(b["timestamp"]) for b in blocks if _TS_RE.search(b["timestamp"])]
    first = min((s for s, _ in starts), default=0)
    last_end = max((e for _, e in starts), default=0)
    room = first - NOTICE_CLEARANCE_MS - NOTICE_START_MS
    if first >= NOTICE_MIN_GAP_MS and room >= 800:
        end = NOTICE_START_MS + min(dur, room)
        notice = {"id": "0", "timestamp": make_timestamp(NOTICE_START_MS, end), "text_lines": [text],
                  "_notice": "start"}
        out, where = [notice] + [dict(b) for b in blocks], "start"
    else:
        s = last_end + 1000
        notice = {"id": "0", "timestamp": make_timestamp(s, s + dur), "text_lines": [text], "_notice": "end"}
        out, where = [dict(b) for b in blocks] + [notice], "end"
    for k, b in enumerate(out):
        b["id"] = str(k + 1)
    return out, where


# ═══════════════════════════════════════════════════════════════════════
# SMALL HELPERS  (v0.9.0 · M1)
# ═══════════════════════════════════════════════════════════════════════

RECENT_LIMIT = 8
COST_HISTORY_LIMIT = 50


def push_recent(recent: list, path: str, limit: int = RECENT_LIMIT) -> list:
    """Newest first, no duplicates (same file in another spelling counts as the same), at most `limit`."""
    out = [path] + [p for p in (recent or []) if not same_file(p, path)]
    return out[:limit]


def prune_recent(recent: list) -> list:
    return [p for p in (recent or []) if p and Path(p).exists()]


def middle_ellipsis(text: str, max_chars: int) -> str:
    """'Don't Let Go (2019) […] Horror].en.srt': keeps the start and the end (language tag, extension)."""
    if len(text) <= max_chars or max_chars < 8:
        return text
    keep = max_chars - 1
    tail = max(keep // 2, min(18, keep - 4))
    head = keep - tail
    return text[:head].rstrip() + "…" + text[-tail:].lstrip()


def pick_sample(blocks: list, n: int = 20, where: str = "middle") -> int:
    """Start index of the sample. 'start' = 0. 'middle' = the n consecutive blocks with the most words per
    minute after the first 10 % of the film (opening credits and music are usually at the start)."""
    if where != "middle" or len(blocks) <= n:
        return 0
    words = [len(re.findall(r"[^\W\d_]{2,}", " ".join(b["text_lines"]))) for b in blocks]
    times = [timestamp_ms(b["timestamp"]) for b in blocks]
    lo = max(0, len(blocks) // 10)
    best_i, best = lo, -1.0
    total = sum(words[lo:lo + n])
    for i in range(lo, len(blocks) - n + 1):
        if i > lo:
            total += words[i + n - 1] - words[i - 1]
        span = max(1, times[i + n - 1][1] - times[i][0])
        score = total / (span / 60000) if span > 1 else 0
        if score > best:
            best, best_i = score, i
    return best_i


def estimate_vs_actual(est: dict, usage, cost) -> str:
    """'Estimate ~$0.0186 · actual $0.0281 (+51 %) · in 29,810 → 82,260 · out 27,087 → 39,420'."""
    if not est or est.get("total_cost") is None or cost is None:
        return ""
    e = est["total_cost"]
    diff = f" ({(cost - e) / e * 100:+.0f} %)" if e else ""
    real_in = usage.input + usage.cache_read + usage.cache_write
    return (t_('estimate_vs_actual.estimate_p0_actual_p1_diff_input', p0=format_usd(e), p1=format_usd(cost), diff=diff, p2=est.get('input_tokens', 0), real_in=real_in, p3=est.get('output_tokens', 0), p4=usage.output))


def cost_history_entry(model_id: str, n_blocks: int, est: dict, usage, cost) -> dict:
    return {"date": datetime.now().strftime("%Y-%m-%d %H:%M"), "model": model_id, "blocks": n_blocks,
            "est_in": int((est or {}).get("input_tokens") or 0), "est_out": int((est or {}).get("output_tokens") or 0),
            "est_cost": (est or {}).get("total_cost"),
            "in": usage.input + usage.cache_read + usage.cache_write, "out": usage.output, "cost": cost}


def push_cost_history(history: list, entry: dict, limit: int = COST_HISTORY_LIMIT) -> list:
    return ((history or []) + [entry])[-limit:]


# ═══════════════════════════════════════════════════════════════════════
# LANGUAGE DETECTION & BATCH SIZE
# ═══════════════════════════════════════════════════════════════════════

_SCRIPTS = [   # (name, letters of the script)
    ("kana", r"[\u3040-\u30ff]"), ("hangul", r"[\uac00-\ud7af\u1100-\u11ff]"), ("han", r"[\u4e00-\u9fff]"),
    ("thai", r"[\u0e00-\u0e7f]"), ("hebrew", r"[\u0590-\u05ff]"), ("arabic", r"[\u0600-\u06ff]"),
    ("devanagari", r"[\u0900-\u097f]"), ("greek", r"[\u0370-\u03ff]"), ("cyrillic", r"[\u0400-\u04ff]"),
]
_SCRIPT_LANG = {"hangul": "ko-KR", "thai": "th-TH", "hebrew": "he-IL", "arabic": "ar-AR",
                "devanagari": "hi-IN", "greek": "el-GR"}
_TRAD_CHARS = set("這們個來說時會為還麼對見點後發開關國過話學們嗎聽讓謝")
_SIMP_CHARS = set("这们个来说时会为还么对见点后发开关国过话学吗听让谢")
# Words that are common in one Latin-script language and rare in the others (shared words left out).
_LATIN_WORDS = [
    ("en-US", "the and is are you have what this that with not but they was will would could how who where when why"),
    ("pt-BR", "não nao você voce está uma isso ele ela tem são sao muito então entao também fazer quando obrigado agora"),
    ("es-ES", "los las pero más muy usted tiene son puede hacer cuando gracias ahora estoy eso aquí"),
    ("fr-FR", "les des une est pas pour dans avec qui sur sont mais plus tout peut cette aussi faire comme je vous"),
    ("de-DE", "und der die das ist nicht ein eine ich sie wir auf mit den von hat für sind auch aber oder wenn"),
    ("it-IT", "che non una per sono come più questo anche della quello hanno essere fare tutto cosa"),
    ("nl-NL", "het een niet dat wat zijn voor maar hij zij ook naar weet goed hier"),
    ("sv-SE", "och att är jag inte vad hur varför mig dig det som har på kan"),
    ("nb-NO", "hva meg deg seg noe kanskje ikke jeg det er og har ikkje"),
    ("da-DK", "hvad mig dig sig noget måske ikke jeg det er og har"),
    ("fi-FI", "ja on ei se että mitä minä sinä tämä kun niin mutta hän olen"),
    ("pl-PL", "nie się że to jest jak co tak ale już mnie czy jestem"),
    ("cs-CZ", "je se že na co jak ale tak jsem není už mi to"),
    ("hu-HU", "és az hogy nem egy is van mit ez meg csak"),
    ("ro-RO", "și nu este că în pe ce cu un mai sunt"),
    ("tr-TR", "ve bir bu ne için değil ben sen ama çok var mı"),
    ("id-ID", "yang dan tidak ini itu saya kamu apa dengan untuk ada aku"),
    ("vi-VN", "và không là của tôi có một này được anh em"),
]
_LATIN_RE = [(code, re.compile(r"(?<!\w)(?:" + "|".join(map(re.escape, words.split())) + r")(?!\w)"))
             for code, words in _LATIN_WORDS]


def detect_language(blocks: list) -> str:
    """Language code of the subtitle, or "" when it cannot be told (the user then picks).
    First by script (Thai, Cyrillic, Greek, Hebrew, Arabic, Devanagari, Hangul, Kana, Han), then by common
    words for Latin-script languages. Never a confident wrong guess."""
    sample = " ".join(" ".join(b["text_lines"]) for b in blocks[:200]).lower()
    sample = _TAG_RE.sub(" ", sample)
    letters = len(re.findall(r"[^\W\d_]", sample))
    if not letters:
        return ""
    counts = {name: len(re.findall(rx, sample)) for name, rx in _SCRIPTS}
    cjk = counts["kana"] + counts["han"]
    if counts["kana"] >= 10 and counts["kana"] >= 0.1 * cjk:
        return "ja-JP"
    name, n = max(counts.items(), key=lambda kv: kv[1])
    if n >= 20 and n >= 0.3 * letters:
        if name == "han":
            trad = sum(1 for ch in sample if ch in _TRAD_CHARS)
            simp = sum(1 for ch in sample if ch in _SIMP_CHARS)
            return "zh-TW" if trad > simp else "zh-CN"
        if name == "cyrillic":
            return "uk-UA" if len(re.findall(r"[іїєґ]", sample)) >= 5 else "ru-RU"
        if name in _SCRIPT_LANG:
            return _SCRIPT_LANG[name]
    scores = sorted(((len(rx.findall(sample)), code) for code, rx in _LATIN_RE), reverse=True)
    (best, code), (second, _) = scores[0], scores[1]
    if best >= 8 and best >= 1.25 * second:
        return code
    return ""


def suggest_batch_size(blocks: list) -> int:
    if not blocks:
        return 25
    avg = sum(len(" ".join(b["text_lines"])) for b in blocks) / len(blocks)
    if avg < 50:
        return 40
    if avg < 120:
        return 25
    return 15


# ═══════════════════════════════════════════════════════════════════════
# OUTPUT NAMING  —  strip the source language tag (Movie.en.srt → Movie)
# ═══════════════════════════════════════════════════════════════════════

_LANG_TAG_WORDS = {
    "en", "eng", "english", "es", "spa", "spanish", "pt", "por", "ptbr", "portuguese",
    "fr", "fra", "fre", "french", "de", "ger", "deu", "german", "it", "ita", "italian",
    "ja", "jpn", "japanese", "ko", "kor", "korean", "zh", "chi", "zho", "chinese",
    "ar", "ara", "arabic", "ru", "rus", "nl", "dut", "sv", "swe", "no", "nor", "da", "dan",
    "fi", "fin", "pl", "pol", "tr", "tur", "hi", "hin", "cs", "hu", "el", "he", "th", "vi",
    "sdh", "cc", "forced", "hi", "uk", "ukr", "ro", "ron", "rum", "id", "ind", "vie", "heb", "tha", "gre", "ell",
    "hun", "ces", "cze", "nob", "nno", "nb", "swe", "fin", "pob", "pb", "esp", "lat", "latam", "chs", "cht",
}
_LANG_TAG_RE = re.compile(r"\.([A-Za-z]{2,10})(?:[-_]([A-Za-z]{2,4}))?$")


def strip_language_tag(stem: str) -> str:
    """'Movie.en' → 'Movie'; 'Movie.en-US.sdh' → 'Movie'; 'Movie.2023' unchanged."""
    changed = True
    while changed:
        changed = False
        m = _LANG_TAG_RE.search(stem)
        if m and m.group(1).lower() in _LANG_TAG_WORDS:
            stem = stem[:m.start()]
            changed = True
    return stem


def default_output_name(input_path: str, target_code: str, ext: str = ".srt") -> str:
    return f"{strip_language_tag(Path(input_path).stem)}.{target_code}{ext}"


# ═══════════════════════════════════════════════════════════════════════
# SUBTITLE STATISTICS  (v0.10.1 · LY1)  —  the "At a glance" numbers of the left column
# ═══════════════════════════════════════════════════════════════════════

STATS_FAST_CPS = 20.0          # a block above this many characters per second is counted as "too fast"
STATS_SHORT_GAP_MS = 100       # a gap between 0 and this is counted as "short"
_SOUND_LABEL_RE = re.compile(r"[\[(][^\[\]()]{1,40}[\])]|♪|♫")
_ITALIC_RE = re.compile(r"<i>|\{\\i1\}", re.I)
_SPEAKER_RE = re.compile(r"^\s*(?:<[^>]+>|\{[^}]*\})*\s*[-–—]\s*\S")


def visible_text(line: str) -> str:
    """A subtitle line without <i>…</i> and {\\an8}-style tags."""
    return _TAG_RE.sub("", line)


def subtitle_stats(blocks: list, fast_cps: float = STATS_FAST_CPS) -> dict:
    """Plain counts for one subtitle (never changes the blocks). Reading speed is characters per second of the
    visible text (spaces count, line breaks do not); the full reading-speed check with profiles is RS1 (v0.10.2)."""
    out = {"blocks": len(blocks), "length_ms": 0, "words": 0, "avg_cps": 0.0, "too_fast": 0, "longest_line": 0,
           "overlaps": 0, "short_gaps": 0, "italic": 0, "sound_labels": 0, "speakers": 0}
    timed, chars_total, dur_total = [], 0, 0
    for b in blocks:
        lines = [visible_text(l) for l in b.get("text_lines") or []]
        text = "".join(l.strip() for l in lines)
        out["words"] += sum(len(l.split()) for l in lines)
        out["longest_line"] = max([out["longest_line"]] + [len(l.strip()) for l in lines])
        raw = "\n".join(b.get("text_lines") or [])
        out["italic"] += bool(_ITALIC_RE.search(raw))
        out["sound_labels"] += bool(_SOUND_LABEL_RE.search(raw))
        out["speakers"] += any(_SPEAKER_RE.match(l) for l in (b.get("text_lines") or []))
        s, e = timestamp_ms(b.get("timestamp", ""))
        if e <= 0 and s <= 0:
            continue
        timed.append((s, e))
        dur = e - s
        if dur > 0 and text:
            chars_total += len(text)
            dur_total += dur
            if len(text) * 1000 / dur > fast_cps:
                out["too_fast"] += 1
    if timed:
        out["length_ms"] = max(e for _, e in timed) - min(s for s, _ in timed)
        timed.sort()
        for (s0, e0), (s1, _) in zip(timed, timed[1:]):
            if s1 < e0:
                out["overlaps"] += 1
            elif s1 - e0 < STATS_SHORT_GAP_MS:
                out["short_gaps"] += 1
    if dur_total:
        out["avg_cps"] = round(chars_total * 1000 / dur_total, 1)
    return out


def to_quality_blocks(blocks: list, lines_for=None) -> list:
    """v0.10.2 (RS1): the app's blocks as srt_quality blocks {start, end, lines} (+ _resplit / _refused).
    lines_for(i) gives other lines for block i (the translation), else the block's own text."""
    out = []
    for i, b in enumerate(blocks):
        s, e = timestamp_ms(b.get("timestamp", ""))
        lines = lines_for(i) if lines_for else None
        d = {"start": s, "end": e, "lines": list(b.get("text_lines") or [] if lines is None else lines)}
        for k in ("_resplit", "_refused"):
            if b.get(k):
                d[k] = True
        out.append(d)
    return out


def reading_summary(rep, profile, source_rep=None) -> str:
    """v0.10.2 (RS1): '37 blocks too fast to read (limit 17 cps); 21 already in the source'."""
    n = sum(1 for f in rep.flags if f.kind == "too_fast")
    lim = t_('rs1.limit_wpm', wpm=int(profile.wpm)) if profile.wpm else t_('rs1.limit_cps', cps=profile.cps)
    s = t_('rs1.n_too_fast', n=n, limit=lim)
    if source_rep is not None:
        s += t_('rs1.already_in_source', n=sum(1 for f in source_rep.flags if f.kind == "too_fast"))
    return s


STAT_TILES = (   # key, label, tooltip — the AT A GLANCE tiles of the left column (LY1)
    ("length", t_('tables.length_first_last'), t_('tables.from_the_start_of_the_first')),
    ("words", t_('tables.words'), t_('tables.words_in_the_visible_text_tags')),
    ("avg_cps", t_('tables.reading_speed_avg'), t_('tables.characters_per_second_over_all_blocks')),
    ("too_fast", t_('tables.too_fast_20_cps'), t_('tables.blocks_shown_for_less_time_than')),
    ("longest_line", t_('tables.longest_line'), t_('tables.characters_in_the_longest_line_streaming')),
    ("overlaps", t_('tables.overlaps_short_gaps'), t_('tables.blocks_that_start_before_the_previous')),
    ("italic", t_('tables.italic_sound_labels'), t_('tables.blocks_with_italic_text_blocks_with')),
    ("speakers", t_('tables.speakers_dashes'), t_('tables.blocks_with_a_line_that_starts')),
)


def format_length(ms: int) -> str:
    sec = max(0, int(round(ms / 1000)))
    h, rem = divmod(sec, 3600)
    m, s = divmod(rem, 60)
    if h:
        return f"{h} h {m} min"
    return f"{m} min {s} s" if m else f"{s} s"


def stats_display(s: dict) -> dict:
    """The tile texts for subtitle_stats() (LY1)."""
    return {"length": format_length(s["length_ms"]) if s["length_ms"] else "—",
            "words": num(s['words'], ","),                    # UI1: region marks, translated units
            "avg_cps": t_('stats.avg_cps', v=s['avg_cps']) if s["avg_cps"] else "—",
            "too_fast": num(s['too_fast'], ","),
            "longest_line": t_('stats.n_chars', n=s['longest_line']),
            "overlaps": f"{num(s['overlaps'], ',')} · {num(s['short_gaps'], ',')}",
            "italic": f"{num(s['italic'], ',')} · {num(s['sound_labels'], ',')}",
            "speakers": num(s['speakers'], ",")}


# ═══════════════════════════════════════════════════════════════════════
# CUES, TAGS & PASSTHROUGH
# ═══════════════════════════════════════════════════════════════════════

_TAG_RE = re.compile(r"(</?[A-Za-z][^<>]*>|\{\\[^{}]*\})")
_PUNCT_ONLY_RE = re.compile(r"^[\W\d_♪♫]*$")   # no letters at all (♪, digits, dashes)
_CUE_BRACKET_RE = re.compile(r"^\s*[\[(].*[\])]\s*:?\s*$")
_CUE_CAPS_RE = re.compile(r"^[^a-z]*[A-Z][^a-z]*$")


def protect_tags(line: str) -> tuple:
    """Replace <i>…</i> / {\\an8} tags with {T1}, {T2}… placeholders."""
    tags = []

    def rep(m):
        tags.append(m.group(0))
        return f"{{T{len(tags)}}}"
    return _TAG_RE.sub(rep, line), tags


def restore_tags(line: str, tags: list) -> str:
    for i, tag in enumerate(tags, 1):
        ph = f"{{T{i}}}"
        if ph in line:
            line = line.replace(ph, tag, 1)
        elif tag.startswith("</"):
            line = line + tag
        else:
            line = tag + line
    # Remove any stray placeholder the model may have invented
    return re.sub(r"\{T\d+\}", "", line)


def is_cue(line: str) -> bool:
    """Hearing-impaired cue: [door slams], (laughs), APPLAUSE, MAN ON TV:"""
    s = _TAG_RE.sub("", line).strip()
    if not s or _PUNCT_ONLY_RE.match(s):
        return False
    if _CUE_BRACKET_RE.match(s):
        return True
    letters = re.sub(r"[^A-Za-z]", "", s)
    return len(letters) >= 3 and bool(_CUE_CAPS_RE.match(s))


def is_passthrough(line: str, translate_cues: bool = True) -> bool:
    """Lines that are never sent for translation."""
    s = _TAG_RE.sub("", line).strip()
    if not s or _PUNCT_ONLY_RE.match(s):
        return True
    if not translate_cues and is_cue(s):
        return True
    return False


# ═══════════════════════════════════════════════════════════════════════
# GLOSSARY  (names to preserve)
# ═══════════════════════════════════════════════════════════════════════

def parse_glossary(text: str) -> list:
    """One term per line (commas also accepted). Keeps order, drops duplicates."""
    seen, out = set(), []
    for raw in re.split(r"[\n,;]+", text or ""):
        term = raw.strip().strip("•-–").strip()
        if len(term) >= 2 and term.lower() not in seen:
            seen.add(term.lower())
            out.append(term)
    return out


def notes_sidecar_path(srt_path: str) -> Path:
    """v0.10.2 (RS6): Notes for the translator, next to the subtitle like the names file."""
    p = Path(srt_path)
    return p.with_name(strip_language_tag(p.stem) + ".notes.txt")


def glossary_sidecar_path(srt_path: str) -> Path:
    p = Path(srt_path)
    return p.with_name(strip_language_tag(p.stem) + ".names.txt")


def same_file(a: str, b: str) -> bool:
    if not a or not b:
        return False
    return os.path.normcase(os.path.abspath(a)) == os.path.normcase(os.path.abspath(b))


def saved_names_for(cfg_value, path: str) -> str:
    """Names saved in the config for this subtitle file ('' for another file or the old v0.8.0 string)."""
    if isinstance(cfg_value, dict) and same_file(cfg_value.get("file", ""), path):
        return str(cfg_value.get("names") or "")
    return ""


def names_unsaved(current: list, saved: list) -> bool:
    """True when the list holds names that are not in the subtitle's .names.txt."""
    return bool({c.lower() for c in current} - {s.lower() for s in saved})


def glossary_violations(src_text: str, out_text: str, terms: list) -> list:
    """Terms present in the source block but absent from the translated block."""
    missing = []
    for term in terms:
        pat = r"(?<!\w)" + re.escape(term) + r"(?!\w)"
        if re.search(pat, src_text) and not re.search(pat, out_text, re.IGNORECASE):
            missing.append(term)
    return missing


# ═══════════════════════════════════════════════════════════════════════
# MODEL CATALOG & PRICING
# ═══════════════════════════════════════════════════════════════════════

PRICING_URL = "https://platform.claude.com/docs/en/about-claude/pricing.md"
PRICING_OVERRIDE_PATH = APP_DIR / "pricing.json"
PRICING_TTL_S = 24 * 3600
MODELS_TTL_S  = 24 * 3600
DEFAULT_MODEL = "claude-haiku-5-5"

# $ per million tokens — verified 2026-10-15 against the official pricing page
# (v0.8.1: Sonnet 5.5 cache read corrected from $0.20 to $0.10).
# Keys are "family version" (see model_family_key). Last-resort fallback only.
_BUILTIN_PRICES = {
    "fable 5.1":  {"input": 10.0, "output": 50.0, "cache_read": 0.25, "cache_write": 12.5},
    "fable 5":    {"input": 10.0, "output": 50.0, "cache_read": 1.0,  "cache_write": 12.5},
    "opus 5.5":   {"input": 4.0,  "output": 20.0, "cache_read": 0.20, "cache_write": 5.0},
    "opus 5":     {"input": 5.0,  "output": 25.0, "cache_read": 0.50, "cache_write": 6.25},
    "opus 4.8":   {"input": 5.0,  "output": 25.0, "cache_read": 0.50, "cache_write": 6.25},
    "opus 4.7":   {"input": 5.0,  "output": 25.0, "cache_read": 0.50, "cache_write": 6.25},
    "opus 4.6":   {"input": 5.0,  "output": 25.0, "cache_read": 0.50, "cache_write": 6.25},
    "opus 4.5":   {"input": 5.0,  "output": 25.0, "cache_read": 0.50, "cache_write": 6.25},
    "sonnet 5.5": {"input": 2.0,  "output": 10.0, "cache_read": 0.10, "cache_write": 2.5},
    "sonnet 5":   {"input": 2.0,  "output": 10.0, "cache_read": 0.20, "cache_write": 2.5},
    "sonnet 4.6": {"input": 3.0,  "output": 15.0, "cache_read": 0.30, "cache_write": 3.75},
    "sonnet 4.5": {"input": 3.0,  "output": 15.0, "cache_read": 0.30, "cache_write": 3.75},
    "haiku 5.5":  {"input": 0.10, "output": 0.50, "cache_read": 0.01, "cache_write": 0.125},
    "haiku 4.5":  {"input": 1.0,  "output": 5.0,  "cache_read": 0.10, "cache_write": 1.25},
}

# Offline fallback list (what the API returned on 2026-10-09), newest first.
_BUILTIN_MODELS = [
    {"id": "claude-haiku-5-5",          "display_name": "Claude Haiku 5.5",  "created_at": "2026-10-07", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "disabled", "effort": True,  "structured": True},
    {"id": "claude-sonnet-5-5",         "display_name": "Claude Sonnet 5.5", "created_at": "2026-09-28", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "effort",   "effort": True,  "structured": True},
    {"id": "claude-opus-5-5",           "display_name": "Claude Opus 5.5",   "created_at": "2026-09-21", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "effort",   "effort": True,  "structured": True},
    {"id": "claude-fable-5-1",          "display_name": "Claude Fable 5.1",  "created_at": "2026-08-28", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "effort",   "effort": True,  "structured": True},
    {"id": "claude-opus-5",             "display_name": "Claude Opus 5",     "created_at": "2026-07-24", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "disabled", "effort": True,  "structured": True},
    {"id": "claude-sonnet-5",           "display_name": "Claude Sonnet 5",   "created_at": "2026-06-29", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "disabled", "effort": True,  "structured": True},
    {"id": "claude-fable-5",            "display_name": "Claude Fable 5",    "created_at": "2026-06-07", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "effort",   "effort": True,  "structured": True},
    {"id": "claude-opus-4-8",           "display_name": "Claude Opus 4.8",   "created_at": "2026-05-28", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "disabled", "effort": True,  "structured": True},
    {"id": "claude-opus-4-7",           "display_name": "Claude Opus 4.7",   "created_at": "2026-04-14", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "disabled", "effort": True,  "structured": True},
    {"id": "claude-sonnet-4-6",         "display_name": "Claude Sonnet 4.6", "created_at": "2026-02-17", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "disabled", "effort": True,  "structured": True},
    {"id": "claude-opus-4-6",           "display_name": "Claude Opus 4.6",   "created_at": "2026-02-04", "max_input_tokens": 1000000, "max_tokens": 128000, "thinking_off": "disabled", "effort": True,  "structured": True},
    {"id": "claude-opus-4-5-20251101",  "display_name": "Claude Opus 4.5",   "created_at": "2025-11-24", "max_input_tokens": 200000,  "max_tokens": 64000,  "thinking_off": None,       "effort": False, "structured": True},
    {"id": "claude-haiku-4-5-20251001", "display_name": "Claude Haiku 4.5",  "created_at": "2025-10-15", "max_input_tokens": 200000,  "max_tokens": 64000,  "thinking_off": None,       "effort": False, "structured": True},
    {"id": "claude-sonnet-4-5-20250929","display_name": "Claude Sonnet 4.5", "created_at": "2025-09-29", "max_input_tokens": 200000,  "max_tokens": 64000,  "thinking_off": None,       "effort": False, "structured": True},
]

_FAMILY_NAME_RE = re.compile(r"^\s*Claude\s+(Haiku|Sonnet|Opus|Fable|Mythos)\s+(\d+(?:\.\d+)?)", re.I)
_FAMILY_ID_RE   = re.compile(r"^claude-(haiku|sonnet|opus|fable|mythos)-(\d)(?:-(\d))?(?:-\d{8})?$")


def model_family_key(model_id_or_name: str) -> str:
    """'claude-haiku-4-5-20251001' or 'Claude Haiku 4.5 (…)' → 'haiku 4.5'; '' if unknown."""
    s = model_id_or_name.strip()
    m = _FAMILY_ID_RE.match(s)
    if m:
        ver = m.group(2) + (f".{m.group(3)}" if m.group(3) else "")
        return f"{m.group(1)} {ver}"
    m = _FAMILY_NAME_RE.match(s)
    if m:
        return f"{m.group(1).lower()} {m.group(2)}"
    return ""


def source_ui(code: str) -> str:
    """UI1: where models or prices came from (override, live, cache, built-in), as the screen shows it."""
    key = f"catalog_source.{str(code).replace('-', '_')}"
    return t_(key) if key in srt_i18n.EN else str(code)


def _short_price(x: float) -> str:
    """0.1 → '$0.10', 2.0 → '$2', 2.5 → '$2.5'."""
    return "$" + (num(x, ".2f") if x < 1 else num(x, "g"))


def _money(cell: str):
    m = re.search(r"\$\s*([\d.]+)", cell)
    return float(m.group(1)) if m else None


def parse_pricing_markdown(text: str) -> dict:
    """Parse the official pricing page (markdown) into {family_key: prices}."""
    prices, in_table = {}, False
    for line in text.splitlines():
        if not line.startswith("|"):
            in_table = False
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if "Base input tokens" in line and "Output tokens" in line:
            in_table = True
            continue
        if not in_table or len(cells) < 6 or set(cells[1]) <= set(":- "):
            continue
        key = model_family_key(cells[0])
        if not key or key in prices:          # first row wins (Haiku 5.5 ≤100k tier)
            continue
        vals = [_money(c) for c in cells[1:6]]
        if None in vals:
            continue
        prices[key] = {"input": vals[0], "cache_write": vals[1],
                       "cache_read": vals[3], "output": vals[4]}
    return prices


def fetch_official_prices(timeout: int = 15) -> dict:
    """Download and parse the official pricing page. {} on any failure."""
    try:
        r = _requests().get(PRICING_URL, timeout=timeout,
                            headers={"User-Agent": f"SRT-Studio/{APP_VERSION}"})
        if r.ok:
            return parse_pricing_markdown(r.text)
    except Exception:
        pass
    return {}


def load_pricing_override() -> dict:
    """Optional pricing.json next to the app: {"haiku 5.5": {"input": 0.1, "output": 0.5}, …}"""
    try:
        if PRICING_OVERRIDE_PATH.exists():
            data = json.load(open(PRICING_OVERRIDE_PATH, encoding="utf-8"))
            return {k.lower().strip(): v for k, v in data.items() if isinstance(v, dict)}
    except Exception:
        pass
    return {}


def _cap(caps: dict, *path) -> bool:
    node = caps or {}
    for p in path:
        if not isinstance(node, dict):
            return False
        node = node.get(p)
    return bool(node)


def model_info_from_api(m) -> dict:
    """Normalise an SDK ModelInfo into the dict shape used by the app."""
    caps = getattr(m, "capabilities", None) or {}
    if hasattr(caps, "model_dump"):
        caps = caps.model_dump()
    thinking_off = None
    if _cap(caps, "thinking", "types", "disabled", "supported"):
        thinking_off = "disabled"
    elif _cap(caps, "effort", "low", "supported"):
        thinking_off = "effort"
    created = getattr(m, "created_at", None)
    return {
        "id":               m.id,
        "display_name":     getattr(m, "display_name", m.id),
        "created_at":       created.strftime("%Y-%m-%d") if hasattr(created, "strftime") else str(created or "")[:10],
        "max_input_tokens": getattr(m, "max_input_tokens", None),
        "max_tokens":       getattr(m, "max_tokens", None),
        "thinking_off":     thinking_off,
        "effort":           _cap(caps, "effort", "supported"),
        "structured":       _cap(caps, "structured_outputs", "supported") if "structured_outputs" in caps else True,
    }


def fetch_models(api_key: str) -> list:
    """Live model list from the API, newest first. Raises on failure."""
    client = _anthropic().Anthropic(api_key=api_key.strip(), max_retries=2, timeout=20)
    models = [model_info_from_api(m) for m in client.models.list(limit=100)]
    models = [m for m in models if model_family_key(m["id"])]      # Claude chat models only
    models.sort(key=lambda m: m["created_at"], reverse=True)
    return models


class Catalog:
    """Models + prices with offline cache in the config file."""

    def __init__(self, cfg: dict):
        mc = cfg.get("models_cache") or {}
        pc = cfg.get("pricing_cache") or {}
        self.models: list = mc.get("models") or list(_BUILTIN_MODELS)
        self.models_fetched_at: float = float(mc.get("fetched_at") or 0)
        self.models_source = "cache" if mc.get("models") else "built-in"
        self.prices: dict = pc.get("prices") or {}
        self.prices_fetched_at: float = float(pc.get("fetched_at") or 0)
        self.prices_source = "cache" if pc.get("prices") else "built-in"
        self.override = load_pricing_override()

    # ── refresh ──────────────────────────────────────────────────────
    def models_stale(self) -> bool:
        return time.time() - self.models_fetched_at > MODELS_TTL_S

    def prices_stale(self) -> bool:
        return time.time() - self.prices_fetched_at > PRICING_TTL_S

    def refresh_models(self, api_key: str) -> bool:
        if not api_key.strip():
            return False
        self.models = fetch_models(api_key)
        self.models_fetched_at = time.time()
        self.models_source = "live"
        save_config({"models_cache": {"models": self.models, "fetched_at": self.models_fetched_at}})
        return True

    def refresh_prices(self) -> bool:
        prices = fetch_official_prices()
        if not prices:
            return False
        self.prices = prices
        self.prices_fetched_at = time.time()
        self.prices_source = "live"
        save_config({"pricing_cache": {"prices": prices, "fetched_at": self.prices_fetched_at}})
        return True

    # ── lookups ──────────────────────────────────────────────────────
    def model(self, model_id: str) -> dict:
        for m in self.models:
            if m["id"] == model_id:
                return m
        for m in _BUILTIN_MODELS:
            if m["id"] == model_id:
                return m
        return {"id": model_id, "display_name": model_id, "created_at": "", "max_input_tokens": None,
                "max_tokens": None, "thinking_off": None, "effort": False, "structured": True}

    def has_model(self, model_id: str) -> bool:
        return any(m["id"] == model_id for m in self.models)

    def pick_default(self, preferred: str) -> str:
        if preferred and self.has_model(preferred):
            return preferred
        if self.has_model(DEFAULT_MODEL):
            return DEFAULT_MODEL
        return self.models[0]["id"] if self.models else DEFAULT_MODEL

    def price(self, model_id: str) -> dict:
        """{input, output, cache_read, cache_write, source}; None values if unknown."""
        key = model_family_key(model_id)
        for src, table in (("override", self.override), (self.prices_source, self.prices),
                           ("built-in", _BUILTIN_PRICES)):
            p = table.get(key)
            if p and p.get("input") is not None and p.get("output") is not None:
                out = {"input": float(p["input"]), "output": float(p["output"]),
                       "cache_read": float(p.get("cache_read", p["input"] * 0.1)),
                       "cache_write": float(p.get("cache_write", p["input"] * 1.25)),
                       "source": src}
                return out
        return {"input": None, "output": None, "cache_read": None, "cache_write": None, "source": "unknown"}

    def _label_parts(self, model_id: str) -> tuple:
        m, p = self.model(model_id), self.price(model_id)
        ctx = m.get("max_input_tokens")
        ctx_s = f"{ctx // 1000}K" if ctx and ctx < 1_000_000 else ("1M" if ctx else "?")
        return m, p, ctx_s

    def label(self, model_id: str) -> str:
        """Short drop-down label: 'Claude Haiku 5.5 · $0.10/$0.50 · 1M ★' (fits the column)."""
        m, p, ctx_s = self._label_parts(model_id)
        price_s = (f"{_short_price(p['input'])}/{_short_price(p['output'])}" if p["input"] is not None
                   else t_('label.price'))
        tag = " ★" if model_id == DEFAULT_MODEL else (" (older)" if re.search(r"-\d{8}$", model_id) else "")
        return f"{m['display_name']} · {price_s} · {ctx_s}{tag}"

    def long_label(self, model_id: str) -> str:
        """Full description for the tooltip."""
        m, p, ctx_s = self._label_parts(model_id)
        price_s = (t_('long_label.p0_g_input_p1_g_output', p0=p['input'], p1=p['output'], p2=source_ui(p['source']))
                   if p["input"] is not None else t_('long_label.price_unknown'))
        tag = (t_('long_label.recommended_the_cheapest_current_model') if model_id == DEFAULT_MODEL
               else (t_('long_label.older_model') if re.search(r"-\d{8}$", model_id) else ""))
        return t_('long_label.p0_model_id_price_s_context', p0=m['display_name'], model_id=model_id, price_s=price_s, ctx_s=ctx_s, tag=tag)


# ═══════════════════════════════════════════════════════════════════════
# COST ESTIMATE & USAGE
# ═══════════════════════════════════════════════════════════════════════

_OUTPUT_RATIO = {"ja": 0.9, "zh": 0.8, "ko": 0.9, "ar": 1.0, "de": 1.1, "pt": 1.15,
                 "es": 1.15, "fr": 1.15, "it": 1.1, "en": 1.0, "th": 1.6, "hi": 1.6, "ru": 1.3,
                 "uk": 1.3, "el": 1.4, "he": 1.0}


class UsageTotals:
    """Thread-safe accumulator for API usage across batches."""

    def __init__(self):
        self.lock = threading.Lock()
        self.input = self.output = self.cache_read = self.cache_write = 0
        self.calls = 0

    def add(self, usage):
        if usage is None:
            return
        with self.lock:
            self.input       += int(getattr(usage, "input_tokens", 0) or 0)
            self.output      += int(getattr(usage, "output_tokens", 0) or 0)
            self.cache_read  += int(getattr(usage, "cache_read_input_tokens", 0) or 0)
            self.cache_write += int(getattr(usage, "cache_creation_input_tokens", 0) or 0)
            self.calls += 1

    def cost(self, price: dict):
        if price.get("input") is None:
            return None
        return (self.input * price["input"] + self.output * price["output"]
                + self.cache_read * price["cache_read"] + self.cache_write * price["cache_write"]) / 1e6

    def summary(self, price: dict) -> str:
        c = self.cost(price)
        cost_s = "$" + num(c, ".4f") if c is not None else t_('summary.unknown_price')
        return (t_('summary.cost_s_p0_in_p1_out', cost_s=cost_s, p0=self.input, p1=self.output, p2=self.cache_read, p3=self.calls))


BUILTIN_PRICES_CHECKED = "15 Oct 2026"


def format_usd(x) -> str:
    """$0.0171 under one dollar, $1.23 from one dollar; 'unknown' for None."""
    if x is None:
        return "unknown"
    return "$" + (num(x, ".4f") if x < 1 else num(x, ",.2f"))          # UI1: region marks


def price_source_text(catalog, price: dict) -> tuple:
    """(text, trustworthy) saying where the price used for a cost came from."""
    if price.get("input") is None:
        return t_('price_source_text.price_unknown_tokens_are_shown_the'), False
    src = price.get("source")
    if src == "override":
        return t_('price_source_text.your_name_file', name=PRICING_OVERRIDE_PATH.name), True
    if src in ("live", "cache"):
        when = (date_ui(datetime.fromtimestamp(catalog.prices_fetched_at), "%d %b %Y")
                if getattr(catalog, "prices_fetched_at", 0) else t_('price_source_text.date_unknown'))
        return t_('price_source_text.anthropic_pricing_page_updated_when', when=when), True
    return t_('price_source_text.built_in_prices_checked_builtin_prices', BUILTIN_PRICES_CHECKED=date_ui(datetime.strptime(BUILTIN_PRICES_CHECKED, "%d %b %Y"), "%d %b %Y")), False


class CostLedger:
    """Paid API use for the subtitle that is loaded now. Cleared when another file is loaded."""

    LABELS = {"translation": "run", "sample": "sample", "names": "names", "shorten": "shorten"}

    def __init__(self):
        self.entries = []

    def clear(self):
        self.entries = []

    def add(self, kind: str, model_id: str, usage: "UsageTotals", price: dict):
        cost = usage.cost(price)
        self.entries.append({"kind": kind, "model": model_id, "input": usage.input, "output": usage.output,
                             "cache_read": usage.cache_read, "cache_write": usage.cache_write,
                             "calls": usage.calls, "cost": cost})
        return cost

    def total(self):
        """Sum of all entries; None if any entry has an unknown price."""
        if any(e["cost"] is None for e in self.entries):
            return None
        return sum(e["cost"] for e in self.entries)

    def breakdown(self) -> str:
        """'run $0.0171 + sample $0.0031 + names $0.0011' (counts shown when a kind repeats)."""
        parts = []
        for kind in ("translation", "sample", "names", "shorten"):
            es = [e for e in self.entries if e["kind"] == kind]
            if not es:
                continue
            costs = [e["cost"] for e in es]
            amount = format_usd(None if None in costs else sum(costs))
            label = t_(f"cost_kind.{kind}") + (f" ×{len(es)}" if len(es) > 1 else "")    # UI1 (LABELS = English)
            parts.append(f"{label} {amount}")
        return " + ".join(parts)


def refused_row(block: dict) -> dict:
    """v0.10.1 (RF1): a block the model declined, for the finish message: number, time, first words."""
    s = timestamp_ms(block.get("timestamp", ""))[0]
    text = " / ".join(l.strip() for l in block.get("text_lines") or [] if l.strip())
    return {"id": block.get("id", ""), "time": ms_to_srt_time(s), "text": text[:48] + ("…" if len(text) > 48 else "")}


def finish_summary(result: dict) -> tuple:
    """(dialog, status_text) after a run.
    dialog: 'finished' (saved), 'save_failed', or None (sample, cancel, error)."""
    paid = result.get("engine") == "claude"
    cost = format_usd(result.get("cost")) if paid else "free"
    n_flag = result.get("flagged", 0)
    flags = t_('finish_summary.n_flag_block_s_flagged', n_flag=n_flag) if n_flag else t_('finish_summary.no_blocks_flagged')
    if result.get("cancelled"):
        return None, (t_('finish_summary.cancelled_cost_so_far_cost', cost=cost) if paid else t_('finish_summary.cancelled'))
    if result.get("failed"):                                            # v0.9.1 (X1): nothing was saved
        return "failed", t_('finish_summary.failed_p0', p0=result.get('fail_short') or t_('finish_summary.see_the_log')) + (t_('finish_summary.cost_cost', cost=cost) if paid else "")
    if result.get("save_error"):
        return "save_failed", t_('finish_summary.not_saved_p0', p0=result['save_error'])
    if not result.get("ok"):
        return None, t_('finish_summary.completed_with_errors_check_the_activity') + (t_('finish_summary.cost_cost', cost=cost) if paid else "")
    kept = result.get("kept") or []
    if result.get("sample"):
        return None, (t_('finish_summary.sample_done_p0_of_p1_blocks', p0=result.get('translated', result.get('total', 0)), p1=result.get('total', 0), flags=flags, cost=cost))
    name = Path(result.get("saved_path") or "").name
    if kept:
        return "finished", (t_('finish_summary.done_with_problems_saved_name_p0', name=name, p0=len(kept), cost=cost))
    refused = result.get("refused") or []
    if refused:                                                          # v0.10.1 (RF1)
        return "finished", (t_('finish_summary.done_saved_name_p0_line_s', name=name, p0=len(refused), cost=cost))
    return "finished", t_('finish_summary.done_saved_name_flags_cost_cost', name=name, flags=flags, cost=cost)


class FreeLimitReached(RuntimeError):
    """MyMemory answered that the free daily volume is used up (v0.9.1)."""


def failure_info(e: Exception, engine: str = "claude") -> dict:
    """v0.9.1 (X1): a failed batch in plain words.
    {kind, reason, short, advice}; kind = key | model | request | refused | limit | network | server | other."""
    service = "api.anthropic.com" if engine == "claude" else t_('failure_info.the_mymemory_service_api_mymemory_translated')
    status = getattr(e, "status_code", None)
    name = type(e).__name__
    if isinstance(e, BatchRefused):
        return {"kind": "refused", "reason": t_('failure_info.claude_refused_to_translate_this_text'),
                "short": t_('failure_info.claude_refused_the_text'), "advice": t_('failure_info.try_another_model_or_translate_the')}
    if isinstance(e, FreeLimitReached):
        return {"kind": "limit", "reason": t_('failure_info.mymemory_s_free_daily_limit_is'),
                "short": t_('failure_info.mymemory_daily_limit_reached'), "advice": t_('failure_info.try_again_tomorrow_or_use_claude')}
    if status == 401:
        return {"kind": "key", "reason": t_('failure_info.the_api_key_was_rejected_http'), "short": t_('failure_info.api_key_rejected'),
                "advice": t_('failure_info.check_the_key_in_settings_general')}
    if status == 403:
        return {"kind": "key", "reason": t_('failure_info.the_api_key_is_not_allowed'),
                "short": t_('failure_info.api_key_not_allowed'),
                "advice": t_('failure_info.check_the_key_and_its_workspace')}
    if status == 404:
        return {"kind": "model", "reason": t_('failure_info.the_model_was_not_found_http'), "short": t_('failure_info.model_not_found'),
                "advice": t_('failure_info.pick_another_model_or_press_next')}
    if status in (400, 413, 422):
        return {"kind": "request", "reason": t_('failure_info.the_api_did_not_accept_the', p0=_err(e)),
                "short": t_('failure_info.request_refused_http_status', status=status),
                "advice": t_('failure_info.try_a_smaller_batch_size_translate')}
    if "Connection" in name or "Timeout" in name or (isinstance(e, OSError) and not status):
        return {"kind": "network", "reason": t_('failure_info.could_not_reach_service', service=service), "short": t_('failure_info.no_connection'),
                "advice": t_('failure_info.check_the_internet_connection_and_try')}
    if status == 429 or (status and status >= 500):
        return {"kind": "server", "reason": t_('failure_info.the_service_is_busy_or_not', p0=_err(e)),
                "short": t_('failure_info.service_error_http_status', status=status), "advice": t_('failure_info.wait_a_minute_and_try_again')}
    return {"kind": "other", "reason": _err(e) or name, "short": "error", "advice": t_('failure_info.see_the_log_tab_for_details')}


def nothing_translated_info(engine: str) -> dict:
    """v0.9.1 (X1): every block came back unchanged without an error (e.g. MyMemory with the same language)."""
    return {"kind": "unchanged", "reason": t_('nothing_translated_info.nothing_was_translated_every_block_came'),
            "short": t_('nothing_translated_info.nothing_translated'),
            "advice": t_('nothing_translated_info.check_the_source_and_target_languages') + (t_('nothing_translated_info.or_try_claude') if engine != "claude" else ".")}


# ── v0.9.1 (X11): check for updates ──────────────────────────────────

RELEASES_API = "https://api.github.com/repos/junqueirach/srt-studio/releases/latest"


def parse_version(tag) -> tuple:
    """'v0.10.0' / '0.9.1' → (0, 10, 0) / (0, 9, 1); anything else → ()."""
    m = re.match(r"^\s*v?(\d+(?:\.\d+){1,3})\s*$", str(tag or ""))
    return tuple(int(x) for x in m.group(1).split(".")) if m else ()


def is_newer(tag, current: str = APP_VERSION) -> bool:
    a, b = parse_version(tag), parse_version(current)
    return bool(a and b and a > b)


def check_latest_release(get=None, timeout: float = 5) -> dict:
    """Ask GitHub for the latest published release (no login; nothing else is sent).
    {'status': 'newer' | 'latest' | 'none' | 'error', 'version', 'url', 'error'}. Never raises."""
    try:
        if get is None:
            get = _requests().get
        r = get(RELEASES_API, timeout=timeout,
                headers={"User-Agent": f"SRT-Studio/{APP_VERSION}", "Accept": "application/vnd.github+json"})
        if getattr(r, "status_code", 200) == 404:
            return {"status": "none", "version": "", "url": APP_REPO_URL + "/releases", "error": ""}
        if getattr(r, "status_code", 200) != 200:
            return {"status": "error", "version": "", "url": "", "error": f"HTTP {r.status_code}"}
        data = r.json()
        tag, url = data.get("tag_name", ""), data.get("html_url") or APP_REPO_URL + "/releases"
        if not parse_version(tag):
            return {"status": "error", "version": "", "url": "", "error": f"unexpected version tag {tag!r}"}
        ver = ".".join(map(str, parse_version(tag)))
        return {"status": "newer" if is_newer(tag) else "latest", "version": ver, "url": url, "error": ""}
    except Exception as e:
        return {"status": "error", "version": "", "url": "", "error": _err(e) or type(e).__name__}


# ── v0.9.1 (X7): Subtitles table column widths ───────────────────────

def table_column_widths(free_px: int, translated: bool, narrow_px: int) -> tuple:
    """(source, translation) widths for the free width of the table. Before any translation the Translation
    column is narrow (its heading) and Source gets the rest; once translations arrive they share it."""
    free_px = max(0, int(free_px))
    if translated:
        half = free_px // 2
        return free_px - half, half
    dst = min(narrow_px, free_px // 2)
    return free_px - dst, dst


def estimate_cost(blocks: list, model_id: str, catalog: Catalog, *, api_key: str = "",
                  ctx_blocks: list = None, glossary: list = None, batch_size: int = 25,
                  translate_cues: bool = True, target_code: str = "pt-BR",
                  src_label: str = "English", tgt_label: str = "Portuguese",
                  exact: bool = False, budget=None, notes: str = "", window: bool = True) -> dict:
    """
    Cost estimate. exact=True calls the free count_tokens endpoint for the
    input side (needs api_key); otherwise ~3.5 chars per token.
    """
    if not blocks:
        return {}
    glossary = glossary or []
    ctx_blocks = ctx_blocks or []
    n_batches = max(1, -(-len(blocks) // max(1, batch_size)))
    system = build_system_prompt(src_label, tgt_label, glossary, notes)
    all_prompt, items = build_batch_prompt(blocks, translate_cues, budget)
    n_lines = sum(len(needs) for _, needs, _, _ in items)
    if window and items:       # v0.10.2 (RS6): ≈ 8 context lines + the label line per batch
        avg = sum(len(" ".join(context_lines(blocks, i, i + 1, translate_cues))) for i, _, _, _ in items) / len(items)
        all_prompt += "x" * int(n_batches * ((CONTEXT_BEFORE + CONTEXT_AFTER) * (avg + 1) + 160))
    ctx_script = "\n".join(l for b in ctx_blocks for l in b["text_lines"] if l.strip())

    method = "approx"
    if exact and api_key.strip():
        try:
            client = _anthropic().Anthropic(api_key=api_key.strip(), max_retries=1, timeout=30)

            def count(text):
                return client.messages.count_tokens(
                    model=model_id, messages=[{"role": "user", "content": text or "x"}]).input_tokens
            sys_tokens  = count(system)
            text_tokens = count(all_prompt)
            ctx_tokens  = count(ctx_script) if ctx_script else 0
            method = "exact"
        except Exception:
            exact = False
    if method == "approx":
        sys_tokens  = len(system) / 3.5
        text_tokens = len(all_prompt) / 3.5
        ctx_tokens  = len(ctx_script) / 3.5

    ratio = _OUTPUT_RATIO.get(target_code.split("-")[0].lower(), 1.1)
    input_tokens  = text_tokens + n_batches * (sys_tokens + 40) + ctx_tokens * 1.3
    output_tokens = text_tokens * ratio + n_lines * 7 + n_batches * 12

    price = catalog.price(model_id)
    if price["input"] is None:
        return {"input_tokens": int(input_tokens), "output_tokens": int(output_tokens),
                "total_cost": None, "method": method, "price": price}
    in_cost  = input_tokens / 1e6 * price["input"]
    out_cost = output_tokens / 1e6 * price["output"]
    return {"input_tokens": int(input_tokens), "output_tokens": int(output_tokens),
            "input_cost": in_cost, "output_cost": out_cost, "total_cost": in_cost + out_cost,
            "method": method, "price": price, "n_batches": n_batches}


# ═══════════════════════════════════════════════════════════════════════
# PROMPTS & TRANSLATION  (Claude)
# ═══════════════════════════════════════════════════════════════════════

_SYSTEM_PROMPT = """You are a professional subtitle translator. Translate from {src} to {tgt}.

Rules:
1. Translate EVERY line, including hearing-impaired cues such as [door slams], (laughs) or APPLAUSE. Keep the same bracket, parenthesis or ALL-CAPS style the cue had.
2. Each block is shown on screen at its own time, so translate each block using only the words of that block: never move words into the previous or next block. Each block has a fixed number of lines; return exactly that many lines, in order. You may rebalance wording between the lines of one block so each line reads naturally, but never merge lines, drop a line or add one.
3. Keep placeholders like {{T1}} exactly where they belong; they stand for formatting tags. {{Q}} stands for a double-quote character: keep {{Q}} where the quote belongs in the translation.
4. Do NOT translate or transliterate proper names of people, schools, universities, companies, institutions, brands and titles of works: keep them exactly as written. Countries, cities and nationalities use their normal {tgt} form.{glossary}
5. Natural, idiomatic {tgt}; preserve tone, register, humour, slang and profanity level. Keep numbers, dates and currency as written.
6. If a block is already in {tgt} or is a name/number only, return it unchanged.
7. Subtitles are condensed, not transcripts. A label may carry the block's time on screen and a character budget, e.g. [k07] (2.1 s, max 36 chars): keep all lines of that block together within the budget (spaces count). When a block's budget is tight, say the same thing in fewer words; never drop a name used to address someone, a negation, a number or the point of a joke.
8. Idioms, proverbs, wordplay and culture-specific references: use the natural {tgt} equivalent; if there is none, translate the meaning, never the literal words.
9. Lines marked as context only are there to help you understand the scene: never translate them and never return them.

Input: labelled blocks like
[k07] (2.1 s, max 36 chars)
line one
line two

Output: JSON only, of the form {{"blocks":[{{"k":"k07","lines":["…","…"]}}]}} with one entry per input block. Copy each label exactly as given (labels are not sequential and must never be invented or renumbered) and keep the line count of that block.
{notes}"""

_OUTPUT_SCHEMA = {
    "type": "object",
    "properties": {
        "blocks": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "k": {"type": "string"},
                    "lines": {"type": "array", "items": {"type": "string"}},
                },
                "required": ["k", "lines"],
                "additionalProperties": False,
            },
        }
    },
    "required": ["blocks"],
    "additionalProperties": False,
}

_NAMES_SCHEMA = {
    "type": "object",
    "properties": {"names": {"type": "array", "items": {"type": "string"}}},
    "required": ["names"],
    "additionalProperties": False,
}

CONTEXT_MARGIN_MS = 8000
CONTEXT_MAX_LINES = 150


NOTES_MAX = 500                # v0.10.2 (RS6): Notes for the translator, per file
CONTEXT_BEFORE = 5             # v0.10.2 (RS6, decision 32): source blocks sent before each batch (NG: 4–10)
CONTEXT_AFTER = 3              # and after it (SRT Studio's own addition)


def build_system_prompt(src_label: str, tgt_label: str, glossary: list, notes: str = "") -> str:
    g = ""
    if glossary:
        g = "\n   Preserve exactly these terms: " + "; ".join(glossary)
    n = ""
    notes = (notes or "").strip()[:NOTES_MAX]
    if notes:                  # v0.10.2 (RS6): in the system prompt, so it is cached with it
        n = "\nNotes from the user about this film (setting, style, register); follow them:\n" + notes + "\n"
    return _SYSTEM_PROMPT.format(src=src_label, tgt=tgt_label, glossary=g, notes=n)


def char_budget(block: dict, profile) -> tuple:
    """v0.10.2 (RS2): (seconds on screen, character budget) of a block = duration × the profile's characters per
    second, capped by lines × characters per line. (0, 0) when the block has no usable time."""
    s, e = timestamp_ms(block.get("timestamp", ""))
    if e <= s or profile is None:
        return 0, 0
    sec = (e - s) / 1000
    return sec, int(min(sec * profile.cps, profile.max_lines * profile.max_chars))


def context_lines(blocks: list, lo: int, hi: int, translate_cues: bool = True, skip=()) -> list:
    """v0.10.2 (RS6): one line per source block in blocks[lo:hi] (lines joined, tags out); blocks with nothing to
    translate and blocks kept in the original after a refusal (RF1, `skip`) are never used as context."""
    out = []
    for i in range(max(0, lo), min(len(blocks), hi)):
        if i in skip or blocks[i].get("_refused"):
            continue
        parts = [visible_text(ln).strip() for ln in blocks[i]["text_lines"] if not is_passthrough(ln, translate_cues)]
        if any(parts):
            out.append(" ".join(p for p in parts if p))
    return out


_KEY_ALPHA = "abcdefghjkmnpqrstuvwxyz"   # no i / l / o


def block_key(n: int) -> str:
    """Non-sequential label for the n-th block of a batch (unique for n < 69).
    Labels that cannot be produced by counting force the model to copy them,
    so a merged or dropped block becomes a missing key instead of a silent
    shift of every following block."""
    # 36n + 41 is never a multiple of 100, so the digits never equal n itself
    return f"{_KEY_ALPHA[n % len(_KEY_ALPHA)]}{(n * 37 + 41) % 100:02d}"


def build_batch_prompt(blocks: list, translate_cues: bool, budget=None) -> tuple:
    """
    Returns (prompt_text, items). items = [(block_index, needs, tags_per_line, key)]
    where needs lists the line indexes sent for translation.
    v0.10.2 (RS2): with a quality profile (`budget`) each label carries the time and the character budget.
    """
    parts, items = [], []
    for i, block in enumerate(blocks):
        needs = [j for j, ln in enumerate(block["text_lines"]) if not is_passthrough(ln, translate_cues)]
        if not needs:
            continue
        protected, tags = [], {}
        for j in needs:
            core, t = protect_tags(block["text_lines"][j])
            protected.append(core.replace('"', "{Q}"))   # quotes as a placeholder: no JSON escaping needed
            tags[j] = t
        key = block_key(len(items) + 1)
        items.append((i, needs, tags, key))
        sec, cap = char_budget(block, budget)
        label = f"[{key}] ({sec:.1f} s, max {cap} chars)" if cap else f"[{key}]"
        parts.append(label + "\n" + "\n".join(protected))
    return "\n\n".join(parts), items


def context_window_text(ctx_blocks: list, start_ms: int, end_ms: int,
                        frac_start: float = 0.0, frac_end: float = 1.0) -> str:
    """Context lines whose timing overlaps [start-margin, end+margin]; falls back to
    the proportional position in the file when timings do not overlap at all."""
    if not ctx_blocks:
        return ""
    lo, hi = start_ms - CONTEXT_MARGIN_MS, end_ms + CONTEXT_MARGIN_MS
    lines = []
    for b in ctx_blocks:
        s, e = b.get("_ms") or timestamp_ms(b["timestamp"])
        if e >= lo and s <= hi:
            lines.extend(l.strip() for l in b["text_lines"] if l.strip())
    if not lines:
        n = len(ctx_blocks)
        a = max(0, int(frac_start * n) - 5)
        z = min(n, int(frac_end * n) + 5)
        lines = [l.strip() for b in ctx_blocks[a:z] for l in b["text_lines"] if l.strip()]
    return "\n".join(lines[:CONTEXT_MAX_LINES])


def rewrap(lines: list, n: int) -> list:
    """Force a list of lines into exactly n lines, balancing by length."""
    text = " ".join(l.strip() for l in lines if l is not None).strip()
    text = re.sub(r"\s+", " ", text)
    if n <= 1:
        return [text]
    words = text.split(" ")
    if len(words) <= n:
        return words + [""] * (n - len(words))
    out, target = [], len(text) / n
    cur = ""
    for w in words:
        remaining = n - len(out) - 1
        if remaining > 0 and cur and len(cur) + 1 + len(w) > target and len(words) - words.index(w) >= remaining:
            out.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    out.append(cur)
    while len(out) < n:
        out.append("")
    while len(out) > n:
        last = out.pop()
        out[-1] = (out[-1] + " " + last).strip()
    return out


def _parse_json_blocks(raw: str) -> dict:
    """{key: [lines]} from the model text; tolerant of stray text around the JSON."""
    txt = raw.strip()
    try:
        data = json.loads(txt)
    except Exception:
        m = re.search(r"\{.*\}", txt, re.DOTALL)
        data = json.loads(m.group(0)) if m else {"blocks": []}
    out = {}
    for b in data.get("blocks", []):
        try:
            key = str(b.get("k", b.get("n", ""))).strip().strip("[]")
            out[key] = [str(x) for x in b.get("lines", [])]
        except Exception:
            continue
    return out


class BatchRefused(RuntimeError):
    pass


def _request_options(model_info: dict) -> dict:
    """Thinking/effort settings that keep translation cheap on every model."""
    opts = {}
    if model_info.get("thinking_off") == "disabled":
        opts["thinking"] = {"type": "disabled"}
    elif model_info.get("thinking_off") == "effort":
        opts.setdefault("output_config", {})["effort"] = "low"
    if model_info.get("structured", True):
        opts.setdefault("output_config", {})["format"] = {"type": "json_schema", "schema": _OUTPUT_SCHEMA}
    return opts


REFUSAL_MAX_DEPTH = 6      # v0.10.1 (RF1): 60 blocks → 6 halvings reach one block; shared with the max_tokens split


def claude_translate_batch(client, blocks: list, src_label: str, tgt_label: str,
                           model_info: dict, glossary: list, ctx_text: str,
                           translate_cues: bool, usage: UsageTotals, depth: int = 0,
                           _resent: bool = False, opts: dict = None) -> list:
    """
    Translate one batch. Returns new block dicts (same order). Lines that
    could not be translated keep the source text and are flagged with
    block["_untranslated"] = True so the QC pass can retry them.
    v0.10.1 (RF1): a refusal never leaves this function as an error the caller retries. The batch is resent once,
    then split in halves down to the refused block; that block is tried once without the context text and, if
    still refused, kept in the original language and flagged block["_refused"] = True.
    v0.10.2: opts = {"budget": quality profile (RS2), "notes": Notes for the translator (RS6),
    "window": (lines before, lines after) context only (RS6)}. Every resend after a bad reply goes without the
    window (decision 32).
    """
    opts = dict(opts or {})
    results = [{**b, "text_lines": b["text_lines"][:]} for b in blocks]
    prompt, items = build_batch_prompt(blocks, translate_cues, opts.get("budget"))
    if not items:
        return results

    system = build_system_prompt(src_label, tgt_label, glossary, opts.get("notes", ""))
    user = ""
    if ctx_text:
        user += ("REFERENCE (same scene in another language; use only to understand "
                 "meaning, names and context; never copy it):\n---\n" + ctx_text + "\n---\n\n")
    before, after = opts.get("window") or ((), ())
    if before or after:
        user += "CONTEXT ONLY (source lines around this batch: do not translate them, they are not in the output):\n"
        if before:
            user += "Before this batch:\n" + "\n".join(before) + "\n"
        if after:
            user += "After this batch:\n" + "\n".join(after) + "\n"
        user += "\n"
    user += (f"CURRENT INPUT: return exactly {len(items)} blocks, keys {items[0][3]} to {items[-1][3]}.\n"
             "SUBTITLES:\n\n" + prompt)
    bare = {**opts, "window": None}                                 # resends never carry the context window

    max_out = min(int(model_info.get("max_tokens") or 16000), 16000)
    resp = client.messages.create(
        model=model_info["id"],
        max_tokens=max_out,
        system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user}],
        **_request_options(model_info),
    )
    usage.add(resp.usage)

    if resp.stop_reason == "refusal":
        again = dict(client=client, src_label=src_label, tgt_label=tgt_label, model_info=model_info,
                     glossary=glossary, translate_cues=translate_cues, usage=usage, _resent=True, opts=bare)
        if not _resent:                                              # 1. the same text, once more
            return claude_translate_batch(blocks=blocks, ctx_text=ctx_text, depth=depth, **again)
        if len(blocks) > 1:                                          # 2. halves, down to the refused block
            if depth >= REFUSAL_MAX_DEPTH:
                raise BatchRefused("the model declined this batch (safety filter)")
            mid = len(blocks) // 2
            return (claude_translate_batch(blocks=blocks[:mid], ctx_text=ctx_text, depth=depth + 1, **again)
                    + claude_translate_batch(blocks=blocks[mid:], ctx_text=ctx_text, depth=depth + 1, **again))
        if ctx_text:                                                 # 3. one block, without the reference text
            return claude_translate_batch(blocks=blocks, ctx_text="", depth=depth, **again)
        results[0]["_refused"] = True                                # 4. kept in the original, listed at the end
        return results
    if resp.stop_reason == "max_tokens":
        if len(blocks) > 1 and depth < REFUSAL_MAX_DEPTH:
            mid = len(blocks) // 2
            left  = claude_translate_batch(client, blocks[:mid], src_label, tgt_label, model_info,
                                           glossary, ctx_text, translate_cues, usage, depth + 1, opts=bare)
            right = claude_translate_batch(client, blocks[mid:], src_label, tgt_label, model_info,
                                           glossary, ctx_text, translate_cues, usage, depth + 1, opts=bare)
            return left + right
        raise RuntimeError("output cut off (max_tokens) even for a single block")

    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    parsed = _parse_json_blocks(text)

    missing = 0
    for idx, needs, tags, key in items:
        got = parsed.get(key)
        if not got or not any(g.strip() for g in got):
            missing += 1
            results[idx]["_untranslated"] = True
            continue
        if len(got) != len(needs):
            got = rewrap(got, len(needs))
            results[idx]["_resplit"] = True              # v0.10.2 (QC10): the app re-split the lines
        for k, j in enumerate(needs):
            results[idx]["text_lines"][j] = restore_tags(got[k].replace("{Q}", '"').strip(), tags[j])
    if missing and missing > len(items) // 2:
        raise RuntimeError(f"model returned {len(items) - missing}/{len(items)} blocks")
    return results


# ═══════════════════════════════════════════════════════════════════════
# SHORTEN WITH AI  (v0.10.2 · RS4)  —  only the blocks still too fast, one request per block, BBC editing rules
# ═══════════════════════════════════════════════════════════════════════

_SHORTEN_SYSTEM = """You edit {tgt} subtitles that are too fast to read. Shorten the translation of ONE block so it fits its character budget (all lines together, spaces count), following the BBC Subtitle Guidelines on editing:
1. Prefer verbatim: edit only what is needed to fit the budget.
2. Keep the speaker's first and last words.
3. Keep names used to address people.
4. Edit evenly: take a little from each sentence rather than dropping a whole sentence.
5. Preserve register, era and dialect; don't simplify the vocabulary.
6. Keep punchlines and catchphrases.
7. Never change the meaning, never drop a negation or a number.
8. Return exactly the same number of lines as the current translation. Keep placeholders like {{T1}} and {{Q}} where they belong. Do NOT translate or change proper names.{glossary}
The source and the neighbouring lines are context only: never return them.
Output: JSON only, of the form {{"blocks":[{{"k":"k07","lines":["…"]}}]}} with the one block.{notes}"""


def build_shorten_request(item: dict, src_label: str, tgt_label: str, glossary: list, notes: str = "") -> tuple:
    """(system, user) for one block. item: {key, src_lines, lines, sec, cap, before, after}."""
    g = ("\n   Preserve exactly these terms: " + "; ".join(glossary)) if glossary else ""
    n = ""
    notes = (notes or "").strip()[:NOTES_MAX]
    if notes:
        n = "\nNotes from the user about this film (setting, style, register); follow them:\n" + notes + "\n"
    system = _SHORTEN_SYSTEM.format(tgt=tgt_label, glossary=g, notes=n)
    protected = []
    for ln in item["lines"]:
        core, _tags = protect_tags(ln)
        protected.append(core.replace('"', "{Q}"))
    user = ""
    if item.get("before") or item.get("after"):
        user += "CONTEXT ONLY (neighbouring translated lines; do not change or return them):\n"
        if item.get("before"):
            user += "Before:\n" + "\n".join(item["before"]) + "\n"
        if item.get("after"):
            user += "After:\n" + "\n".join(item["after"]) + "\n"
        user += "\n"
    user += f"SOURCE ({src_label}): " + " / ".join(visible_text(x).strip() for x in item["src_lines"] if x.strip()) + "\n\n"
    user += (f"CURRENT INPUT: shorten this {tgt_label} block to at most {item['cap']} characters "
             f"({item['sec']:.1f} s on screen, {len(protected)} lines).\nSUBTITLES:\n\n"
             f"[{item['key']}] ({item['sec']:.1f} s, max {item['cap']} chars)\n" + "\n".join(protected))
    return system, user


def claude_shorten_block(client, item: dict, src_label: str, tgt_label: str, model_info: dict, glossary: list,
                         usage: "UsageTotals", notes: str = "") -> dict:
    """One block → {"lines": [...]} or {"declined": True} (RF1 rule, no split) or {"error": text}."""
    system, user = build_shorten_request(item, src_label, tgt_label, glossary, notes)
    resp = client.messages.create(
        model=model_info["id"], max_tokens=min(int(model_info.get("max_tokens") or 4000), 4000),
        system=[{"type": "text", "text": system, "cache_control": {"type": "ephemeral"}}],
        messages=[{"role": "user", "content": user}], **_request_options(model_info))
    usage.add(resp.usage)
    if resp.stop_reason == "refusal":
        return {"declined": True}
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    got = _parse_json_blocks(text).get(item["key"])
    if not got or not any(g.strip() for g in got):
        return {"error": t_('rs4.err_no_reply')}
    n = len(item["lines"])
    if len(got) != n:
        got = rewrap(got, n)
    tags = [protect_tags(ln)[1] for ln in item["lines"]]
    lines = [restore_tags(got[k].replace("{Q}", '"').strip(), tags[k]) for k in range(n)]
    lost = [g for g in glossary if g.lower() in " ".join(item["lines"]).lower()
            and g.lower() not in " ".join(lines).lower()]
    if lost:
        return {"error": t_('rs4.err_name_lost', names=", ".join(lost))}
    return {"lines": lines}


def extract_names(client, blocks: list, model_info: dict, src_label: str) -> tuple:
    """Ask the model for proper names found in the subtitles. Returns (names, usage)."""
    usage = UsageTotals()
    script = "\n".join(l.strip() for b in blocks for l in b["text_lines"] if l.strip())
    opts = {}
    if model_info.get("thinking_off") == "disabled":
        opts["thinking"] = {"type": "disabled"}
    elif model_info.get("thinking_off") == "effort":
        opts.setdefault("output_config", {})["effort"] = "low"
    if model_info.get("structured", True):
        opts.setdefault("output_config", {})["format"] = {"type": "json_schema", "schema": _NAMES_SCHEMA}
    resp = client.messages.create(
        model=model_info["id"], max_tokens=8000,
        system=(f"You extract proper names from {src_label} subtitles. Return a JSON object "
                '{"names": [...]} listing every distinct proper name that must stay untranslated '
                "in a subtitle translation: people (full names and surnames as they appear), "
                "companies, schools, universities, institutions, foundations, brands, product names, "
                "streets, venues and titles of works. Exclude countries, continents, nationalities, "
                "well-known cities and regions (they have a translated form), common nouns, job titles "
                "and generic words. "
                "Keep the original spelling and casing. Return JSON only."),
        messages=[{"role": "user", "content": script[:400_000]}],
        **opts,
    )
    usage.add(resp.usage)
    if getattr(resp, "stop_reason", "") == "refusal":                # v0.10.1 (RF1): no names, the run goes on
        usage.declined = True
        return [], usage
    text = "".join(b.text for b in resp.content if getattr(b, "type", "") == "text")
    try:
        data = json.loads(text)
    except Exception:
        m = re.search(r"\{.*\}", text, re.DOTALL)
        data = json.loads(m.group(0)) if m else {"names": []}
    names = parse_glossary("\n".join(str(x) for x in data.get("names", [])))
    return names, usage


# ═══════════════════════════════════════════════════════════════════════
# TRANSLATION  (MyMemory, free)
# ═══════════════════════════════════════════════════════════════════════

_MM_LANG = {"pt-BR": "pt", "pt-PT": "pt", "es-ES": "es", "es-LATAM": "es", "en-US": "en",
            "en-GB": "en", "de-DE": "de", "fr-FR": "fr", "it-IT": "it", "ja-JP": "ja",
            "ko-KR": "ko", "zh-CN": "zh-CN", "zh-TW": "zh-TW", "ar-AR": "ar", "nb-NO": "no",
            "th-TH": "th", "ru-RU": "ru", "uk-UA": "uk", "pl-PL": "pl", "nl-NL": "nl", "sv-SE": "sv",
            "da-DK": "da", "fi-FI": "fi", "cs-CZ": "cs", "hu-HU": "hu", "ro-RO": "ro", "el-GR": "el",
            "tr-TR": "tr", "he-IL": "he", "hi-IN": "hi", "id-ID": "id", "vi-VN": "vi"}


def translate_free(text_lines: list, source_lang: str, target_lang: str,
                   translate_cues: bool = True) -> list:
    requests = _requests()
    src = _MM_LANG.get(source_lang, source_lang.split("-")[0].lower()[:2])
    tgt = _MM_LANG.get(target_lang, target_lang.split("-")[0].lower()[:2])
    results = []
    asked, failed, last_error = 0, 0, None
    for line in text_lines:
        if is_passthrough(line, translate_cues):
            results.append(line)
            continue
        core, tags = protect_tags(line)
        asked += 1
        try:
            url = (f"https://api.mymemory.translated.net/get"
                   f"?q={requests.utils.quote(core)}&langpair={src}|{tgt}")
            data = requests.get(url, timeout=10).json()
            text = str((data.get("responseData") or {}).get("translatedText") or "")
            if str(data.get("responseStatus")) == "429" or "MYMEMORY WARNING" in text.upper():
                raise FreeLimitReached(text or "daily limit reached")     # v0.9.1: stop, do not save the warning
            out = text if str(data.get("responseStatus")) == "200" and text else core
        except FreeLimitReached:
            raise
        except Exception as e:
            failed, last_error, out = failed + 1, e, core
        results.append(restore_tags(out, tags))
    if asked and failed == asked:         # v0.9.1 (X1): not one line answered → the batch failed (retried, then reported)
        raise last_error
    return results


# ═══════════════════════════════════════════════════════════════════════
# QUALITY CONTROL
# ═══════════════════════════════════════════════════════════════════════

def _norm(text: str) -> str:
    return re.sub(r"[^\w]+", " ", _TAG_RE.sub("", text).lower()).strip()


def _word_count(text: str) -> int:
    return len([w for w in re.findall(r"[^\W\d_]{2,}", _TAG_RE.sub("", text))])


def qc_block(src: dict, out: dict, glossary: list, translate_cues: bool) -> list:
    """Issues for one block: list of (kind, detail)."""
    issues = []
    s_lines, o_lines = src["text_lines"], out["text_lines"]
    if len(s_lines) != len(o_lines):
        issues.append(("line_count", f"{len(s_lines)} → {len(o_lines)} lines"))
    translatable = [l for l in s_lines if not is_passthrough(l, translate_cues)]
    if translatable:
        s_text, o_text = " ".join(s_lines), " ".join(o_lines)
        if out.get("_untranslated"):
            issues.append(("untranslated", t_('qc_block.no_translation_returned')))
        elif _norm(s_text) == _norm(o_text) and _word_count(s_text) >= 3:
            issues.append(("unchanged", t_('qc_block.text_identical_to_source')))
        for j, (a, b) in enumerate(zip(s_lines, o_lines)):
            if a.strip() and not is_passthrough(a, translate_cues) and not b.strip():
                issues.append(("empty_line", f"line {j + 1} empty"))
        if re.search(r"\{T\d+\}", o_text):
            issues.append(("placeholder", t_('qc_block.tag_placeholder_left_in_text')))
        miss = glossary_violations(s_text, o_text, glossary)
        if miss:
            issues.append(("name", "missing: " + ", ".join(miss)))
        years = [y for y in re.findall(r"\b(1[89]\d\d|20\d\d)\b", s_text) if y not in o_text]
        if years:
            issues.append(("number", "missing: " + ", ".join(years)))
    return issues


def qc_report(source_blocks: list, out_blocks: list, glossary: list, translate_cues: bool,
              target_code: str = "") -> list:
    """[(index, kind, detail)] for every block with a problem.
    v0.10.2: QC9 wrong alphabet (with a target language; RF1 blocks skipped) and QC10 re-split reply."""
    report = []
    for i, (s, o) in enumerate(zip(source_blocks, out_blocks)):
        for kind, detail in qc_block(s, o, glossary, translate_cues):
            report.append((i, kind, detail))
        if target_code and not o.get("_refused"):
            w = srt_quality.wrong_script(o["text_lines"], target_code, glossary)
            if w:
                report.append((i, "wrong_script", t_('quality.d.script', script=w)))
        if o.get("_resplit"):
            report.append((i, "resplit", t_('quality.d.resplit')))
    return report


# ═══════════════════════════════════════════════════════════════════════
# LANGUAGE LISTS & OPTIONS
# ═══════════════════════════════════════════════════════════════════════

LANGUAGES = [
    ("ar-AR",    "Arabic",                   "🇸🇦"),
    ("zh-CN",    "Chinese — Simplified",     "🇨🇳"),
    ("zh-TW",    "Chinese — Traditional",    "🇹🇼"),
    ("cs-CZ",    "Czech",                    "🇨🇿"),
    ("da-DK",    "Danish",                   "🇩🇰"),
    ("nl-NL",    "Dutch",                    "🇳🇱"),
    ("en-GB",    "English — UK",             "🇬🇧"),
    ("en-US",    "English — US",             "🇺🇸"),
    ("fi-FI",    "Finnish",                  "🇫🇮"),
    ("fr-FR",    "French",                   "🇫🇷"),
    ("de-DE",    "German",                   "🇩🇪"),
    ("el-GR",    "Greek",                    "🇬🇷"),
    ("he-IL",    "Hebrew",                   "🇮🇱"),
    ("hi-IN",    "Hindi",                    "🇮🇳"),
    ("hu-HU",    "Hungarian",                "🇭🇺"),
    ("id-ID",    "Indonesian",               "🇮🇩"),
    ("it-IT",    "Italian",                  "🇮🇹"),
    ("ja-JP",    "Japanese",                 "🇯🇵"),
    ("ko-KR",    "Korean",                   "🇰🇷"),
    ("nb-NO",    "Norwegian",                "🇳🇴"),
    ("pl-PL",    "Polish",                   "🇵🇱"),
    ("pt-BR",    "Portuguese — Brazilian",   "🇧🇷"),
    ("pt-PT",    "Portuguese — European",    "🇵🇹"),
    ("ro-RO",    "Romanian",                 "🇷🇴"),
    ("ru-RU",    "Russian",                  "🇷🇺"),
    ("es-LATAM", "Spanish — Latin American", "🇲🇽"),
    ("es-ES",    "Spanish — European",       "🇪🇸"),
    ("sv-SE",    "Swedish",                  "🇸🇪"),
    ("th-TH",    "Thai",                     "🇹🇭"),
    ("tr-TR",    "Turkish",                  "🇹🇷"),
    ("uk-UA",    "Ukrainian",                "🇺🇦"),
    ("vi-VN",    "Vietnamese",               "🇻🇳"),
]
_LANG_LABEL = {code: label for code, label, _ in LANGUAGES}

BATCH_OPTIONS  = [(10, t_('tables.10_conservative')), (25, t_('tables.25_recommended')), (40, t_('tables.40_fast')), (50, t_('tables.50_max_throughput'))]
WORKER_OPTIONS = [(1, t_('tables.1_safe_sequential')), (3, t_('tables.3_moderate')), (5, t_('tables.5_recommended')), (8, t_('tables.8_high_rate_plan_only'))]
SAMPLE_BLOCKS  = 20


# ═══════════════════════════════════════════════════════════════════════
# HELP TEXT
# ═══════════════════════════════════════════════════════════════════════

HELP_TEXT = t_('help.text', APP_TITLE=APP_TITLE, APP_NAME=APP_NAME, APP_AUTHORS=APP_AUTHORS, APP_LICENCE=APP_LICENCE, APP_CONTACT=APP_CONTACT, p0=APP_REPO_URL.replace("https://", ""))


ENGINE_HELP_TEXT = t_('help.engines')


# ═══════════════════════════════════════════════════════════════════════
# DRAG AND DROP  (v0.10.1 · AF2: WM_DROPFILES; tkinterdnd2 removed)
# ═══════════════════════════════════════════════════════════════════════

class FileDrop:
    """Files dropped onto a top-level window, through the plain shell message WM_DROPFILES.
    Replaces tkinterdnd2: its OLE drop target (RegisterDragDrop) could block for good while
    the window was being built when the previous run of the exe had been ended hard (Task
    Manager, crash, power loss). Copied from MD Converter v0.3.0 (mdc_winsys.FileDrop).
    v0.10.2 (DR1): the window procedure only stores the dropped paths in `pending`; the app takes them with take() from
    an after() timer. It must never call tkinter: Explorer POSTS WM_DROPFILES, so the procedure runs inside Tk's event
    loop (mainloop), and a tkinter call from there (0.10.1: after_idle) loses tkinter's saved thread state, so the next
    Tk callback aborted Python (the exe crashed on every drop)."""

    WM_DROPFILES = 0x0233
    GWLP_WNDPROC = -4

    def __init__(self, hwnd: int):
        self.hwnd = hwnd
        self.pending = collections.deque()      # lists of paths, oldest first; filled by the window procedure only
        self._old = None
        self._proc = None
        if os.name != "nt" or not hwnd:
            return
        import ctypes
        from ctypes import wintypes
        u, sh = ctypes.windll.user32, ctypes.windll.shell32
        lresult = ctypes.c_ssize_t
        wndproc = ctypes.WINFUNCTYPE(lresult, wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
        u.CallWindowProcW.argtypes = [ctypes.c_void_p, wintypes.HWND, wintypes.UINT, wintypes.WPARAM,
                                      wintypes.LPARAM]
        u.CallWindowProcW.restype = lresult
        u.SetWindowLongPtrW.argtypes = [wintypes.HWND, ctypes.c_int, ctypes.c_void_p]
        u.SetWindowLongPtrW.restype = ctypes.c_void_p
        sh.DragQueryFileW.argtypes = [ctypes.c_void_p, wintypes.UINT, ctypes.c_wchar_p, wintypes.UINT]
        sh.DragQueryFileW.restype = wintypes.UINT
        sh.DragFinish.argtypes = [ctypes.c_void_p]
        sh.DragAcceptFiles.argtypes = [wintypes.HWND, wintypes.BOOL]
        self._u, self._sh, self._ct = u, sh, ctypes

        def proc(h, msg, wp, lp):
            if msg == self.WM_DROPFILES:
                paths = []
                try:
                    for i in range(sh.DragQueryFileW(wp, 0xFFFFFFFF, None, 0)):
                        n = sh.DragQueryFileW(wp, i, None, 0)
                        buf = ctypes.create_unicode_buffer(n + 1)
                        sh.DragQueryFileW(wp, i, buf, n + 1)
                        paths.append(buf.value)
                finally:
                    sh.DragFinish(wp)
                if paths:
                    self.pending.append(paths)    # nothing else here: no tkinter call (see the class note)
                return 0
            return u.CallWindowProcW(self._old, h, msg, wp, lp)

        self._proc = wndproc(proc)   # kept on self: the window calls it until release()
        self._old = u.SetWindowLongPtrW(hwnd, self.GWLP_WNDPROC, ctypes.cast(self._proc, ctypes.c_void_p))
        if self._old:
            sh.DragAcceptFiles(hwnd, True)
        else:
            self._proc = None

    @property
    def active(self) -> bool:
        return self._proc is not None

    def take(self):
        """The oldest drop not yet handled (a list of paths), or None. Call it on the Tk thread, outside the window
        procedure (an after() timer)."""
        return self.pending.popleft() if self.pending else None

    def release(self) -> None:
        """Gives the window its own procedure back (before it is destroyed)."""
        if self._proc is None:
            return
        try:
            self._sh.DragAcceptFiles(self.hwnd, False)
            self._u.SetWindowLongPtrW(self.hwnd, self.GWLP_WNDPROC, self._old)
        except Exception:
            pass
        self._proc = None


def open_in_file_manager(folder) -> None:
    """LX1: a folder in the desktop's file manager on Linux (xdg-open) and macOS (open); raises when neither works."""
    cmd = ["open" if sys.platform == "darwin" else "xdg-open", str(folder)]
    try:
        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                         start_new_session=True)
    except OSError:
        if not webbrowser.open(Path(folder).as_uri()):
            raise


def hwnd_of(tk_widget_id: int) -> int:
    """Top-level window handle for a Tk winfo_id() (as MD Converter)."""
    if os.name != "nt":
        return 0
    import ctypes
    return ctypes.windll.user32.GetParent(tk_widget_id) or tk_widget_id


def _clean_dnd_path(raw: str) -> str:
    raw = raw.strip()
    if raw.startswith("{") and raw.endswith("}"):
        raw = raw[1:-1]
    if raw.startswith("file:///"):
        from urllib.parse import unquote
        raw = unquote(raw[8:])
        if not re.match(r"^[A-Za-z]:", raw):
            raw = "/" + raw
    return raw


# ═══════════════════════════════════════════════════════════════════════
# SMALL UI HELPERS
# ═══════════════════════════════════════════════════════════════════════

class Tooltip:
    """Hover tooltip: appears after a short delay, disappears on leave or click."""

    def __init__(self, widget, text, delay_ms=550):
        self.widget, self.text, self.delay = widget, text, delay_ms
        self._after = None
        self._tip = None
        widget.bind("<Enter>", self._schedule, add="+")
        widget.bind("<Leave>", self._hide, add="+")
        widget.bind("<ButtonPress>", self._hide, add="+")

    def _schedule(self, _e=None):
        self._cancel()
        self._after = self.widget.after(self.delay, self._show)

    def _cancel(self):
        if self._after:
            try:
                self.widget.after_cancel(self._after)
            except Exception:
                pass
            self._after = None

    def _show(self):
        if self._tip or not self.text:
            return
        try:
            x = self.widget.winfo_rootx() + 12
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 6
        except Exception:
            return
        tip = tk.Toplevel(self.widget)
        tip.wm_overrideredirect(True)
        tip.attributes("-topmost", True)
        tk.Label(tip, text=self.text, font=FONTS["tiny"], fg=COLORS["text_bright"],
                 bg="#2a3550", padx=8, pady=5, justify="left", wraplength=320,
                 highlightbackground=COLORS["accent"], highlightthickness=1).pack()
        tip.wm_geometry(f"+{x}+{y}")
        self._tip = tip

    def _hide(self, _e=None):
        self._cancel()
        if self._tip:
            try:
                self._tip.destroy()
            except Exception:
                pass
            self._tip = None


def _no_wheel(widget):
    """Stop the mouse wheel from changing a combobox/spinbox under the pointer."""
    widget.bind("<MouseWheel>", lambda e: "break")


# ═══════════════════════════════════════════════════════════════════════
# MAIN APP  (v0.9.0 · G1 layout: toolbar · adjustable left/right division · Subtitles table · status bar)
# ═══════════════════════════════════════════════════════════════════════

_GEOMETRY_RE = re.compile(r"^(\d{3,4})x(\d{3,4})([+-]\d+)([+-]\d+)$")
DEFAULT_GEOMETRY = "1280x800"
MIN_SIZE = (1100, 700)
DEFAULT_LEFT_PX = 330            # v0.10.1 (LY1): the left column holds only the subtitle and its numbers (was 460)
LEFT_MIN_PX, RIGHT_MIN_PX, LEFT_MAX_SHARE = 300, 765, 0.60     # right minimum = the width checked at 1100 × 700
LAYOUT_ID = "ly1"                # a divider position saved before LY1 is ignored once
TAB_NAMES_LY1 = ("overview", "translate", "sync", "fix", "convert", "log")
SAMPLE_WHERE = [("middle", "middle"), ("start", "start")]
OUTPUT_FORMATS = [("same", t_('tables.same_as_the_source_ass_stays')), ("srt", t_('tables.always_srt'))]
OUTPUT_ENCODINGS = [("utf-8-sig", t_('tables.utf_8_with_bom_recommended')), ("utf-8", t_('tables.utf_8_without_bom')),
                    ("same", t_('tables.same_as_the_source'))]
ENGINES = [("claude", "Claude (Anthropic)"), ("free", t_('tables.mymemory_free'))]


def clamp_left(width_px: int, left_px: int) -> int:
    """The divider position allowed for a window body of `width_px`."""
    hi = min(int(width_px * LEFT_MAX_SHARE), width_px - RIGHT_MIN_PX)
    return max(LEFT_MIN_PX, min(left_px, max(LEFT_MIN_PX, hi)))


def program_path() -> str:
    """The running program file. Running from source: the Python interpreter. PyInstaller: sys.executable is the exe.
    Nuitka (NB1): sys.executable names a python.exe in the program folder that does NOT exist (found in the v0.10.1
    build: Restart now failed with WinError 2), so the exe's real path comes from Windows (GetModuleFileNameW)."""
    if IS_COMPILED:
        if os.name == "nt":
            try:
                import ctypes
                buf = ctypes.create_unicode_buffer(32768)
                n = ctypes.windll.kernel32.GetModuleFileNameW(None, buf, len(buf))
                if 0 < n < len(buf) and os.path.isfile(buf.value):
                    return buf.value
            except Exception:
                pass
        return os.path.abspath(sys.argv[0])
    return sys.executable


def _set_dpi_awareness():
    """Sharp text on 125 % / 150 % displays (Windows). Must run before the first Tk window."""
    if os.name != "nt":
        return
    try:
        import ctypes
        try:
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            ctypes.windll.user32.SetProcessDPIAware()
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(APP_ID)
    except Exception:
        pass


def asset_path(name: str) -> Path:
    """assets/ next to the app, or inside the frozen exe (PyInstaller's _MEIPASS)."""
    base = Path(getattr(sys, "_MEIPASS", "")) if IS_FROZEN and getattr(sys, "_MEIPASS", None) else APP_DIR
    return base / "assets" / name


# ── v0.9.1: Windows title bar (X4 icon, X6 dark) — every call is optional and never raises ──

_HICONS = {}       # (path, size) → icon handle, kept for the life of the app


def _win_frame(win) -> int:
    """The Windows frame (title bar owner) of a Tk toplevel, or 0."""
    try:
        return int(win.wm_frame(), 16)
    except Exception:
        return 0


def _colorref(hex_colour: str) -> int:
    """'#1a2331' → 0x0031231a (Windows COLORREF is 0x00BBGGRR)."""
    h = hex_colour.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    return (b << 16) | (g << 8) | r


def set_window_icons(win) -> bool:
    """Title bar: the transparent small icon (ICON_SMALL); taskbar / Alt+Tab: the tile (ICON_BIG)."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        from ctypes import wintypes
        small, big = asset_path("icon-small.ico"), asset_path("icon.ico")
        hwnd = _win_frame(win)
        if not hwnd or not small.exists() or not big.exists():
            return False
        user32 = ctypes.windll.user32
        user32.LoadImageW.restype = wintypes.HANDLE
        user32.LoadImageW.argtypes = [wintypes.HINSTANCE, wintypes.LPCWSTR, wintypes.UINT, ctypes.c_int,
                                      ctypes.c_int, wintypes.UINT]
        user32.SendMessageW.restype = ctypes.c_ssize_t
        user32.SendMessageW.argtypes = [wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM]

        def load(path, size):
            key = (str(path), size)
            if key not in _HICONS:
                _HICONS[key] = user32.LoadImageW(None, str(path), 1, size, size, 0x10)   # IMAGE_ICON, LR_LOADFROMFILE
            return _HICONS[key]
        hs = load(small, user32.GetSystemMetrics(49))        # SM_CXSMICON: 16 / 20 / 24 / 32 px with the scaling
        hb = load(big, user32.GetSystemMetrics(11))          # SM_CXICON
        if not hs or not hb:
            return False
        user32.SendMessageW(hwnd, 0x0080, 0, hs)             # WM_SETICON, ICON_SMALL
        user32.SendMessageW(hwnd, 0x0080, 1, hb)             # WM_SETICON, ICON_BIG
        return True
    except Exception:
        return False


def set_dark_title_bar(win, on: bool = True) -> bool:
    """Windows 10 1809+ / 11: dark title bar; on Windows 11 it takes the toolbar colour. Older Windows: no change."""
    if os.name != "nt":
        return False
    try:
        import ctypes
        hwnd = _win_frame(win)
        if not hwnd:
            return False
        dwm = ctypes.windll.dwmapi
        val = ctypes.c_int(1 if on else 0)
        ok = dwm.DwmSetWindowAttribute(hwnd, 20, ctypes.byref(val), 4) == 0          # DWMWA_USE_IMMERSIVE_DARK_MODE
        if not ok:
            ok = dwm.DwmSetWindowAttribute(hwnd, 19, ctypes.byref(val), 4) == 0      # Windows 10 1809–1909
        if sys.getwindowsversion().build >= 22000:
            default = 0xFFFFFFFF                                                     # DWMWA_COLOR_DEFAULT
            cap = ctypes.c_uint(_colorref(COLORS["bg_card"]) if on else default)
            txt = ctypes.c_uint(_colorref(COLORS["text"]) if on else default)
            dwm.DwmSetWindowAttribute(hwnd, 35, ctypes.byref(cap), 4)               # DWMWA_CAPTION_COLOR
            dwm.DwmSetWindowAttribute(hwnd, 36, ctypes.byref(txt), 4)               # DWMWA_TEXT_COLOR
        # repaint the frame now (SWP_NOSIZE | SWP_NOMOVE | SWP_NOZORDER | SWP_FRAMECHANGED)
        ctypes.windll.user32.SetWindowPos(hwnd, None, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0004 | 0x0020)
        return ok
    except Exception:
        return False


def app_version_info(tk_patchlevel: str = "") -> str:
    """One line for bug reports (About → Copy). Nothing is sent anywhere."""
    if os.name == "nt":
        try:
            osname = f"Windows (build {sys.getwindowsversion().build})"
        except Exception:
            osname = "Windows"
    else:
        osname = sys.platform
    return " · ".join(p for p in (f"{APP_NAME} {APP_VERSION.lstrip('v')}",
                                  (t_('app_version_info.windows_exe') if os.name == "nt" else
                                   t_('app_version_info.linux_build')) if IS_FROZEN else
                                  t_('app_version_info.running_from_source'), osname,
                                  f"Python {sys.version.split()[0]}",
                                  f"Tk {tk_patchlevel}" if tk_patchlevel else "") if p)


# ═══════════════════════════════════════════════════════════════════════
# ERROR LOG, DIAGNOSTICS AND RUN LOGS  (v0.10.2 · AF4 / X4, decision 32 and Q14)
# ═══════════════════════════════════════════════════════════════════════
# Plain file writes with our own rotation: logging.handlers is not used (it pulls pywin32 into a frozen build).
ENV_LOGS = "SRT_STUDIO_LOGS_DIR"          # tests and tools: another logs folder (never the user's)
APP_LOG_MAX = 1_000_000                   # app.log rotates at about 1 MB, keeping app.log.1 … app.log.3
APP_LOG_KEEP = 3
RUN_LOGS_KEEP = 200                       # the newest 200 run logs are kept
_log_lock = threading.Lock()


def logs_dir() -> Path:
    env = os.environ.get(ENV_LOGS, "").strip()
    return Path(env) if env else Path.home() / ".srt_studio" / "logs"


def write_app_log(text: str, level: str = "ERROR") -> Path:
    """Append to logs/app.log (rotated). Never raises: logging must not break the app."""
    path = logs_dir() / "app.log"
    try:
        with _log_lock:
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() and path.stat().st_size > APP_LOG_MAX:
                for k in range(APP_LOG_KEEP, 0, -1):
                    src = path if k == 1 else path.with_name(f"app.log.{k - 1}")
                    dst = path.with_name(f"app.log.{k}")
                    if src.exists():
                        if dst.exists():
                            dst.unlink()
                        src.rename(dst)
            stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            with open(path, "a", encoding="utf-8") as f:
                f.write(f"{stamp} {level} {threading.current_thread().name} {scrub_secrets(text).rstrip()}\n")
    except OSError:
        pass
    return path


def log_exception(where: str, exc_type, exc, tb) -> None:
    import traceback
    write_app_log(f"{where}: " + "".join(traceback.format_exception(exc_type, exc, tb)))


def install_error_hooks() -> None:
    """Unhandled exceptions of the main thread and of worker threads go to app.log (also in the windowed exe)."""
    old_sys, old_thr = sys.excepthook, threading.excepthook

    def sys_hook(t, e, tb):
        log_exception("unhandled", t, e, tb)
        try:
            old_sys(t, e, tb)
        except Exception:
            pass

    def thr_hook(args):
        log_exception(f"thread {getattr(args.thread, 'name', '?')}", args.exc_type, args.exc_value, args.exc_traceback)
        try:
            old_thr(args)
        except Exception:
            pass
    sys.excepthook = sys_hook
    threading.excepthook = thr_hook


def last_log_lines(n: int = 20) -> list:
    path = logs_dir() / "app.log"
    try:
        return path.read_text(encoding="utf-8", errors="replace").splitlines()[-n:]
    except OSError:
        return []


def diagnostics_text(version_line: str, paths: dict, secrets=()) -> str:
    """About → Copy diagnostics: version, exe / source, Windows, Python, Tk, the paths and the last 20 log lines,
    with every API key masked (the known keys too, whatever their shape)."""
    import platform
    lines = [version_line, f"Platform: {platform.platform()}", f"Python: {sys.version.split()[0]} ({sys.executable})"]
    lines += [f"{k}: {v}" for k, v in paths.items()]
    tail = last_log_lines(20)
    lines.append(t_('af4.diag_last_lines', n=len(tail)))
    lines += tail or ["-"]
    text = "\n".join(lines)
    for s in secrets:
        s = (s or "").strip()
        if len(s) >= 8:
            text = text.replace(s, s[:7] + "…")
    return scrub_secrets(text)


class RunLog:
    """One translation or sync run, written line by line as it goes (a failed run still leaves its log). Settings,
    each batch's result and retries, refusals, QC counts, cost and how the run ended. Never subtitle text, never a
    key: callers pass counts, names of settings and short error kinds only (and scrub_secrets runs on every line)."""

    def __init__(self, kind: str, source_name: str):
        d = logs_dir() / "runs"
        stamp = datetime.now().strftime("%Y-%m-%d %H-%M-%S")
        safe = re.sub(r'[\\/:*?"<>|]+', "_", Path(source_name or "subtitle").stem)[:80]
        self.path = d / f"{stamp} {kind} {safe}.log"
        k = 2
        while self.path.exists():                      # two runs in the same second: never one file
            self.path = d / f"{stamp} {kind} {safe} ({k}).log"
            k += 1
        self.lock = threading.Lock()
        try:
            d.mkdir(parents=True, exist_ok=True)
            prune_run_logs(d)
        except OSError:
            self.path = None

    def event(self, name: str, **fields):
        if self.path is None:
            return
        parts = " ".join(f"{k}={v}" for k, v in fields.items() if v is not None and v != "")
        line = f"{datetime.now().strftime('%H:%M:%S')} {name} {parts}".rstrip()
        try:
            with self.lock, open(self.path, "a", encoding="utf-8") as f:
                f.write(scrub_secrets(line) + "\n")
        except OSError:
            pass

    def copy_next_to(self, output_path: str):
        """Q14: the optional copy `<output name>.log` next to the saved file."""
        if self.path is None or not output_path:
            return None
        try:
            dst = Path(output_path).with_suffix(Path(output_path).suffix + ".log")
            dst.write_bytes(self.path.read_bytes())
            return dst
        except OSError:
            return None


def prune_run_logs(folder: Path, keep: int = RUN_LOGS_KEEP):
    logs = sorted(folder.glob("*.log"), key=lambda p: p.stat().st_mtime, reverse=True)
    for p in logs[keep:]:
        try:
            p.unlink()
        except OSError:
            pass


# ═══════════════════════════════════════════════════════════════════════
# SINGLE INSTANCE  (v0.10.2 · AF5 / X5, after AF2)
# ═══════════════════════════════════════════════════════════════════════
# A named mutex keyed to the settings file (the profile): a test or a harness run with another home never meets the
# user's window. A second start writes the files it was given into the first one's inbox, brings that window
# forward and exits. MD Converter's SingleInstance, with an inbox for the file argument.
INBOX_POLL_MS = 500


def instance_key(config_path) -> str:
    import hashlib
    return hashlib.sha1(os.path.normcase(os.path.abspath(str(config_path))).encode("utf-8")).hexdigest()[:12]


def instance_folder(config_path=None) -> Path:
    cp = Path(config_path or CONFIG_PATH)
    return cp.parent / ".srt_studio" / "instance" / instance_key(cp)


class SingleInstance:
    def __init__(self, config_path=None):
        self.name = "Local\\SRTStudio.SingleInstance." + instance_key(config_path or CONFIG_PATH)
        self.handle = None
        self.already = False
        if os.name == "nt":
            import ctypes
            k32 = ctypes.windll.kernel32
            k32.CreateMutexW.restype = ctypes.c_void_p
            self.handle = k32.CreateMutexW(None, False, self.name)
            self.already = k32.GetLastError() == 183             # ERROR_ALREADY_EXISTS

    def release(self):
        if os.name == "nt" and self.handle:
            import ctypes
            ctypes.windll.kernel32.CloseHandle(ctypes.c_void_p(self.handle))
            self.handle = None


def post_to_inbox(folder: Path, paths: list) -> Path:
    """The second start's request: the files to open (may be empty: then only 'come forward')."""
    inbox = Path(folder) / "inbox"
    inbox.mkdir(parents=True, exist_ok=True)
    f = inbox / f"{time.time_ns()}-{os.getpid()}.json"
    tmp = f.with_suffix(".tmp")
    tmp.write_text(json.dumps({"paths": [str(p) for p in paths]}), encoding="utf-8")
    os.replace(tmp, f)
    return f


def take_inbox(folder: Path) -> list:
    """Read and remove every waiting request (oldest first). Returns the list of paths asked for."""
    out = []
    inbox = Path(folder) / "inbox"
    for f in sorted(inbox.glob("*.json")) if inbox.is_dir() else []:
        try:
            out += [p for p in json.loads(f.read_text(encoding="utf-8")).get("paths", []) if isinstance(p, str)]
        except (OSError, ValueError):
            pass
        try:
            f.unlink()
        except OSError:
            pass
    return out


def bring_window_forward(folder: Path) -> bool:
    """Restore and raise the first instance's window (its handle is in window.json)."""
    if os.name != "nt":
        return False
    try:
        hwnd = int(json.loads((Path(folder) / "window.json").read_text(encoding="utf-8"))["hwnd"])
    except (OSError, ValueError, KeyError, TypeError):
        return False
    import ctypes
    user32 = ctypes.windll.user32
    if not user32.IsWindow(hwnd):
        return False
    user32.ShowWindow(hwnd, 9)                                    # SW_RESTORE
    user32.SetForegroundWindow(hwnd)
    return True


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        cfg = load_config()
        self._cfg = cfg
        try:
            self._scale = float(self.tk.call("tk", "scaling")) / (96 / 72)
        except Exception:
            self._scale = 1.0
        win = cfg.get("window") if isinstance(cfg.get("window"), dict) else {}
        geo = win.get("geometry") or cfg.get("window_geometry", "")
        self.geometry(geo if _GEOMETRY_RE.match(geo or "") else self._geo_default())
        self.minsize(self.px(MIN_SIZE[0]), self.px(MIN_SIZE[1]))
        self.configure(bg=COLORS["bg_dark"])
        self._set_icon()

        self.catalog = Catalog(cfg)

        # State
        self.doc               = None
        self.source_blocks     = []
        self.translated_blocks = []      # what was written (incl. the AI notice)
        self._tr_lines         = {}      # source index → translated lines (for the table)
        self._flags            = {}      # source index → [qc kinds]
        self.context_blocks    = []
        self.qc_issues         = []
        self.problems          = []
        self._repair_log       = []
        self.input_path        = ""
        self._origin           = None      # v0.10.0 (S5): {"video", "track", "label"} for a track from a video
        self.context_path      = ""
        self.output_path       = ""
        self._last_saved       = ""
        self._last_output_dir  = cfg.get("last_output_dir", "")
        self._api_key          = cfg.get("api_key") or os.environ.get("ANTHROPIC_API_KEY", "")
        self._settings_dlg     = None
        self._detected_code    = ""
        self._enc_short        = ""
        self._recent           = prune_recent(cfg.get("recent_files") or [])
        self._cost_history     = cfg.get("cost_history") or []
        self._left_ratio       = (float(win.get("left_ratio") or 0) or None) if win.get("layout") == LAYOUT_ID else None
        self._enc_choices      = dict(cfg.get("encoding_choices") or {})   # v0.10.1 (EN1): sha256 → code page
        self._names            = ""        # v0.10.1 (LY1): the names list of the loaded subtitle (model, no widget)
        self._names_win        = None      # the Names window while it is open
        self._names_busy       = False     # auto-detect running

        # Vars
        self.source_lang    = tk.StringVar(value=cfg.get("source_lang", "en-US"))
        self.target_lang    = tk.StringVar(value=cfg.get("target_lang", "pt-BR"))
        self.engine         = tk.StringVar(value=cfg.get("engine", "claude"))
        self.claude_model   = tk.StringVar(value=self.catalog.pick_default(cfg.get("claude_model", "")))
        self.same_folder    = tk.BooleanVar(value=cfg.get("same_folder", False))
        self.translate_cues = tk.BooleanVar(value=cfg.get("translate_cues", True))
        self.batch_size     = tk.IntVar(value=int(cfg.get("batch_size", 25)))
        self.workers        = tk.IntVar(value=int(cfg.get("workers", 5)))
        self.finish_message = tk.BooleanVar(value=cfg.get("finish_message", True))
        self.output_format  = tk.StringVar(value=cfg.get("output_format", "same"))
        self.output_enc     = tk.StringVar(value=cfg.get("output_encoding", "utf-8-sig"))
        rtl = cfg.get("rtl_output") if isinstance(cfg.get("rtl_output"), dict) else {}      # v0.10.1 (RT1)
        self.rtl_on         = tk.BooleanVar(value=rtl.get("enabled", True))
        self.rtl_method     = tk.StringVar(value=rtl.get("method", "smart") if rtl.get("method") in
                                           ("smart", "basic", "off") else "smart")
        notice = cfg.get("ai_notice") if isinstance(cfg.get("ai_notice"), dict) else {}
        self.notice_on      = tk.BooleanVar(value=notice.get("enabled", True))
        self.notice_text    = tk.StringVar(value=notice.get("text", ""))
        self.notice_secs    = tk.IntVar(value=int(notice.get("seconds", 4)))
        self.remove_ads     = tk.BooleanVar(value=cfg.get("remove_ads", True))
        self._ad_extra      = list(cfg.get("ad_patterns_extra") or [])
        self.sample_from    = tk.StringVar(value=cfg.get("sample_from", "middle"))
        self.dark_title     = tk.BooleanVar(value=cfg.get("dark_title_bar", True))          # v0.9.1 (X6)
        self.ui_language    = tk.StringVar(value=cfg.get("ui_language") if cfg.get("ui_language") in
                                           UI_LANGUAGE_SETTINGS else "auto")                # v0.10.1 (UI1)
        self.check_updates  = tk.BooleanVar(value=cfg.get("check_updates", False))          # v0.9.1 (X11)
        self.sync_check_on_load = tk.BooleanVar(value=cfg.get("sync_check_on_load", True))  # v0.10.0 (S2)
        rl = cfg.get("run_log") if isinstance(cfg.get("run_log"), dict) else {}             # v0.10.2 (AF4, Q10 7)
        self.run_log_on = tk.BooleanVar(value=rl.get("enabled", True))
        self.run_log_copy = tk.BooleanVar(value=rl.get("copy_next_to_output", False))
        qcfg = cfg.get("quality") if isinstance(cfg.get("quality"), dict) else {}           # v0.10.2 (RS1)
        self.quality_profile = tk.StringVar(value=qcfg.get("profile") if qcfg.get("profile") in
                                            srt_quality.QUALITY_SOURCES else "streaming")
        self._quality_custom = dict(qcfg.get("custom") or {}) if isinstance(qcfg.get("custom"), dict) else {}
        self._ffmpeg_path   = cfg.get("ffmpeg_path", "")                                     # v0.10.0 (S3)
        self._last_update_check = cfg.get("last_update_check", "")
        self._skipped_version   = cfg.get("skipped_version", "")
        self._cols_user     = False      # v0.9.1 (X7): the user dragged a column edge for this file
        self.progress_var   = tk.DoubleVar(value=0)
        self.status_text    = tk.StringVar(value=t_('init.open_a_subtitle_to_begin_ctrl'))
        self._catalog_status = tk.StringVar(value="")
        self._names_count   = tk.StringVar(value=t_('init.0_names'))
        self._names_status  = tk.StringVar(value="")          # v0.10.1 (LY1): last names action (load, detect…)
        self.is_translating = False
        self.cancel_flag    = False
        self.cost_ledger    = CostLedger()
        self._last_est      = {}
        self._saved_glossary = cfg.get("glossary", "")
        self._filter        = tk.StringVar(value="all")
        self._search        = tk.StringVar(value="")

        self._ui_queue = queue.Queue()
        self._build_ui()
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.after(40, self._drain_ui_queue)

        self.claude_model.trace_add("write", lambda *_: self._refresh_cost())
        self.target_lang.trace_add("write", lambda *_: (self._update_output_line(), self._refresh_cost(),
                                                         self._update_table_headings(),
                                                         self._update_target_track_note()))
        self.source_lang.trace_add("write", lambda *_: self._update_table_headings())
        for v in (self.translate_cues, self.batch_size):
            v.trace_add("write", lambda *_: (self._update_options_summary(), self._refresh_cost()))
        for v in (self.workers, self.same_folder, self.notice_on, self.sample_from, self.output_format):
            v.trace_add("write", lambda *_: (self._update_options_summary(), self._update_output_line()))
        self.engine.trace_add("write", self._on_engine_change)
        self._filter.trace_add("write", lambda *_: self._fill_table())
        self._search.trace_add("write", lambda *_: self._fill_table())
        self._on_engine_change()
        self._update_options_summary()
        self._update_names_count()
        self._show_empty_state()
        self._bind_keys()
        self._decorate(self)
        self.after(300, self._startup_refresh)

    # ── scaling helpers ──────────────────────────────────────────────

    def px(self, n: float) -> int:
        return int(round(n * self._scale))

    def _geo_default(self) -> str:
        w, h = self.px(1280), self.px(800)
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        w, h = min(w, sw - 40), min(h, sh - 80)
        return f"{w}x{h}+{max(0, (sw - w) // 2)}+{max(0, (sh - h) // 3)}"

    def _set_icon(self):
        self._icons = {}
        try:
            ico = asset_path("icon.ico")
            if os.name == "nt" and ico.exists():
                self.iconbitmap(default=str(ico))
            pngs = [asset_path(f"icon-{s}.png") for s in (16, 32, 48, 256)]
            imgs = [tk.PhotoImage(file=str(p)) for p in pngs if p.exists()]
            if imgs:
                self.iconphoto(True, *imgs)
            for s in (20, 64):
                p = asset_path(f"icon-{s}.png")
                if p.exists():
                    self._icons[s] = tk.PhotoImage(file=str(p))
        except Exception:
            pass

    def _decorate(self, win):
        """v0.9.1: title-bar icon (X4) and dark title bar (X6) for the main window and every app dialog."""
        try:
            win.update_idletasks()
        except tk.TclError:
            return
        set_window_icons(win)
        if self.dark_title.get():
            set_dark_title_bar(win, True)

    def _apply_dark_title(self):
        on = self.dark_title.get()
        for w in [self] + [c for c in self.winfo_children() if isinstance(c, tk.Toplevel)]:
            set_dark_title_bar(w, on)

    # ── Cross-thread UI updates ──────────────────────────────────────

    def _post(self, fn):
        """Run fn on the Tk main thread (safe to call from worker threads)."""
        self._ui_queue.put(fn)

    def _drain_ui_queue(self):
        try:
            while True:
                fn = self._ui_queue.get_nowait()
                try:
                    fn()
                except Exception:
                    pass
        except queue.Empty:
            pass
        try:
            self.after(40, self._drain_ui_queue)
        except tk.TclError:
            pass

    # ── Lifecycle ────────────────────────────────────────────────────

    def _int(self, var, default, lo, hi) -> int:
        """Safe read of an IntVar bound to a spinbox (empty/invalid text → default)."""
        try:
            v = int(var.get())
        except (tk.TclError, ValueError):
            return default
        return max(lo, min(hi, v))

    def _settings_snapshot(self) -> dict:
        return {
            "api_key":           self._api_key,
            "claude_model":      self.claude_model.get(),
            "source_lang":       self.source_lang.get(),
            "target_lang":       self.target_lang.get(),
            "engine":            self.engine.get(),
            "batch_size":        self._int(self.batch_size, 25, 5, 60),
            "workers":           self._int(self.workers, 5, 1, 8),
            "same_folder":       self.same_folder.get(),
            "translate_cues":    self.translate_cues.get(),
            "last_output_dir":   self._last_output_dir,
            "glossary":          {"file": self.input_path, "names": self._glossary_text()},
            "finish_message":    self.finish_message.get(),
            "output_format":     self.output_format.get(),
            "output_encoding":   self.output_enc.get(),
            "rtl_output":        {"enabled": self.rtl_on.get(), "method": self.rtl_method.get()},     # RT1
            "ai_notice":        {"enabled": self.notice_on.get(), "text": self.notice_text.get(),
                                  "seconds": self._int(self.notice_secs, 4, 2, 10)},
            "remove_ads":        self.remove_ads.get(),
            "ad_patterns_extra": self._ad_extra,
            "sample_from":       self.sample_from.get(),
            "dark_title_bar":    self.dark_title.get(),
            "ui_language":       self.ui_language.get(),                                   # v0.10.1 (UI1)
            "check_updates":     self.check_updates.get(),
            "sync_check_on_load": self.sync_check_on_load.get(),
            "run_log":           {"enabled": self.run_log_on.get(),                            # v0.10.2 (AF4)
                                  "copy_next_to_output": self.run_log_copy.get()},
            "quality":           {"profile": self.quality_profile.get(),                       # v0.10.2 (RS1)
                                  "custom": dict(self._quality_custom)},
            "ffmpeg_path":       self._ffmpeg_path,
            "last_update_check": self._last_update_check,
            "skipped_version":   self._skipped_version,
            "recent_files":      self._recent,
            "window":            {"geometry": self.winfo_geometry(), "left_ratio": self._left_ratio,
                                  "tab": self._current_tab_name(), "layout": LAYOUT_ID},
        }

    # SINGLE INSTANCE (v0.10.2 · AF5) ─────────────────────────────────────────────────────────
    def _attach_instance(self, si, folder: Path):
        """Called by main() (and the harness): keep the mutex, publish the window handle, read the inbox."""
        self._instance, self._instance_dir = si, Path(folder)
        try:
            self._instance_dir.mkdir(parents=True, exist_ok=True)
            hwnd = hwnd_of(self.winfo_id())                        # the top-level frame (as FileDrop)
            (self._instance_dir / "window.json").write_text(json.dumps({"hwnd": int(hwnd), "pid": os.getpid()}),
                                                            encoding="utf-8")
        except OSError:
            pass
        self._inbox_timer = self.after(INBOX_POLL_MS, self._poll_inbox)

    def _poll_inbox(self):
        self._inbox_timer = None
        d = getattr(self, "_instance_dir", None)
        if d is None:
            return
        paths = take_inbox(d)
        if paths:
            self._log(t_('af5.second_start', n=len(paths)), "info")
            self._open_paths(paths)
        self._inbox_timer = self.after(INBOX_POLL_MS, self._poll_inbox)

    def _open_paths(self, paths: list):
        """A file passed on the command line or by a second start: a subtitle or a video, like a drop."""
        try:
            self.deiconify()
            self.lift()
            self.focus_force()
        except tk.TclError:
            pass
        files = [p for p in paths if p and Path(p).is_file()]
        if files and not self.is_translating:
            self._load_source_file(files[0])

    def _release_instance(self):
        """Before another copy may start (close, Restart now, an update's "Start it now?"): stop the inbox timer,
        remove window.json and release the mutex."""
        t = getattr(self, "_inbox_timer", None)
        if t:
            try:
                self.tk.call("after", "cancel", t)                    # CLAUDE.md 4: cancel in Tcl
            except tk.TclError:
                pass
            self._inbox_timer = None
        d = getattr(self, "_instance_dir", None)
        if d is not None:
            try:
                (d / "window.json").unlink()
            except OSError:
                pass
        si = getattr(self, "_instance", None)
        if si is not None:
            si.release()
            self._instance = None

    def report_callback_exception(self, exc, val, tb):
        """v0.10.2 (AF4): an exception in a Tk callback is written to logs/app.log and shown in the Log."""
        log_exception("Tk callback", exc, val, tb)
        try:
            self._log(t_('af4.callback_error', e=f"{exc.__name__}: {val}"), "error")
        except Exception:
            pass

    def _on_close(self):
        save_config(self._settings_snapshot())
        self._release_instance()                 # v0.10.2 (AF5): before any restart or update starts a new copy
        if getattr(self, "_drop_after", None):   # v0.10.2 (DR1): the drop timer, cancelled in Tcl before release()
            try:
                self.tk.call("after", "cancel", self._drop_after)
            except tk.TclError:
                pass
            self._drop_after = None
        if getattr(self, "_file_drop", None) is not None:    # v0.10.1 (AF2): give the window its procedure back
            self._file_drop.release()
        if getattr(self, "_pl_after", None):     # v0.10.1 (PG1): cancel in Tcl (CLAUDE.md section 4)
            try:
                self.tk.call("after", "cancel", self._pl_after)
            except tk.TclError:
                pass
            self._pl_after = None
        self.destroy()

    def _startup_refresh(self):
        for w in CONFIG_WARNINGS:
            self._log(w, "warn")
        CONFIG_WARNINGS.clear()
        if isinstance(self._saved_glossary, str) and self._saved_glossary.strip():
            self._log(t_('startup_refresh.the_names_list_saved_by_v0'), "info")
        self._log(t_('startup_refresh.models_p0_p1_prices_p2', p0=len(self.catalog.models), p1=source_ui(self.catalog.models_source), p2=source_ui(self.catalog.prices_source))
                  + (t_('startup_refresh.pricing_json_override_active') if self.catalog.override else ""), "info")
        if self.catalog.override:
            self._log(t_('startup_refresh.price_override_file_pricing_override_path', PRICING_OVERRIDE_PATH=PRICING_OVERRIDE_PATH), "info")
        if self.catalog.prices_stale() or (self.catalog.models_stale() and self._api_key.strip()):
            self._refresh_catalog(force=False)
        if self.check_updates.get() and self._last_update_check != datetime.now().strftime("%Y-%m-%d"):
            self._check_for_updates(manual=False)

    # ── Styles & small widget helpers ────────────────────────────────

    def _style(self):
        style = ttk.Style()
        style.theme_use("default")
        C = COLORS
        style.configure("Lang.TCombobox", fieldbackground=C["bg_input"], background=C["bg_input"],
                        foreground=C["text"], selectbackground=C["bg_input"], selectforeground=C["text_bright"],
                        arrowcolor=C["text_dim"], bordercolor=C["border"], lightcolor=C["border"],
                        darkcolor=C["border"], padding=(6, 3))
        style.map("Lang.TCombobox", fieldbackground=[("readonly", C["bg_input"]), ("disabled", C["bg_card"])],
                  foreground=[("readonly", C["text"]), ("disabled", C["text_dim"])])
        self.option_add("*TCombobox*Listbox.background", C["bg_input"])
        self.option_add("*TCombobox*Listbox.foreground", C["text"])
        self.option_add("*TCombobox*Listbox.selectBackground", C["select"])
        self.option_add("*TCombobox*Listbox.font", FONTS["small"])
        style.configure("T.TNotebook", background=C["bg_dark"], borderwidth=0, tabmargins=(12, 6, 0, 0))
        style.configure("T.TNotebook.Tab", background=C["bg_dark"], foreground=C["text_dim"],
                        padding=[14, 6], font=FONTS["small"], borderwidth=0)
        style.map("T.TNotebook.Tab", background=[("selected", C["bg_card"])],
                  foreground=[("selected", C["text_bright"])])
        style.configure("P.Horizontal.TProgressbar", troughcolor=C["border"], background=C["accent"],
                        borderwidth=0, thickness=8)
        style.configure("Subs.Treeview", background=C["bg_card"], fieldbackground=C["bg_card"],
                        foreground=C["text"], rowheight=self.px(24), font=FONTS["small"], borderwidth=0)
        style.map("Subs.Treeview", background=[("selected", C["select"])],
                  foreground=[("selected", C["text_bright"])])
        style.configure("Subs.Treeview.Heading", background=C["head"], foreground=C["text_dim"],
                        font=FONTS["tiny"], relief="flat", borderwidth=0, padding=(6, 4))
        style.map("Subs.Treeview.Heading", background=[("active", C["head"])])
        style.configure("D.Vertical.TScrollbar", background=C["bg_input"], troughcolor=C["bg_card"],
                        arrowcolor=C["text_dim"], bordercolor=C["bg_card"])

    def _flat_btn(self, parent, text, cmd, primary=False, danger=False, dim=False, font=None, **kw):
        C = COLORS
        bg = kw.pop("bg", None) or (C["btn_primary"] if primary else C["btn_danger"] if danger else C["bg_input"])
        fg = "#ffffff" if (primary or danger) else C["text_dim"] if dim else C["text"]
        return tk.Button(parent, text=text, font=font or FONTS["small"], bg=bg, fg=fg, relief="flat", bd=0,
                         activebackground=C["btn_hover"] if primary else C["border"],
                         activeforeground=C["text_bright"], cursor="hand2", highlightthickness=0,
                         padx=kw.pop("padx", 12), pady=kw.pop("pady", 4), command=cmd, **kw)

    def _link(self, parent, text, cmd, bg=None, font=None):
        lbl = tk.Label(parent, text=text, font=font or FONTS["tiny"], fg=COLORS["accent"],
                       bg=bg or COLORS["bg_card"], cursor="hand2")
        lbl.bind("<Button-1>", lambda e: cmd())
        return lbl

    def _heading(self, parent, text, right=None):
        fr = tk.Frame(parent, bg=COLORS["bg_card"])
        tk.Label(fr, text=text, font=FONTS["badge"], fg=COLORS["accent"], bg=COLORS["bg_card"]).pack(side="left")
        if right:
            right(fr).pack(side="right")
        return fr

    def _chip(self, parent, text="", kind=""):
        C = COLORS
        fg, bg, bd = {"ok": (C["chip_ok_fg"], C["chip_ok_bg"], C["chip_ok_bd"]),
                      "warn": (C["warning"], C["chip_warn_bg"], C["chip_warn_bd"]),
                      "bad": (C["error"], C["chip_bad_bg"], C["chip_bad_bd"])}.get(
            kind, (C["text"], C["bg_input"], C["border"]))
        return tk.Label(parent, text=text, font=FONTS["tiny"], fg=fg, bg=bg, padx=7, pady=0,
                        highlightbackground=bd, highlightthickness=1)

    # ── UI build ─────────────────────────────────────────────────────

    def _build_ui(self):
        self._style()
        self.grid_rowconfigure(2, weight=1)          # v0.10.1 (PG1): toolbar 0 · progress line 1 · body 2 · status 3
        self.grid_columnconfigure(0, weight=1)
        self._build_toolbar()
        self._build_progress_line()
        self._paned = tk.PanedWindow(self, orient="horizontal", bg=COLORS["border"], sashwidth=self.px(6),
                                     sashrelief="flat", bd=0, opaqueresize=True, sashcursor="sb_h_double_arrow")
        self._paned.grid(row=2, column=0, sticky="nsew")
        # v0.9.1 (X12): both sides have their own arrow cursor. Without it they inherit the divider's double arrow,
        # which Tk leaves set when the mouse leaves the divider quickly into a side.
        left = tk.Frame(self._paned, bg=COLORS["bg_card"], cursor="arrow")
        right = tk.Frame(self._paned, bg=COLORS["bg_dark"], cursor="arrow")
        self._paned.add(left, minsize=self.px(LEFT_MIN_PX), stretch="always")
        self._paned.add(right, minsize=self.px(RIGHT_MIN_PX), stretch="always")
        self._left_frame, self._right_frame = left, right
        self._build_left(left)
        self._build_right(right)
        self._build_statusbar()
        self._paned.bind("<Configure>", self._on_paned_configure)
        self._paned.bind("<ButtonRelease-1>", self._on_sash_release)
        self._paned.bind("<Double-Button-1>", self._on_sash_double)
        Tooltip(self._paned, t_('ui.drag_the_divider_to_make_either'))
        self._dnd_ok = False                     # v0.10.1 (AF2): set when the window exists (_enable_file_drop)
        self._file_drop = None
        self._drop_after = None                  # v0.10.2 (DR1): the timer that opens waiting drops
        self._update_drop_text()
        self.after(150, self._enable_file_drop)

    # TOOLBAR ─────────────────────────────────────────────────────────
    def _build_toolbar(self):
        C = COLORS
        bar = tk.Frame(self, bg=C["bg_card"], height=self.px(44))
        bar.grid(row=0, column=0, sticky="ew")
        bar.pack_propagate(False)
        tk.Frame(self, bg=C["border"], height=1).grid(row=0, column=0, sticky="sew")
        brand = tk.Frame(bar, bg=C["bg_card"])
        brand.pack(side="left", padx=(self.px(12), self.px(18)))
        brand_parts = []
        if 20 in self._icons:
            brand_parts.append(tk.Label(brand, image=self._icons[20], bg=C["bg_card"]))
            brand_parts[-1].pack(side="left", padx=(0, 8))
        brand_parts.append(tk.Label(brand, text=APP_NAME, font=FONTS["heading"], fg=C["text_bright"],
                                    bg=C["bg_card"]))
        brand_parts[-1].pack(side="left")
        brand_parts.append(tk.Label(brand, text=APP_VERSION.lstrip("v"), font=FONTS["tiny"], fg=C["text_dim"],
                                    bg=C["bg_card"]))
        brand_parts[-1].pack(side="left", padx=(6, 0), pady=(4, 0))
        for w in brand_parts:                                    # v0.9.1 (X5): the logo opens About
            w.configure(cursor="hand2")
            w.bind("<Button-1>", lambda e: self._show_about())
        Tooltip(brand_parts[-2], t_('toolbar.about_app_name', APP_NAME=APP_NAME))
        b = self._flat_btn(bar, t_('toolbar.open'), self._browse, padx=12, pady=3, bg=C["bg_card"])
        b.configure(highlightbackground=C["border"], highlightthickness=1)
        b.pack(side="left", pady=self.px(8))
        Tooltip(b, t_('toolbar.open_a_subtitle_srt_ass_ssa'))
        self._recent_btn = tk.Menubutton(bar, text=t_('toolbar.recent'), font=FONTS["small"], bg=C["bg_card"], fg=C["text"],
                                         activebackground=C["border"], activeforeground=C["text_bright"],
                                         relief="flat", cursor="hand2", padx=12, pady=3, bd=0)
        self._recent_menu = tk.Menu(self._recent_btn, tearoff=False, bg=C["bg_input"], fg=C["text"],
                                    activebackground=C["select"], activeforeground=C["text_bright"],
                                    postcommand=self._fill_recent_menu)
        self._recent_btn.configure(menu=self._recent_menu)
        self._recent_btn.pack(side="left", padx=(6, 0))
        fv = self._flat_btn(bar, t_('toolbar.sub_from_video'), self._from_video, padx=12, pady=3, bg=C["bg_card"])
        fv.pack(side="left", padx=(6, 0))
        Tooltip(fv, t_('toolbar.take_a_subtitle_that_is_inside'))
        qb = self._flat_btn(bar, t_('quality.check_quality'), self._show_quality, padx=12, pady=3, bg=C["bg_card"])
        qb.pack(side="left", padx=(6, 0))                    # v0.10.2 (Q10 point 3: toolbar + Fix tab link)
        Tooltip(qb, t_('quality.check_quality_tip'))
        # v0.9.1 (X5): Help ▾ menu (Help, engines, updates, About), like Recent ▾
        help_btn = tk.Menubutton(bar, text=t_('toolbar.help'), font=FONTS["small"], bg=C["bg_card"], fg=C["text"],
                                 activebackground=C["border"], activeforeground=C["text_bright"],
                                 relief="flat", cursor="hand2", padx=12, pady=3, bd=0)
        hm = tk.Menu(help_btn, tearoff=False, bg=C["bg_input"], fg=C["text"], activebackground=C["select"],
                     activeforeground=C["text_bright"])
        hm.add_command(label=t_('toolbar.help_2'), accelerator="F1", command=self._show_help)
        hm.add_command(label=t_('toolbar.translation_engines'), command=self._show_engine_help)
        hm.add_command(label=t_('toolbar.check_for_updates'), command=lambda: self._check_for_updates(manual=True))
        hm.add_command(label=t_('af4.open_logs_folder'), command=self._open_logs_folder)        # v0.10.2 (AF4)
        hm.add_separator()
        hm.add_command(label=t_('toolbar.about_app_name', APP_NAME=APP_NAME), command=self._show_about)
        help_btn.configure(menu=hm)
        help_btn.pack(side="right", padx=(4, 12))
        self._help_menu = hm
        s = self._flat_btn(bar, t_('toolbar.settings'), self._show_settings, bg=C["bg_card"], padx=12, pady=3)
        s.pack(side="right")
        Tooltip(s, t_('toolbar.api_key_prices_output_format_and'))

    # LEFT COLUMN ─────────────────────────────────────────────────────
    def _build_left(self, parent):
        C = COLORS
        col = tk.Frame(parent, bg=C["bg_card"])
        col.pack(side="top", fill="both", expand=True, padx=self.px(16), pady=(self.px(14), 0))
        self._left_col = col

        # SUBTITLE (v0.10.1 · LY1: the subtitle, its numbers, its status and linked files; nothing about translation)
        card = tk.Frame(col, bg=C["bg_card"])
        card.pack(fill="both", expand=True, anchor="n")
        self._source_card = card
        self._heading(card, t_('left.subtitle')).pack(fill="x", pady=(0, 6))
        self.file_label = tk.Label(card, text=t_('left.no_subtitle_loaded'), font=FONTS["body"], fg=C["text_dim"],
                                   bg=C["bg_input"], anchor="w", padx=10, pady=6, cursor="hand2",
                                   highlightbackground=C["border"], highlightthickness=1)
        self.file_label.pack(fill="x")
        self.file_label.bind("<Button-1>", lambda e: self._browse())
        self.file_label.bind("<Configure>", lambda e: self._update_file_label())
        self._file_tip = Tooltip(self.file_label, t_('left.click_to_open_a_subtitle_or'))
        self._chips = tk.Frame(card, bg=C["bg_card"])
        self._chips.pack(fill="x", pady=(8, 0))
        self._chips.bind("<Configure>", self._flow_chips)
        self._hint = tk.Label(card, text=t_('left.open_a_subtitle_srt_ass_vtt'),
                              font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w", justify="left")
        # (v0.10.1 · LY1: not shown any more; the empty-state box below says it)

        # empty state: what the app needs, the recent files and what it can do
        empty = tk.Frame(card, bg=C["bg_card"])
        self._left_empty = empty
        box = tk.Frame(empty, bg=C["bg_card"], highlightbackground=C["drop_border"], highlightthickness=2)
        box.pack(fill="x", pady=(10, 0))
        tk.Label(box, text=t_('left.open_a_subtitle_or_a_video'), font=FONTS["heading"], fg=C["text_bright"],
                 bg=C["bg_card"]).pack(pady=(14, 2))
        tk.Label(box, text=t_('left.drop_it_here_or'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).pack()
        brow = tk.Frame(box, bg=C["bg_card"])
        brow.pack(pady=(8, 8))
        self._flat_btn(brow, t_('toolbar.open'), self._browse, primary=True, bg=C["accent"], pady=4).pack(side="left")
        self._flat_btn(brow, t_('toolbar.sub_from_video'), self._from_video, pady=4).pack(side="left", padx=(6, 0))
        self._left_formats = tk.Label(box, text=t_('left.srt_ass_ssa_webvtt_microdvd_sami'), font=FONTS["tiny"], fg=C["text_dim"],
                                      bg=C["bg_card"], justify="center", wraplength=self.px(250))
        self._left_formats.pack(padx=8, pady=(0, 12))
        self._heading(empty, t_('left.recent')).pack(fill="x", pady=(14, 4))
        self._left_recent = tk.Frame(empty, bg=C["bg_card"])
        self._left_recent.pack(fill="x")
        self._heading(empty, t_('left.what_srt_studio_does')).pack(fill="x", pady=(14, 4))
        for icon, name, what in (("⏱", t_('left.sync_2'), t_('left.to_another_subtitle_to_the_video')),
                                 ("文", t_('left.translate_2'), t_('left.with_claude_or_mymemory')),
                                 ("✚", t_('left.fix_2'), t_('left.ad_lines_broken_blocks_overlaps')),
                                 ("⇄", t_('left.convert_extract'), t_('left.between_subtitle_formats_or_out_of'))):
            r = tk.Frame(empty, bg=C["bg_card"])
            r.pack(fill="x", pady=2)
            tk.Label(r, text=icon, width=2, font=FONTS["small"], fg=C["text_dim"], bg=C["bg_card"]).pack(
                side="left", anchor="n")
            tk.Label(r, text=f"{name}  ·  {what}", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w",
                     justify="left", wraplength=self.px(250)).pack(side="left", fill="x", expand=True)

        # loaded state
        loaded = tk.Frame(card, bg=C["bg_card"])
        self._left_loaded = loaded
        self._heading(loaded, t_('left.at_a_glance')).pack(fill="x", pady=(14, 6))
        grid = tk.Frame(loaded, bg=C["bg_card"])
        grid.pack(fill="x")
        grid.columnconfigure(0, weight=1, uniform="tile")
        grid.columnconfigure(1, weight=1, uniform="tile")
        self._stat_tiles = {}
        self._stat_tile_labels = {}
        for i, (key, label, tip) in enumerate(STAT_TILES):
            tile = tk.Frame(grid, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
            tile.grid(row=i // 2, column=i % 2, sticky="nsew", padx=(0, 3) if i % 2 == 0 else (3, 0), pady=3)
            tl = tk.Label(tile, text=label, font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"], anchor="w")
            tl.pack(fill="x", padx=8, pady=(4, 0))
            self._stat_tile_labels[key] = tl
            v = tk.Label(tile, text="—", font=FONTS["mono"], fg=C["text"], bg=C["bg_input"], anchor="w")
            v.pack(fill="x", padx=8, pady=(0, 4))
            self._stat_tiles[key] = v
            Tooltip(tile, tip)

        self._heading(loaded, t_('left.status')).pack(fill="x", pady=(14, 4))

        def stat_row(label, parent=loaded):
            r = tk.Frame(parent, bg=C["bg_card"])
            r.pack(fill="x", pady=(2, 0))
            tk.Label(r, text=label, width=12, anchor="w", font=FONTS["tiny"], fg=C["text_dim"],
                     bg=C["bg_card"]).pack(side="left")
            return r
        self._sync_row = stat_row(t_('stat.sync_state'))             # v0.10.0 (S1); the state, not the verb
        self._sync_row_chip = self._chip(self._sync_row, t_('sync_row.not_checked'))
        self._sync_row_link = self._link(self._sync_row, t_('left.sync'), self._open_sync_tab)
        self._sync_row_link.pack(side="right")       # UI1: the link first, so a long chip is cut, never the link
        self._sync_row_chip.pack(side="left")
        Tooltip(self._sync_row, t_('left.timing_of_the_subtitle_check_it'))
        self._repair_row = stat_row(t_('stat.source_check'))     # UI1: a short label (12 characters wide)
        self._repair_chip = self._chip(self._repair_row)
        self._repair_note = tk.Label(self._repair_row, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"])
        self._repair_link = self._link(self._repair_row, t_('left.fix'), lambda: self.notebook.select(self.TAB_FIX))
        self._repair_link.pack(side="right")         # UI1: the link first (see the sync row)
        self._repair_chip.pack(side="left")
        self._repair_note.pack(side="left", padx=(6, 0))
        self._tr_row = stat_row(t_('stat.translation'))
        self._tr_row_label = tk.Label(self._tr_row, text=t_('left.none_yet'), font=FONTS["tiny"], fg=C["text_dim"],
                                      bg=C["bg_card"], anchor="w")
        self._tr_row_label.pack(side="left", fill="x", expand=True)
        self._link(self._tr_row, t_('left.translate'), lambda: self.notebook.select(self.TAB_TRANSLATE)).pack(side="right")

        self._heading(loaded, t_('left.linked_files')).pack(fill="x", pady=(14, 4))
        self._video_row = stat_row(t_('stat.video'))
        self._video_row_label = tk.Label(self._video_row, text=t_('left.none'), font=FONTS["tiny"], fg=C["text_dim"],
                                         bg=C["bg_card"], anchor="w")
        self._video_row_label.pack(side="left", fill="x", expand=True)
        self._video_row_link = self._link(self._video_row, t_('left.add'), self._choose_video_link)
        self._video_row_link.pack(side="right")
        Tooltip(self._video_row, t_('left.the_video_this_subtitle_belongs_to'))
        self._ref_row = stat_row(t_('stat.reference'))
        self._ref_row_label = tk.Label(self._ref_row, text=t_('left.none'), font=FONTS["tiny"], fg=C["text_dim"],
                                       bg=C["bg_card"], anchor="w")
        self._ref_row_label.pack(side="left", fill="x", expand=True)
        self._ref_row_link = self._link(self._ref_row, t_('left.add'), self._choose_reference)
        self._ref_row_link.pack(side="right")
        Tooltip(self._ref_row, t_('left.a_subtitle_of_the_same_film'))
        self._ctx_row = stat_row(t_('stat.context'))
        self._ctx_label = tk.Label(self._ctx_row, text=t_('left.none'), font=FONTS["tiny"], fg=C["text_dim"],
                                   bg=C["bg_card"], anchor="w")
        self._ctx_label.pack(side="left", fill="x", expand=True)
        self._ctx_link = self._link(self._ctx_row, t_('left.add'), self._ctx_action)
        self._ctx_link.pack(side="right")
        Tooltip(self._ctx_row, t_('left.optional_claude_only_the_same_film'))
        self._left_empty.pack(fill="x")

    def _flow_chips(self, event=None):
        """v0.10.1 (LY1): the file chips wrap onto a second row instead of being cut off in a narrow column."""
        width = self._chips.winfo_width()
        if width <= 1:
            width = self.px(DEFAULT_LEFT_PX - 32)
        if event is not None and width == getattr(self, "_chips_width", None):
            return
        self._chips_width = width
        # creation order (winfo_children follows the stacking order, which lift() below changes)
        chips = [w for w in getattr(self, "_chip_widgets", []) if w.winfo_exists()]
        for r in getattr(self, "_chip_rows", []):
            r.destroy()
        rows, cur, x = [], None, 0
        for w in chips:
            need = w.winfo_reqwidth() + self.px(6)
            if cur is None or (x and x + need > width):
                cur = tk.Frame(self._chips, bg=COLORS["bg_card"])
                cur._chip_row = True
                cur.pack(fill="x", pady=(0, 4))
                rows.append(cur)
                x = 0
            w.pack(in_=cur, side="left", padx=(0, 6))
            w.lift(cur)
            x += need
        self._chip_rows = rows

    def _show_left_state(self, loaded: bool):
        if loaded:
            self._left_empty.pack_forget()
            self._left_loaded.pack(fill="x")
        else:
            self._left_loaded.pack_forget()
            self._left_empty.pack(fill="x")

    def _choose_video_link(self):
        start = Path(self._video_path or self.input_path or ".").parent
        path = filedialog.askopenfilename(title=t_('choose_video_link.the_video_of_this_subtitle'), initialdir=str(start),
                                          filetypes=[(t_('choose_video_link.videos'), " ".join(f"*{e}" for e in OPEN_VIDEO_EXTS)),
                                                     (t_('tables.all_files'), "*.*")])
        if path:
            self._set_video(path)
            self._update_linked()

    def _update_stats(self):
        """Fill the AT A GLANCE tiles from the loaded blocks (v0.10.1 · LY1)."""
        if not getattr(self, "_stat_tiles", None):
            return
        prof = self._qprofile(self._detected_code or self.source_lang.get())     # v0.10.2: the profile's limit
        s = subtitle_stats(self.source_blocks, prof.cps)
        lbl = self._stat_tile_labels.get("too_fast")
        if lbl is not None:
            lbl.configure(text=t_('rs1.too_fast_tile', cps=prof.cps))
        for key, text in stats_display(s).items():
            lbl = self._stat_tiles.get(key)
            if lbl is not None:
                lbl.configure(text=text, fg=COLORS["warning"] if key == "too_fast" and s["too_fast"] else COLORS["text"])

    def _update_linked(self):
        if not hasattr(self, "_video_row_label"):
            return
        C = COLORS
        vid = getattr(self, "_video_path", "") or ((self._origin or {}).get("video") or "")
        ref = getattr(self, "_ref_path", "")
        for lbl, link, path, name in ((self._video_row_label, self._video_row_link, vid, Path(vid).name if vid else ""),
                                      (self._ref_row_label, self._ref_row_link, ref,
                                       self._ref_name(ref) if ref else "")):
            lbl.configure(text=middle_ellipsis(name, 26) if path else t_('left.none'), fg=C["text"] if path else C["text_dim"])
            link.configure(text=t_('linked.change') if path else t_('left.add'))

    def _update_translation_row(self):
        if not hasattr(self, "_tr_row_label"):
            return
        C = COLORS
        n = len(self._tr_lines)
        if n and self.translated_blocks:
            text = f"{n:,} of {len(self.source_blocks):,} blocks"
        elif n:
            text = f"sample: {n} blocks"
        else:
            text = t_('left.none_yet')
        self._tr_row_label.configure(text=text, fg=C["text"] if n else C["text_dim"])

    def _build_translate_panel(self, parent):
        """v0.10.1 (LY1): the Translate tab's side panel: languages, engine, options, names, cost, Start, Sample
        (everything the left column held before)."""
        C = COLORS
        self._build_action_card(parent)          # bottom first, so it is always visible
        col = tk.Frame(parent, bg=C["bg_card"])
        col.pack(side="top", fill="both", expand=True, padx=self.px(14), pady=(self.px(12), 0))
        self._tr_col = col
        gap = self.px(12)

        # LANGUAGES
        card = tk.Frame(col, bg=C["bg_card"])
        card.pack(fill="x", pady=(gap, 0), anchor="n")
        self._heading(card, t_('translate_panel.languages')).pack(fill="x", pady=(0, 6))
        row = tk.Frame(card, bg=C["bg_card"])          # v0.10.1 (LY1): source on its own row, target + swap below
        row.pack(fill="x")
        row.columnconfigure(0, weight=1)
        self._src_combo, self._src_codes, self._src_combo_var = self._make_dropdown(row, self.source_lang)
        self._src_combo.grid(row=0, column=0, columnspan=2, sticky="ew")
        self._tgt_combo, self._tgt_codes, self._tgt_combo_var = self._make_dropdown(row, self.target_lang)
        self._tgt_combo.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        swap = self._flat_btn(row, "⇅", self._swap_languages, font=FONTS["body"], padx=8, pady=1)
        swap.grid(row=1, column=1, padx=(6, 0), pady=(6, 0), sticky="ns")
        Tooltip(swap, t_('translate_panel.swap_source_and_target_language'))
        Tooltip(self._src_combo, t_('translate_panel.language_of_the_subtitle_detected_from'))
        Tooltip(self._tgt_combo, t_('translate_panel.language_to_translate_into_remembered_between'))
        # v0.10.2 (UX1, decision 32): "this video already has a … subtitle track" — never blocks Start
        self._ttrack_note = tk.Frame(card, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
        self._ttrack_lbl = tk.Label(self._ttrack_note, text="", font=FONTS["tiny"], fg=C["text"], bg=C["bg_input"],
                                    anchor="w", justify="left", wraplength=self.px(260))
        self._ttrack_lbl.pack(fill="x", padx=8, pady=(5, 2))
        r = tk.Frame(self._ttrack_note, bg=C["bg_input"])
        r.pack(fill="x", padx=8, pady=(0, 5))
        self._link(r, t_('ux1.use_that_track'), self._use_target_track, bg=C["bg_input"]).pack(side="left")
        self._link(r, t_('ux1.translate_anyway'), self._translate_anyway, bg=C["bg_input"]).pack(side="left", padx=(14, 0))

        # ENGINE
        card = tk.Frame(col, bg=C["bg_card"])
        card.pack(fill="x", pady=(gap, 0), anchor="n")
        self._heading(card, t_('translate_panel.engine'), lambda fr: self._link(fr, t_('translate_panel.which_one'), self._show_engine_help)).pack(
            fill="x", pady=(0, 6))

        def labelled(text):
            r = tk.Frame(card, bg=C["bg_card"])
            r.pack(fill="x", pady=(0, 6))
            tk.Label(r, text=text, width=8, anchor="w", font=FONTS["tiny"], fg=C["text_dim"],
                     bg=C["bg_card"]).pack(side="left")
            return r
        r = labelled(t_('translate_panel.provider'))
        self._engine_var = tk.StringVar(value=dict(ENGINES).get(self.engine.get(), ENGINES[0][1]))
        self._engine_combo = ttk.Combobox(r, textvariable=self._engine_var, values=[l for _, l in ENGINES],
                                          state="readonly", style="Lang.TCombobox", font=FONTS["small"])
        self._engine_combo.pack(side="left", fill="x", expand=True)
        self._engine_combo.bind("<<ComboboxSelected>>",
                                lambda e: self.engine.set(ENGINES[self._engine_combo.current()][0]))
        _no_wheel(self._engine_combo)
        Tooltip(self._engine_combo, t_('translate_panel.claude_best_quality_needs_your_api'))
        r = labelled(t_('translate_panel.model'))
        self._model_combo_var = tk.StringVar()
        self._model_combo = ttk.Combobox(r, textvariable=self._model_combo_var, state="readonly",
                                         style="Lang.TCombobox", font=FONTS["small"])
        self._model_combo.pack(side="left", fill="x", expand=True)
        self._model_combo.bind("<<ComboboxSelected>>", self._on_model_selected)
        _no_wheel(self._model_combo)
        self._model_refresh_btn = self._flat_btn(r, "↻", lambda: self._refresh_catalog(force=True),
                                                 font=FONTS["small"], padx=8, pady=1)
        self._model_refresh_btn.pack(side="right", padx=(6, 0))
        self._model_tip = Tooltip(self._model_combo, "")
        Tooltip(self._model_refresh_btn, t_('translate_panel.re_read_the_model_list_from'))
        self._fill_model_combo()

        # OPTIONS
        card = tk.Frame(col, bg=C["bg_card"])
        card.pack(fill="x", pady=(gap, 0), anchor="n")
        self._heading(card, t_('translate_panel.options'), lambda fr: self._link(fr, t_('translate_panel.edit'), self._show_options)).pack(
            fill="x", pady=(0, 4))
        self._opt_summary = tk.Label(card, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"],
                                     anchor="w", justify="left")
        self._opt_summary.pack(fill="x")
        self._out_line = tk.Label(card, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"],
                                  anchor="w", justify="left")
        self._out_line.pack(fill="x", pady=(2, 0))
        card.bind("<Configure>", lambda e: self._wrap_left_labels(e.width))

        # NAMES (v0.10.1 · LY1: a line here and the list window replace the Names tab)
        card = tk.Frame(col, bg=C["bg_card"])
        card.pack(fill="x", pady=(gap, 0), anchor="n")
        def names_links(fr):                     # v0.10.2: Notes… here too (the inline box can be below the fold)
            box = tk.Frame(fr, bg=C["bg_card"])
            self._link(box, t_('notes.open_link'), self._show_notes_window).pack(side="right", padx=(10, 0))
            self._link(box, t_('translate_panel.edit_list'), self._show_names_window).pack(side="right")
            return box
        self._heading(card, t_('translate_panel.names'), names_links).pack(
            fill="x", pady=(0, 4))
        r = tk.Frame(card, bg=C["bg_card"])
        r.pack(fill="x")
        self._names_line = tk.Label(r, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w")
        self._names_line.pack(side="left", fill="x", expand=True)
        self._detect_link = self._link(r, t_('translate_panel.detect'), self._auto_detect_names)
        self._detect_link.pack(side="right")
        Tooltip(self._detect_link, t_('translate_panel.ask_the_cheapest_claude_model_to'))
        Tooltip(self._names_line, t_('translate_panel.names_that_are_never_translated_people'))

        # NOTES FOR THE TRANSLATOR (v0.10.2 · RS6, approved mock-up 4: up to 500 characters, per file)
        card = tk.Frame(col, bg=C["bg_card"])
        card.pack(fill="x", pady=(gap, 0), anchor="n")
        self._heading(card, t_('notes.heading'), lambda fr: self._link(fr, t_('notes.save'), self._save_notes_sidecar)).pack(
            fill="x", pady=(0, 4))
        self._notes_box = tk.Text(card, height=3, wrap="word", font=FONTS["small"], bg=C["bg_input"], fg=C["text"],
                                  insertbackground=C["text"], relief="flat", highlightbackground=C["border"],
                                  highlightthickness=1, padx=6, pady=4, undo=True)
        self._notes_box.pack(fill="x")
        r = tk.Frame(card, bg=C["bg_card"])
        r.pack(fill="x", pady=(2, 0))
        self._notes_hint = tk.Label(r, text=t_('notes.hint'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"],
                                    anchor="w")
        self._notes_hint.pack(side="left", fill="x", expand=True)
        self._notes_count = tk.Label(r, text=f"0 / {NOTES_MAX}", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"])
        self._notes_count.pack(side="right")
        Tooltip(self._notes_box, t_('notes.tip'))
        self._notes_box.bind("<KeyRelease>", lambda e: self._notes_changed(), add="+")
        self._notes_box.bind("<<Paste>>", lambda e: self.after_idle(self._notes_changed), add="+")
        self._notes_box.bind("<FocusOut>", lambda e: self._refresh_cost(), add="+")

    # NOTES FOR THE TRANSLATOR (v0.10.2 · RS6) ─────────────────────────────────────────────
    def _notes_text(self) -> str:
        box = getattr(self, "_notes_box", None)
        if box is None:
            return ""
        try:
            return box.get("1.0", "end").strip()[:NOTES_MAX]
        except tk.TclError:
            return ""

    def _set_notes(self, text: str):
        box = getattr(self, "_notes_box", None)
        if box is not None:
            box.delete("1.0", "end")
            box.insert("1.0", (text or "").strip()[:NOTES_MAX])
            box.edit_reset()
        self._notes_saved = (text or "").strip()[:NOTES_MAX]
        self._notes_changed()

    def _notes_changed(self):
        box = getattr(self, "_notes_box", None)
        if box is None:
            return
        text = box.get("1.0", "end-1c")
        if len(text) > NOTES_MAX:                                  # the limit: extra characters are cut
            box.delete(f"1.0+{NOTES_MAX}c", "end")
            text = text[:NOTES_MAX]
        self._notes_count.configure(text=f"{len(text)} / {NOTES_MAX}",
                                    fg=COLORS["warning"] if len(text) >= NOTES_MAX else COLORS["text_dim"])
        unsaved = text.strip() != getattr(self, "_notes_saved", "")
        self._notes_hint.configure(text=t_('notes.unsaved') if unsaved and self.input_path else t_('notes.hint'))

    def _show_notes_window(self):
        """The same notes in a small window (the inline box is below the fold at 1100 × 700)."""
        C = COLORS
        dlg = self._dialog(t_('notes.heading_plain'), 520, 260)
        txt = tk.Text(dlg, height=6, wrap="word", font=FONTS["small"], bg=C["bg_input"], fg=C["text"],
                      insertbackground=C["text"], relief="flat", highlightbackground=C["border"], highlightthickness=1)
        txt.pack(fill="both", expand=True, padx=16, pady=(14, 4))
        txt.insert("1.0", self._notes_text())
        cnt = tk.Label(dlg, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="e")
        cnt.pack(fill="x", padx=16)

        def upd(_e=None):
            t = txt.get("1.0", "end-1c")
            if len(t) > NOTES_MAX:
                txt.delete(f"1.0+{NOTES_MAX}c", "end")
            cnt.configure(text=f"{min(len(t), NOTES_MAX)} / {NOTES_MAX}")
        txt.bind("<KeyRelease>", upd)
        upd()

        def ok():
            self._notes_box.delete("1.0", "end")
            self._notes_box.insert("1.0", txt.get("1.0", "end-1c").strip()[:NOTES_MAX])
            self._notes_changed()
            self._refresh_cost()
            dlg.destroy()
        self._notes_dlg_ok = ok
        bar = tk.Frame(dlg, bg=C["bg_card"])
        bar.pack(fill="x", padx=16, pady=10)
        self._flat_btn(bar, t_('rs4.ok'), ok, primary=True).pack(side="right")
        self._flat_btn(bar, t_('notes.save'), lambda: (ok(), self._save_notes_sidecar())).pack(side="right", padx=(0, 6))
        self._notes_dlg = dlg

    def _save_notes_sidecar(self):
        if not self.input_path:
            messagebox.showwarning(t_('save_glossary_sidecar.no_file'), t_('save_glossary_sidecar.open_a_subtitle_first'))
            return
        path = notes_sidecar_path(self.input_path)
        text = self._notes_text()
        try:
            if text:
                path.write_text(text + "\n", encoding="utf-8")
            elif path.exists():
                path.write_text("", encoding="utf-8")                # emptied: the file stays, empty
            self._notes_saved = text
            self._notes_changed()
            self._log(t_('notes.saved_to', path=path), "info")
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), str(e))

    def _confirm_notes_switch(self) -> bool:
        """Before another subtitle replaces this one: offer to save changed notes (as for names)."""
        text = self._notes_text()
        if not self.input_path or text == getattr(self, "_notes_saved", ""):
            return True
        ans = messagebox.askyesnocancel(t_('notes.heading_plain'),
                                        t_('notes.save_before_switch', p1=Path(self.input_path).name,
                                           p2=notes_sidecar_path(self.input_path).name), parent=self)
        if ans is None:
            return False
        if ans:
            self._save_notes_sidecar()
        return True

    def _load_notes_for(self, shown: str):
        side = notes_sidecar_path(shown)
        text = ""
        if side.exists():
            try:
                text = side.read_text(encoding="utf-8-sig")
                self._log(t_('notes.loaded', p0=side.name), "info")
            except Exception as e:
                self._log(t_('load_source_file.could_not_read_p0_e', p0=side.name, e=e), "warn")
        self._set_notes(text)

    def _wrap_left_labels(self, width):
        for w in (self._opt_summary, self._out_line, self._hint, self._cost_detail):
            try:
                w.configure(wraplength=max(200, width - 4))
            except tk.TclError:
                pass

    def _make_dropdown(self, parent, textvariable):
        # Windows shows flag emoji as two letters: left out. UI1: names in the interface language, in its order
        pairs = sorted(((lang_ui(code), code) for code, _, _ in LANGUAGES), key=lambda p: _sort_key(p[0]))
        values = [label for label, _ in pairs]
        codes  = [code for _, code in pairs]
        try:
            cur_idx = codes.index(textvariable.get())
        except ValueError:
            cur_idx = 0
        combo_var = tk.StringVar(value=values[cur_idx])
        combo = ttk.Combobox(parent, textvariable=combo_var, values=values, state="readonly",
                             style="Lang.TCombobox", font=FONTS["small"], height=20)
        _no_wheel(combo)

        def _on_select(event=None):
            idx = combo.current()
            if idx >= 0:
                textvariable.set(codes[idx])
        combo.bind("<<ComboboxSelected>>", _on_select)
        return combo, codes, combo_var

    def _set_combo(self, combo, codes, var, code):
        try:
            combo.current(codes.index(code))
            var.set(code)
        except (ValueError, AttributeError):
            pass

    def _set_src_combo(self, code):
        self._set_combo(self._src_combo, self._src_codes, self.source_lang, code)

    def _swap_languages(self):
        s, t = self.source_lang.get(), self.target_lang.get()
        self._set_combo(self._src_combo, self._src_codes, self.source_lang, t)
        self._set_combo(self._tgt_combo, self._tgt_codes, self.target_lang, s)

    # ACTION CARD ─────────────────────────────────────────────────────
    def _build_action_card(self, parent):
        C = COLORS
        bar = tk.Frame(parent, bg=C["key_bg"])
        bar.pack(side="bottom", fill="x")
        tk.Frame(bar, bg=C["border"], height=1).pack(fill="x")
        inner = tk.Frame(bar, bg=C["key_bg"])
        inner.pack(fill="x", padx=self.px(16), pady=(self.px(10), self.px(14)))
        top = tk.Frame(inner, bg=C["key_bg"])          # v0.10.1 (LY1): label and "exact" on one row, the amount below
        top.pack(fill="x")
        tk.Label(top, text=t_('action_card.estimated_cost'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["key_bg"]).pack(side="left")
        exact = self._link(top, t_('action_card.exact'), lambda: self._refresh_cost(exact=True), bg=C["key_bg"])
        exact.pack(side="right")
        amt = tk.Frame(inner, bg=C["key_bg"])
        amt.pack(fill="x")
        self._cost_main = tk.Label(amt, text="—", font=(MONO, 15, "bold"), fg=C["text_dim"], bg=C["key_bg"])
        self._cost_main.pack(side="left")
        self._cost_method = tk.Label(amt, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["key_bg"])
        self._cost_method.pack(side="left", padx=8)
        Tooltip(exact, t_('action_card.count_the_real_input_tokens_with'))
        self._cost_detail = tk.Label(inner, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["key_bg"],
                                     anchor="w", justify="left")
        self._cost_detail.pack(fill="x", pady=(2, 8))
        self.start_btn = tk.Button(inner, text=t_('action_card.start_translation'), font=FONTS["heading"],
                                   bg=C["btn_primary"], fg="#ffffff", relief="flat", bd=0,
                                   activebackground=C["btn_hover"], activeforeground="#ffffff",
                                   disabledforeground="#6f9a7a", cursor="hand2", pady=self.px(8),
                                   command=lambda: self._start(sample=False))
        self.start_btn.pack(fill="x")
        Tooltip(self.start_btn, t_('action_card.translate_the_whole_subtitle_ctrl_enter'))
        row = tk.Frame(inner, bg=C["key_bg"])
        row.pack(fill="x", pady=(8, 0))
        row.columnconfigure(0, weight=1, uniform="sample")      # v0.10.1 (LY1): two equal halves, no Cancel
        row.columnconfigure(1, weight=1, uniform="sample")
        self.sample_btn = self._flat_btn(row, t_('action_card.sample_sample_blocks', SAMPLE_BLOCKS=SAMPLE_BLOCKS), lambda: self._start(sample=True), pady=5)
        self.sample_btn.grid(row=0, column=0, sticky="ew", padx=(0, 3))
        self._sample_where = ttk.Combobox(row, values=[t_('action_card.from_the_middle'), t_('action_card.from_the_start')], state="readonly",
                                          width=self._combo_chars([t_('action_card.from_the_middle'), t_('action_card.from_the_start')],
                                                                  FONTS["tiny"]),
                                          style="Lang.TCombobox", font=FONTS["tiny"])
        self._sample_where.current(0 if self.sample_from.get() == "middle" else 1)
        self._sample_where.bind("<<ComboboxSelected>>", lambda e: self.sample_from.set(
            "middle" if self._sample_where.current() == 0 else "start"))
        self._sample_where.grid(row=0, column=1, padx=(3, 0), sticky="nsew")
        _no_wheel(self._sample_where)
        Tooltip(self.sample_btn, t_('action_card.translate_sample_blocks_blocks_only_show', SAMPLE_BLOCKS=SAMPLE_BLOCKS))
        self._set_cancel_state(False)

    def _combo_chars(self, values, font) -> int:
        """v0.9.1 (X9): a Combobox width (in average characters) that shows the longest value in full,
        measured in its font, plus room for the arrow and the padding."""
        try:
            from tkinter import font as tkfont
            f = tkfont.Font(root=self, font=font)
            need = max(f.measure(v) for v in values) + self.px(30)      # arrow + padding (6 px each side)
            return max(8, -(-need // max(1, f.measure("0"))))
        except Exception:
            return 18

    def _set_cancel_state(self, active: bool):
        """v0.10.1 (LY1): no separate Cancel button: during a run (or a Sample) Start becomes ■ Stop."""
        C = COLORS
        if active:
            self.start_btn.configure(text=t_('set_cancel_state.stop'), command=self._cancel, state="normal",
                                     bg=C["chip_bad_bg"], fg=C["error"], activebackground=C["chip_bad_bg"],
                                     activeforeground=C["error"])
        else:
            self.start_btn.configure(text=t_('action_card.start_translation'), command=lambda: self._start(sample=False),
                                     bg=C["btn_primary"], fg="#ffffff", activebackground=C["btn_hover"],
                                     activeforeground="#ffffff")
        self.after_idle(lambda: (self._update_overview(), self._update_fix_tab()))

    # RIGHT SIDE ──────────────────────────────────────────────────────
    def _build_right(self, parent):
        C = COLORS
        nb = ttk.Notebook(parent, style="T.TNotebook")
        nb.pack(fill="both", expand=True)
        self.notebook = nb
        # v0.10.1 (LY1): one tab per service. The Subtitles table is one widget shown in Overview and Translate.
        (self.TAB_OVERVIEW, self.TAB_TRANSLATE, self.TAB_SYNC, self.TAB_FIX, self.TAB_CONVERT,
         self.TAB_LOG) = range(6)
        self.TAB_SUBS = self.TAB_OVERVIEW                          # the tab that shows the table first
        self.TAB_COMPARE = self.TAB_PREVIEW = self.TAB_SUBS        # names used before v0.9.0
        self.TAB_NAMES = self.TAB_TRANSLATE                        # the Names tab became a part of Translate

        ov = tk.Frame(nb, bg=C["bg_card"])
        nb.add(ov, text=t_('right.overview'))
        self._ov_band = tk.Frame(ov, bg=C["bg_card"])
        self._ov_band.pack(fill="x")
        self._build_overview_cards(self._ov_band)
        self._ov_host = tk.Frame(ov, bg=C["bg_card"])
        self._ov_host.pack(fill="both", expand=True)

        tr = tk.Frame(nb, bg=C["bg_card"])
        nb.add(tr, text=t_('right.translate'))
        side = tk.Frame(tr, bg=C["bg_card"], width=self.px(300))
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Frame(tr, bg=C["border"], width=1).pack(side="left", fill="y")
        self._tr_side = side
        self._build_translate_panel(side)
        self._tr_host = tk.Frame(tr, bg=C["bg_card"])
        self._tr_host.pack(side="left", fill="both", expand=True)

        ts = tk.Frame(nb, bg=C["bg_card"])
        nb.add(ts, text=t_('right.sync'))
        self._build_sync_tab(ts)
        tf = tk.Frame(nb, bg=C["bg_card"])
        nb.add(tf, text=t_('right.fix'))
        self._build_fix_tab(tf)
        tc = tk.Frame(nb, bg=C["bg_card"])
        nb.add(tc, text=t_('right.convert_extract'))
        self._build_convert_tab(tc)
        t3 = tk.Frame(nb, bg=C["bg_card"])
        nb.add(t3, text=t_('right.log'))
        self._build_log_tab(t3)

        # the shared table: a child of the notebook, so it can be packed into any tab (made last: on top)
        self._subs_frame = tk.Frame(nb, bg=C["bg_card"])
        self._build_subtitles_tab(self._subs_frame)
        nb.bind("<<NotebookTabChanged>>", lambda e: (self._place_table(), self._on_tab_changed_activity(),
                                                     self._tab_index() == self.TAB_CONVERT and self._cv_refresh()),
                add="+")
        self._update_tab_dots()                  # v0.10.1 (PG1): a blank dot on every tab, so widths never jump
        tab = (self._cfg.get("window") or {}).get("tab") if isinstance(self._cfg.get("window"), dict) else None
        if tab in TAB_NAMES_LY1:
            nb.select(TAB_NAMES_LY1.index(tab))
        elif tab == "names":
            nb.select(self.TAB_TRANSLATE)
        self._place_table()

    # OVERVIEW CARDS (v0.10.1 · LY1) ──────────────────────────────────
    def _build_overview_cards(self, band):
        """Four cards with the same rows (name; state chip; two-line note ending in a link; one full-width button),
        so the buttons line up at any width (the button rule)."""
        C = COLORS
        self._ov_cards = {}
        self._ov_grid = tk.Frame(band, bg=C["bg_card"])
        for i in range(4):
            self._ov_grid.columnconfigure(i, weight=1, uniform="ovcard")
        for i, (key, title, link, tab) in enumerate((("sync", t_('overview_cards.sync'), t_('overview_cards.sync_2'), "TAB_SYNC"),
                                                     ("fix", t_('overview_cards.fix'), t_('overview_cards.review'), "TAB_FIX"),
                                                     ("translate", t_('overview_cards.translate'), t_('overview_cards.options'), "TAB_TRANSLATE"),
                                                     ("convert", t_('overview_cards.convert_extract'), t_('overview_cards.open'), "TAB_CONVERT"))):
            card = tk.Frame(self._ov_grid, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
            card.grid(row=0, column=i, sticky="nsew", padx=self.px(3))      # same gap on both sides: equal cards
            tk.Label(card, text=title, font=FONTS["heading"], fg=C["text_bright"], bg=C["bg_input"],
                     anchor="w").pack(fill="x", padx=10, pady=(8, 4))
            chip_row = tk.Frame(card, bg=C["bg_input"])
            chip_row.pack(fill="x", padx=10)
            chip = self._chip(chip_row, " ")
            chip.configure(bg=C["bg_card"])
            chip.pack(side="left")
            note = tk.Label(card, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"], anchor="nw",
                            justify="left", height=2, width=1)   # width=1: the note never widens the card
            note.pack(fill="x", padx=10, pady=(4, 0))
            lk = self._link(card, link, lambda t=tab: self.notebook.select(getattr(self, t)), bg=C["bg_input"])
            lk.pack(anchor="w", padx=10)
            btn = self._flat_btn(card, " ", None, pady=5)
            btn.pack(fill="x", padx=10, pady=(6, 10))
            def wrap(e, n=note):                  # UI1: set only on a change (a resize loop froze the PT window)
                w = max(60, e.width - self.px(24))
                if round(n.winfo_fpixels(n.cget("wraplength"))) != w:     # Tk 8.6.12: cget gives a Tcl object
                    n.configure(wraplength=w)
            card.bind("<Configure>", wrap)
            self._ov_cards[key] = {"chip": chip, "note": note, "btn": btn, "link": lk}

    def _set_ov_card(self, key, chip_text, chip_kind, note, button, command, style="", enabled=True):
        C = COLORS
        c = self._ov_cards[key]
        fg, bg, bd = {"ok": (C["chip_ok_fg"], C["chip_ok_bg"], C["chip_ok_bd"]),
                      "warn": (C["warning"], C["chip_warn_bg"], C["chip_warn_bd"]),
                      "bad": (C["error"], C["chip_bad_bg"], C["chip_bad_bd"])}.get(
            chip_kind, (C["text"], C["bg_card"], C["border"]))
        c["chip"].configure(text=chip_text, fg=fg, bg=bg, highlightbackground=bd)
        c["note"].configure(text=note)
        bg_btn, fg_btn = {"primary": (C["accent"], "#ffffff"), "go": (C["btn_primary"], "#ffffff"),
                          "stop": (C["chip_bad_bg"], C["error"])}.get(style, (C["bg_card"], C["text"]))
        c["btn"].configure(text=button, command=command, bg=bg_btn, fg=fg_btn, activeforeground=fg_btn,
                           state="normal" if enabled else "disabled",
                           disabledforeground=C["text_dim"])

    def _update_overview(self):
        """Fill the Overview cards from the loaded subtitle (v0.10.1 · LY1)."""
        if not getattr(self, "_ov_cards", None):
            return
        if not self.source_blocks:
            self._ov_grid.pack_forget()
            return
        self._ov_grid.pack(fill="x", padx=self.px(12), pady=(self.px(10), self.px(4)))
        # Sync
        status = sync_status_text(self.doc) if self.doc is not None else ""
        ref = getattr(self, "_ref_path", "")
        vid = getattr(self, "_video_path", "")
        info = getattr(self, "_sync_info", None)
        check = getattr(self, "_sync_check", None)
        if status:
            saved = bool(info and info.get("output"))
            self._set_ov_card("sync", "✓ " + status, "ok",
                              t_('overview.saved') if saved else t_('overview.in_the_app_only_save_a'),
                              t_('overview.save_synced_copy'), self._sync_save_copy, "primary", enabled=not saved)
        else:
            chk = check if check and check[2] is self.source_blocks else None
            text, kind = sync_check_chip(chk[0], chk[1]) if chk else (t_('sync_row.not_checked'), "")
            linked = (t_('overview.reference_p0', p0=self._ref_name(ref)) if ref else
                      t_('overview.video_p0', p0=Path(vid).name) if vid else t_('overview.no_reference_or_video_linked_yet'))
            self._set_ov_card("sync", text, kind, linked, t_('overview.check_sync'), self._ov_check_sync, "primary",
                              enabled=not self.is_translating)
        # Fix
        if self._repair_log:
            self._set_ov_card("fix", t_('overview.repaired'), "ok", t_('overview.p0_change_s_in_the_app', p0=len(self._repair_log)),
                              t_('overview.save_repaired_copy'), self._save_repaired_copy, "primary")
        elif self.problems:
            note = problem_summary(self.problems).capitalize() + "."
            self._set_ov_card("fix", t_('overview.p0_found', p0=len(self.problems)), "warn", note,
                              t_('overview.fix_all_p0', p0=len(self.problems)), self._repair_now, "primary",
                              enabled=not self.is_translating)
        else:
            self._set_ov_card("fix", t_('overview.no_problems'), "ok", t_('overview.the_source_check_found_nothing_to'),
                              t_('overview.nothing_to_fix'), None, enabled=False)
        # Translate
        src = lang_ui(self._detected_code) if self._detected_code in _LANG_LABEL else t_('chips.language_unknown')
        tgt = lang_ui(self.target_lang.get())
        cost = self._cost_main.cget("text") if hasattr(self, "_cost_main") else ""
        note = t_('overview.to_tgt', tgt=tgt) + (f", {cost}." if cost and cost != "—" else ".")
        if self.is_translating:
            self._set_ov_card("translate", src.split(" — ")[0], "", note, t_('set_cancel_state.stop'), self._cancel, "stop")
        else:
            self._set_ov_card("translate", src.split(" — ")[0], "" if self._detected_code else "warn", note,
                              t_('overview.start'), lambda: self._start(sample=False), "go")
        # Convert / Extract
        self._set_ov_card("convert", self.doc.label if self.doc is not None else "", "",
                          t_('overview.save_it_as_ass_webvtt_or'), t_('overview.convert'),
                          lambda: self.notebook.select(self.TAB_CONVERT))

    def _ov_check_sync(self):
        """Overview → Check sync: the Sync tab with the Check method (against the reference or the video)."""
        self.notebook.select(self.TAB_SYNC)
        self._select_sync_method("check")

    def _place_table(self):
        """Show the Subtitles table in the Overview or Translate tab, whichever is open (LY1)."""
        host = {self.TAB_OVERVIEW: self._ov_host, self.TAB_TRANSLATE: self._tr_host}.get(self._tab_index())
        if host is None:
            self._subs_frame.pack_forget()
            return
        self._subs_frame.pack(in_=host, fill="both", expand=True)
        self._subs_frame.lift(host)

    def _tab_index(self) -> int:
        try:
            return self.notebook.index(self.notebook.select())
        except Exception:
            return 0

    def _current_tab_name(self) -> str:
        i = self._tab_index()
        return TAB_NAMES_LY1[i] if 0 <= i < len(TAB_NAMES_LY1) else "overview"

    def _select_table_tab(self):
        """Bring the table into view without leaving the Translate tab (LY1)."""
        if self._tab_index() not in (self.TAB_OVERVIEW, self.TAB_TRANSLATE):
            self.notebook.select(self.TAB_OVERVIEW)

    # FIX TAB (v0.10.1 · LY1: today's source check and repair as a tab) ───
    def _build_fix_tab(self, t):
        C = COLORS
        self._fix_tab = t
        self._fix_kind = None                    # None = every problem
        nav = tk.Frame(t, bg=C["key_bg"], width=self.px(210))
        nav.pack(side="left", fill="y")
        nav.pack_propagate(False)
        tk.Frame(t, bg=C["border"], width=1).pack(side="left", fill="y")
        tk.Label(nav, text=t_('fix_tab.problems_found'), font=FONTS["badge"], fg=C["accent"], bg=C["key_bg"], anchor="w").pack(
            fill="x", padx=self.px(14), pady=(self.px(12), 4))
        self._fix_nav = tk.Frame(nav, bg=C["key_bg"])
        self._fix_nav.pack(fill="x")
        main = tk.Frame(t, bg=C["bg_card"])
        main.pack(side="left", fill="both", expand=True)
        band = tk.Frame(main, bg=C["bg_card"])
        band.pack(fill="x", padx=self.px(16), pady=(self.px(12), self.px(8)))
        band.columnconfigure(0, weight=1)
        left = tk.Frame(band, bg=C["bg_card"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, self.px(16)))
        self._fix_verdict = tk.Frame(left, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
        self._fix_verdict.pack(fill="x")
        self._fix_title = tk.Label(self._fix_verdict, text=t_('fix_tab.open_a_subtitle_to_check_it'), font=FONTS["heading"],
                                   fg=C["text_bright"], bg=C["bg_input"], anchor="w")
        self._fix_title.pack(fill="x", padx=10, pady=(6, 0))
        self._fix_sub = tk.Label(self._fix_verdict, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"],
                                 anchor="w", justify="left")
        self._fix_sub.pack(fill="x", padx=10, pady=(0, 6))
        expl = tk.Label(left, text=t_('fix_tab.fix_all_changes_the_subtitle_in'), width=1,
                        font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w", justify="left",
                        wraplength=self.px(420))
        expl.pack(fill="x", pady=(6, 0))

        def wrap_expl(e, n=expl):                 # UI1: wrap to the room left beside the buttons
            w = max(120, e.width - 4)
            if round(n.winfo_fpixels(n.cget("wraplength"))) != w:         # Tk 8.6.12: cget gives a Tcl object
                n.configure(wraplength=w)
        left.bind("<Configure>", wrap_expl)
        self._check(left, t_('fix_tab.remove_ad_and_credit_lines_they'), self.remove_ads)
        self._link(left, t_('quality.fix_tab_link'), self._show_quality, font=FONTS["small"]).pack(anchor="w", pady=(4, 0))
        btns = tk.Frame(band, bg=C["bg_card"])
        btns.grid(row=0, column=1, sticky="n")
        btns.columnconfigure(0, weight=1, uniform="fixbtn")
        self._fix_all_btn = self._flat_btn(btns, t_('fix_tab.fix_all'), self._repair_now, primary=True, bg=C["accent"], pady=5)
        self._fix_undo_btn = self._flat_btn(btns, t_('fix_tab.undo'), self._repair_undo, pady=5)
        self._fix_save_btn = self._flat_btn(btns, t_('overview.save_repaired_copy'), self._save_repaired_copy, pady=5)
        for i, b in enumerate((self._fix_all_btn, self._fix_undo_btn, self._fix_save_btn)):
            b.grid(row=i, column=0, sticky="ew", pady=(0 if i == 0 else 6, 0))
        frame = tk.Frame(main, bg=C["bg_card"])
        frame.pack(fill="both", expand=True)
        self._fix_tree = ttk.Treeview(frame, columns=("num", "time", "kind", "detail"), show="headings",
                                      style="Subs.Treeview", selectmode="browse")
        for c, w, txt in (("num", 60, "#"), ("time", 120, t_('fix_tab.time')), ("kind", 190, t_('fix_tab.problem')), ("detail", 400, t_('fix_tab.detail'))):
            self._fix_tree.heading(c, text=txt, anchor="w")
            self._fix_tree.column(c, width=self.px(w), stretch=c == "detail", anchor="w")
        self._fix_tree.tag_configure("warn", foreground=C["warning"])
        sb = ttk.Scrollbar(frame, orient="vertical", command=self._fix_tree.yview, style="D.Vertical.TScrollbar")
        self._fix_tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._fix_tree.pack(side="left", fill="both", expand=True)
        self._repair_snapshot = None

    def _update_fix_tab(self):
        """Fill the Fix tab from the source check (problems) or the repair log (v0.10.1 · LY1)."""
        if not hasattr(self, "_fix_tree"):
            return
        C = COLORS
        busy = self.is_translating
        for w in self._fix_nav.winfo_children():
            w.destroy()
        self._fix_tree.delete(*self._fix_tree.get_children())
        kinds = {}
        for p in self.problems:
            kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
        if self._fix_kind not in kinds:
            self._fix_kind = None

        def nav_row(text, n, key):
            on = key == self._fix_kind
            r = tk.Frame(self._fix_nav, bg=C["select"] if on else C["key_bg"], cursor="hand2")
            r.pack(fill="x")
            a = tk.Label(r, text=text, font=FONTS["small"], fg=C["text"], bg=r.cget("bg"), anchor="w")
            a.pack(side="left", padx=self.px(14), pady=3)
            b = tk.Label(r, text=str(n), font=FONTS["tiny"], fg=C["warning"] if n else C["text_dim"], bg=r.cget("bg"))
            b.pack(side="right", padx=self.px(12))
            for w in (r, a, b):
                w.bind("<Button-1>", lambda e, k=key: (setattr(self, "_fix_kind", k), self._update_fix_tab()))
        if self._repair_log:
            self._fix_title.configure(text=t_('fix_tab.repaired_p0_change_s', p0=len(self._repair_log)), fg=C["chip_ok_fg"])
            self._fix_sub.configure(text=t_('fix_tab.in_the_app_only_save_repaired'))
            self._fix_verdict.configure(highlightbackground=C["chip_ok_bd"])
            for i, line in enumerate(self._repair_log):
                self._fix_tree.insert("", "end", iid=f"log{i}", values=("", "", "changed", line))
        elif self.problems:
            for kind, n in kinds.items():
                nav_row(PROBLEM_LABELS.get(kind, kind), n, kind)
            nav_row(t_('fix_tab.every_problem'), len(self.problems), None)
            self._fix_title.configure(text=f"⚠ {problem_summary(self.problems)}", fg=C["warning"])
            self._fix_sub.configure(text=t_('fix_tab.found_when_the_file_was_opened'))
            self._fix_verdict.configure(highlightbackground=C["chip_warn_bd"])
            for i, p in enumerate(self.problems):
                if self._fix_kind and p["kind"] != self._fix_kind:
                    continue
                b = self.source_blocks[p["block"]] if p.get("block") is not None else None
                tcol = ""
                if b is not None and _TS_RE.search(b["timestamp"]):
                    tcol = ms_to_srt_time(timestamp_ms(b["timestamp"])[0])
                self._fix_tree.insert("", "end", iid=f"p{i}", tags=("warn",),
                                      values=(b["id"] if b else "–", tcol, PROBLEM_LABELS.get(p["kind"], p["kind"]),
                                              p["detail"]))
        else:
            self._fix_title.configure(text=t_('fix_tab.no_problems_found') if self.source_blocks else
                                      t_('fix_tab.open_a_subtitle_to_check_it'),
                                      fg=C["chip_ok_fg"] if self.source_blocks else C["text_bright"])
            self._fix_sub.configure(text=t_('overview.the_source_check_found_nothing_to') if self.source_blocks else "")
            self._fix_verdict.configure(highlightbackground=C["border"])
        n = len(self.problems)
        self._fix_all_btn.configure(text=t_('fix_tab.fix_all_n', n=n) if n else t_('fix_tab.fix_all'),
                                    state="normal" if n and not busy else "disabled")
        self._fix_undo_btn.configure(state="normal" if self._repair_undo_ok() else "disabled")
        self._fix_save_btn.configure(state="normal" if self._repair_log and not busy else "disabled")

    def _repair_undo_ok(self) -> bool:
        """Undo of Fix all is only safe while nothing else changed the blocks since: no sync applied or undone, no
        translation or sample (their rows point into the repaired list), no run going."""
        snap = getattr(self, "_repair_snapshot", None)
        return bool(snap is not None and self.doc is not None and not self.is_translating and not self._tr_lines
                    and len(self.doc.time_maps) == snap[3])

    def _repair_undo(self):
        """Undo Fix all (v0.10.1 · LY1): the blocks, the problems and the removed ASS events as before."""
        if not self._repair_undo_ok():
            return
        blocks, problems, removed, _maps = self._repair_snapshot
        self._drop_quality_undo()                       # v0.10.2
        self.source_blocks = blocks
        self.doc.blocks = blocks
        self.problems = problems
        self.doc.removed_events = removed
        self._repair_log = []
        self._repair_snapshot = None
        self._log(t_('repair_undo.repair_undone_the_subtitle_is_as'), "info")
        self._update_file_info()
        self._fill_table()
        self._refresh_cost()

    # CONVERT / EXTRACT TAB (v0.10.1 · CV1) ──────────────────────────
    def _build_convert_tab(self, t):
        C = COLORS
        self._convert_tab = t
        cfg = self._cfg.get("convert") if isinstance(self._cfg.get("convert"), dict) else {}
        self._cv_mode = "one"
        self._cv_files, self._cv_video, self._cv_tracks, self._cv_rows = [], "", [], {}
        self._cv_job = None
        self._cv_view = "output"
        labels = [lbl for _, lbl, _ in WRITE_FORMATS]
        fmt0 = cfg.get("format", "srt")
        self._cv_fmt = tk.StringVar(value=next((lbl for f, lbl, _ in WRITE_FORMATS if f == fmt0), labels[0]))
        enc_labels = [lbl for _, lbl in OUTPUT_ENCODINGS]
        self._cv_enc = tk.StringVar(value=enc_labels[0])
        sty = cfg.get("styling") if isinstance(cfg.get("styling"), dict) else {}
        self._cv_keep_basic = tk.BooleanVar(value=sty.get("keep_basic", True))
        self._cv_leave_signs = tk.BooleanVar(value=sty.get("leave_out_signs", True))
        self._cv_fps = tk.StringVar(value="23.976")

        band = tk.Frame(t, bg=C["bg_card"])
        band.pack(fill="x", padx=self.px(16), pady=(self.px(10), self.px(6)))
        band.columnconfigure(0, weight=3)
        band.columnconfigure(1, weight=2)
        left = tk.Frame(band, bg=C["bg_card"])
        left.grid(row=0, column=0, sticky="nsew", padx=(0, self.px(14)))
        pills = tk.Frame(t, bg=C["bg_card"])               # the modes on their own row (fits at 1100 × 700)
        pills.pack(fill="x", padx=self.px(16), pady=(self.px(12), 0), before=band)
        self._cv_pills = {}
        for key, text in (("one", t_('convert_tab.this_subtitle')), ("many", t_('convert_tab.several_files')), ("extract", t_('convert_tab.extract_from_a_video'))):
            p = tk.Label(pills, text=text, font=FONTS["tiny"], padx=9, pady=2, cursor="hand2", highlightthickness=1)
            p.pack(side="left", padx=(0, 6))
            p.bind("<Button-1>", lambda e, k=key: self._cv_set_mode(k))
            self._cv_pills[key] = p
        self._cv_from = tk.Label(left, text="", font=FONTS["small"], fg=C["text"], bg=C["bg_card"], anchor="w",
                                 justify="left", wraplength=self.px(300))
        self._cv_from.pack(fill="x")
        links = tk.Frame(left, bg=C["bg_card"])
        links.pack(fill="x", pady=(4, 0))
        self._cv_link_files = self._link(links, t_('convert_tab.choose_files'), self._cv_choose_files)
        self._cv_link_folder = self._link(links, t_('convert_tab.choose_a_folder'), self._cv_choose_folder)
        self._cv_link_video = self._link(links, t_('convert_tab.choose_a_video'), self._cv_choose_video)
        self._cv_links = links
        self._cv_hint = tk.Label(left, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w",
                                 justify="left", wraplength=self.px(330))
        self._cv_hint.pack(fill="x", pady=(6, 0))

        mid = tk.Frame(band, bg=C["bg_card"])
        mid.grid(row=0, column=1, sticky="nsew", padx=(0, self.px(14)))
        mid.columnconfigure(1, weight=1)
        tk.Label(mid, text=t_('convert_tab.save_as'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).grid(row=0, column=0,
                                                                                                   sticky="w")
        self._cv_fmt_combo = ttk.Combobox(mid, textvariable=self._cv_fmt, values=labels, state="readonly",
                                          style="Lang.TCombobox", font=FONTS["small"])
        self._cv_fmt_combo.grid(row=0, column=1, sticky="ew", padx=(8, 0))
        _no_wheel(self._cv_fmt_combo)
        tk.Label(mid, text=t_('convert_tab.encoding'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).grid(row=1, column=0,
                                                                                                    sticky="w", pady=(6, 0))
        self._cv_enc_combo = ttk.Combobox(mid, textvariable=self._cv_enc, values=enc_labels, state="readonly",
                                          style="Lang.TCombobox", font=FONTS["small"])
        self._cv_enc_combo.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(6, 0))
        _no_wheel(self._cv_enc_combo)
        self._cv_fps_row = tk.Frame(mid, bg=C["bg_card"])
        tk.Label(self._cv_fps_row, text=t_('convert_tab.frame_rate'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).pack(
            side="left")
        tk.Entry(self._cv_fps_row, textvariable=self._cv_fps, width=8, font=FONTS["small"], bg=C["bg_input"],
                 fg=C["text"], insertbackground=C["text"], relief="flat").pack(side="left", padx=(8, 0))
        opts = tk.Frame(mid, bg=C["bg_card"])
        opts.grid(row=3, column=0, columnspan=2, sticky="ew", pady=(6, 0))
        self._check(opts, t_('convert_tab.keep_italic_bold_and_underline'), self._cv_keep_basic)
        self._check(opts, t_('convert_tab.leave_out_signs_and_drawings'), self._cv_leave_signs)

        right = tk.Frame(band, bg=C["bg_card"])
        right.grid(row=0, column=2, sticky="n")
        right.columnconfigure(0, weight=1, uniform="cvbtn")
        self._cv_go = self._flat_btn(right, t_('convert_tab.convert_and_save'), self._cv_go_action, primary=True, bg=C["accent"],
                                     pady=5)
        self._cv_go.grid(row=0, column=0, sticky="ew")
        self._cv_second = self._flat_btn(right, t_('convert_tab.open_the_result_here'), self._cv_second_action, pady=5)
        self._cv_second.grid(row=1, column=0, sticky="ew", pady=(6, 0))
        self._cv_note = tk.Label(right, text=t_('convert_tab.the_original_is_never_changed'), font=FONTS["tiny"], fg=C["text_dim"],
                                 bg=C["bg_card"], justify="left", wraplength=self.px(190))
        self._cv_note.grid(row=2, column=0, sticky="w", pady=(6, 0))

        fbar = tk.Frame(t, bg=C["bg_card"])
        fbar.pack(fill="x", padx=self.px(16), pady=(0, self.px(4)))
        self._cv_view_lbl = tk.Label(fbar, text=t_('convert_tab.preview'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"])
        self._cv_view_lbl.pack(side="left", padx=(0, 6))
        self._cv_view_pills = {}
        for key in ("output", "lost"):
            p = tk.Label(fbar, text=key, font=FONTS["tiny"], padx=9, pady=1, cursor="hand2", highlightthickness=1)
            p.pack(side="left", padx=(0, 6))
            p.bind("<Button-1>", lambda e, k=key: (setattr(self, "_cv_view", k), self._cv_refresh()))
            self._cv_view_pills[key] = p
        frame = tk.Frame(t, bg=C["bg_card"])
        frame.pack(fill="both", expand=True)
        self._cv_tree = ttk.Treeview(frame, show="headings", style="Subs.Treeview", selectmode="browse")
        self._cv_tree.tag_configure("lost", foreground=C["warning"])
        self._cv_tree.tag_configure("ok", foreground=C["chip_ok_fg"])
        self._cv_tree.tag_configure("bad", foreground=C["error"])
        self._cv_tree.tag_configure("off", foreground=C["text_dim"])
        sb = ttk.Scrollbar(frame, orient="vertical", command=self._cv_tree.yview, style="D.Vertical.TScrollbar")
        self._cv_tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._cv_tree.pack(side="left", fill="both", expand=True)
        self._cv_tree.bind("<ButtonRelease-1>", self._cv_tree_click)
        for v in (self._cv_fmt, self._cv_keep_basic, self._cv_leave_signs):
            v.trace_add("write", lambda *_: self._cv_refresh())
        self._cv_set_mode("one")

    # ── Convert / Extract: modes, preview and actions ───────────────
    def _cv_fmt_info(self):
        lbl = self._cv_fmt.get()
        return next(((f, ext) for f, l, ext in WRITE_FORMATS if l == lbl), ("srt", ".srt"))

    def _cv_enc_choice(self) -> str:
        return next((k for k, l in OUTPUT_ENCODINGS if l == self._cv_enc.get()), "utf-8-sig")

    def _cv_float_fps(self):
        try:
            return float(self._cv_fps.get().replace(",", "."))
        except ValueError:
            return None

    def _cv_set_mode(self, mode: str):
        self._cv_mode = mode
        C = COLORS
        for key, p in self._cv_pills.items():
            on = key == mode
            p.configure(fg=C["chip_sel_fg"] if on else C["text"], bg=C["chip_sel_bg"] if on else C["bg_card"],
                        highlightbackground=C["chip_sel_bd"] if on else C["border"])
        for w in (self._cv_link_files, self._cv_link_folder, self._cv_link_video):
            w.pack_forget()
        if mode == "many":
            self._cv_link_files.pack(side="left")
            self._cv_link_folder.pack(side="left", padx=(12, 0))
        elif mode == "extract":
            self._cv_link_video.pack(side="left")
        self._cv_refresh()

    def _cv_columns(self, cols):
        tv = self._cv_tree
        tv.delete(*tv.get_children())
        tv.configure(columns=[c for c, _, _ in cols])
        for c, w, text in cols:
            tv.heading(c, text=text, anchor="w")
            tv.column(c, width=self.px(w), stretch=w >= 200, anchor="w", minwidth=self.px(30))

    def _cv_refresh(self):
        """Fill the band and the table for the mode (called on any change; cheap enough for a whole film)."""
        if not hasattr(self, "_cv_tree"):
            return
        C = COLORS
        fmt, ext = self._cv_fmt_info()
        if fmt == "microdvd":
            self._cv_fps_row.grid(row=2, column=0, columnspan=2, sticky="w", pady=(6, 0))
        else:
            self._cv_fps_row.grid_forget()
        busy = self._cv_job is not None
        mode = self._cv_mode
        for key, p in self._cv_view_pills.items():
            p.pack_forget()
        self._cv_view_lbl.configure(text=t_('convert_tab.preview') if mode == "one" else t_('cv_refresh.result'))
        if mode == "one":
            for key in ("output", "lost"):
                self._cv_view_pills[key].pack(side="left", padx=(0, 6))
            self._cv_go.configure(text=t_('convert_tab.convert_and_save'), state="normal" if self.doc is not None and not busy
                                  else "disabled")
            self._cv_second.configure(text=t_('convert_tab.open_the_result_here'), state="normal" if getattr(
                self, "_cv_last_out", "") else "disabled")
            self._cv_columns((("num", 60, "#"), ("now", 360, t_('sync_tab.now')), ("after", 360, t_('sync_tab.after'))))
            if self.doc is None:
                self._cv_from.configure(text=t_('cv_refresh.open_a_subtitle_first_open_or'))
                self._cv_hint.configure(text="")
                return
            self._cv_from.configure(text=t_('cv_refresh.from_p0_p1_blocks_p2', p0=self.doc.label, p1=len(self.source_blocks), p2=middle_ellipsis(Path(self.input_path).name, 44)))
            out = converted_path(self.input_path, ext)
            self._cv_hint.configure(text=t_('cv_refresh.saves_next_to_the_source_as', p0=middle_ellipsis(Path(out).name, 48)))
            try:
                _text, changes = convert_doc(self.doc, fmt, self._cv_keep_basic.get(), self._cv_leave_signs.get(),
                                             self._cv_float_fps(), blocks=self.source_blocks)
            except Exception as e:
                self._cv_hint.configure(text=t_('cv_refresh.cannot_convert_e', e=e))
                return
            by_n = {c[0]: c for c in changes if c[0]}
            drawings = sum(1 for c in changes if not c[0])
            if drawings:                                      # drawings are not blocks: one summary row on top
                self._cv_tree.insert("", "end", iid="drawings", tags=("lost",),
                                     values=("—", f"{drawings} drawing(s)", t_('cv_refresh.left_out_drawing')))
            self._cv_view_pills["output"].configure(text=t_('cv_refresh.output'))
            self._cv_view_pills["lost"].configure(text=t_('cv_refresh.lost_or_changed_p0', p0=len(changes)))
            for key, p in self._cv_view_pills.items():
                on = key == self._cv_view
                p.configure(fg=C["chip_sel_fg"] if on else C["text"], bg=C["chip_sel_bg"] if on else C["bg_card"],
                            highlightbackground=C["chip_sel_bd"] if on else C["border"])
            for i, b in enumerate(self.source_blocks):
                n = i + 1
                now = " / ".join(l for l in b["text_lines"] if l.strip())
                c = by_n.get(n)
                if self._cv_view == "lost" and c is None:
                    continue
                after = (c[2].replace("\n", " / ") if c[2] else "— " + c[3] + " —") if c else now
                self._cv_tree.insert("", "end", iid=f"b{n}", values=(n, now, after + ("  ⚠ " + c[3] if c and c[2]
                                                                                        else "")),
                                     tags=("lost",) if c else ())
            return
        if mode == "many":
            self._cv_columns((("file", 360, t_('folder_report.file')), ("from", 150, t_('cv_refresh.from')), ("result", 300, t_('cv_refresh.result_2'))))
            n = len(self._cv_files)
            self._cv_from.configure(text=t_('cv_refresh.n_file_p0_chosen', n=n, p0='s' if n != 1 else '') if n else
                                    t_('cv_refresh.choose_the_files_or_a_folder'))
            self._cv_hint.configure(text=t_('cv_refresh.each_file_is_saved_next_to'))
            self._cv_go.configure(text=t_('cv_refresh.convert_n_file_p0', n=n, p0='s' if n != 1 else '') if n else t_('cv_refresh.convert'),
                                  state="normal" if n and not busy else "disabled")
            self._cv_second.configure(text=t_('cv_refresh.stop'), state="normal" if busy else "disabled")
            for i, p in enumerate(self._cv_files):
                r = self._cv_rows.get(p, ("", ""))
                self._cv_tree.insert("", "end", iid=f"f{i}", values=(Path(p).name, r[0], r[1]),
                                     tags=(r[2],) if len(r) > 2 else ())
            return
        # extract
        self._cv_columns((("pick", 34, "✓"), ("n", 40, "#"), ("lang", 170, t_('track_picker.language')), ("fmt", 110, t_('track_picker.format')),
                          ("kind", 90, t_('cv_refresh.kind')), ("lines", 70, t_('track_picker.lines')), ("result", 260, t_('cv_refresh.result_2'))))
        v = self._cv_video
        texts = [t for t in self._cv_tracks if t["text"]]
        picked = [t for t in texts if t.get("_pick")]
        self._cv_from.configure(text=t_('cv_refresh.video_p0_p1_subtitle_tracks_p2', p0=middle_ellipsis(Path(v).name, 48), p1=len(self._cv_tracks), p2=len(texts)) if v else t_('cv_refresh.choose_a_video_mkv_mp4'))
        self._cv_hint.configure(text=t_('cv_refresh.text_tracks_are_saved_next_to'))
        self._cv_go.configure(text=t_('cv_refresh.extract_p0_track_p1', p0=len(picked), p1='s' if len(picked) != 1 else ''),
                              state="normal" if picked and not busy else "disabled")
        self._cv_second.configure(text=t_('cv_refresh.open_the_first_one_here'), state="normal" if picked and not busy
                                  else "disabled")
        for t in self._cv_tracks:
            lang = language_name_ui(t.get("language", "")) or t.get("language") or "—"
            kind = "forced" if t.get("forced") else "SDH" if t.get("sdh") else "full"
            fmt_txt = f"{t.get('codec', '')} · {'text' if t['text'] else 'picture'}"
            res = t.get("_result", "") or ("" if t["text"] else t_('cv_refresh.needs_ocr_v0_10_2'))
            tag = "off" if not t["text"] else t.get("_tag", "")
            self._cv_tree.insert("", "end", iid=f"t{t['n']}", tags=(tag,) if tag else (),
                                 values=("☑" if t.get("_pick") else "☐" if t["text"] else "", t["n"], lang, fmt_txt,
                                         kind, t.get("lines", "") or "", res))

    def _cv_tree_click(self, event):
        if self._cv_mode != "extract" or self._cv_job is not None:
            return
        iid = self._cv_tree.identify_row(event.y)
        if not iid or not iid.startswith("t"):
            return
        t = next((x for x in self._cv_tracks if f"t{x['n']}" == iid), None)
        if t is not None and t["text"]:
            t["_pick"] = not t.get("_pick")
            self._cv_refresh()

    def _cv_choose_files(self):
        exts = " ".join(f"*{e}" for e in convert_input_exts())
        paths = filedialog.askopenfilenames(title=t_('cv_choose_files.subtitles_to_convert'), filetypes=[(t_('cv_choose_files.subtitles'), exts),
                                                                                     (t_('tables.all_files'), "*.*")])
        if paths:
            self._cv_files, self._cv_rows = list(paths), {}
            self._cv_refresh()

    def _cv_choose_folder(self):
        folder = filedialog.askdirectory(title=t_('cv_choose_folder.folder_with_subtitles_to_convert'))
        if folder:
            exts = set(convert_input_exts())
            self._cv_files = [str(q) for q in sorted(Path(folder).iterdir()) if q.is_file() and q.suffix.lower() in exts]
            self._cv_rows = {}
            self._cv_refresh()

    def _cv_choose_video(self, video: str = None):
        if video is None:
            start = Path(self._cv_video or self.input_path or ".").parent
            video = filedialog.askopenfilename(title=t_('cv_choose_video.video_with_subtitles_inside'), initialdir=str(start),
                                               filetypes=[(t_('choose_video_link.videos'), " ".join(f"*{e}" for e in OPEN_VIDEO_EXTS)),
                                                          (t_('tables.all_files'), "*.*")])
        if video:
            self.ensure_ffmpeg(t_('cv_choose_video.extract_subtitles_from_a_video'), lambda ff: self._cv_read_video(ff, video))

    def _cv_read_video(self, ff, video: str):
        self._cv_video, self._cv_tracks = video, []
        token = {"cancel": False}
        self._cv_job = token
        self._job_start("convert", self.TAB_CONVERT)
        self._cv_refresh()
        self._cv_from.configure(text=t_('cv_read_video.reading_p0', p0=middle_ellipsis(Path(video).name, 48)))

        def work():
            try:
                info = srt_media.probe(ff, video, timeout=60)
                tracks = srt_media.subtitle_tracks(info)
                files = srt_media.extract_tracks(ff, video, tracks, cancel=lambda: token["cancel"]) if any(
                    t["text"] for t in tracks) else {}
                for t in tracks:
                    t["file"] = files.get(t["index"], "")
                    if t["file"]:
                        try:
                            t["lines"] = len(load_subtitle(t["file"]).blocks)
                        except Exception:
                            t["lines"], t["file"] = 0, ""
                    t["_pick"] = bool(t["text"] and t["file"] and not t.get("forced") and not t.get("sdh"))
                self._post(lambda: done(tracks, ""))
            except srt_media.Cancelled:
                self._post(lambda: done([], "cancelled"))
            except Exception as e:
                err = _err(e)
                self._post(lambda: done([], err))

        def done(tracks, error):
            self._cv_job = None
            self._job_end("convert", ok=error in ("", "cancelled"))
            self._cv_tracks = tracks
            if error and error != "cancelled":
                self._log(t_('done.extract_could_not_read_p0_error', p0=Path(video).name, error=error), "error")
            else:
                self._log(t_('done.extract_p0_has_p1_subtitle_track', p0=Path(video).name, p1=len(tracks), p2=sum(1 for t in tracks if t['text'])), "info")
            self._cv_refresh()
        threading.Thread(target=work, daemon=True).start()

    def _cv_go_action(self):
        if self._cv_mode == "one":
            self._cv_convert_one()
        elif self._cv_mode == "many":
            self._cv_convert_many()
        else:
            self._cv_extract()

    def _cv_second_action(self):
        if self._cv_mode == "one":
            if getattr(self, "_cv_last_out", ""):
                self._load_source_file(self._cv_last_out)
        elif self._cv_mode == "many":
            if self._cv_job is not None:
                self._cv_job["cancel"] = True
        else:
            picked = [t for t in self._cv_tracks if t.get("_pick") and t.get("file")]
            if picked:
                self._use_track(self._cv_video, picked[0], "source")

    def _cv_convert_one(self, out: str = None):
        if self.doc is None:
            return
        fmt, ext = self._cv_fmt_info()
        out = out or converted_path(self.input_path, ext)
        if Path(out).exists() and not messagebox.askyesno(
                t_('cv_refresh.convert'), t_('cv_convert_one.p0_already_exists_replace_it_the', p0=Path(out).name), parent=self):
            return
        try:
            text, changes = convert_doc(self.doc, fmt, self._cv_keep_basic.get(), self._cv_leave_signs.get(),
                                        self._cv_float_fps(), blocks=self.source_blocks)   # after a sync / Fix all
            note = write_converted(text, out, fmt, self._cv_enc_choice(), self.doc.encoding)
        except Exception as e:
            self._log(t_('cv_convert_one.convert_failed_e', e=e), "error")
            messagebox.showerror(t_('cv_refresh.convert'), t_('cv_convert_one.nothing_was_saved_e', e=e), parent=self)
            return
        if note:
            self._log(note, "warn")
        self._cv_last_out = out
        self._log(t_('cv_convert_one.converted_p0_p1_p2_line_s', p0=Path(self.input_path).name, p1=Path(out).name, p2=len(changes)), "success")
        self.status_text.set(t_('cv_convert_one.converted_p0', p0=Path(out).name))
        self._last_saved = out
        self._show_open_link(True)
        self._save_convert_cfg()
        self._cv_refresh()

    def _cv_convert_many(self):
        files = list(self._cv_files)
        if not files or self._cv_job is not None:
            return
        fmt, ext = self._cv_fmt_info()
        keep, signs, fps, enc = (self._cv_keep_basic.get(), self._cv_leave_signs.get(), self._cv_float_fps(),
                                 self._cv_enc_choice())
        ff = self._ffmpeg()
        token = {"cancel": False}
        self._cv_job = token
        self._cv_rows = {}
        self._job_start("convert", self.TAB_CONVERT, determinate=True)
        self._save_convert_cfg()
        self._cv_refresh()

        def work():
            tmp = Path(tempfile.mkdtemp(prefix="srtstudio_conv_"))
            ok = bad = 0
            for i, p in enumerate(files):
                if token["cancel"]:
                    break
                try:
                    doc = load_for_convert(p, ff=ff, tmp_dir=tmp, fps=fps)
                    text, changes = convert_doc(doc, fmt, keep, signs, fps)
                    out = converted_path(p, ext)
                    k = 1
                    while Path(out).exists():                   # never overwrite, not even an earlier batch's output
                        out = str(Path(p).with_name(Path(p).stem + (".converted" if k == 1 else f".converted{k}") + ext))
                        k += 1
                    write_converted(text, out, fmt, enc, doc.encoding)
                    row = (doc.label, f"✓ {Path(out).name}" + (t_('cv_convert_many.p0_lost_or_changed', p0=len(changes)) if changes else "")
                           + ("" if doc.enc_certain else t_('cv_convert_many.encoding_uncertain_check_the_letters')), "ok")
                    ok += 1
                except Exception as e:
                    row = ("", f"✗ {e}", "bad")
                    bad += 1
                self._post(lambda p=p, row=row, i=i: (self._cv_rows.__setitem__(p, row),
                                                      self._job_progress("convert", 100 * (i + 1) / len(files)),
                                                      self._cv_refresh()))
            self._post(lambda: done(ok, bad, token["cancel"]))

        def done(ok, bad, cancelled):
            self._cv_job = None
            self._job_end("convert", ok=bad == 0)
            self._log(t_('done.convert_ok_file_s_converted_bad', ok=ok, bad=bad) + (t_('done.stopped') if cancelled else ""),
                      "success" if not bad else "warn")
            self.status_text.set(t_('done.converted_ok_of_p0_file_s', ok=ok, p0=len(files)) + (t_('done.stopped_2') if cancelled else ""))
            self._cv_refresh()
        threading.Thread(target=work, daemon=True).start()

    def _cv_extract(self):
        picked = [t for t in self._cv_tracks if t.get("_pick") and t.get("file")]
        if not picked:
            return
        fmt, ext = self._cv_fmt_info()
        taken, saved = set(), []
        for t in picked:
            try:
                doc = load_subtitle(t["file"])
                text, changes = convert_doc(doc, fmt, self._cv_keep_basic.get(), self._cv_leave_signs.get(),
                                            self._cv_float_fps())
                out = extract_name(self._cv_video, t, ext, taken)
                if Path(out).exists() and not messagebox.askyesno(
                        t_('cv_extract.extract'), t_('cv_extract.p0_already_exists_replace_it', p0=Path(out).name), parent=self):
                    t["_result"], t["_tag"] = t_('cv_extract.skipped_exists'), "off"
                    continue
                write_converted(text, out, fmt, self._cv_enc_choice(), doc.encoding)
                t["_result"], t["_tag"] = t_('cv_extract.saved_p0', p0=Path(out).name), "ok"
                saved.append(out)
            except Exception as e:
                t["_result"], t["_tag"] = f"✗ {e}", "bad"
        if saved:
            self._last_saved = saved[0]
            self._show_open_link(True)
        self._log(t_('cv_extract.extract_p0_of_p1_track_s', p0=len(saved), p1=len(picked), p2=Path(self._cv_video).name),
                  "success" if len(saved) == len(picked) else "warn")
        self.status_text.set(t_('cv_extract.extracted_p0_track_s', p0=len(saved)))
        self._save_convert_cfg()
        self._cv_refresh()

    def _save_convert_cfg(self):
        fmt, _ext = self._cv_fmt_info()
        save_config({"convert": {"format": fmt, "styling": {"keep_basic": self._cv_keep_basic.get(),
                                                            "leave_out_signs": self._cv_leave_signs.get()}}})

    # SUBTITLES TAB ───────────────────────────────────────────────────
    def _build_subtitles_tab(self, t):
        C = COLORS
        self._subs_host = t
        # empty state: a large drop zone with Open and the recent files
        dz = tk.Frame(t, bg=C["bg_card"])
        self._drop_zone = dz
        box = tk.Frame(dz, bg=C["bg_card"], highlightbackground=C["drop_border"], highlightthickness=2)
        box.pack(fill="both", expand=True, padx=self.px(26), pady=self.px(26))
        mid = tk.Frame(box, bg=C["bg_card"])
        mid.place(relx=0.5, rely=0.45, anchor="center")
        if 64 in self._icons:
            tk.Label(mid, image=self._icons[64], bg=C["bg_card"]).pack()
        self._drop_title = tk.Label(mid, text="", font=FONTS["heading"], fg=C["text_bright"], bg=C["bg_card"])
        self._drop_title.pack(pady=(12, 2))
        tk.Label(mid, text=t_('subtitles_tab.the_cards_for_sync_fix_translate'),
                 font=FONTS["small"], fg=C["text_dim"], bg=C["bg_card"]).pack()
        tk.Label(mid, text=t_('subtitles_tab.without_a_file_sync_check_a'),
                 font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).pack(pady=(6, 0))
        self._recent_box = self._left_recent           # v0.10.1 (LY1): the recent files are on the left

        # table view
        tv = tk.Frame(t, bg=C["bg_card"])
        self._table_view = tv
        bar = tk.Frame(tv, bg=C["bg_card"])
        bar.pack(fill="x", padx=self.px(12), pady=(self.px(8), self.px(6)))
        tk.Label(bar, text=t_('subtitles_tab.show'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).pack(side="left", padx=(0, 6))
        self._filter_btns = {}
        for key in ("all", "flagged", "repaired", "synced"):
            b = tk.Label(bar, text=key, font=FONTS["tiny"], padx=9, pady=1, cursor="hand2",
                         highlightthickness=1)
            b.pack(side="left", padx=(0, 6))
            b.bind("<Button-1>", lambda e, k=key: self._filter.set(k))
            self._filter_btns[key] = b
        se = tk.Entry(bar, textvariable=self._search, font=FONTS["tiny"], bg=C["bg_input"], fg=C["text"],
                      insertbackground=C["text"], relief="flat", highlightbackground=C["border"],
                      highlightthickness=1, width=26)
        se.pack(side="right", ipady=2)
        tk.Label(bar, text=t_('subtitles_tab.search'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).pack(side="right", padx=6)

        detail = tk.Frame(tv, bg=C["detail_bg"], height=self.px(118))
        detail.pack(side="bottom", fill="x")
        detail.pack_propagate(False)
        tk.Frame(detail, bg=C["border"], height=1).pack(fill="x")
        self._detail_meta = tk.Label(detail, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["detail_bg"],
                                     anchor="w")          # v0.9.1 (X8): the app font, not Consolas
        self._detail_meta.pack(fill="x", padx=self.px(14), pady=(6, 2))
        self._detail_text = tk.Text(detail, font=FONTS["small"], bg=C["detail_bg"], fg=C["text"], relief="flat",
                                    wrap="word", height=4, highlightthickness=0, padx=self.px(12), pady=0)
        self._detail_text.pack(fill="both", expand=True)
        self._detail_text.tag_configure("dst", foreground=C["translated"])
        self._detail_text.tag_configure("dim", foreground=C["text_dim"])
        self._detail_text.configure(state="disabled")

        frame = tk.Frame(tv, bg=C["bg_card"])
        frame.pack(fill="both", expand=True)
        cols = ("num", "time", "src", "dst", "cps", "flag")                 # v0.10.2 (RS1): CPS column
        self.tree = ttk.Treeview(frame, columns=cols, show="headings", style="Subs.Treeview", selectmode="browse")
        widths = {"num": 54, "time": 180, "src": 300, "dst": 300, "cps": 48, "flag": 34}
        for c in cols:
            self.tree.column(c, width=self.px(widths[c]), stretch=c in ("src", "dst"),
                             anchor="center" if c in ("flag", "cps") else "w", minwidth=self.px(30))
        self.tree.heading("num", text="#", anchor="w")
        self.tree.heading("time", text=t_('subtitles_tab.time'), anchor="w")
        self.tree.heading("flag", text="⚑")
        self.tree.heading("cps", text=t_('rs1.cps_heading'))
        self._update_table_headings()
        sb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview, style="D.Vertical.TScrollbar")
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.tree.pack(side="left", fill="both", expand=True)
        self.tree.tag_configure("flagged", foreground=C["warning"])
        self.tree.tag_configure("repaired", foreground=C["accent_soft"])
        self.tree.tag_configure("notr", foreground=C["text"])
        self.tree.bind("<<TreeviewSelect>>", lambda e: self._show_detail())
        self.tree.bind("<Configure>", lambda e: self._layout_columns(), add="+")
        self.tree.bind("<ButtonPress-1>", self._on_tree_press, add="+")
        self._update_filter_buttons()

    # v0.9.1 (X7): Source uses the width until translations arrive, then Source and Translation share it
    def _on_tree_press(self, event):
        try:
            if self.tree.identify_region(event.x, event.y) == "separator":
                self._cols_user = True           # the user resizes a column: keep their widths for this file
        except tk.TclError:
            pass

    def _layout_columns(self):
        if self._cols_user or not hasattr(self, "tree"):
            return
        width = self.tree.winfo_width()
        if width <= 1:
            return
        fixed = sum(int(self.tree.column(c, "width")) for c in ("num", "time", "cps", "flag"))
        src, dst = table_column_widths(width - fixed - 2, bool(self._tr_lines), self.px(170))
        if (int(self.tree.column("src", "width")), int(self.tree.column("dst", "width"))) != (src, dst):
            self.tree.column("src", width=src)
            self.tree.column("dst", width=dst)

    def _update_table_headings(self):
        if not hasattr(self, "tree"):
            return
        src = lang_ui(self.source_lang.get())
        tgt = lang_ui(self.target_lang.get())
        self.tree.heading("src", text=t_('table_headings.source_src', src=src), anchor="w")
        self.tree.heading("dst", text=t_('table_headings.translation_tgt', tgt=tgt), anchor="w")

    def _show_empty_state(self):
        self._table_view.pack_forget()
        self._drop_zone.pack(fill="both", expand=True)
        self._show_left_state(False)                      # v0.10.1 (LY1): the recent files are on the left
        self._update_overview()
        for w in self._recent_box.winfo_children():
            w.destroy()
        self._recent = prune_recent(self._recent)
        if not self._recent:
            tk.Label(self._recent_box, text=t_('empty_state.no_recent_files_yet'), font=FONTS["tiny"], fg=COLORS["text_dim"],
                     bg=COLORS["bg_card"], anchor="w").pack(fill="x")
        for p in self._recent[:4]:
            r = tk.Frame(self._recent_box, bg=COLORS["bg_input"], highlightbackground=COLORS["border"],
                         highlightthickness=1, cursor="hand2")
            r.pack(fill="x", pady=2)
            name = tk.Label(r, text=middle_ellipsis(Path(p).name, 34), font=FONTS["small"], fg=COLORS["text"],
                            bg=COLORS["bg_input"], anchor="w", padx=10, pady=4, cursor="hand2")
            name.pack(side="left", fill="x", expand=True)
            when = date_ui(datetime.fromtimestamp(Path(p).stat().st_mtime), "%d %b") if Path(p).exists() else ""
            tk.Label(r, text=when, font=FONTS["tiny"], fg=COLORS["text_dim"], bg=COLORS["bg_input"],
                     padx=10).pack(side="right")
            for w in (r, name):
                w.bind("<Button-1>", lambda e, path=p: self._load_source_file(path))

    def _show_table(self):
        self._drop_zone.pack_forget()
        self._table_view.pack(fill="both", expand=True)

    def _update_drop_text(self):
        self._drop_title.configure(text=t_('drop_text.open_a_subtitle_to_see_what'))

    def _update_filter_buttons(self):
        C = COLORS
        n_all = len(self.source_blocks)
        n_flag = len(self._flags)
        n_rep = sum(1 for b in self.source_blocks if b.get("_repaired"))
        n_syn = sum(1 for b in self.source_blocks if b.get("_synced"))
        labels = {"all": t_('filter_buttons.all_n_all', n_all=n_all), "flagged": t_('filter_buttons.flagged_n_flag', n_flag=n_flag), "repaired": t_('filter_buttons.repaired_n_rep', n_rep=n_rep),
                  "synced": t_('filter_buttons.synced_n_syn', n_syn=n_syn)}
        for key, b in self._filter_btns.items():
            on = self._filter.get() == key
            b.configure(text=labels[key], fg=C["chip_sel_fg"] if on else C["text"],
                        bg=C["chip_sel_bg"] if on else C["bg_card"],
                        highlightbackground=C["chip_sel_bd"] if on else C["border"])

    def _row_values(self, i, b):
        s, e = timestamp_ms(b["timestamp"]) if _TS_RE.search(b["timestamp"]) else (None, None)
        if s is None:
            tcol = b["timestamp"][:22]
        else:
            start, end = ms_to_srt_time(s), ms_to_srt_time(e)
            # the end is shortened to what differs: "00:01:59.329 → 02:02.123", "00:02:43.414 → 46.084"
            cut = 6 if start[:6] == end[:6] else 3 if start[:3] == end[:3] else 0
            tcol = f"{start.replace(',', '.')} → {end[cut:].replace(',', '.')}"
        src = " / ".join(l for l in b["text_lines"] if l.strip())
        dst = " / ".join(l for l in self._tr_lines.get(i, []) if l.strip()) if i in self._tr_lines else ""
        flag = "⚠" if i in self._flags else ""
        cps = ""
        if s is not None and e > s:                       # v0.10.2 (RS1): the translation's speed once there
            lines = self._tr_lines[i] if i in self._tr_lines else b["text_lines"]
            c = srt_quality.chars(lines) * 1000 / (e - s)
            if c:
                lim = getattr(self, "_table_cps", 0) or STATS_FAST_CPS
                cps = f"{round(c)}" + (" ▲" if c > lim else "")
        return (b["id"], tcol, src, dst, cps, flag)

    def _fill_table(self):
        if not hasattr(self, "tree"):
            return
        self._update_filter_buttons()
        self._table_cps = self._qprofile(self.target_lang.get() if self._tr_lines else
                                         (self._detected_code or self.source_lang.get())).cps
        sel = self.tree.selection()
        self.tree.delete(*self.tree.get_children())
        f, q = self._filter.get(), self._search.get().strip().lower()
        for i, b in enumerate(self.source_blocks):
            if f == "flagged" and i not in self._flags:
                continue
            if f == "repaired" and not b.get("_repaired"):
                continue
            if f == "synced" and not b.get("_synced"):
                continue
            vals = self._row_values(i, b)
            if q and q not in " ".join(vals).lower():
                continue
            tags = ("flagged",) if i in self._flags else ("repaired",) if b.get("_repaired") else ()
            self.tree.insert("", "end", iid=str(i), values=vals, tags=tags)
        if sel and self.tree.exists(sel[0]):
            self.tree.selection_set(sel[0])
            self.tree.see(sel[0])
        self._layout_columns()
        self._show_detail()
        self._update_translation_row()

    def _show_detail(self):
        sel = self.tree.selection()
        t = self._detail_text
        t.configure(state="normal")
        t.delete("1.0", "end")
        if not sel:
            self._detail_meta.configure(text=t_('detail.select_a_row_to_see_the') if self.source_blocks else "")
            t.configure(state="disabled")
            return
        i = int(sel[0])
        b = self.source_blocks[i]
        flags = ", ".join(self._flags.get(i, []))
        self._detail_meta.configure(text=f"#{b['id']}   {b['timestamp']}" + (f"    ⚠ {flags}" if flags else "")
                                    + (t_('detail.repaired') if b.get("_repaired") else "")
                                    + (t_('detail.synced') if b.get("_synced") else ""),
                                    fg=COLORS["warning"] if flags else COLORS["text_dim"])
        t.insert("end", "\n".join(b["text_lines"]) + "\n")
        if i in self._tr_lines:
            t.insert("end", "\n".join(self._tr_lines[i]), "dst")
        t.configure(state="disabled")

    # NAMES (v0.10.1 · LY1: a model + a window built when opened; was the Names tab) ───────────
    def _show_names_window(self):
        if self._names_win is not None and self._names_win.winfo_exists():
            self._names_win.deiconify()
            self._names_win.lift()
            return
        C = COLORS
        win = tk.Toplevel(self)
        win.title(t_('names_window.names_p0', p0=Path(self.input_path).name) if self.input_path else t_('names_window.names'))
        win.configure(bg=C["bg_card"])
        win.geometry(f"{self.px(560)}x{self.px(460)}")
        win.minsize(self.px(420), self.px(320))
        win.transient(self)
        self._names_win = win
        self._build_names_tab(win)
        self._gloss_text.insert("1.0", self._names)
        self._update_names_count()

        def closed(event=None):
            if event is not None and event.widget is not win:
                return
            self._sync_names_from_window()
            self._names_win = None
        win.bind("<Destroy>", closed)
        win.protocol("WM_DELETE_WINDOW", lambda: (self._sync_names_from_window(), win.destroy()))
        self._decorate(win)

    def _sync_names_from_window(self):
        """Copy what the user typed in the Names window into the model."""
        w = self._names_win
        if w is not None:
            try:
                self._names = self._gloss_text.get("1.0", "end").strip()
            except tk.TclError:
                pass

    def _set_names(self, text: str):
        self._names = (text or "").strip()
        w = self._names_win
        if w is not None:
            try:
                self._gloss_text.delete("1.0", "end")
                self._gloss_text.insert("1.0", self._names)
            except tk.TclError:
                pass
        self._update_names_count()

    def _set_names_busy(self, busy: bool):
        self._names_busy = busy
        C = COLORS
        try:
            self._detect_link.configure(fg=C["text_dim"] if busy else C["accent"], cursor="" if busy else "hand2")
        except (tk.TclError, AttributeError):
            pass
        if self._names_win is not None:
            try:
                self._names_btn.configure(state="disabled" if busy else "normal")
            except tk.TclError:
                pass

    def _build_names_tab(self, t):
        C = COLORS
        top = tk.Frame(t, bg=C["bg_card"])
        top.pack(fill="x", padx=self.px(14), pady=(self.px(12), 4))
        tk.Label(top, text=t_('names_tab.preserve_names_never_translated'), font=FONTS["badge"], fg=C["accent"],
                 bg=C["bg_card"]).pack(side="left")
        tk.Label(top, textvariable=self._names_count, font=FONTS["tiny"], fg=C["text_dim"],
                 bg=C["bg_card"]).pack(side="right")
        tk.Label(t, text=t_('names_tab.one_name_per_line_people_companies'),
                 font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w", justify="left",
                 wraplength=self.px(640)).pack(fill="x", padx=self.px(14))
        self._gloss_text = tk.Text(t, font=FONTS["mono"], bg=C["bg_input"], fg=C["text"],
                                   insertbackground=C["text"], relief="flat", wrap="word",
                                   highlightbackground=C["border"], highlightthickness=1, padx=8, pady=6)
        self._gloss_text.pack(fill="both", expand=True, padx=self.px(14), pady=(8, 6))
        self._gloss_text.bind("<KeyRelease>", lambda e: (self._sync_names_from_window(), self._update_names_count()))
        row = tk.Frame(t, bg=C["bg_card"])
        row.pack(fill="x", padx=self.px(14), pady=(0, 6))
        self._names_btn = self._flat_btn(row, t_('names_tab.auto_detect_names_claude'), self._auto_detect_names,
                                         font=FONTS["tiny"], pady=4)
        self._names_btn.pack(side="left")
        Tooltip(self._names_btn, t_('translate_panel.ask_the_cheapest_claude_model_to'))
        self._flat_btn(row, t_('names_tab.save_next_to_the_subtitle'), self._save_glossary_sidecar, dim=True,
                       font=FONTS["tiny"], pady=4).pack(side="left", padx=(6, 0))
        self._flat_btn(row, t_('names_tab.load_from_file'), self._load_glossary_file, dim=True, font=FONTS["tiny"],
                       pady=4).pack(side="left", padx=(6, 0))
        self._flat_btn(row, t_('names_tab.clear'), self._clear_glossary, dim=True, font=FONTS["tiny"], pady=4).pack(side="right")
        self._gloss_status = tk.Label(t, textvariable=self._names_status, font=FONTS["tiny"], fg=C["text_dim"],
                                      bg=C["bg_card"], anchor="w")
        self._gloss_status.pack(fill="x", padx=self.px(14), pady=(0, 10))
        if self._names_busy:
            self._names_btn.configure(state="disabled")

    def _glossary_text(self) -> str:
        self._sync_names_from_window()
        return self._names.strip()

    def _glossary_terms(self) -> list:
        return parse_glossary(self._glossary_text())

    def _update_names_count(self):
        n = len(self._glossary_terms())
        self._names_count.set(f"{n} name{'s' if n != 1 else ''}")
        try:
            self._names_line.configure(text=t_('names_count.n_name_p0_for_this_subtitle', n=n, p0='s' if n != 1 else '') if n
                                       else t_('names_count.no_names_for_this_subtitle'))
        except (tk.TclError, AttributeError):
            pass

    def _merge_glossary(self, terms: list) -> int:
        existing = {t.lower() for t in self._glossary_terms()}
        new = [t for t in terms if t.lower() not in existing]
        if new:
            cur = self._glossary_text()
            self._set_names(cur + ("\n" if cur else "") + "\n".join(new))
        self._update_names_count()
        self._refresh_cost()
        return len(new)

    def _clear_glossary(self):
        self._set_names("")
        self._names_status.set("")
        self._refresh_cost()

    def _load_glossary_file(self):
        path = filedialog.askopenfilename(title=t_('load_glossary_file.load_names_list'),
                                          filetypes=[(t_('load_glossary_file.text_files'), "*.txt"), (t_('tables.all_files'), "*.*")])
        if not path:
            return
        try:
            n = self._merge_glossary(parse_glossary(Path(path).read_text(encoding="utf-8")))
            self._names_status.set(t_('load_glossary_file.loaded_p0_n_new_names', p0=Path(path).name, n=n))
        except Exception as e:
            messagebox.showerror(t_('load_glossary_file.load_failed'), str(e))

    def _save_glossary_sidecar(self):
        if not self.input_path:
            messagebox.showwarning(t_('save_glossary_sidecar.no_file'), t_('save_glossary_sidecar.open_a_subtitle_first'))
            return
        path = glossary_sidecar_path(self.input_path)
        try:
            path.write_text("\n".join(self._glossary_terms()) + "\n", encoding="utf-8")
            self._names_status.set(t_('save_glossary_sidecar.saved_p0', p0=path.name))
            self._log(t_('save_glossary_sidecar.names_saved_to_path', path=path), "info")
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), str(e))

    def _auto_detect_names(self):
        if not self.source_blocks:
            messagebox.showwarning(t_('save_glossary_sidecar.no_file'), t_('save_glossary_sidecar.open_a_subtitle_first'))
            return
        if not self._api_key.strip():
            messagebox.showwarning(t_('auto_detect_names.api_key'), t_('auto_detect_names.auto_detect_needs_a_claude_api'))
            return
        mid = DEFAULT_MODEL if self.catalog.has_model(DEFAULT_MODEL) else self.claude_model.get()
        model_info = self.catalog.model(mid)
        if self._names_busy:
            return
        self._set_names_busy(True)
        self._job_start("names", self.TAB_TRANSLATE)                      # v0.10.1 (PG1)
        self._names_status.set(t_('auto_detect_names.detecting_names_with_p0', p0=model_info['display_name']))
        file_at_start = self.input_path
        blocks = self.source_blocks
        src_label = _LANG_LABEL.get(self.source_lang.get(), self.source_lang.get())

        def work():
            try:
                client = _anthropic().Anthropic(api_key=self._api_key.strip(), max_retries=2, timeout=180)
                names, usage = extract_names(client, blocks, model_info, src_label)
                price = self.catalog.price(mid)
                cost = usage.summary(price)

                def done():
                    if not same_file(file_at_start, self.input_path):
                        self._log(t_('done.auto_detect_names_finished_for_a', cost=cost), "warn")
                        return
                    self.cost_ledger.add("names", mid, usage, price)
                    if getattr(usage, "declined", False):              # v0.10.1 (RF1)
                        self._names_status.set(t_('done.no_names_found_the_model_declined', cost=cost))
                        self._log(t_('done.auto_detect_names_no_names_found', cost=cost), "warn")
                        return
                    n = self._merge_glossary(names)
                    self._names_status.set(t_('done.p0_names_found_n_added_cost', p0=len(names), n=n, cost=cost))
                    self._log(t_('done.auto_detect_names_p0_found_n', p0=len(names), n=n, cost=cost), "accent")
                self._post(done)
            except Exception as e:
                msg = _err(e)
                self._post(lambda: (self._names_status.set(t_('work.failed_msg', msg=msg)),
                                    self._log(t_('work.auto_detect_names_failed_msg', msg=msg), "error")))
            finally:
                self._post(lambda: (self._set_names_busy(False), self._job_end("names")))
        threading.Thread(target=work, daemon=True).start()

    # LOG TAB ─────────────────────────────────────────────────────────
    def _build_log_tab(self, t):
        """v0.10.1 (LG1): timed lines with a source tag, filters, Copy and Save log…"""
        C = COLORS
        self._log_records = []           # {"time", "src", "tag", "msg", "run"}
        self._log_run = 0                # increases when a job starts ("This run only")
        self._log_mode = "all"
        bar = tk.Frame(t, bg=C["bg_card"])
        bar.pack(side="top", fill="x", padx=self.px(12), pady=(self.px(8), self.px(4)))
        tk.Label(bar, text=t_('subtitles_tab.show'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).pack(side="left", padx=(0, 6))
        self._log_pills = {}
        for key in ("all", "warn", "error", "run"):
            p = tk.Label(bar, text=key, font=FONTS["tiny"], padx=9, pady=1, cursor="hand2", highlightthickness=1)
            p.pack(side="left", padx=(0, 6))
            p.bind("<Button-1>", lambda e, k=key: self._set_log_mode(k))
            self._log_pills[key] = p
        b = self._flat_btn(bar, t_('log_tab.save_log'), self._save_log, dim=True, font=FONTS["tiny"], pady=2)
        b.pack(side="right")
        Tooltip(b, t_('log_tab.save_the_lines_shown_as_a'))
        c = self._flat_btn(bar, t_('log_tab.copy'), self._copy_log, dim=True, font=FONTS["tiny"], pady=2)
        c.pack(side="right", padx=(0, 6))
        Tooltip(c, t_('log_tab.copy_the_lines_shown'))
        self.log_text = scrolledtext.ScrolledText(t, font=FONTS["mono_sm"], bg=C["bg_card"], fg=C["text_dim"],
                                                  insertbackground=C["text"], selectbackground=C["select"],
                                                  relief="flat", state="disabled", wrap="word", highlightthickness=0)
        self.log_text.pack(fill="both", expand=True, padx=self.px(10), pady=(0, self.px(8)))
        for tag, color in [("info", C["text_dim"]), ("success", C["success"]), ("warn", C["warning"]),
                           ("error", C["error"]), ("accent", C["accent"]), ("src", C["accent_soft"]),
                           ("time", C["text_dim"])]:
            self.log_text.tag_configure(tag, foreground=color)
        self._update_log_pills()

    def _update_log_pills(self):
        C = COLORS
        n_warn = sum(1 for r in self._log_records if r["tag"] in ("warn", "error"))
        n_err = sum(1 for r in self._log_records if r["tag"] == "error")
        labels = {"all": t_('log_pills.all'), "warn": t_('log_pills.warnings_n_warn', n_warn=n_warn), "error": t_('log_pills.errors_n_err', n_err=n_err), "run": t_('log_pills.this_run_only')}
        for key, p in self._log_pills.items():
            on = key == self._log_mode
            p.configure(text=labels[key], fg=C["chip_sel_fg"] if on else C["text"],
                        bg=C["chip_sel_bg"] if on else C["bg_card"],
                        highlightbackground=C["chip_sel_bd"] if on else C["border"])

    def _set_log_mode(self, mode: str):
        self._log_mode = mode
        self._render_log()

    def _log_insert(self, rec: dict):
        t = self.log_text
        t.insert("end", f"[{rec['time']}] ", "time")
        t.insert("end", f"{rec['src']:<9} ", "src")
        t.insert("end", rec["msg"] + "\n", rec["tag"])

    def _render_log(self):
        t = self.log_text
        t.configure(state="normal")
        t.delete("1.0", "end")
        for rec in self._log_records:
            if log_line_passes(rec, self._log_mode, self._log_run):
                self._log_insert(rec)
        t.see("end")
        t.configure(state="disabled")
        self._update_log_pills()

    def _shown_log_text(self) -> str:
        return "".join(f"[{r['time']}] {r['src']:<9} {r['msg']}\n" for r in self._log_records
                       if log_line_passes(r, self._log_mode, self._log_run))

    def _copy_log(self):
        self.clipboard_clear()
        self.clipboard_append(self._shown_log_text())
        self.status_text.set(t_('copy_log.log_copied'))

    def _save_log(self):
        stem = strip_language_tag(Path(self.input_path).stem) if self.input_path else "srt-studio"
        out = filedialog.asksaveasfilename(title=t_('save_log.save_log'), defaultextension=".txt",
                                           initialfile=f"{stem}.log.txt",
                                           initialdir=str(Path(self.input_path).parent) if self.input_path else "",
                                           filetypes=[(t_('load_glossary_file.text_files'), "*.txt")])
        if not out:
            return
        try:
            _atomic_write_text(Path(out), self._shown_log_text())     # v0.10.1 (LG1): the lines shown
            self.status_text.set(t_('save_log.log_saved_p0', p0=Path(out).name))
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), str(e))

    # SYNC TAB (v0.10.0 · S1) ───────────────────────────────────────
    def _build_sync_tab(self, t):
        C = COLORS
        self._sync_method = "shift"
        self._sync_snapshot = None       # the loaded blocks before the first Apply (Undo sync restores them)
        self._sync_info = None           # report info of the last Apply
        self._sync_pending = None        # (TimeMap, SyncResult) for the values typed in the method panel
        self._sync_error = ""
        self._video_ms = None            # the video's length, when known (hints); filled by S3/S4
        self._video_fps = None
        self._auto = None                # v0.10.0 (S2): last automatic result {res, ref_path, ref_blocks, blocks}
        self._sync_check = None          # (MatchResult, reference name) for the SOURCE card
        self._sync_job = None            # token of the running analysis
        self._sync_cancel = False
        self._ref_path = ""
        self._detect_cuts = tk.BooleanVar(value=True)
        self._video_path = ""            # v0.10.0 (S4)
        self._video_probe = None
        self._audio_streams = []

        left = tk.Frame(t, bg=C["bg_card"], width=self.px(196))
        left.pack(side="left", fill="y")
        left.pack_propagate(False)
        tk.Frame(t, bg=C["border"], width=1).pack(side="left", fill="y")
        self._sync_items = {}
        group = None
        for grp, key, label, note, ready in SYNC_METHODS:
            if grp != group:
                tk.Label(left, text=grp, font=FONTS["badge"], fg=C["text_dim"], bg=C["bg_card"],
                         anchor="w").pack(fill="x", padx=self.px(14), pady=(self.px(14 if group else 10), 2))
                group = grp
            row = tk.Frame(left, bg=C["bg_card"], cursor="hand2")
            row.pack(fill="x", padx=self.px(6), pady=1)
            a = tk.Label(row, text=label, font=FONTS["small"], anchor="w", bg=C["bg_card"], padx=8, pady=4,
                         cursor="hand2")
            a.pack(side="left")
            b = tk.Label(row, text=note if ready else t_('sync_tab.coming'), font=FONTS["tiny"], bg=C["bg_card"],
                         fg=C["text_dim"], cursor="hand2")
            b.pack(side="right", padx=(0, 8))
            Tooltip(a, (t_('ux1.method_tip') if key == "auto_track" else note) if ready else t_('sync_tab.coming'))

            def fit(e, a=a, b=b):                      # UI1: the note only when label and note both fit
                room = e.width - a.winfo_reqwidth() - b.winfo_reqwidth() - self.px(12)
                if room < 0 and b.winfo_manager():
                    b.pack_forget()
                elif room >= 0 and not b.winfo_manager():
                    b.pack(side="right", padx=(0, 8))
            row.bind("<Configure>", fit)
            for w in (row, a, b):
                w.bind("<Button-1>", lambda e, k=key: self._select_sync_method(k))
            self._sync_items[key] = (row, a, b, ready)

        main = tk.Frame(t, bg=C["bg_card"])
        main.pack(side="left", fill="both", expand=True, padx=self.px(14), pady=(self.px(12), self.px(10)))
        self._sync_main = main

        # bottom first, so the buttons and the timeline always show
        bar = tk.Frame(main, bg=C["bg_card"])
        bar.pack(side="bottom", fill="x", pady=(self.px(10), 0))
        self._sync_apply_btn = self._flat_btn(bar, t_('sync_tab.apply'), self._sync_apply, primary=True, padx=18, pady=5)
        self._sync_apply_btn.pack(side="right")
        Tooltip(self._sync_apply_btn, t_('sync_tab.give_the_loaded_subtitle_these_times'))
        self._sync_save_btn = self._flat_btn(bar, t_('overview.save_synced_copy'), self._sync_save_copy, padx=12, pady=5)
        self._sync_save_btn.pack(side="right", padx=(0, 6))
        Tooltip(self._sync_save_btn, t_('sync_tab.write_the_synced_subtitle_to_a'))
        self._sync_report_btn = self._flat_btn(bar, t_('sync_tab.report'), self._show_sync_report, padx=12, pady=5)
        self._sync_report_btn.pack(side="right", padx=(0, 6))
        self._sync_undo_btn = self._flat_btn(bar, t_('sync_tab.undo_sync'), self._sync_undo, dim=True, padx=12, pady=5)
        self._sync_undo_btn.pack(side="left")
        Tooltip(self._sync_undo_btn, t_('sync_tab.restore_the_times_the_subtitle_had'))

        tl = tk.Frame(main, bg=C["bg_card"])
        tl.pack(side="bottom", fill="x", pady=(self.px(10), 0))
        self._timeline = tk.Canvas(tl, height=self.px(74), bg=C["timeline_bg"], highlightthickness=1,
                                   highlightbackground=C["border"], bd=0)
        self._timeline.pack(fill="x")
        self._timeline.bind("<Configure>", lambda e: self._draw_timeline())

        # verdict: one sentence, a sub-line and (for automatic results and hints) one button
        v = tk.Frame(main, bg=C["bg_input"], highlightthickness=1, highlightbackground=C["border"])
        v.pack(fill="x")
        v.columnconfigure(0, weight=1)
        self._sv_box = v
        self._sv_title = tk.Label(v, text="", font=FONTS["heading"], anchor="w", justify="left", bg=C["bg_input"])
        self._sv_title.grid(row=0, column=0, sticky="ew", padx=(12, 8), pady=(9, 0))
        self._sv_sub = tk.Label(v, text="", font=FONTS["small"], anchor="w", justify="left", bg=C["bg_input"])
        self._sv_sub.grid(row=1, column=0, sticky="ew", padx=(12, 8), pady=(1, 9))
        self._sv_hints = tk.Frame(v, bg=C["bg_input"])
        self._sv_btn = self._flat_btn(v, "", None, primary=True, padx=16, pady=6)
        v.bind("<Configure>", lambda e: self._wrap_verdict())

        facts = tk.Frame(main, bg=C["bg_card"])
        facts.pack(fill="x", pady=(self.px(10), 0))
        self._facts = {}
        for i, (k, label) in enumerate(SYNC_FACTS):
            f = tk.Frame(facts, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
            f.grid(row=0, column=i, sticky="ew", padx=(0 if i == 0 else self.px(8), 0))
            facts.columnconfigure(i, weight=1, uniform="facts")
            tk.Label(f, text=label, font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"],
                     anchor="w").pack(fill="x", padx=10, pady=(5, 0))
            val = tk.Label(f, text="—", font=FONTS["mono"], fg=C["text"], bg=C["bg_input"], anchor="w")
            val.pack(fill="x", padx=10, pady=(0, 5))
            self._facts[k] = val

        self._sync_panel_host = tk.Frame(main, bg=C["bg_card"])
        self._sync_panel_host.pack(fill="x", pady=(self.px(12), 0))
        self._sync_panels = {"shift": self._build_shift_panel(self._sync_panel_host),
                             "scale": self._build_scale_panel(self._sync_panel_host),
                             "two_point": self._build_two_point_panel(self._sync_panel_host),
                             "auto": self._build_auto_panel(self._sync_panel_host),
                             "video": self._build_video_panel(self._sync_panel_host),
                             "track": self._build_track_panel(self._sync_panel_host),
                             "folder": self._build_folder_panel(self._sync_panel_host),
                             "later": self._build_later_panel(self._sync_panel_host)}

        pv = tk.Frame(main, bg=C["bg_card"])
        pv.pack(fill="both", expand=True, pady=(self.px(10), 0))
        self._sync_preview_frame = pv
        cols = ("num", "old", "new", "text", "ref")
        self._sync_tree = ttk.Treeview(pv, columns=cols, show="headings", style="Subs.Treeview",
                                       selectmode="none", height=6)
        for c, w, txt in (("num", 54, "#"), ("old", 112, t_('sync_tab.now')), ("new", 112, t_('sync_tab.after')), ("text", 300, t_('sync_tab.text')),
                          ("ref", 260, t_('sync_tab.reference_at_that_time'))):
            self._sync_tree.heading(c, text=txt, anchor="w")
            self._sync_tree.column(c, width=self.px(w), stretch=c in ("text", "ref"), anchor="w",
                                   minwidth=self.px(30))
        sb = ttk.Scrollbar(pv, orient="vertical", command=self._sync_tree.yview, style="D.Vertical.TScrollbar")
        self._sync_tree.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._sync_tree.pack(side="left", fill="both", expand=True)
        self._sync_tree.tag_configure("moved", foreground=C["warning"])
        self._sync_tree.tag_configure("gap", foreground=C["text_dim"])
        self._sync_tree.tag_configure("dropped", foreground=C["error"])
        self._select_sync_method("shift")

    def _sync_entry(self, parent, var, width=12):
        C = COLORS
        e = tk.Entry(parent, textvariable=var, font=FONTS["mono"], width=width, bg=C["bg_input"], fg=C["text"],
                     insertbackground=C["text"], relief="flat", highlightbackground=C["border"],
                     highlightcolor=C["accent"], highlightthickness=1)
        return e

    def _panel_help(self, parent, text):
        lbl = tk.Label(parent, text=text, font=FONTS["tiny"], fg=COLORS["text_dim"], bg=COLORS["bg_card"], anchor="w",
                       justify="left")
        lbl.bind("<Configure>", lambda e: lbl.configure(wraplength=max(200, e.width - 4)))
        return lbl

    def _build_shift_panel(self, host):
        C = COLORS
        p = tk.Frame(host, bg=C["bg_card"])
        row = tk.Frame(p, bg=C["bg_card"])
        row.pack(fill="x")
        tk.Label(row, text=t_('shift_panel.offset'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left")
        self._sh_var = tk.StringVar(value="0.000")
        e = self._sync_entry(row, self._sh_var, 12)
        e.pack(side="left", padx=(8, 4), ipady=2)
        self._sh_entry = e
        tk.Label(row, text="s", font=FONTS["small"], fg=C["text_dim"], bg=C["bg_card"]).pack(side="left")
        for label, d in (("−1 s", -1000), ("−0.1 s", -100), ("+0.1 s", 100), ("+1 s", 1000)):
            self._flat_btn(row, label, lambda d=d: self._nudge_shift(d), font=FONTS["tiny"], padx=9,
                           pady=2).pack(side="left", padx=(6 if label == "−1 s" else 4, 0))
        self._sh_var.trace_add("write", lambda *_: self._sync_recompute())
        self._panel_help(p, t_('shift_panel.subtitles_appear_too_late_negative_value')).pack(fill="x", pady=(6, 0))
        return p

    def _nudge_shift(self, delta_ms):
        try:
            cur = srt_sync.to_ms(self._sh_var.get() or "0")
        except ValueError:
            cur = 0
        self._sh_var.set(srt_sync.fmt_seconds(cur + delta_ms))

    def _build_scale_panel(self, host):
        C = COLORS
        p = tk.Frame(host, bg=C["bg_card"])
        row = tk.Frame(p, bg=C["bg_card"])
        row.pack(fill="x")
        values = ["23.976", "24", "25", "29.97", "30"]
        tk.Label(row, text=t_('scale_panel.subtitle_made_for'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left")
        self._fr_from = tk.StringVar(value="25")
        self._fr_to = tk.StringVar(value="25")
        for var, lbl in ((self._fr_from, None), (self._fr_to, t_('scale_panel.fps_video'))):
            if lbl:
                tk.Label(row, text=lbl, font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left",
                                                                                                padx=(6, 0))
            cb = ttk.Combobox(row, textvariable=var, values=values, width=8, style="Lang.TCombobox",
                              font=FONTS["mono"])
            cb.pack(side="left", padx=(8, 0))
            _no_wheel(cb)
            var.trace_add("write", lambda *_: self._sync_recompute())
        tk.Label(row, text=t_('scale_panel.fps'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left", padx=(6, 0))
        pr = tk.Frame(p, bg=C["bg_card"])
        pr.pack(fill="x", pady=(8, 0))
        tk.Label(pr, text=t_('scale_panel.presets'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"]).pack(side="left",
                                                                                                padx=(0, 4))
        for f, to in srt_sync.FPS_PRESETS:
            chip = tk.Label(pr, text=f"{f:g} → {to:g}", font=FONTS["tiny"], fg=C["text"], bg=C["bg_input"],
                            padx=7, cursor="hand2", highlightthickness=1, highlightbackground=C["border"])
            chip.pack(side="left", padx=(4, 0))
            chip.bind("<Button-1>", lambda e, f=f, to=to: (self._fr_from.set(f"{f:g}"), self._fr_to.set(f"{to:g}")))
        self._panel_help(p, t_('scale_panel.for_a_subtitle_that_drifts_more')).pack(
            fill="x", pady=(6, 0))
        return p

    def _build_two_point_panel(self, host):
        C = COLORS
        p = tk.Frame(host, bg=C["bg_card"])
        g = tk.Frame(p, bg=C["bg_card"])
        g.pack(fill="x")
        for col, txt in enumerate(("", t_('two_point_panel.block'), t_('sync_tab.now'), t_('two_point_panel.correct_time'), "")):
            tk.Label(g, text=txt, font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"],
                     anchor="w").grid(row=0, column=col, sticky="w", padx=(0, 10))
        self._tp = {}
        for r, key in ((1, "a"), (2, "b")):
            blk, correct = tk.StringVar(), tk.StringVar()
            tk.Label(g, text="A" if key == "a" else "B", font=FONTS["small"], fg=C["accent_soft"],
                     bg=C["bg_card"]).grid(row=r, column=0, sticky="w", padx=(0, 10), pady=2)
            eb = self._sync_entry(g, blk, 7)
            eb.grid(row=r, column=1, sticky="w", padx=(0, 10), pady=2, ipady=1)
            now = tk.Label(g, text="", font=FONTS["mono"], fg=C["text"], bg=C["bg_card"], anchor="w")
            now.grid(row=r, column=2, sticky="w", padx=(0, 10))
            ec = self._sync_entry(g, correct, 14)
            ec.grid(row=r, column=3, sticky="w", padx=(0, 10), pady=2, ipady=1)
            words = tk.Label(g, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w")
            words.grid(row=r, column=4, sticky="w")
            self._tp[key] = {"block": blk, "correct": correct, "now": now, "words": words, "entry": ec}
            blk.trace_add("write", lambda *_, k=key: self._tp_block_changed(k))
            correct.trace_add("write", lambda *_: self._sync_recompute())
        self._panel_help(p, t_('two_point_panel.pick_a_line_near_the_start')).pack(
            fill="x", pady=(6, 0))
        return p

    def _build_auto_panel(self, host):
        """To another subtitle / Check sync: the reference, Analyse, progress and Cancel (v0.10.0 · S2)."""
        C = COLORS
        p = tk.Frame(host, bg=C["bg_card"])
        row = tk.Frame(p, bg=C["bg_card"])
        row.pack(fill="x")
        tk.Label(row, text=t_('auto_panel.reference'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left")
        self._ref_label = tk.Label(row, text=t_('auto_panel.none_chosen'), font=FONTS["small"], fg=C["text_dim"], bg=C["bg_input"],
                                   anchor="w", padx=8, pady=2, highlightbackground=C["border"], highlightthickness=1)
        self._ref_label.pack(side="left", fill="x", expand=True, padx=(8, 6))
        self._ref_tip = Tooltip(self._ref_label, t_('auto_panel.a_subtitle_of_the_same_film'))
        self._flat_btn(row, t_('auto_panel.choose'), self._choose_reference, padx=10, pady=2).pack(side="left")
        row2 = tk.Frame(p, bg=C["bg_card"])
        row2.pack(fill="x", pady=(8, 0))
        self._check_cuts = tk.Checkbutton(row2, text=t_('auto_panel.look_for_cuts_another_version_of'),
                                          variable=self._detect_cuts, font=FONTS["tiny"], fg=C["text"],
                                          bg=C["bg_card"], activebackground=C["bg_card"], selectcolor=C["bg_input"],
                                          activeforeground=C["text"], highlightthickness=0, bd=0)
        self._check_cuts.pack(side="left")
        self._sync_cancel_link = self._link(row2, t_('auto_panel.cancel'), self._sync_cancel_job)
        self._sync_prog = ttk.Progressbar(row2, style="P.Horizontal.TProgressbar", length=self.px(140),
                                          mode="determinate", maximum=1.0)
        self._sync_prog_label = tk.Label(row2, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"])
        self._analyse_btn = self._flat_btn(row2, t_('auto_panel.analyse'), self._sync_analyse, padx=14, pady=3)
        self._analyse_btn.pack(side="right")
        self._panel_help(p, t_('auto_panel.any_language_works_only_the_timing')).pack(fill="x", pady=(6, 0))
        self._refcheck_row = tk.Frame(p, bg=C["bg_card"])
        self._refcheck_link = self._link(self._refcheck_row, t_('auto_panel.check_the_reference_against_the_video'),
                                         self._check_reference_audio)
        self._refcheck_link.pack(side="left")
        self._refcheck_note = tk.Label(self._refcheck_row, text="", font=FONTS["tiny"], fg=C["text_dim"],
                                       bg=C["bg_card"])
        self._refcheck_note.pack(side="left", padx=(8, 0))
        return p

    def _build_track_panel(self, host):
        """Sub from video (S5; named so since v0.10.2, UX1): a subtitle inside an MKV/MP4 becomes the reference for To
        another subtitle."""
        C = COLORS
        p = tk.Frame(host, bg=C["bg_card"])
        row = tk.Frame(p, bg=C["bg_card"])
        row.pack(fill="x")
        self._flat_btn(row, t_('convert_tab.choose_a_video'), lambda: self._open_video(None, "reference"), padx=14,
                       pady=3).pack(side="left")
        self._panel_help(p, t_('track_panel.many_mkv_files_carry_subtitles_that')).pack(fill="x", pady=(6, 0))
        return p

    def _build_video_panel(self, host):
        """To the video (v0.10.0 · S4): the video, its audio track, Analyse."""
        C = COLORS
        p = tk.Frame(host, bg=C["bg_card"])
        row = tk.Frame(p, bg=C["bg_card"])
        row.pack(fill="x")
        tk.Label(row, text=t_('video_panel.video'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"], width=9,
                 anchor="w").pack(side="left")
        self._video_label = tk.Label(row, text=t_('auto_panel.none_chosen'), font=FONTS["small"], fg=C["text_dim"],
                                     bg=C["bg_input"], anchor="w", padx=8, pady=2, highlightbackground=C["border"],
                                     highlightthickness=1)
        self._video_label.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self._video_tip = Tooltip(self._video_label, t_('video_panel.the_video_this_subtitle_belongs_to'))
        self._flat_btn(row, t_('auto_panel.choose'), self._choose_video, padx=10, pady=2).pack(side="left")
        row2 = tk.Frame(p, bg=C["bg_card"])
        row2.pack(fill="x", pady=(6, 0))
        tk.Label(row2, text=t_('video_panel.audio'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"], width=9,
                 anchor="w").pack(side="left")
        self._audio_var = tk.StringVar()
        self._audio_combo = ttk.Combobox(row2, textvariable=self._audio_var, state="readonly",
                                         style="Lang.TCombobox", font=FONTS["small"], width=46)
        self._audio_combo.pack(side="left")
        _no_wheel(self._audio_combo)
        self._video_analyse_btn = self._flat_btn(row2, t_('auto_panel.analyse'), self._video_analyse, padx=14, pady=3)
        self._video_analyse_btn.pack(side="right")
        self._video_prog_row = tk.Frame(p, bg=C["bg_card"])
        self._video_prog_label = tk.Label(self._video_prog_row, text="", font=FONTS["tiny"], fg=C["text_dim"],
                                          bg=C["bg_card"])
        self._video_prog_label.pack(side="left")
        self._video_prog = ttk.Progressbar(self._video_prog_row, style="P.Horizontal.TProgressbar",
                                           length=self.px(200), mode="determinate", maximum=1.0)
        self._video_prog.pack(side="left", padx=(8, 0))
        self._link(self._video_prog_row, t_('auto_panel.cancel'), self._sync_cancel_job).pack(side="left", padx=(8, 0))
        self._sy1_audio_only = tk.BooleanVar(value=False)                  # v0.10.1 (SY1)
        tk.Checkbutton(p, text=t_('video_panel.use_the_audio_even_when_the'),
                       variable=self._sy1_audio_only, font=FONTS["tiny"], fg=C["text"], bg=C["bg_card"],
                       selectcolor=C["bg_input"], activebackground=C["bg_card"], activeforeground=C["text"],
                       anchor="w").pack(fill="x", pady=(6, 0))
        self._panel_help(p, t_('video_panel.if_the_video_carries_a_text')).pack(fill="x", pady=(6, 0))
        return p

    def _build_folder_panel(self, host):
        C = COLORS
        p = tk.Frame(host, bg=C["bg_card"])
        row = tk.Frame(p, bg=C["bg_card"])
        row.pack(fill="x")
        self._folder_btn = self._flat_btn(row, t_('convert_tab.choose_a_folder'), self._check_folder, padx=14, pady=3)
        self._folder_btn.pack(side="left")
        self._folder_status = tk.Label(row, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"])
        self._folder_status.pack(side="left", padx=(10, 0))
        self._panel_help(p, t_('folder_panel.every_subtitle_in_the_folder_is')).pack(
            fill="x", pady=(6, 0))
        return p

    def _build_later_panel(self, host):
        p = tk.Frame(host, bg=COLORS["bg_card"])
        self._later_label = self._panel_help(p, "")
        self._later_label.pack(fill="x")
        return p

    def _tp_index(self, key):
        """Index of the block typed in Two points (by its number, else its position); None if not found."""
        text = self._tp[key]["block"].get().strip().lstrip("#")
        if not text:
            return None
        for i, b in enumerate(self.source_blocks):
            if str(b.get("id")) == text:
                return i
        if text.isdigit() and 1 <= int(text) <= len(self.source_blocks):
            return int(text) - 1
        return None

    def _tp_block_changed(self, key):
        i = self._tp_index(key)
        w = self._tp[key]
        if i is None:
            w["now"].configure(text="?")
            w["words"].configure(text="")
        else:
            s, _ = timestamp_ms(self.source_blocks[i]["timestamp"])
            w["now"].configure(text=srt_sync.fmt_ms(s))
            w["words"].configure(text=middle_ellipsis(srt_sync.first_words(self.source_blocks[i], 7), 46))
        self._sync_recompute()

    def _sync_set_defaults(self):
        """Fine-tune values that change nothing: offset 0, same frame rate, both points at their own times."""
        self._sh_var.set("0.000")
        fps = f"{self.doc.fps:g}" if self.doc is not None and self.doc.fps else "25"
        self._fr_from.set(fps)
        self._fr_to.set(fps)
        idx = srt_sync.dialogue_indexes(self.source_blocks) or list(range(len(self.source_blocks)))
        for key, i in (("a", idx[0] if idx else None), ("b", idx[-1] if idx else None)):
            w = self._tp[key]
            if i is None:
                w["block"].set("")
                w["correct"].set("")
                continue
            w["block"].set(str(self.source_blocks[i]["id"]))
            w["correct"].set(srt_sync.fmt_ms(timestamp_ms(self.source_blocks[i]["timestamp"])[0]))

    def _sync_reset(self):
        """A new subtitle was loaded: forget the sync of the last one."""
        self._sync_snapshot = None
        self._sync_info = None
        self._video_ms = self._video_fps = None
        self._auto, self._sync_check = None, None
        self._sync_job = None            # a running analysis of the previous file is ignored when it ends
        self._set_reference(self.context_path if self.context_path and Path(self.context_path).exists() else "")
        vids = video_candidates(self.input_path) if self.input_path else []
        self._set_video(vids[0] if vids else "", probe=False)
        self._sync_set_defaults()
        self._update_sync_row()
        self._sync_recompute()
        self.after(150, self._start_check_on_load)

    def _select_sync_method(self, key):
        C = COLORS
        self._sync_method = key
        for k, (row, a, b, ready) in self._sync_items.items():
            on = k == key
            bg = C["chip_sel_bg"] if on else C["bg_card"]
            for w in (row, a, b):
                w.configure(bg=bg)
            a.configure(fg=C["chip_sel_fg"] if on else (C["text"] if ready else C["text_dim"]))
        ready = self._sync_items[key][3]
        panel = ("auto" if key in ("auto_sub", "check") else "video" if key == "auto_video" else
                 "track" if key == "auto_track" else key) if ready else "later"
        for k, p in self._sync_panels.items():
            if k == panel:
                p.pack(fill="x")
            else:
                p.pack_forget()
        if not ready:
            label = next(m[2] for m in SYNC_METHODS if m[1] == key)
            self._later_label.configure(text=t_('select_sync_method.label_built_in_a_later_step', label=label))
        if key in ("auto_sub", "check"):
            self._analyse_btn.configure(text=t_('select_sync_method.check') if key == "check" else t_('auto_panel.analyse'))
            self._check_cuts.configure(state="normal")
            if self._video_path:
                self._refcheck_row.pack(fill="x", pady=(4, 0))
            else:
                self._refcheck_row.pack_forget()
        self._sync_tree.configure(displaycolumns=("num", "old", "new", "text", "ref") if key == "auto_sub"
                                  else ("num", "old", "new", "text"))
        self._sync_recompute()

    def _sync_build_map(self):
        """(TimeMap, '') for the values in the current panel, or (None, reason)."""
        m = self._sync_method
        try:
            if m == "shift":
                return srt_sync.map_shift(srt_sync.to_ms(self._sh_var.get() or "0")), ""
            if m == "scale":
                f, to = float(self._fr_from.get().replace(",", ".")), float(self._fr_to.get().replace(",", "."))
                if not (10 <= f <= 120 and 10 <= to <= 120):
                    return None, t_('sync_build_map.frame_rates_go_from_10_to')
                return srt_sync.map_scale(srt_sync.fps_ratio(f, to)), ""
            if m in ("auto_sub", "auto_video"):
                a = self._auto_valid(m)
                if a is None or a["res"].status == "cannot_tell":
                    return None, ""
                return a["res"].tmap, ""
            if m == "two_point":
                pts = []
                for key in ("a", "b"):
                    i = self._tp_index(key)
                    if i is None:
                        return None, t_('sync_build_map.block_p0_type_the_number_of', p0=key.upper())
                    old = timestamp_ms(self.source_blocks[i]["timestamp"])[0]
                    pts.append((old, srt_sync.to_ms(self._tp[key]["correct"].get())))
                return srt_sync.map_two_point(*pts), ""
        except ValueError as e:
            msg = str(e)
            return None, (t_('sync_build_map.type_a_number_of_seconds_2') if msg.startswith("not a")
                          else msg[:1].upper() + msg[1:] + ".")
        return None, ""

    def _sync_recompute(self):
        if not hasattr(self, "_sync_tree"):
            return
        self._sync_pending, self._sync_error = None, ""
        ready = self._sync_items[self._sync_method][3]
        if self.source_blocks and ready and self._sync_method not in ("check", "folder", "auto_track"):
            tmap, err = self._sync_build_map()
            self._sync_error = err
            if tmap is not None:
                self._sync_pending = (tmap, srt_sync.apply_map(self.source_blocks, tmap))
        self._fill_sync_preview()
        self._update_sync_facts()
        self._update_sync_verdict()
        self._draw_timeline()
        self._update_sync_buttons()

    def _fill_sync_preview(self):
        tv = self._sync_tree
        tv.delete(*tv.get_children())
        if not self.source_blocks:
            return
        res = self._sync_pending[1] if self._sync_pending else srt_sync.apply_map(self.source_blocks,
                                                                                  srt_sync.map_shift(0))
        rows = srt_sync.preview_rows(self.source_blocks, res)
        idx = srt_sync.preview_indexes(len(self.source_blocks))
        prev = None
        for i, row in zip(idx, rows):
            if prev is not None and i != prev + 1:
                tv.insert("", "end", values=("…", "", "", ""), tags=("gap",))
            prev = i
            tag = "dropped" if row[2] == "(dropped)" else "moved" if row[1] != row[2] else ""
            ref = self._ref_text_at(row[2]) if self._sync_method == "auto_sub" else ""
            tv.insert("", "end", values=row + (ref,), tags=(tag,) if tag else ())

    def _ref_text_at(self, when: str) -> str:
        """The reference line on screen at this time (or starting within 1 s of it)."""
        a = self._auto_valid("auto_sub")
        if a is None or not when or when.startswith("("):
            return ""
        try:
            t = srt_sync.to_ms(when)
        except ValueError:
            return ""
        import bisect
        starts = a["ref_starts"]
        k = bisect.bisect_right(starts, t + 1000) - 1
        for j in (k, k - 1):
            if 0 <= j < len(starts):
                s, e = a["ref_times"][j]
                if s - 1000 <= t <= e:
                    return " / ".join(l for l in a["ref_blocks"][j]["text_lines"] if l.strip())
        return ""

    def _auto_valid(self, method=None):
        """The automatic result, if it was found for the subtitle as it is now (and, if given, by this method:
        'auto_sub' / 'check' use a subtitle result, 'auto_video' a video result)."""
        a = self._auto
        if a is None or a["blocks"] is not self.source_blocks:
            return None
        if method == "auto_video" and a.get("kind") not in ("video", "video_track"):
            return None
        if method in ("auto_sub", "check") and a.get("kind") in ("video", "video_track"):
            return None
        return a

    def _update_sync_facts(self):
        f = self._facts
        for k in f:
            f[k].configure(text="—", fg=COLORS["text"])
        if not self.source_blocks:
            return
        a = self._auto_valid(self._sync_method) if self._sync_method in ("auto_sub", "check", "auto_video") else None
        dec = srt_i18n.number_marks()[0]          # UI1: the tiles use the region's decimal mark

        def off_s(ms):
            return srt_sync.fmt_offset(ms).replace(".", dec)
        if a is not None:
            res = a["res"]
            f["offset"].configure(text=off_s(-res.offset_ms))     # how far off it is now
            f["speed"].configure(text=num(res.ratio, ".4f"))
            f["cuts"].configure(text=t_('left.none') if len(res.segments) == 1 else
                                (f"{len(res.segments) - 1}" if res.status == "cut" else
                                 t_('sync_facts.p0_sections', p0=len(res.segments))))
            f["match"].configure(text=f"{num(res.overlap_before, '.1%')} → {num(res.overlap_after, '.1%')}")
            f["unmatched"].configure(text=f"{len(res.unmatched)}")
            return
        if self._sync_method in ("check", "folder", "auto_sub", "auto_video"):
            return
        tmap = self._sync_pending[0] if self._sync_pending else None
        if tmap is None or tmap.is_identity:
            status = sync_status_text(self.doc)
            if status:
                f["offset"].configure(text=status.replace("synced: ", ""), fg=COLORS["chip_ok_fg"])
            else:
                f["offset"].configure(text=off_s(0))
            f["speed"].configure(text=num(1.0, ".4f"))
            f["cuts"].configure(text=t_('left.none'))
            return
        idx = srt_sync.dialogue_indexes(self.source_blocks)
        t0 = timestamp_ms(self.source_blocks[idx[0]]["timestamp"])[0] if idx else 0
        f["offset"].configure(text=off_s(tmap.offset_at(t0)))
        f["speed"].configure(text=num(tmap.ratio, ".4f"))
        f["cuts"].configure(text=t_('left.none') if tmap.is_linear else str(len(tmap.segments) - 1))

    def _wrap_verdict(self):
        """Wrap the verdict text to the box, leaving room for the Fix-it button when it shows."""
        width = self._sv_box.winfo_width() - self.px(40)
        if self._sv_btn.winfo_manager():
            width -= self._sv_btn.winfo_reqwidth() + self.px(12)
        for w in (self._sv_title, self._sv_sub):
            w.configure(wraplength=max(200, width))

    def _set_verdict(self, title, sub, kind="", hints=(), button=None):
        C = COLORS
        fg, bg, bd, subfg = {"warn": (C["warning"], C["chip_warn_bg"], C["chip_warn_bd"], C["verdict_warn_sub"]),
                             "ok": (C["chip_ok_fg"], C["chip_ok_bg"], C["chip_ok_bd"], C["text"]),
                             "bad": (C["error"], C["chip_bad_bg"], C["chip_bad_bd"], C["text"]),
                             "info": (C["accent_soft"], C["chip_sel_bg"], C["chip_sel_bd"], C["text"])}.get(
            kind, (C["text_bright"], C["bg_input"], C["border"], C["text_dim"]))
        self._sv_box.configure(bg=bg, highlightbackground=bd)
        self._sv_title.configure(text=title, fg=fg, bg=bg)
        self._sv_sub.configure(text=sub, fg=subfg, bg=bg)
        h = self._sv_hints
        for w in h.winfo_children():
            w.destroy()
        h.configure(bg=bg)
        if button:
            text, cmd, enabled = button
            self._sv_btn.configure(text=text, command=cmd, state="normal" if enabled else "disabled")
            self._sv_btn.grid(row=0, column=1, rowspan=2, padx=(0, 12), pady=8, sticky="e")
        else:
            self._sv_btn.grid_forget()
        self._wrap_verdict()
        if hints:
            h.grid(row=2, column=0, sticky="ew", padx=12, pady=(0, 9))
            for hint in hints:
                r = tk.Frame(h, bg=bg)
                r.pack(fill="x", pady=1)
                lbl = tk.Label(r, text="• " + hint["text"], font=FONTS["tiny"], fg=C["text"], bg=bg, anchor="w",
                               justify="left", wraplength=max(240, self._sv_box.winfo_width() - self.px(140)))
                lbl.pack(side="left", fill="x", expand=True)
                self._link(r, t_('set_verdict.try_it'), lambda hint=hint: self._try_hint(hint), bg=bg).pack(side="right", padx=(8, 0))
        else:
            h.grid_forget()

    def _update_sync_verdict(self):
        if not self.source_blocks:
            self._set_verdict(t_('left.no_subtitle_loaded'), t_('sync_verdict.open_a_subtitle_first_then_check'))
            return
        m = self._sync_method
        if not self._sync_items[m][3]:
            label = next(x[2] for x in SYNC_METHODS if x[1] == m)
            self._set_verdict(t_('sync_verdict.label_not_ready_yet', label=label), t_('sync_verdict.this_method_comes_in_a_later'))
            return
        if m in ("auto_sub", "check", "auto_video"):
            self._auto_verdict(m)
            return
        if m == "auto_track":
            self._set_verdict(t_('sync_verdict.track_in_a_video'), t_('sync_verdict.choose_a_video_with_subtitles_inside'))
            return
        if m == "folder":
            self._set_verdict(t_('sync_verdict.check_a_folder'), t_('sync_verdict.choose_a_folder_each_subtitle_in'))
            return
        if self._sync_error:
            self._set_verdict(t_('sync_verdict.cannot_use_these_values'), self._sync_error, "bad")
            return
        tmap, res = self._sync_pending
        if tmap.is_identity:
            hints = srt_sync.hints(self.source_blocks, self._video_ms, self._video_fps, Path(self.input_path).name)
            status = sync_status_text(self.doc)
            if status:
                self._set_verdict(f"✓ {status[0].upper()}{status[1:]}",
                                  t_('sync_verdict.the_loaded_subtitle_has_the_new'), "ok", hints)
            else:
                self._set_verdict(t_('sync_verdict.no_change_yet'), t_('sync_verdict.type_a_value_the_preview_shows')
                                  + (t_('sync_verdict.hints_from_the_subtitle_alone') if hints else
                                     t_('sync_verdict.no_reference_is_chosen_and_the')),
                                  "", hints)
            return
        parts = [t_('sync_verdict.p0_of_p1_blocks_move', p0=res.moved, p1=len(self.source_blocks))]
        if res.dropped:
            parts.append(t_('sync_verdict.p0_block_s_would_end_before', p0=len(res.dropped)))
        if res.clamped:
            parts.append(t_('sync_verdict.p0_block_s_start_at_0', p0=len(res.clamped)))
        parts.append(t_('sync_verdict.apply_gives_the_loaded_subtitle_these'))
        self._set_verdict(tmap.label, " ".join(parts), "warn" if res.dropped else "info")

    def _auto_verdict(self, m):
        if self._sync_job is not None:
            if m == "auto_video":
                self._set_verdict(t_('auto_verdict.analysing'), t_('auto_verdict.reading_the_audio_and_finding_the'), "info")
            else:
                self._set_verdict(t_('auto_verdict.analysing'), t_('auto_verdict.comparing_the_timing_of_the_two'), "info")
            return
        a = self._auto_valid(m)
        if a is None:
            status = sync_status_text(self.doc)
            if status:
                self._set_verdict(f"✓ {status[0].upper()}{status[1:]}",
                                  t_('auto_verdict.the_loaded_subtitle_has_the_new'), "ok")
            elif m == "auto_video":
                self._set_verdict(t_('auto_verdict.ready_to_compare') if self._video_path else t_('auto_verdict.choose_the_video'),
                                  t_('auto_verdict.video_p0_press_analyse', p0=Path(self._video_path).name) if self._video_path else
                                  t_('auto_verdict.the_video_this_subtitle_belongs_to'), "")
            elif self._ref_path:
                self._set_verdict(t_('auto_verdict.ready_to_compare'), t_('auto_verdict.reference_p0_press_p1', p0=Path(self._ref_path).name, p1=t_('auto_panel.check') if m == 'check' else t_('auto_panel.analyse')), "")
            else:
                self._set_verdict(t_('auto_verdict.choose_a_reference'), t_('auto_verdict.a_subtitle_of_the_same_film'), "")
            return
        res, name = a["res"], (Path(a["ref_path"]).name if a.get("kind") in ("video", "video_track")
                               else self._ref_name(a["ref_path"]))
        conf = t_('auto_verdict.confidence_p0_2f', p0=res.confidence)
        what_ref = (t_('auto_verdict.the_speech_in_its_audio') if a.get("kind") == "video" else      # v0.10.1 (SY1)
                    t_('auto_verdict.p0_timing_only', p0=a.get('track_label', t_('auto_verdict.its_subtitle_track'))) if a.get("kind") == "video_track"
                    else t_('auto_verdict.timing_only'))
        if res.status == "cut":
            what = f"{len(res.segments)} parts; " + (t_('auto_verdict.p0_stretch_es_of_the_reference', p0=len(res.ref_gaps)) if res.ref_gaps else "")
        elif res.status == "uneven" and len(res.segments) > 1:
            what = t_('auto_verdict.p0_sections_with_slightly_different_offsets', p0=len(res.segments))
        elif res.status == "cannot_tell":
            what = t_('auto_verdict.the_two_subtitles_have_too_little')
        else:
            what = (t_('auto_verdict.same_speed') if abs(res.ratio - 1) < 1e-6 else srt_sync.describe_ratio(res.ratio)) + \
                   (t_('auto_verdict.no_cuts_found') if len(res.segments) == 1 else ".")
        if res.status == "cut" and a.get("kind") == "video" and res.ref_gaps:
            what = t_('auto_verdict.p0_parts_p1_stretch_es_of', p0=len(res.segments), p1=len(res.ref_gaps))
        sub = t_('auto_verdict.compared_with_name_what_ref_what', name=name, what_ref=what_ref, what=what, conf=conf)
        if res.low_confidence and res.status != "cannot_tell":
            sub += t_('auto_verdict.low_confidence_check_the_preview_before')
        kind = {"in_sync": "ok", "cannot_tell": "", "cut": "bad"}.get(res.status, "warn")
        title = res.status_text()
        if res.status == "in_sync":
            self._set_verdict(title, t_('auto_verdict.compared_with_name_what_ref_nothing', name=name, what_ref=what_ref, conf=conf), "ok")
            return
        if res.status == "cannot_tell":
            self._set_verdict(title, sub, kind)
            return
        if m == "check":
            btn = (t_('auto_verdict.fix_it'), lambda: self._select_sync_method("auto_sub"), True)
        else:
            btn = (res.fix_label(), self._sync_apply, not self.is_translating)
        self._set_verdict(title, sub, kind, button=btn)

    def _try_hint(self, hint):
        fill = hint.get("fill") or {}
        m = fill.get("method")
        if m == "scale":
            self._fr_from.set(f"{fill['from']:g}")
            self._fr_to.set(f"{fill['to']:g}")
        elif m == "two_point":
            for key in ("a", "b"):
                i = fill.get(key)
                if i is not None and i < len(self.source_blocks):
                    self._tp[key]["block"].set(str(self.source_blocks[i]["id"]))
        if m in self._sync_panels:
            self._select_sync_method(m)
            if m == "two_point":
                self._tp["a"]["entry"].focus_set()
                self._tp["a"]["entry"].select_range(0, "end")

    def _draw_timeline(self):
        cv = getattr(self, "_timeline", None)
        if cv is None:
            return
        C = COLORS
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        if w < 50:
            return
        pad = self.px(10)
        if not self.source_blocks:
            cv.create_text(w // 2, h // 2, text=t_('draw_timeline.the_timing_of_the_subtitle_shows'), fill=C["text_dim"],
                           font=FONTS["tiny"])
            return
        res = self._sync_pending[1] if self._sync_pending else None
        idx = srt_sync.dialogue_indexes(self.source_blocks) or [0]
        t0 = max(0, timestamp_ms(self.source_blocks[idx[0]]["timestamp"])[0] - 5_000)
        span = TIMELINE_SPAN_MS
        old = [timestamp_ms(b["timestamp"]) for b in self.source_blocks]
        new = [timestamp_ms(b["timestamp"]) for b in res.blocks] if res is not None else old
        a = self._auto_valid(self._sync_method) if self._sync_method in ("auto_sub", "check", "auto_video") \
            else None
        if a is not None:                      # reference, this subtitle now, and after the fix
            lanes = [(a["ref_times"], C["accent"]), (old, C["warning"]), (new, C["success"])]
            title = (t_('draw_timeline.speech_blue') if a.get("kind") == "video" else t_('draw_timeline.video_s_track_blue')
                     if a.get("kind") == "video_track" else t_('draw_timeline.reference_blue')) + \
                t_('draw_timeline.this_subtitle_now_amber_and_after')
        else:
            lanes = [(old, C["warning"]), (new, C["accent"])]
            title = t_('draw_timeline.now_amber_and_after_the_change')
        lane_h = self.px(12) if len(lanes) == 2 else self.px(9)
        y1 = self.px(20)
        ys = [y1 + k * (lane_h + self.px(4 if len(lanes) == 3 else 6)) for k in range(len(lanes))]
        y2 = ys[-1]
        x = lambda t: pad + (t - t0) / span * (w - 2 * pad)       # noqa: E731
        for y in ys:
            cv.create_rectangle(pad, y, w - pad, y + lane_h, fill=C["lane_bg"], outline="")
        for (times, col), y in zip(lanes, ys):
            for s, e in times:
                if e < t0 or s > t0 + span:
                    continue
                cv.create_rectangle(max(pad, x(s)), y + 2, min(w - pad, max(x(s) + 2, x(e))), y + lane_h - 2,
                                    fill=col, outline="")
        cv.create_text(pad, self.px(10), text=srt_sync.fmt_ms(t0)[:8], anchor="w", fill=C["text_dim"],
                       font=FONTS["tiny"])
        cv.create_text(w - pad, self.px(10), text=srt_sync.fmt_ms(t0 + span)[:8], anchor="e", fill=C["text_dim"],
                       font=FONTS["tiny"])
        cv.create_text(w // 2, self.px(10), text=title, fill=C["text_dim"], font=FONTS["tiny"])
        moved = res is not None and not self._sync_pending[0].is_identity
        cv.create_text(w // 2, y2 + lane_h + self.px(10),
                       text=t_('draw_timeline.the_bars_move_with_the_change') if moved else t_('draw_timeline.no_change_both_lanes_are_the'),
                       fill=C["text_dim"], font=FONTS["tiny"])

    def _update_sync_buttons(self):
        busy = self.is_translating
        can_apply = bool(self._sync_pending and not self._sync_pending[0].is_identity and not busy)
        synced = bool(self.doc is not None and self.doc.time_maps)
        self._sync_apply_btn.configure(state="normal" if can_apply else "disabled")
        self._sync_save_btn.configure(state="normal" if synced and not busy else "disabled")
        self._sync_undo_btn.configure(state="normal" if self._sync_snapshot is not None and not busy else "disabled")
        self._sync_report_btn.configure(state="normal" if self._sync_info else "disabled")
        sync_running = getattr(self, "_sync_job", None) is not None       # v0.10.1 (PG1): sync, check, folder
        if sync_running and "sync" not in self._jobs:
            self._job_start("sync", self.TAB_SYNC)
        elif not sync_running and "sync" in self._jobs:
            self._job_end("sync")
        if hasattr(self, "_analyse_btn"):
            running = self._sync_job is not None
            self._analyse_btn.configure(state="disabled" if running or busy or not self.source_blocks else "normal")
            self._video_analyse_btn.configure(state="disabled" if running or busy or not self.source_blocks
                                              or not self._video_path else "normal")
            if running and self._sync_method == "auto_video":
                self._video_prog_row.pack(fill="x", pady=(6, 0))
            else:
                self._video_prog_row.pack_forget()
            self._folder_btn.configure(state="disabled" if running or busy or not self.source_blocks else "normal")
            if running:
                self._sync_prog_label.pack(side="left", padx=(10, 0))
                self._sync_prog.pack(side="left", padx=(8, 0))
                self._sync_cancel_link.pack(side="left", padx=(8, 0))
            else:
                for wdg in (self._sync_prog_label, self._sync_prog, self._sync_cancel_link):
                    wdg.pack_forget()

    def _update_sync_row(self):
        if not hasattr(self, "_sync_row_chip"):
            return
        C = COLORS
        status = sync_status_text(self.doc) if self.doc is not None else ""
        chk = self._sync_check if self._sync_check and self._sync_check[2] is self.source_blocks else None
        if status:
            self._sync_row_chip.configure(text="✓ " + status, fg=C["chip_ok_fg"], bg=C["chip_ok_bg"],
                                          highlightbackground=C["chip_ok_bd"])
            self._sync_row_link.configure(text=t_('left.sync'))
        elif chk:
            text, kind = sync_check_chip(chk[0], chk[1])
            fg, bg, bd = {"ok": (C["chip_ok_fg"], C["chip_ok_bg"], C["chip_ok_bd"]),
                          "warn": (C["warning"], C["chip_warn_bg"], C["chip_warn_bd"]),
                          "bad": (C["error"], C["chip_bad_bg"], C["chip_bad_bd"])}.get(
                kind, (C["text_dim"], C["bg_input"], C["border"]))
            self._sync_row_chip.configure(text=text, fg=fg, bg=bg, highlightbackground=bd)
            self._sync_row_link.configure(text=t_('left.sync'))
        else:
            self._sync_row_chip.configure(text=t_('sync_row.not_checked'), fg=C["text_dim"], bg=C["bg_input"],
                                          highlightbackground=C["border"])
            self._sync_row_link.configure(text=t_('left.sync'))
        self._update_stats()                 # v0.10.1 (LY1): a sync changes the times, so the numbers too
        self._update_linked()
        self._update_overview()
        self._update_fix_tab()               # Undo of Fix all is no longer safe after a sync

    def _open_sync_tab(self):
        if self.source_blocks:
            self.notebook.select(self.TAB_SYNC)
            a = self._auto_valid()
            if a is not None and self._sync_method not in ("auto_sub", "check", "auto_video"):
                self._select_sync_method("auto_video" if a.get("kind") in ("video", "video_track") else "auto_sub")

    # ── automatic sync (S2) ──────────────────────────────────────────

    def _ref_name(self, path: str) -> str:
        """The name shown for a reference: a track taken from a video shows the video and the track."""
        return getattr(self, "_ref_names", {}).get(path) or Path(path).name

    def _set_reference(self, path: str):
        self._ref_path = path or ""
        self._update_linked()                # v0.10.1 (LY1): LINKED FILES on the left
        if hasattr(self, "_ref_label"):
            self._ref_label.configure(text=middle_ellipsis(self._ref_name(path), 60) if path else t_('auto_panel.none_chosen'),
                                      fg=COLORS["text"] if path else COLORS["text_dim"])
            self._ref_tip.text = path or t_('auto_panel.a_subtitle_of_the_same_film')

    def _choose_reference(self):
        start = Path(self._ref_path or self.input_path or ".").parent
        path = filedialog.askopenfilename(title=t_('choose_reference.reference_subtitle_in_sync_with_the'),
                                          initialdir=str(start), filetypes=OPEN_ANY_FILETYPES)
        if path and Path(path).suffix.lower() in OPEN_VIDEO_EXTS:
            self._open_video(path, "reference")
        elif path:
            self._set_reference(path)
            self._auto = None
            self._sync_recompute()

    def _sync_cancel_job(self):
        self._sync_cancel = True

    def _sync_analyse(self, quiet: bool = False):
        """Compare the loaded subtitle with the reference in a worker thread. quiet: the check on load (no
        message boxes; only the SOURCE card and the log)."""
        if self._sync_job is not None or not self.source_blocks or self.is_translating:
            return
        if not self._ref_path:
            if quiet:
                return
            self._choose_reference()
            if not self._ref_path:
                return
        if same_file(self._ref_path, self.input_path):
            if not quiet:
                messagebox.showwarning(t_('auto_panel.reference'), t_('sync_analyse.the_reference_is_the_loaded_subtitle'), parent=self)
            return
        if not _has_numpy():
            if not quiet:
                messagebox.showwarning(t_('sync_analyse.package_missing'), t_('sync_analyse.sync_to_another_subtitle_needs_the'), parent=self)
            return
        if quiet:
            try:
                ref = load_subtitle(self._ref_path)
            except Exception as e:
                self._log(t_('sync_analyse.sync_check_skipped_cannot_read_p0', p0=Path(self._ref_path).name, e=e), "warn")
                return
        else:
            ref = self._read_doc(self._ref_path, t_('check_reference_audio.the_reference'))
            if not ref:
                return
        blocks, path, cuts = self.source_blocks, self._ref_path, self._detect_cuts.get()
        fps = [d.fps for d in (self.doc, ref) if d is not None and d.fmt == "microdvd" and d.fps]
        frame_ms = 1000 / min(fps) if fps else None
        token = object()
        self._sync_job, self._sync_cancel = token, False
        self._sync_prog["value"] = 0
        self._sync_prog_label.configure(text=t_('sync_analyse.starting'))
        self._sync_recompute()

        def progress(frac, text):
            self._post(lambda: self._sync_progress(token, frac, text))

        def work():
            try:
                res = srt_sync.match_blocks(ref.blocks, blocks, detect_cuts=cuts, progress=progress,
                                            cancel=lambda: self._sync_cancel or self._sync_job is not token,
                                            frame_ms=frame_ms)
                self._post(lambda: self._sync_done(token, res, path, ref, blocks, quiet))
            except srt_sync.Cancelled:
                self._post(lambda: self._sync_done(token, None, path, ref, blocks, quiet, "cancelled"))
            except Exception as e:
                err = _err(e)
                self._post(lambda: self._sync_done(token, None, path, ref, blocks, quiet, err))
        threading.Thread(target=work, daemon=True).start()

    def _sync_progress(self, token, frac, text):
        if token is self._sync_job:
            self._sync_prog["value"] = frac
            self._sync_prog_label.configure(text=text)

    def _sync_done(self, token, res, path, ref, blocks, quiet, error=""):
        if token is not self._sync_job:
            return
        self._sync_job = None
        name = self._ref_name(path)
        if error == "cancelled":
            self._log(t_('sync_done.sync_analysis_cancelled'), "info")
        elif error:
            self._log(t_('sync_done.sync_analysis_failed_error', error=error), "error")
            if not quiet:
                messagebox.showerror(t_('sync_done.sync'), t_('sync_done.the_analysis_failed_error', error=error), parent=self)
        elif blocks is self.source_blocks:
            times = [timestamp_ms(b["timestamp"]) for b in ref.blocks]
            order = sorted(range(len(times)), key=lambda i: times[i][0])
            self._auto = {"res": res, "ref_path": path, "ref_blocks": [ref.blocks[i] for i in order],
                          "ref_times": [times[i] for i in order], "ref_starts": [times[i][0] for i in order],
                          "blocks": blocks, "ref_label": ref.label}
            self._sync_check = (res, name, blocks)
            self._log(t_('sync_done.sync_check_p0_p1_confidence_p2', p0=t_('sync_done.on_load') if quiet else '',p1=res.status_text(name), p2=res.confidence, p3=res.overlap_before, p4=res.overlap_after, p5=res.elapsed), "success" if res.status == "in_sync" else "warn")
            self._prefill_fine_tune(res)
        self._update_sync_row()
        self._sync_recompute()

    def _prefill_fine_tune(self, res):
        """Fine-tune starts from what the automatic step found (decision 24)."""
        if res.status == "cannot_tell" or res.tmap is None:
            return
        if res.tmap.is_linear and abs(res.ratio - 1) < 1e-6:
            self._sh_var.set(srt_sync.fmt_seconds(res.offset_ms))
        if abs(res.ratio - 1) > 1e-6:
            for f, to in srt_sync.FPS_PRESETS:
                if abs(srt_sync.fps_ratio(f, to) - res.ratio) < 1e-4:
                    self._fr_from.set(f"{f:g}")
                    self._fr_to.set(f"{to:g}")
        idx = srt_sync.dialogue_indexes(self.source_blocks)
        if idx:
            for key, i in (("a", idx[0]), ("b", idx[-1])):
                self._tp[key]["block"].set(str(self.source_blocks[i]["id"]))
                self._tp[key]["correct"].set(srt_sync.fmt_ms(res.tmap(timestamp_ms(
                    self.source_blocks[i]["timestamp"])[0])))

    def _start_check_on_load(self):
        """After a subtitle is opened: compare it with the context file or a subtitle of the same film next to it
        (Settings → Output → SYNC CHECK). It only reports."""
        if not self.sync_check_on_load.get() or not self.input_path:
            return
        cands = ([self.context_path] if self.context_path and Path(self.context_path).exists() else []) + \
            reference_candidates(self.input_path)
        if not cands:
            return
        self._set_reference(cands[0])
        self._sync_analyse(quiet=True)

    # ── subtitles inside a video (S5) ─────────────────────────────────

    def _from_video(self):
        """v0.10.1 (CV1): 'Sub from video…' opens Convert / Extract in Extract mode and asks for the video."""
        self.notebook.select(self.TAB_CONVERT)
        self._cv_set_mode("extract")
        self._cv_choose_video()

    def _open_video(self, video, purpose: str):
        """purpose 'source' (load a track as the subtitle) or 'reference' (a track as the sync reference)."""
        if purpose == "reference" and not self.source_blocks:
            messagebox.showinfo(t_('sync_verdict.track_in_a_video'), t_('open_video.open_the_subtitle_to_sync_first'), parent=self)
            return
        if video is None:
            start = Path(self._video_path or self.input_path or ".").parent
            video = filedialog.askopenfilename(title=t_('cv_choose_video.video_with_subtitles_inside'), initialdir=str(start),
                                               filetypes=[(t_('choose_video_link.videos'), " ".join(f"*{e}" for e in OPEN_VIDEO_EXTS)),
                                                          (t_('tables.all_files'), "*.*")])
            if not video:
                return
        self.ensure_ffmpeg(t_('open_video.taking_a_subtitle_from_a_video'), lambda ff: self._read_tracks(ff, video, purpose))

    def _read_tracks(self, ff, video, purpose):
        C = COLORS
        dlg = self._dialog(t_('read_tracks.reading_the_video'), 480, 150)
        dlg.resizable(False, False)
        tk.Label(dlg, text=t_('read_tracks.reading_the_subtitles_of_p0', p0=middle_ellipsis(Path(video).name, 50)), font=FONTS["small"],
                 fg=C["text"], bg=C["bg_card"], anchor="w").pack(fill="x", padx=20, pady=(18, 8))
        bar = ttk.Progressbar(dlg, style="P.Horizontal.TProgressbar", mode="indeterminate")
        bar.pack(fill="x", padx=20)
        bar.start(12)
        stop = {"cancel": False}
        self._flat_btn(dlg, t_('auto_panel.cancel'), lambda: stop.update(cancel=True), padx=16, pady=4).pack(
            side="bottom", anchor="e", padx=20, pady=12)
        dlg.protocol("WM_DELETE_WINDOW", lambda: stop.update(cancel=True))
        self._tracks_dlg = dlg
        self._job_start("tracks")                    # v0.10.1 (PG1): reading the video (length unknown)

        def work():
            try:
                info = srt_media.probe(ff, video, timeout=60)
                tracks = srt_media.subtitle_tracks(info)
                files = srt_media.extract_tracks(ff, video, tracks, cancel=lambda: stop["cancel"]) if any(
                    t["text"] for t in tracks) else {}
                for t in tracks:
                    t["file"] = files.get(t["index"], "")
                    if t["file"]:
                        try:
                            t["lines"] = len(load_subtitle(t["file"]).blocks)
                        except Exception:
                            t["lines"], t["file"] = 0, ""
                self._post(lambda: done(tracks, ""))
            except srt_media.Cancelled:
                self._post(lambda: done(None, "cancelled"))
            except Exception as e:
                err = _err(e)
                self._post(lambda: done(None, err))

        def done(tracks, error):
            self._job_end("tracks", ok=error in ("", "cancelled"))
            if dlg.winfo_exists():
                dlg.destroy()
            if error == "cancelled":
                return
            if error:
                messagebox.showerror(t_('video_panel.video'), t_('done.cannot_read_the_subtitles_of_p0', p0=Path(video).name, error=error),
                                     parent=self)
                return
            self._show_track_picker(video, tracks, purpose)
        threading.Thread(target=work, daemon=True).start()

    def _show_track_picker(self, video, tracks, purpose):
        self._video_tracks = (video, list(tracks))          # v0.10.2 (UX1): for the target-track note
        name = Path(video).name
        text = [t for t in tracks if t["text"] and t.get("file")]
        if not text:
            pics = [t for t in tracks if not t["text"]]
            messagebox.showinfo(t_('track_picker.no_text_subtitles'), t_('track_picker.name_has_no_text_subtitles', name=name)
                                + (t_('track_picker.it_has_p0_picture_subtitle_s', p0=len(pics)) if pics else ""), parent=self)
            return
        best = best_track(tracks, self.source_lang.get() if purpose == "source" else "")
        if purpose == "source" and len(text) == 1 and len(tracks) == 1:
            self._use_track(video, text[0], "source")                  # one text track: no question
            return
        C = COLORS
        dlg = self._dialog(t_('track_picker.subtitles_in_p0', p0=middle_ellipsis(name, 50)), 860, 460)
        dlg.minsize(self.px(620), self.px(320))
        tk.Label(dlg, text=t_('track_picker.pick_a_track_picture_subtitles_pgs'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"], anchor="w",
                 justify="left", wraplength=self.px(820)).pack(fill="x", padx=16, pady=(14, 6))
        br = tk.Frame(dlg, bg=C["bg_card"])
        br.pack(side="bottom", fill="x", padx=16, pady=12)
        fr = tk.Frame(dlg, bg=C["bg_card"])
        fr.pack(fill="both", expand=True, padx=16)
        cols = (("n", 40, "#"), ("lang", 170, t_('track_picker.language')), ("title", 230, t_('track_picker.title')), ("fmt", 90, t_('track_picker.format')),
                ("flags", 120, t_('track_picker.flags')), ("lines", 70, t_('track_picker.lines')))
        tv = ttk.Treeview(fr, columns=[c for c, _, _ in cols], show="headings", style="Subs.Treeview",
                          selectmode="browse")
        for c, w, t in cols:
            tv.heading(c, text=t, anchor="w")
            tv.column(c, width=self.px(w), stretch=c == "title", anchor="w")
        tv.tag_configure("pic", foreground=C["text_dim"])
        sb = ttk.Scrollbar(fr, orient="vertical", command=tv.yview, style="D.Vertical.TScrollbar")
        tv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        tv.pack(fill="both", expand=True)
        for k, t in enumerate(tracks):
            lang = language_name_ui(t["language"]) or t["language"] or "–"
            flags = ", ".join(x for x, on in (("default", t["default"]), ("forced", t["forced"]), ("SDH", t["sdh"])) if on)
            fmt = (t["codec"] or "?").upper() if t["text"] else "picture"
            tv.insert("", "end", iid=str(k), values=(t["n"], lang, t["title"], fmt, flags,
                                                    t.get("lines", "") if t["text"] else t_('track_picker.ocr_needed')),
                      tags=() if t["text"] and t.get("file") else ("pic",))
        if best >= 0:
            tv.selection_set(str(best))
            tv.see(str(best))
        note = tk.Label(br, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"])
        note.pack(side="left")

        def chosen():
            sel = tv.selection()
            t = tracks[int(sel[0])] if sel else None
            if t is None or not t["text"] or not t.get("file"):
                note.configure(text=t["note"] if t else t_('chosen.pick_a_text_track'), fg=C["warning"])
                return None
            return t

        def act(what):
            t = chosen()
            if t is None:
                return
            if what == "save":
                self._save_track_as(video, t)
                return
            dlg.destroy()
            self._use_track(video, t, what)
        primary = "reference" if purpose == "reference" else "source"
        buttons = [(t_('track_picker.save_as_file'), "save"), (t_('track_picker.use_as_sync_reference'), "reference"), (t_('track_picker.load_and_translate'), "source")]
        if purpose == "reference":
            buttons = [(t_('track_picker.save_as_file'), "save"), (t_('track_picker.use_as_sync_reference'), "reference")]
        self._flat_btn(br, t_('auto_panel.cancel'), dlg.destroy, dim=True, padx=14, pady=5).pack(side="right")
        for label, what in buttons:
            self._flat_btn(br, label, lambda w=what: act(w), primary=what == primary, padx=14, pady=5).pack(
                side="right", padx=(0, 6))
        if not self.source_blocks:
            for w in br.winfo_children():
                if isinstance(w, tk.Button) and w.cget("text") == t_('track_picker.use_as_sync_reference'):
                    w.configure(state="disabled")
        tv.bind("<Double-Button-1>", lambda e: act(primary))
        self._track_dlg = dlg
        self._track_tree = tv

    # v0.10.2 (UX1): the video already has a subtitle track in the target language ───────────────────────
    def _target_track_info(self):
        origin = getattr(self, "_origin", None) or {}
        vt = getattr(self, "_video_tracks", None)
        if not origin.get("video") or not vt or not same_file(vt[0], origin["video"]):
            return None, False
        if origin.get("video") in getattr(self, "_ttrack_dismissed", set()):
            return None, False
        track, exact = target_track(vt[1], self.target_lang.get())
        if track is None or (origin.get("track") or {}).get("file") == track.get("file"):
            return None, False
        return track, exact

    def _update_target_track_note(self):
        note = getattr(self, "_ttrack_note", None)
        if note is None:
            return
        track, exact = self._target_track_info()
        if track is None:
            note.pack_forget()
            return
        tgt = lang_ui(self.target_lang.get())
        name = tgt if exact else tgt.split(" — ")[0]
        self._ttrack_lbl.configure(text=t_('ux1.note_exact' if exact else 'ux1.note_base', lang=name))
        note.pack(fill="x", pady=(8, 0))

    def _use_target_track(self):
        """Load the video's track in the target language (no translation, no cost)."""
        track, _exact = self._target_track_info()
        if track is not None:
            self._use_track(self._origin["video"], track, "source")

    def _translate_anyway(self):
        """Q10 point 6 (user: \"translate from the selected source\"): hide the note for this video and start the
        translation of the open subtitle through the same handler as Start (every check of Start applies)."""
        origin = getattr(self, "_origin", None) or {}
        self._ttrack_dismissed = getattr(self, "_ttrack_dismissed", set()) | {origin.get("video")}
        self._update_target_track_note()
        self._start(sample=False)

    def _use_track(self, video, track, what):
        label = track_display(video, track)
        if what == "source":
            self._load_source_file(track["file"], display=track_virtual_path(video, track),
                                   origin={"video": video, "track": track, "label": label})
            self._log(t_('use_track.taken_from_the_video_label_the', label=label), "info")
        else:
            if not hasattr(self, "_ref_names"):
                self._ref_names = {}
            self._ref_names[track["file"]] = label
            self._set_reference(track["file"])
            self._auto = None
            self.notebook.select(self.TAB_SYNC)
            self._select_sync_method("auto_sub")

    def _save_track_as(self, video, track):
        target = Path(track_virtual_path(video, track))
        out = filedialog.asksaveasfilename(title=t_('save_track_as.save_the_subtitle_track'), initialdir=str(target.parent),
                                           initialfile=target.name, defaultextension=target.suffix,
                                           filetypes=OPEN_FILETYPES)
        if not out:
            return
        try:
            if Path(out).exists():
                bak = write_backup(out)
                self._log(t_('save_track_as.backup_written_p0', p0=bak.name), "info")
            _atomic_write_bytes(Path(out), Path(track["file"]).read_bytes())
            self._log(t_('save_track_as.track_saved_p0_out', p0=track_display(video, track), out=out), "success")
            self.status_text.set(t_('save_track_as.track_saved_p0', p0=Path(out).name))
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), t_('save_track_as.could_not_save_out_e', out=out, e=e), parent=self)

    # ── sync to the video (S4) ───────────────────────────────────────

    def _set_video(self, path: str, probe: bool = True):
        self._video_path = path or ""
        self._video_probe, self._audio_streams = None, []
        self._update_linked()                # v0.10.1 (LY1): LINKED FILES on the left
        if not hasattr(self, "_video_label"):
            return
        self._video_label.configure(text=middle_ellipsis(Path(path).name, 60) if path else t_('auto_panel.none_chosen'),
                                    fg=COLORS["text"] if path else COLORS["text_dim"])
        self._video_tip.text = path or t_('video_panel.the_video_this_subtitle_belongs_to')
        self._audio_combo.configure(values=[])
        self._audio_var.set("" if not path else t_('set_video.read_when_you_press_analyse'))
        if path and probe:
            ff = self._ffmpeg()
            if ff:
                self._probe_video(ff)

    def _probe_video(self, ff) -> bool:
        try:
            info = srt_media.probe(ff, self._video_path, timeout=30)
        except (srt_media.MediaError, OSError) as e:
            messagebox.showwarning(t_('video_panel.video'), t_('probe_video.cannot_read_p0_e', p0=Path(self._video_path).name, e=e), parent=self)
            return False
        self._video_probe = info
        self._audio_streams = [x for x in info["streams"] if x["type"] == "audio"]
        labels = [audio_track_label(x, k) for k, x in enumerate(self._audio_streams)]
        self._audio_combo.configure(values=labels)
        if labels:
            self._audio_combo.current(default_audio_track(self._audio_streams, self._detected_code))
        else:
            self._audio_var.set(t_('probe_video.no_audio_track'))
        fps = [x["fps"] for x in info["streams"] if x["type"] == "video" and x.get("fps")]
        self._video_ms, self._video_fps = info.get("duration_ms"), (fps[0] if fps else None)
        return True

    def _choose_video(self):
        start = Path(self._video_path or self.input_path or ".").parent
        path = filedialog.askopenfilename(title=t_('choose_video_link.the_video_of_this_subtitle'), initialdir=str(start),
                                          filetypes=[(t_('choose_video_link.videos'), " ".join(f"*{e}" for e in VIDEO_EXTS)),
                                                     (t_('tables.all_files'), "*.*")])
        if path:
            self._set_video(path)
            if self._auto is not None and self._auto.get("kind") in ("video", "video_track"):
                self._auto = None
            self._sync_recompute()

    def _video_analyse(self):
        if self._sync_job is not None or not self.source_blocks or not self._video_path or self.is_translating:
            return
        if not _has_numpy():
            messagebox.showwarning(t_('sync_analyse.package_missing'), t_('video_analyse.sync_to_the_video_needs_the'), parent=self)
            return
        self.ensure_ffmpeg(t_('video_analyse.sync_to_the_video'), lambda ff: self._video_analyse_with(ff, self.source_blocks))

    def _video_analyse_with(self, ff, blocks, check_only_name=None):
        """check_only_name: the reference subtitle is checked against the audio instead (T11)."""
        if self._sync_job is not None or blocks is None:
            return
        if self._video_probe is None and not self._probe_video(ff):
            return
        if not self._audio_streams:
            messagebox.showwarning(t_('video_panel.video'), t_('video_analyse_with.p0_has_no_audio_track', p0=Path(self._video_path).name), parent=self)
            return
        k = max(0, self._audio_combo.current())
        stream = self._audio_streams[k]
        track = audio_track_label(stream, k)
        video, duration, cuts = self._video_path, self._video_probe.get("duration_ms"), self._detect_cuts.get()
        token = object()
        self._sync_job, self._sync_cancel = token, False
        self._video_prog["value"] = 0
        self._video_prog_label.configure(text=t_('video_analyse_with.reading_the_audio'))
        self._sync_recompute()

        def progress_audio(frac):
            self._post(lambda: token is self._sync_job and (self._video_prog.configure(value=frac * 0.85),
                                                          self._video_prog_label.configure(
                                                              text=t_('progress_audio.reading_the_audio_p0_0f', p0=frac * 100))))

        def progress_match(frac, text):
            self._post(lambda: token is self._sync_job and (self._video_prog.configure(value=0.85 + frac * 0.15),
                                                          self._video_prog_label.configure(text=text)))

        force_audio = bool(getattr(self, "_sy1_audio_only", None) and self._sy1_audio_only.get())
        probe = self._video_probe

        def work():
            cancel = lambda: self._sync_cancel or self._sync_job is not token      # noqa: E731
            try:
                ch = stream.get("channels")
                if check_only_name is None and not force_audio:            # v0.10.1 (SY1): the text track first
                    tr = self._sy1_try_track(ff, video, probe, blocks, cancel, stream["index"], ch, progress_match)
                    if tr.get("res") is not None:
                        self._post(lambda: self._video_track_done(token, tr, blocks))
                        return
                    if tr.get("reason"):
                        self._log(t_('work.sync_to_the_video_p0_using', p0=tr['reason']), "info")
                sp = srt_media.load_cached_speech(video, stream["index"], channels=ch)
                if sp is None:
                    sp = srt_media.detect_speech(ff, video, stream["index"], duration, progress_audio, cancel,
                                                 channels=ch)
                    srt_media.save_cached_speech(video, stream["index"], sp, channels=ch)
                self._last_speech = {"video": video, "times": [tuple(int(v) for v in x) for x in sp["times"]]}
                res = srt_sync.match_speech(sp["times"], blocks, detect_cuts=cuts, progress=progress_match,
                                            cancel=cancel)
                self._post(lambda: self._video_done(token, res, sp, track, blocks, check_only_name))
            except (srt_sync.Cancelled, srt_media.Cancelled):
                self._post(lambda: self._video_done(token, None, None, track, blocks, check_only_name,
                                                    "cancelled"))
            except Exception as e:
                err = _err(e)
                self._post(lambda: self._video_done(token, None, None, track, blocks, check_only_name, err))
        threading.Thread(target=work, daemon=True).start()

    def _video_done(self, token, res, sp, track, blocks, check_only_name, error=""):
        if token is not self._sync_job:
            return
        self._sync_job = None
        name = Path(self._video_path).name
        if error == "cancelled":
            self._log(t_('video_done.sync_to_the_video_cancelled_ffmpeg'), "info")
        elif error:
            self._log(t_('video_done.sync_to_the_video_failed_error', error=error), "error")
            messagebox.showerror(t_('sync_done.sync'), t_('sync_done.the_analysis_failed_error', error=error), parent=self)
        elif check_only_name:                  # T11: is the reference subtitle itself in sync with the audio?
            ok = res.status == "in_sync"
            note = (t_('video_done.in_sync_with_the_audio') if ok else res.status_text().replace("⚠ ", "⚠ "))
            self._refcheck_note.configure(text=note, fg=COLORS["chip_ok_fg"] if ok else COLORS["warning"])
            self._log(t_('video_done.reference_check_check_only_name_vs', check_only_name=check_only_name, name=name, p0=res.status_text(), p1=res.confidence), "success" if ok else "warn")
            if not ok and res.status != "cannot_tell":
                messagebox.showwarning(t_('video_done.reference_not_in_sync'),
                                       t_('video_done.check_only_name_is_not_in', check_only_name=check_only_name, p0=res.status_text()), parent=self)
        elif blocks is self.source_blocks:
            self._auto = {"res": res, "ref_path": self._video_path, "ref_blocks": None, "kind": "video",
                          "ref_times": [tuple(x) for x in sp["times"]], "ref_starts": [x[0] for x in sp["times"]],
                          "blocks": blocks, "track": track, "detector": sp["detector"], "channel": sp.get("channel")}
            self._sync_check = (res, name, blocks)
            src = "cached" if sp.get("cached") else f"{sp['detector']}, {sp['elapsed']:.0f} s"
            self._log(t_('video_done.sync_to_the_video_p0_confidence', p0=res.status_text(name), p1=res.confidence, src=src, p2=res.elapsed), "success" if res.status == "in_sync" else "warn")
            self._prefill_fine_tune(res)
        self._update_sync_row()
        self._sync_recompute()

    # ── v0.10.1 · SY1: the video's own text track before its audio ───
    def _sy1_try_track(self, ff, video, probe, blocks, cancel, stream_index, channels, progress) -> dict:
        """(worker thread) {"res", "track", "track_blocks", "label"} when a text track of the video matches the
        subtitle; else {"reason": …} and the audio is used. Timing only (S2 engine), so any language works."""
        tracks = srt_media.subtitle_tracks(probe or {})
        cands = [t for t in tracks if t["text"] and not t.get("forced")]
        if not cands:
            pics = sum(1 for t in tracks if not t["text"])
            return {"reason": t_('sy1_try_track.the_video_has_no_text_subtitle') + (t_('sy1_try_track.only_pics_picture_track_s_which', pics=pics) if pics else "")}
        progress(0.0, t_('sy1_try_track.reading_the_video_s_subtitle_tracks'))
        files = srt_media.extract_tracks(ff, video, cands, cancel=cancel)
        for t in cands:
            t["file"] = files.get(t["index"], "")
            try:
                t["_blocks"] = load_subtitle(t["file"]).blocks if t["file"] else []
            except Exception:
                t["_blocks"] = []
            t["lines"] = len(t["_blocks"])
        track = pick_sync_track(cands)
        if track is None:
            return {"reason": t_('sy1_try_track.the_video_s_text_tracks_could')}
        lang = language_name_ui(track.get("language", "")) or track.get("language") or t_('track_display.no_language_tag')
        short = t_('sy1_try_track.lang_subtitle_track_track_n', lang=lang, n=track['n'])
        label = t_('sy1_try_track.its_lang_subtitle_track_track', lang=lang, n=track['n'])
        progress(0.3, t_('sy1_try_track.comparing_with_label', label=label))
        res = srt_sync.match_blocks(track["_blocks"], blocks, cancel=cancel)
        if res.status == "cannot_tell" or res.low_confidence:
            return {"reason": t_('sy1_try_track.label_did_not_match_this_subtitle', label=label, p0=res.confidence)}
        sp = srt_media.load_cached_speech(video, stream_index, channels=channels)
        if sp is not None:                                     # T11-style: is the track itself in sync with speech?
            chk = srt_sync.match_speech(sp["times"], track["_blocks"], cancel=cancel)
            if chk.status not in ("in_sync", "cannot_tell"):
                return {"reason": t_('sy1_try_track.label_is_itself_not_in_sync', label=label, p0=chk.status_text())}
        return {"res": res, "track": track, "track_blocks": track["_blocks"], "label": label, "short": short}

    def _video_track_done(self, token, tr, blocks):
        if token is not self._sync_job:
            return
        self._sync_job = None
        if blocks is self.source_blocks:
            ref = tr["track_blocks"]
            times = [timestamp_ms(b["timestamp"]) for b in ref]
            order = sorted(range(len(times)), key=lambda i: times[i][0])
            res = tr["res"]
            self._auto = {"res": res, "ref_path": self._video_path, "ref_blocks": [ref[i] for i in order],
                          "ref_times": [times[i] for i in order], "ref_starts": [times[i][0] for i in order],
                          "blocks": blocks, "kind": "video_track", "track_label": tr["label"],
                          "ref_label": tr["label"]}
            name = Path(self._video_path).name
            self._sync_check = (res, name, blocks)
            self._log(t_('video_track_done.sync_to_the_video_s_p0', p0=tr['short'],p1=res.status_text(name), p2=res.confidence), "success" if res.status == "in_sync" else "warn")
            self._prefill_fine_tune(res)
        self._update_sync_row()
        self._sync_recompute()

    def _check_reference_audio(self):
        """T11: test the reference subtitle against the video's audio before trusting it."""
        if not self._ref_path or not self._video_path or self._sync_job is not None:
            return
        ref = self._read_doc(self._ref_path, t_('check_reference_audio.the_reference'))
        if ref:
            self._refcheck_note.configure(text=t_('check_reference_audio.checking'), fg=COLORS["text_dim"])
            self.ensure_ffmpeg(t_('check_reference_audio.checking_the_reference_against_the_video'),
                               lambda ff: self._video_analyse_with(ff, ref.blocks, Path(self._ref_path).name))

    # ── Check a folder (S2) ──────────────────────────────────────────

    def _check_folder(self, folder: str = None):
        if self._sync_job is not None or not self.source_blocks:
            return
        if not _has_numpy():
            messagebox.showwarning(t_('sync_analyse.package_missing'), t_('check_folder.checking_needs_the_numpy_package_python'),
                                   parent=self)
            return
        if folder is None:
            folder = filedialog.askdirectory(title=t_('check_folder.folder_with_subtitles_to_check'),
                                             initialdir=str(Path(self.input_path).parent))
        if not folder:
            return
        paths = [str(q) for q in sorted(Path(folder).iterdir()) if q.is_file() and q.suffix.lower() in TEXT_FORMATS
                 and not same_file(str(q), self.input_path) and not picture_subtitle_reason(str(q))]
        if not paths:
            messagebox.showinfo(t_('sync_verdict.check_a_folder'), t_('check_folder.there_are_no_other_subtitles_in'), parent=self)
            return
        ref_blocks, ref_name = self.source_blocks, Path(self.input_path).name
        token = object()
        self._sync_job, self._sync_cancel = token, False
        self._sync_recompute()

        def progress(k, n, name):
            self._post(lambda: token is self._sync_job and self._folder_status.configure(
                text=t_('progress.p0_of_n_p1', p0=k + 1, n=n, p1=middle_ellipsis(name, 40))))

        def work():
            try:
                rows = folder_check_rows(ref_blocks, paths, progress,
                                         cancel=lambda: self._sync_cancel or self._sync_job is not token)
                self._post(lambda: self._folder_done(token, ref_name, rows))
            except srt_sync.Cancelled:
                self._post(lambda: self._folder_done(token, ref_name, None))
        threading.Thread(target=work, daemon=True).start()

    def _folder_done(self, token, ref_name, rows):
        if token is not self._sync_job:
            return
        self._sync_job = None
        self._folder_status.configure(text="" if rows is not None else t_('folder_done.cancelled'))
        self._sync_recompute()
        if rows is None:
            return
        self._folder_rows = rows
        self._log(t_('folder_done.folder_check_against_ref_name_p0', ref_name=ref_name, p0=len(rows)), "info")
        for r in rows:
            self._log(f"  {Path(r['file']).name}: {r['text']}", "info")
        self._show_folder_report(ref_name, rows)

    def _show_folder_report(self, ref_name, rows):
        C = COLORS
        dlg = self._dialog(t_('folder_report.sync_check_of_a_folder'), 940, 480)
        dlg.minsize(self.px(640), self.px(320))
        tk.Label(dlg, text=t_('folder_report.compared_with_ref_name_timing_only', ref_name=ref_name), font=FONTS["small"],
                 fg=C["text"], bg=C["bg_card"], anchor="w").pack(fill="x", padx=16, pady=(14, 6))
        br = tk.Frame(dlg, bg=C["bg_card"])
        br.pack(side="bottom", fill="x", padx=16, pady=12)
        fr = tk.Frame(dlg, bg=C["bg_card"])
        fr.pack(fill="both", expand=True, padx=16)
        cols = (("file", 330, t_('folder_report.file')), ("status", 330, t_('folder_report.status')), ("conf", 80, t_('folder_report.confidence')),
                ("overlap", 170, t_('folder_report.overlap_before_after')))
        tv = ttk.Treeview(fr, columns=[c for c, _, _ in cols], show="headings", style="Subs.Treeview")
        for c, w, t in cols:
            tv.heading(c, text=t, anchor="w")
            tv.column(c, width=self.px(w), stretch=c in ("file", "status"), anchor="w")
        sb = ttk.Scrollbar(fr, orient="vertical", command=tv.yview, style="D.Vertical.TScrollbar")
        tv.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        tv.pack(fill="both", expand=True)
        for r in rows:
            res = r["res"]
            tv.insert("", "end", values=(Path(r["file"]).name, r["text"], num(res.confidence, '.1%') if res else "",
                                         f"{num(res.overlap_before, '.1%')} → {num(res.overlap_after, '.1%')}"
                                         if res else ""))
        text = folder_report_text(ref_name, rows)

        def save():
            out = filedialog.asksaveasfilename(title=t_('save.save_the_folder_report'), defaultextension=".md",
                                               initialfile="sync_check_report.md",
                                               filetypes=[("Markdown", "*.md"), (t_('load_glossary_file.text_files'), "*.txt")])
            if out:
                try:
                    _atomic_write_text(Path(out), text)
                    self._log(t_('save.folder_report_saved_out', out=out), "info")
                except Exception as e:
                    messagebox.showerror(t_('save_glossary_sidecar.save_failed'), str(e), parent=dlg)
        self._flat_btn(br, t_('folder_report.close'), dlg.destroy, primary=True, padx=18, pady=5).pack(side="right")
        self._flat_btn(br, t_('folder_report.save_report'), save, padx=12, pady=5).pack(side="right", padx=(0, 6))
        self._flat_btn(br, t_('folder_report.copy_report'), lambda: self._copy_text(text, t_('folder_report.report_copied')), padx=12,
                       pady=5).pack(side="right", padx=(0, 6))
        self._folder_dlg = dlg

    def _clear_translation_for_sync(self, what: str) -> bool:
        """A translation in the table was made with the old times: confirm, then clear it. False = cancelled."""
        if not (self._tr_lines or self.translated_blocks):
            return True
        if not messagebox.askokcancel(
                what, t_('clear_translation_for_sync.the_translation_in_the_table_was'),
                parent=self):
            return False
        self._tr_lines, self._flags, self.translated_blocks, self.qc_issues = {}, {}, [], []
        self._show_open_link(False)
        return True

    def _sync_apply(self):
        if self.is_translating or not self._sync_pending or self._sync_pending[0].is_identity:
            return
        if not self._clear_translation_for_sync(t_('sync_apply.apply_sync')):
            return
        tmap = self._sync_pending[0]
        auto = self._auto_valid(self._sync_method) if self._sync_method in ("auto_sub", "auto_video") else None
        if auto is not None and auto["res"].low_confidence and not messagebox.askokcancel(
                t_('sync_apply.low_confidence'), t_('sync_apply.the_match_has_a_low_confidence', p0=auto['res'].confidence),
                icon="warning", parent=self):
            return                       # X1: nothing changes until the user confirms
        doc = self.doc
        if self._sync_snapshot is None:
            self._sync_snapshot = {"blocks": self.source_blocks, "removed": set(doc.removed_events),
                                   "problems": list(self.problems), "repair_log": list(self._repair_log)}
        old = self.source_blocks
        res = sync_doc_blocks(doc, old, tmap)
        self.source_blocks = res.blocks
        doc.blocks = res.blocks
        self._sync_info = self._sync_report_info(tmap, res, old, auto)
        msg = t_('sync_apply.sync_applied_p0_p1_block_s', p0=tmap.label, p1=res.moved)
        if res.dropped:
            msg += t_('sync_apply.p0_dropped_ended_before_0_00', p0=len(res.dropped))
        if res.clamped:
            msg += t_('sync_apply.p0_clamped_at_0_00', p0=len(res.clamped))
        self._log(msg + t_('sync_apply.the_file_on_disk_is_unchanged'), "success")
        self._sync_set_defaults()
        self._update_file_info()
        self._fill_table()
        self._refresh_cost()
        self._sync_recompute()
        self.status_text.set(t_('sync_apply.synced_in_the_app_p0_translate', p0=tmap.label))
        self._drop_quality_undo()                       # v0.10.2: quality Undo never reverts a sync

    def _sync_undo(self):
        snap = self._sync_snapshot
        if snap is None or self.is_translating:
            return
        if not self._clear_translation_for_sync(t_('sync_tab.undo_sync')):
            return
        doc = self.doc
        self.source_blocks = snap["blocks"]
        doc.blocks = snap["blocks"]
        doc.removed_events = set(snap["removed"])
        doc.time_maps, doc.sync_dropped = [], set()
        self.problems, self._repair_log = snap["problems"], snap["repair_log"]
        self._sync_snapshot = None
        self._sync_info = None
        self._log(t_('sync_undo.sync_undone_the_original_times_are'), "info")
        self._sync_set_defaults()
        self._update_file_info()
        self._fill_table()
        self._refresh_cost()
        self._sync_recompute()
        self.status_text.set(t_('sync_undo.sync_undone_the_original_times_are_2'))
        self._drop_quality_undo()

    def _sync_report_info(self, tmap, res, old_blocks, auto=None) -> dict:
        doc = self.doc
        ratio_line = (t_('sync_report_info.speed_p0_5f_p1', p0=tmap.ratio, p1=srt_sync.describe_ratio(tmap.ratio)) if tmap.is_linear
                      else t_('sync_report_info.segments_p0', p0=len(tmap.segments)))
        idx = srt_sync.dialogue_indexes(old_blocks)
        t0 = timestamp_ms(old_blocks[idx[0]]["timestamp"])[0] if idx else 0
        lang = lang_ui(self._detected_code) if self._detected_code in _LANG_LABEL else \
            t_('sync_report_info.language_not_detected')
        return {
            "file": self.input_path, "format": doc.label, "encoding": self._enc_short, "language": lang,
            "blocks": len(old_blocks), "method": SYNC_METHOD_NAMES.get(tmap.kind, tmap.kind),
            "result": [tmap.label, t_('sync_report_info.offset_at_the_first_line_p0', p0=srt_sync.fmt_offset(tmap.offset_at(t0))),
                       ratio_line],
            "moved": res.moved,
            "clamped": [(timestamp_ms(old_blocks[i]["timestamp"])[0], srt_sync.first_words(old_blocks[i]))
                        for i in res.clamped],
            "dropped": [(timestamp_ms(old_blocks[i]["timestamp"])[0], srt_sync.first_words(old_blocks[i]))
                        for i in res.dropped],
            "ads_removed": sum(1 for line in self._repair_log if "ad" in english(line).lower()
                               and "remov" in english(line).lower()),       # UI1: looks at the English text
            "sample": srt_sync.sample_for_report(old_blocks, res),
            "output": "", "backup": "", "app_version": APP_VERSION,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        } if auto is None else self._auto_report_info(tmap, res, old_blocks, auto, lang)

    def _auto_report_info(self, tmap, res, old_blocks, auto, lang) -> dict:
        m = auto["res"]
        if auto.get("kind") == "video":
            reference = (t_('auto_report_info.p0_p1_speech_p2_p3', p0=Path(auto['ref_path']).name, p1=auto.get('track', 'audio'), p2=auto.get('detector'), p3=t_('auto_report_info.centre_channel') if auto.get('channel') == 'center' else ''))
            notes = [t_('auto_report_info.p0_p1_speech_but_no_subtitle', p0=srt_sync.fmt_ms(a)[:8], p1=srt_sync.fmt_ms(b)[:8]) for a, b in m.ref_gaps]
        elif auto.get("kind") == "video_track":                        # v0.10.1 (SY1)
            reference = f"{Path(auto['ref_path']).name}, {auto.get('track_label', t_('auto_verdict.its_subtitle_track'))}"
            notes = [t_('auto_report_info.track_text_with_no_line_in', p0=srt_sync.fmt_ms(a)[:8], p1=srt_sync.fmt_ms(b)[:8])
                     for a, b in m.ref_gaps]
        else:
            rcode = detect_language(auto["ref_blocks"])
            ref_lang = lang_ui(rcode) if rcode in _LANG_LABEL else t_('sync_report_info.language_not_detected')
            reference = f"{self._ref_name(auto['ref_path'])} ({auto.get('ref_label', '')}, {ref_lang})"
            notes = [t_('auto_report_info.reference_text_with_no_line_in', p0=srt_sync.fmt_ms(a)[:8], p1=srt_sync.fmt_ms(b)[:8]) for a, b in m.ref_gaps]
        return {
            "file": self.input_path, "format": self.doc.label, "encoding": self._enc_short, "language": lang,
            "blocks": len(old_blocks), "method": t_('auto_report_info.to_the_video_its_audio') if auto.get("kind") == "video" else
            t_('auto_report_info.to_the_video_p0', p0=auto.get('track_label', t_('auto_verdict.its_subtitle_track'))) if auto.get("kind") == "video_track"
            else t_('tables.to_another_subtitle'), "reference": reference,
            "result": [m.status_text(), tmap.label, t_('sync_report_info.speed_p0_5f_p1', p0=m.ratio, p1=srt_sync.describe_ratio(m.ratio))],
            "segments": [(g["from_ms"], g["to_ms"], g["offset_ms"]) for g in m.segments] if len(m.segments) > 1
            else [],
            "confidence": m.confidence, "overlap": (m.overlap_before, m.overlap_after),
            "moved": res.moved,
            "clamped": [(timestamp_ms(old_blocks[i]["timestamp"])[0], srt_sync.first_words(old_blocks[i]))
                        for i in res.clamped],
            "dropped": [(timestamp_ms(old_blocks[i]["timestamp"])[0], srt_sync.first_words(old_blocks[i]))
                        for i in res.dropped],
            "unmatched": [(timestamp_ms(old_blocks[i]["timestamp"])[0], srt_sync.first_words(old_blocks[i]))
                          for i in m.unmatched if i < len(old_blocks)],
            "notes": notes,
            "ads_removed": sum(1 for line in self._repair_log if "ad" in english(line).lower()
                               and "remov" in english(line).lower()),       # UI1: looks at the English text
            "sample": srt_sync.sample_for_report(old_blocks, res),
            "output": "", "backup": "", "app_version": APP_VERSION,
            "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }

    def _sync_report_text(self) -> str:
        return srt_sync.build_report(self._sync_info) if self._sync_info else ""

    def _show_sync_report(self):
        text = self._sync_report_text()
        if not text:
            return
        C = COLORS
        dlg = self._dialog(t_('sync_report.sync_report'), 720, 560)
        dlg.minsize(self.px(480), self.px(320))
        br = tk.Frame(dlg, bg=C["bg_card"])
        br.pack(side="bottom", fill="x", padx=16, pady=12)
        txt = scrolledtext.ScrolledText(dlg, font=FONTS["mono_sm"], bg=C["bg_dark"], fg=C["text"], relief="flat",
                                        wrap="none", padx=14, pady=12, highlightthickness=0)
        txt.pack(fill="both", expand=True)
        txt.insert("1.0", text)
        txt.configure(state="disabled")
        self._flat_btn(br, t_('folder_report.close'), dlg.destroy, primary=True, padx=18, pady=5).pack(side="right")
        self._flat_btn(br, t_('sync_report.save_as_txt'), self._save_sync_report, padx=12, pady=5).pack(side="right", padx=(0, 6))
        self._flat_btn(br, t_('log_tab.copy'), lambda: self._copy_text(text, t_('folder_report.report_copied')), padx=12,
                       pady=5).pack(side="right", padx=(0, 6))
        self._sync_report_dlg = dlg

    def _save_sync_report(self):
        text = self._sync_report_text()
        if not text:
            return
        stem = Path(self.input_path).stem if self.input_path else "subtitle"
        out = filedialog.asksaveasfilename(title=t_('save_sync_report.save_sync_report'), defaultextension=".txt",
                                           initialfile=f"{stem}.sync-report.txt",
                                           initialdir=str(Path(self.input_path).parent) if self.input_path else "",
                                           filetypes=[(t_('load_glossary_file.text_files'), "*.txt")])
        if not out:
            return
        try:
            _atomic_write_text(Path(out), text)
            self._log(t_('save_sync_report.sync_report_saved_out', out=out), "info")
            self.status_text.set(t_('save_sync_report.sync_report_saved_p0', p0=Path(out).name))
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), t_('save_track_as.could_not_save_out_e', out=out, e=e))

    def _sync_save_copy(self, out: str = None):
        """Save the synced subtitle. out=None asks with a Save dialog pre-filled with the original name."""
        doc = self.doc
        if doc is None or not doc.time_maps or self.is_translating:
            return
        src = Path(self.input_path)
        if out is None:
            out = filedialog.asksaveasfilename(title=t_('sync_save_copy.save_synced_subtitle'), initialfile=src.name,
                                               initialdir=str(src.parent), defaultextension=src.suffix,
                                               filetypes=OPEN_FILETYPES)
        if not out:
            return
        try:
            bak = None
            if same_file(out, self.input_path):
                bak = write_backup(src)
                self._log(t_('save_track_as.backup_written_p0', p0=bak.name), "info")
            text = render_subtitle(doc, self.source_blocks, "same")
            enc, note = output_encoding_for(self.output_enc.get(), doc.encoding, text, doc.is_srt)
            if not doc.is_srt and enc == "utf-8-sig" and self.output_enc.get() == "utf-8-sig":
                enc = "utf-8"            # BOM only for SRT, as for translations
            write_subtitle_text(text, out, enc)
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), t_('save_track_as.could_not_save_out_e', out=out, e=e))
            return
        if note:
            self._log(note, "warn")
        if self._sync_info:
            self._sync_info["output"] = out
            self._sync_info["backup"] = str(bak) if bak else ""
            self._sync_info["date"] = datetime.now().strftime("%Y-%m-%d %H:%M")
        self._log(t_('sync_save_copy.synced_copy_saved_out', out=out) + (t_('sync_save_copy.backup_p0', p0=bak.name) if bak else ""), "success")
        self.status_text.set(t_('sync_save_copy.synced_copy_saved_p0', p0=Path(out).name))
        self._last_saved = out
        self._show_open_link(True)
        self._update_overview()                  # v0.10.1 (LY1): the Sync card says "Saved."
        self._show_sync_report()

    # FFMPEG ON DEMAND (v0.10.0 · S3) ───────────────────────────────
    def _ffmpeg(self):
        """{"ffmpeg", "ffprobe", "source"} or None. Never downloads."""
        return srt_media.find_ffmpeg(self._ffmpeg_path)

    def _update_ff_status(self):
        if not getattr(self, "_ff_status", None) or not self._ff_status.winfo_exists():
            return
        ff = self._ffmpeg()
        where = {"settings": t_('ff_status.chosen_file'), "downloaded": t_('ff_status.downloaded_by_the_app'), "path": t_('ff_status.on_the_path'),
                 "registry": t_('af1.on_the_path_registry'), "known": t_('af1.known_folder'),          # v0.10.2 (AF1)
                 "scan": t_('af1.found_by_search')}
        if ff:
            self._ff_status.configure(text=t_('ff_status.found_p0_p1', p0=where[ff['source']], p1=middle_ellipsis(ff['ffmpeg'], 60)),
                                      fg=COLORS["success"])
            self._ff_tip.text = ff["ffmpeg"]
        else:
            self._ff_status.configure(text=t_('ff_status.not_found_download_it_or_choose'), fg=COLORS["text_dim"])
            self._ff_tip.text = ""

    def _ffmpeg_search_again(self):
        """AF1: look in the usual download and package folders (a few levels deep); a working copy found is kept
        in Settings, so the next start finds it at once."""
        if getattr(self, "_ff_status", None) is not None and self._ff_status.winfo_exists():
            self._ff_status.configure(text=t_('af1.searching'), fg=COLORS["text_dim"])

        def work():
            srt_media._WORKS_CACHE.clear()
            ff = srt_media.find_ffmpeg(self._ffmpeg_path, deep=True)

            def done():
                if ff and ff["source"] in ("scan", "known", "registry"):
                    self._ffmpeg_path = ff["ffmpeg"]
                    save_config({"ffmpeg_path": self._ffmpeg_path})
                self._log(t_('af1.search_result', p0=ff["ffmpeg"]) if ff else t_('af1.search_none'),
                          "info" if ff else "warn")
                self._update_ff_status()
            self._post(done)
        threading.Thread(target=work, daemon=True).start()

    def _choose_ffmpeg(self, then=None):
        path = filedialog.askopenfilename(title=t_('choose_ffmpeg.choose_ffmpeg_exe_ffprobe_exe_must'),
                                          filetypes=[("ffmpeg", "ffmpeg.exe ffmpeg"), (t_('tables.all_files'), "*.*")])
        if not path:
            return None
        ff = srt_media.find_ffmpeg(path, tools_dir=Path(path).parent / "__no_download__", path_env="")
        if not ff:
            messagebox.showwarning(t_('choose_ffmpeg.ffmpeg'), t_('choose_ffmpeg.ffprobe_exe_must_be_in_the'), parent=self)
            return None
        try:
            ver = srt_media.ffmpeg_version(ff)
        except srt_media.MediaError as e:
            messagebox.showwarning(t_('choose_ffmpeg.ffmpeg'), str(e), parent=self)
            return None
        self._ffmpeg_path = ff["ffmpeg"]
        save_config({"ffmpeg_path": self._ffmpeg_path})
        self._log(t_('choose_ffmpeg.ffmpeg_chosen_p0_ver', p0=ff['ffmpeg'], ver=ver), "info")
        self._update_ff_status()
        if then:
            then(ff)
        return ff

    def ensure_ffmpeg(self, why: str, then):
        """Call then(ff) with FFmpeg; if it is missing, ask first: download it (about 81 MB), choose one, or cancel."""
        ff = self._ffmpeg()
        if ff:
            then(ff)
            return
        if not srt_media.CAN_DOWNLOAD:           # LX1: Linux / macOS — the system's FFmpeg, no download
            self._ff_ask = self._message_dialog(
                t_('ensure_ffmpeg.video_tools_needed'), t_('ensure_ffmpeg.why_needs_ffmpeg', why=why), [
                    (t_('ensure_ffmpeg.what'), t_('ensure_ffmpeg.install_it_with_your_package_manager'), COLORS["text"]),
                    (t_('ensure_ffmpeg.already_have_it'), t_('choose_ffmpeg.choose_ffmpeg_exe_ffprobe_exe_must'),
                     COLORS["text_dim"])],
                [(t_('ensure_ffmpeg.cancel'), lambda: None, False),
                 (t_('settings.choose_ffmpeg_exe'), lambda: self._choose_ffmpeg(then), True)], w=640)
            return
        size = srt_media.FFMPEG_SIZE / 1e6
        self._ff_ask = self._message_dialog(
            t_('ensure_ffmpeg.video_tools_needed'), t_('ensure_ffmpeg.why_needs_ffmpeg', why=why), [
                (t_('ensure_ffmpeg.what'), t_('ensure_ffmpeg.ffmpeg_the_free_video_toolkit_lgpl') + srt_media.FFMPEG_BUILD, COLORS["text"]),
                (t_('ensure_ffmpeg.download'), t_('ensure_ffmpeg.about_size_0f_mb_about_p0', size=size, p0=size * 2.1), COLORS["text"]),
                (t_('ensure_ffmpeg.saved_in'), str(srt_media.TOOLS_DIR), COLORS["text_dim"]),
                (t_('ensure_ffmpeg.already_have_it'), t_('choose_ffmpeg.choose_ffmpeg_exe_ffprobe_exe_must'), COLORS["text_dim"])],
            [(t_('ensure_ffmpeg.cancel'), lambda: None, False), (t_('settings.choose_ffmpeg_exe'), lambda: self._choose_ffmpeg(then), False),
             (t_('ensure_ffmpeg.download'), lambda: self._download_ffmpeg(then), True)], w=640)

    def _download_ffmpeg(self, then):
        """The download in a worker thread with a progress bar and Cancel; nothing is kept on a failure."""
        if getattr(self, "_ff_job", None) or not srt_media.CAN_DOWNLOAD:
            return
        C = COLORS
        dlg = self._dialog(t_('download_ffmpeg.downloading_ffmpeg'), 520, 170)
        dlg.resizable(False, False)
        tk.Label(dlg, text=t_('download_ffmpeg.ffmpeg_p0', p0=srt_media.FFMPEG_BUILD), font=FONTS["small"], fg=C["text"], bg=C["bg_card"],
                 anchor="w").pack(fill="x", padx=20, pady=(16, 6))
        bar = ttk.Progressbar(dlg, style="P.Horizontal.TProgressbar", mode="determinate", maximum=1.0)
        bar.pack(fill="x", padx=20)
        lab = tk.Label(dlg, text=t_('sync_analyse.starting'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w")
        lab.pack(fill="x", padx=20, pady=(6, 0))
        token = {"cancel": False}
        self._ff_job = token
        self._ff_dlg = dlg

        def cancel():
            token["cancel"] = True
            lab.configure(text=t_('cancel.cancelling'))
        btn = self._flat_btn(dlg, t_('auto_panel.cancel'), cancel, padx=16, pady=4)
        btn.pack(side="bottom", anchor="e", padx=20, pady=12)
        dlg.protocol("WM_DELETE_WINDOW", cancel)

        self._job_start("ffmpeg", determinate=True)  # v0.10.1 (PG1)

        def progress(done, total):
            self._post(lambda: dlg.winfo_exists() and (bar.configure(value=done / total if total else 0),
                                                        lab.configure(text=t_('progress.p0_1f_of_p1_1f_mb', p0=done / 1e6, p1=total / 1e6)),
                                                        self._job_progress("ffmpeg", 100 * done / total if total else 0)))

        def work():
            try:
                ff = srt_media.download_ffmpeg(progress=progress, cancel=lambda: token["cancel"])
                self._post(lambda: finish(ff, ""))
            except srt_media.Cancelled:
                self._post(lambda: finish(None, "cancelled"))
            except Exception as e:
                err = _err(e)
                self._post(lambda: finish(None, err))

        def finish(ff, error):
            self._ff_job = None
            self._job_end("ffmpeg", ok=error in ("", "cancelled"))
            if dlg.winfo_exists():
                dlg.destroy()
            self._update_ff_status()
            if error == "cancelled":
                self._log(t_('finish.ffmpeg_download_cancelled_nothing_was_kept'), "info")
            elif error:
                self._log(t_('finish.ffmpeg_download_failed_error', error=error), "error")
                messagebox.showerror(t_('choose_ffmpeg.ffmpeg'), t_('finish.the_download_failed_nothing_was_kept', error=error), parent=self)
            else:
                self._log(t_('finish.ffmpeg_downloaded_to_p0', p0=srt_media.TOOLS_DIR), "success")
                then(ff)
        threading.Thread(target=work, daemon=True).start()

    # STATUS BAR ──────────────────────────────────────────────────────
    def _build_statusbar(self):
        C = COLORS
        bar = tk.Frame(self, bg=C["bg_mid"], height=self.px(STATUS_BAR_PX))     # v0.10.1 (SB1): taller, larger text
        bar.grid(row=3, column=0, sticky="ew")
        bar.pack_propagate(False)
        self._status_bar = bar
        self._status_label = tk.Label(bar, textvariable=self.status_text, font=FONTS["status"], fg=C["text_bright"],
                                      bg=C["bg_mid"], anchor="w", padx=self.px(14))
        self._status_label.pack(side="left", fill="x", expand=True)
        self._last_cost_lbl = tk.Label(bar, text="", font=FONTS["status_mono"], fg=C["text"], bg=C["bg_mid"],
                                       padx=self.px(14))
        self._last_cost_lbl.pack(side="right")
        self._open_link = self._link(bar, t_('statusbar.open_folder'), lambda: self._open_folder(self._last_saved), bg=C["bg_mid"],
                                     font=FONTS["status"])
        Tooltip(self._open_link, t_('statusbar.show_the_translated_file_in_explorer'))
        self._update_url = ""                                    # v0.9.1 (X11): shown only when a newer release exists
        self._update_link = self._link(bar, "", lambda: self._open_url(self._update_url), bg=C["bg_mid"],
                                       font=FONTS["status"])
        self._update_link.configure(fg=C["success"])
        Tooltip(self._update_link, t_('statusbar.open_the_download_page_of_the'))
        self.pct_label = tk.Label(bar, text="", font=FONTS["status_mono"], fg=C["text"], bg=C["bg_mid"], width=5)
        self.pct_label.pack(side="right")
        self._pbar = ttk.Progressbar(bar, variable=self.progress_var, maximum=100, length=self.px(240),
                                     style="P.Horizontal.TProgressbar")
        self._pbar.pack(side="right", padx=(0, 6))
        self._pbar_shown = True
        self._show_progress(False)

    def _show_progress(self, on: bool):
        # v0.10.1 (PG1): the progress shows on the line under the toolbar; the status bar keeps only the percentage
        if not on:
            self.pct_label.configure(text="")
        if self._pbar_shown:
            self._pbar.pack_forget()
            self._pbar_shown = False

    def _show_open_link(self, on: bool):
        if on:
            self._open_link.pack(side="right", padx=(0, 6), before=self._last_cost_lbl)
        else:
            self._open_link.pack_forget()

    # PROGRESS LINE AND ACTIVITY DOTS (v0.10.1 · PG1) ────────────────
    def _build_progress_line(self):
        C = COLORS
        self._pl = tk.Canvas(self, height=self.px(PROGRESS_LINE_PX), bg=C["border"], highlightthickness=0, bd=0)
        self._pl.grid(row=1, column=0, sticky="ew")
        self._pl.bind("<Configure>", lambda e: self._draw_progress_line())
        self._jobs = {}                  # key → {"tab": int|None, "pct": float|None, "t": started}
        self._pl_flash = None            # None | ("done", until) | ("fail", None)
        self._pl_after = None            # the one animation timer (cancelled in Tcl on close)
        self._pl_phase = 0
        self._log_unread = None          # None | "info" | "warn" | "error"
        self._anim_on = windows_animations_on()
        n = self.px(9)
        self._dot_img = {"": self._make_dot(n, None)}
        for name, color in (("blue", C["accent"]), ("amber", C["warning"]), ("red", C["error"])):
            self._dot_img[name] = self._make_dot(n, color)
        self._dots_shown = {}

    def _make_dot(self, size: int, color):
        """A round dot as a PhotoImage (transparent outside); color None = a blank image of the same size."""
        img = tk.PhotoImage(width=size, height=size)
        if color:
            r = (size - 1) / 2
            for y in range(size):
                xs = [x for x in range(size) if (x - r) ** 2 + (y - r) ** 2 <= (r + 0.2) ** 2]
                if xs:
                    img.put(color, to=(xs[0], y, xs[-1] + 1, y + 1))
        return img

    def _job_start(self, key: str, tab=None, determinate: bool = False):
        """A long job began (call on the Tk thread; workers use _post)."""
        self._jobs[key] = {"tab": tab, "pct": 0.0 if determinate else None, "t": time.time()}
        if key == "sync" and getattr(self, "run_log_on", None) is not None and self.run_log_on.get():
            self._sync_rl = RunLog("sync", self.input_path)               # v0.10.2 (AF4): a sync run log
            self._sync_rl.event("start", app=APP_VERSION, method=getattr(self, "_sync_method", ""),
                                blocks=len(self.source_blocks), file=Path(self.input_path or "").name)
        self._pl_flash = None
        if hasattr(self, "_log_run"):
            self._log_run += 1                   # v0.10.1 (LG1): "This run only" starts here
        self._kick_activity()

    def _job_progress(self, key: str, pct: float):
        j = self._jobs.get(key)
        if j is not None:
            j["pct"] = max(0.0, min(100.0, float(pct)))
            self._draw_progress_line()

    def _job_end(self, key: str, ok: bool = True):
        if self._jobs.pop(key, None) is None:
            return
        rl = getattr(self, "_sync_rl", None) if key == "sync" else None
        if rl is not None:
            res = (getattr(self, "_auto", None) or {}).get("res")
            rl.event("end", status="ok" if ok else "failed", verdict=getattr(res, "status", None),
                     confidence=getattr(res, "confidence", None), kind=(getattr(self, "_auto", None) or {}).get("kind"))
            self._sync_rl = None
        if not self._jobs:
            self._pl_flash = ("done", time.time() + DONE_FLASH_S) if ok else ("fail", None)
        self._kick_activity()

    def _kick_activity(self):
        self._draw_progress_line()
        self._update_tab_dots()
        if self._pl_after is None:
            self._pl_after = self.after(60, self._activity_tick)

    def _activity_tick(self):
        self._pl_after = None
        self._pl_phase += 1
        self._draw_progress_line()
        self._update_tab_dots()
        state = progress_line_state(self._jobs, self._pl_flash, time.time())[0]
        if state == "idle" and self._pl_flash and self._pl_flash[0] == "done":
            self._pl_flash = None
        if self._jobs or (self._pl_flash and self._pl_flash[0] == "done"):
            try:
                self._pl_after = self.after(60, self._activity_tick)
            except tk.TclError:
                pass

    def _draw_progress_line(self):
        if not hasattr(self, "_pl"):
            return
        C = COLORS
        cv = self._pl
        cv.delete("all")
        w, h = cv.winfo_width(), cv.winfo_height()
        state, pct = progress_line_state(self._jobs, self._pl_flash, time.time())
        if state == "bar":
            cv.create_rectangle(0, 0, int(w * (pct or 0) / 100), h, fill=C["accent"], width=0)
        elif state == "slide":
            seg = max(self.px(60), w // 5)
            if self._anim_on:
                x = (self._pl_phase * self.px(14)) % (w + seg) - seg
            else:
                x = (w - seg) // 2                       # 'Show animations' off: a still segment
            cv.create_rectangle(x, 0, x + seg, h, fill=C["accent"], width=0)
        elif state == "done":
            cv.create_rectangle(0, 0, w, h, fill=C["success"], width=0)
        elif state == "fail":
            cv.create_rectangle(0, 0, w, h, fill=C["error"], width=0)

    def _update_tab_dots(self):
        if not hasattr(self, "notebook") or not hasattr(self, "_dot_img"):
            return
        dots = tab_dots(self._jobs, self._log_unread, self.TAB_LOG)
        blink_off = self._anim_on and (self._pl_phase * 60 // BLINK_MS) % 2 == 1
        for i in range(len(TAB_NAMES_LY1)):
            kind = dots.get(i, "")
            if kind == "blue" and blink_off:
                kind = ""
            if self._dots_shown.get(i) != kind:
                try:
                    self.notebook.tab(i, image=self._dot_img[kind], compound="right")
                except tk.TclError:
                    continue
                self._dots_shown[i] = kind

    def _on_tab_changed_activity(self):
        """Opening the Log reads what was new there: its dot and a red line go away."""
        if self._tab_index() == self.TAB_LOG:
            self._log_unread = None
            if self._pl_flash and self._pl_flash[0] == "fail":
                self._pl_flash = None
            self._draw_progress_line()
            self._update_tab_dots()

    def _log_note(self, tag: str):
        """A log line was added: mark the Log tab unless it is open (error > warn > info)."""
        if not hasattr(self, "_jobs") or self._tab_index() == self.TAB_LOG:
            return
        level = {"error": "error", "warn": "warn"}.get(tag, "info")
        rank = {None: 0, "info": 1, "warn": 2, "error": 3}
        if rank[level] > rank[self._log_unread]:
            self._log_unread = level
            self._update_tab_dots()
            if level == "info" and self._jobs and self._pl_after is None:
                self._kick_activity()

    def _show_update_link(self, version: str, url: str):
        self._update_url = url
        self._update_link.configure(text=t_('link.update_available_v_version', version=version))
        self._update_link.pack(side="right", padx=(0, 10), before=self._last_cost_lbl)

    # ── Divider (G1 11b) ─────────────────────────────────────────────

    def _body_width(self) -> int:
        return max(1, self._paned.winfo_width())

    def _default_left(self, width: int) -> int:
        return clamp_left(width, int(width * DEFAULT_LEFT_PX / 1280))

    def _place_sash(self, left: int):
        try:
            self._paned.sash_place(0, left, 1)
        except tk.TclError:
            pass

    def _on_paned_configure(self, event):
        w = event.width
        if w < 50:
            return
        if self._left_ratio is None:
            left = self._default_left(w)
        else:
            left = int(self._left_ratio * w)
        left = int(clamp_left(w / self._scale, left / self._scale) * self._scale)
        self.after_idle(lambda: self._place_sash(left))

    def _on_sash_release(self, event=None):
        w = self._body_width()
        try:
            x = self._paned.sash_coord(0)[0]
        except tk.TclError:
            return
        x2 = int(clamp_left(w / self._scale, x / self._scale) * self._scale)
        if x2 != x:
            self._place_sash(x2)
        self._left_ratio = round(x2 / w, 4)

    def _on_sash_double(self, event):
        try:
            hit = self._paned.identify(event.x, event.y)
        except tk.TclError:
            hit = ""
        if hit and "sash" in str(hit):
            self.reset_layout()

    def reset_layout(self):
        self._left_ratio = None
        w = self._body_width()
        self._place_sash(int(self._default_left(int(w / self._scale)) * self._scale))
        self.after_idle(self._on_sash_release)

    # ── Keyboard ─────────────────────────────────────────────────────

    def _bind_keys(self):
        self.bind_all("<Control-o>", lambda e: self._browse())
        self.bind_all("<Control-Return>", lambda e: self._start(sample=False))
        self.bind_all("<Escape>", lambda e: self._cancel() if self.is_translating else None)
        for i in range(len(TAB_NAMES_LY1)):                                  # v0.10.1 (LY1): Ctrl+1…6
            self.bind_all(f"<Control-Key-{i + 1}>", lambda e, k=i: self.notebook.select(k))
        self.bind_all("<Control-s>", lambda e: self._save_log() if self._current_tab_name() == "log" else None)
        self.bind_all("<F1>", lambda e: self._show_help())

    # ── Engine / model / catalog ─────────────────────────────────────

    def _on_engine_change(self, *args):
        sel = self.engine.get()
        try:
            self._engine_combo.current([k for k, _ in ENGINES].index(sel))
        except ValueError:
            pass
        state = "readonly" if sel == "claude" else "disabled"
        self._model_combo.configure(state=state)
        self._model_refresh_btn.configure(state="normal" if sel == "claude" else "disabled")
        self._refresh_cost()

    def _fill_model_combo(self):
        self._model_ids = [m["id"] for m in self.catalog.models]
        values = [self.catalog.label(mid) for mid in self._model_ids]
        self._model_combo.configure(values=values)
        cur = self.catalog.pick_default(self.claude_model.get())
        if cur != self.claude_model.get():
            self.claude_model.set(cur)
        idx = self._model_ids.index(cur) if cur in self._model_ids else 0
        if values:
            self._model_combo_var.set(values[idx])
        self._update_model_tip()
        when = (date_ui(datetime.fromtimestamp(self.catalog.models_fetched_at), "%d %b %H:%M")
                if self.catalog.models_fetched_at else t_('fill_model_combo.never'))
        pwhen = (date_ui(datetime.fromtimestamp(self.catalog.prices_fetched_at), "%d %b %H:%M")
                 if self.catalog.prices_fetched_at else t_('fill_model_combo.never'))
        self._catalog_status.set(
            t_('fill_model_combo.models_p0_p1_updated_when_prices', p0=len(self._model_ids), p1=source_ui(self.catalog.models_source), when=when, p2=source_ui(self.catalog.prices_source), pwhen=pwhen)
            + (t_('fill_model_combo.override_pricing_json_is_active') if self.catalog.override else ""))

    def _on_model_selected(self, event=None):
        idx = self._model_combo.current()
        if 0 <= idx < len(self._model_ids):
            self.claude_model.set(self._model_ids[idx])
        self._update_model_tip()

    def _update_model_tip(self):
        if getattr(self, "_model_tip", None):
            self._model_tip.text = (self.catalog.long_label(self.claude_model.get())
                                    + t_('model_tip.label_price_per_million_tokens_input'))

    def _refresh_catalog(self, force: bool):
        def work():
            msgs = []
            if force or self.catalog.prices_stale():
                ok = self.catalog.refresh_prices()
                msgs.append(t_('refresh_catalog.prices_updated_from_anthropic_com') if ok else t_('refresh_catalog.price_fetch_failed_using_cached_built'))
            if self._api_key.strip() and (force or self.catalog.models_stale()):
                try:
                    self.catalog.refresh_models(self._api_key)
                    msgs.append(t_('refresh_catalog.p0_models_read_from_the_api', p0=len(self.catalog.models)))
                except Exception as e:
                    msgs.append(t_('refresh_catalog.model_list_fetch_failed_p0', p0=_err(e)))
            elif not self._api_key.strip():
                msgs.append(t_('refresh_catalog.no_api_key_model_list_not'))

            def done():
                self._fill_model_combo()
                self._refresh_cost()
                self._log(t_('done.catalog') + "; ".join(msgs), "info")
            self._post(done)
        self._catalog_status.set("refreshing…")
        threading.Thread(target=work, daemon=True).start()

    # ── Options summary / output line ────────────────────────────────

    def _update_options_summary(self):
        if not hasattr(self, "_opt_summary"):
            return
        on, off = t_('options_summary.on'), t_('options_summary.off')
        parts = [t_('options_summary.batch_n', n=self._int(self.batch_size, 25, 5, 60)),
                 t_('options_summary.n_workers', n=self._int(self.workers, 5, 1, 8)),
                 t_('options_summary.cues_p0', p0=on if self.translate_cues.get() else off),
                 t_('options_summary.ai_notice_p0', p0=on if self.notice_on.get() else off),
                 t_('options_summary.save_next_to_source') if self.same_folder.get() else t_('options_summary.ask_where_to_save')]
        self._opt_summary.configure(text=" · ".join(parts))

    def _output_name(self) -> str:
        if not self.input_path:
            return ""
        return default_output_name(self.input_path, self.target_lang.get(),
                                   output_extension(self.doc, self.output_format.get()))

    def _update_output_line(self):
        if not hasattr(self, "_out_line"):
            return
        name = self._output_name()
        # v0.10.1 (LY1): one line in the 300 px Translate panel; the full name is in the tooltip
        self._out_line.configure(text=t_('output_line.output_p0', p0=middle_ellipsis(name, 38)) if name else "")
        if getattr(self, "_out_tip", None) is None:
            self._out_tip = Tooltip(self._out_line, "")
        self._out_tip.text = name

    # ── Cost ─────────────────────────────────────────────────────────

    def _refresh_cost(self, exact: bool = False):
        if not hasattr(self, "_cost_main"):
            return
        self.after_idle(self._update_overview)      # v0.10.1 (LY1): the Translate card shows target and cost
        if not self.source_blocks or self.engine.get() != "claude":
            self._cost_main.configure(text=t_('refresh_cost.free') if self.engine.get() != "claude" else "—", fg=COLORS["text_dim"])
            self._cost_detail.configure(text=t_('refresh_cost.mymemory_has_no_cost') if self.engine.get() != "claude"
                                        else t_('refresh_cost.open_a_subtitle'))
            self._cost_method.configure(text="")
            return
        args = dict(blocks=self.source_blocks, model_id=self.claude_model.get(), catalog=self.catalog,
                    api_key=self._api_key, ctx_blocks=self.context_blocks,
                    glossary=self._glossary_terms(), batch_size=self._int(self.batch_size, 25, 5, 60),
                    translate_cues=self.translate_cues.get(), target_code=self.target_lang.get(),
                    src_label=_LANG_LABEL.get(self.source_lang.get(), self.source_lang.get()),
                    tgt_label=_LANG_LABEL.get(self.target_lang.get(), self.target_lang.get()),
                    budget=self._qprofile(self.target_lang.get()), notes=self._notes_text())
        if exact:
            self._cost_method.configure(text=t_('refresh_cost.counting'))

            def work():
                est = estimate_cost(exact=True, **args)
                self._post(lambda: self._show_cost(est))
            threading.Thread(target=work, daemon=True).start()
        else:
            self._show_cost(estimate_cost(exact=False, **args))

    def _show_cost(self, est: dict):
        if not est:
            return
        self._last_est = est
        total = est.get("total_cost")
        if total is None:
            self._cost_main.configure(text=t_('cost.price_unknown'), fg=COLORS["warning"])
        else:
            self._cost_main.configure(
                text=f"~{format_usd(total)}",
                fg=COLORS["yellow"] if total < 0.50 else COLORS["error"])
        p = est["price"]
        price_s = (t_('cost.p0_p1_per_mtok_p2', p0=_short_price(p['input']), p1=_short_price(p['output']), p2=source_ui(p['source']))
                   if p["input"] is not None else t_('cost.no_price_found'))
        detail = t_('cost.p0_in_p1_out_tokens_price', p0=est['input_tokens'], p1=est['output_tokens'], price_s=price_s)
        if self.context_blocks:
            detail += t_('cost.context')
        self._cost_detail.configure(text=detail)
        self._cost_method.configure(text=t_('cost.exact_input') if est.get("method") == "exact" else t_('cost.approx'))

    # ── Dialogs ──────────────────────────────────────────────────────

    def _dialog(self, title, w, h):
        dlg = tk.Toplevel(self)
        dlg.title(title)
        dlg.configure(bg=COLORS["bg_card"])
        dlg.transient(self)
        w, h = self.px(w), self.px(h)
        self.update_idletasks()
        dlg.geometry(f"{w}x{h}+{self.winfo_rootx() + max(0, (self.winfo_width() - w) // 2)}"
                     f"+{self.winfo_rooty() + max(0, (self.winfo_height() - h) // 2)}")
        dlg.bind("<Escape>", lambda e: dlg.destroy())
        self._decorate(dlg)
        mapped = []

        def on_map(e):                   # the Windows frame exists only once the dialog is shown: decorate it again
            if e.widget is dlg and not mapped:
                mapped.append(1)
                dlg.after(10, lambda: dlg.winfo_exists() and self._decorate(dlg))
        dlg.bind("<Map>", on_map, add="+")
        return dlg

    def _section(self, parent, text, top=16):
        tk.Label(parent, text=text, font=FONTS["badge"], fg=COLORS["accent"], bg=COLORS["bg_card"],
                 anchor="w").pack(fill="x", pady=(top, 4), padx=20)

    def _check(self, parent, text, var, tip=None, command=None):
        c = tk.Checkbutton(parent, text=text, variable=var, font=FONTS["small"], fg=COLORS["text"],
                           bg=COLORS["bg_card"], selectcolor=COLORS["bg_input"], activebackground=COLORS["bg_card"],
                           activeforeground=COLORS["text_bright"], anchor="w", cursor="hand2", command=command)
        c.pack(fill="x", padx=16)
        if tip:
            Tooltip(c, tip)
        return c

    def _ui_language_changed(self):
        """UI1: the choice is saved at once; it applies at the next start, so Restart now shows when it changes
        the language."""
        save_config({"ui_language": self.ui_language.get()})
        if srt_i18n.resolve_language(self.ui_language.get()) != srt_i18n.language():
            self._ui_restart.pack(side="left", padx=(12, 0))
        else:
            self._ui_restart.pack_forget()

    def _restart_app(self):
        """UI1: close (settings saved as on every close) and start the app again. Not while a job runs."""
        if self._jobs or self.is_translating:
            messagebox.showinfo(t_('settings.restart_now'), t_('settings.finish_or_stop_the_running_job'),
                                parent=self._settings_dlg if self._settings_dlg else self)
            return
        cmd = [program_path()] if IS_FROZEN else [sys.executable, str(Path(__file__).resolve())]
        self._start_other_copy(cmd, cwd=str(APP_DIR))           # v0.10.2 (AF5): close, release, then start

    def _choice(self, parent, label, var, options, width=34):
        r = tk.Frame(parent, bg=COLORS["bg_card"])
        r.pack(fill="x", padx=20, pady=3)
        tk.Label(r, text=label, width=19, anchor="w", font=FONTS["small"], fg=COLORS["text_dim"],   # UI1: 19 for PT/ES
                 bg=COLORS["bg_card"]).pack(side="left")
        keys = [k for k, _ in options]
        cb = ttk.Combobox(r, values=[l for _, l in options], state="readonly", width=width,
                          style="Lang.TCombobox", font=FONTS["small"])
        cb.current(keys.index(var.get()) if var.get() in keys else 0)
        cb.bind("<<ComboboxSelected>>", lambda e: var.set(keys[cb.current()]))
        cb.pack(side="left")
        _no_wheel(cb)
        return cb

    def _show_options(self):
        dlg = self._dialog(t_('options.options'), 540, 440)
        dlg.resizable(False, False)
        C = COLORS
        self._section(dlg, t_('options.translation'))
        r1 = tk.Frame(dlg, bg=C["bg_card"])
        r1.pack(fill="x", padx=20, pady=(0, 6))

        def spin(parent, var, lo, hi, inc):
            s = tk.Spinbox(parent, from_=lo, to=hi, increment=inc, textvariable=var, width=4,
                           font=FONTS["small"], bg=C["bg_input"], fg=C["text"], buttonbackground=C["bg_mid"],
                           insertbackground=C["text"], relief="flat", highlightbackground=C["border"],
                           highlightthickness=1)
            _no_wheel(s)
            return s
        tk.Label(r1, text=t_('options.batch_size'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left")
        sp1 = spin(r1, self.batch_size, 5, 60, 5)
        sp1.pack(side="left", padx=(6, 18))
        tk.Label(r1, text=t_('options.workers'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left")
        sp2 = spin(r1, self.workers, 1, 8, 1)
        sp2.pack(side="left", padx=(6, 0))
        Tooltip(sp1, t_('options.blocks_per_api_call_5_60'))
        Tooltip(sp2, t_('options.simultaneous_api_calls_1_8_more'))
        self._check(dlg, t_('options.translate_hearing_impaired_cues_door_slams'), self.translate_cues,
                    t_('options.cue_lines_are_translated_and_keep'))
        self._section(dlg, t_('options.output'))
        self._check(dlg, t_('options.save_next_to_the_source_file'), self.same_folder,
                    t_('options.output_name_source_name_without_its'))
        self._check(dlg, t_('options.add_a_translated_by_ai_line'), self.notice_on,
                    t_('options.a_short_block_in_the_target'))
        self._section(dlg, t_('options.sample'))
        self._choice(dlg, t_('options.sample_from'), self.sample_from, [("middle", t_('options.the_middle_busiest_dialogue')),
                                                           ("start", t_('options.the_start'))], width=28)
        self._flat_btn(dlg, t_('options.close'), lambda: (dlg.destroy(), self._sync_sample_combo()), primary=True,
                       padx=20, pady=5).pack(side="bottom", pady=14)

    def _sync_sample_combo(self):
        self._sample_where.current(0 if self.sample_from.get() == "middle" else 1)

    def _show_settings(self):
        if self._settings_dlg and self._settings_dlg.winfo_exists():
            self._settings_dlg.lift()
            return
        C = COLORS
        dlg = self._dialog(t_('settings.settings'), 640, 680)          # v0.10.1: RT1 section, UI1 language row
        dlg.minsize(self.px(580), self.px(520))
        self._settings_dlg = dlg
        nb = ttk.Notebook(dlg, style="T.TNotebook")
        nb.pack(fill="both", expand=True, padx=0, pady=(6, 0))
        self._settings_nb = nb

        def page(title):
            f = tk.Frame(nb, bg=C["bg_card"])
            nb.add(f, text=f"  {title}  ")
            return f

        # GENERAL
        p = page(t_('settings.tab_general'))
        self._section(p, t_('settings.claude_api_key'))
        row = tk.Frame(p, bg=C["bg_card"])
        row.pack(fill="x", padx=20)
        self.key_display = tk.Label(row, text=self._mask_key(self._api_key), font=FONTS["mono_sm"],
                                    bg=C["key_bg"], fg=C["text_dim"], anchor="w", padx=8, pady=5,
                                    highlightbackground=C["border"], highlightthickness=1)
        self.key_display.pack(side="left", fill="x", expand=True)
        self._flat_btn(row, t_('settings.edit'), self._edit_key, font=FONTS["tiny"], padx=10, pady=5).pack(side="right", padx=(6, 0))
        tk.Label(p, text=t_('settings.stored_only_on_this_computer_sent'), font=FONTS["tiny"],
                 fg=C["text_dim"], bg=C["bg_card"], anchor="w").pack(fill="x", padx=20, pady=(3, 0))
        self._link(p, t_('settings.get_a_key_at_console_anthropic'),
                   lambda: webbrowser.open("https://console.anthropic.com")).pack(anchor="w", padx=20, pady=(2, 0))
        self._section(p, t_('settings.models_and_prices'))
        row2 = tk.Frame(p, bg=C["bg_card"])
        row2.pack(fill="x", padx=20)
        tk.Label(row2, textvariable=self._catalog_status, font=FONTS["tiny"], fg=C["text"], bg=C["bg_card"],
                 anchor="w", justify="left").pack(side="left", fill="x", expand=True)
        self._flat_btn(row2, t_('settings.refresh_now'), lambda: self._refresh_catalog(force=True), font=FONTS["tiny"],
                       pady=4).pack(side="right")
        # v0.9.1 (X10): status, the path on one line (full path in the tooltip), Open folder / Copy path
        pf = PRICING_OVERRIDE_PATH
        n_over = len(self.catalog.override)
        pstate = (t_('settings.found_n_models', n=n_over) if n_over else t_('settings.found_but_not_readable_see_the')
                  if pf.exists() else t_('settings.not_present'))
        tk.Label(p, text=t_('settings.price_override_file_optional_pstate', pstate=pstate), font=FONTS["tiny"],
                 fg=C["text"] if n_over else C["text_dim"], bg=C["bg_card"],
                 anchor="w").pack(fill="x", padx=20, pady=(6, 0))
        prow = tk.Frame(p, bg=C["bg_card"])
        prow.pack(fill="x", padx=20)
        plabel = tk.Label(prow, text=middle_ellipsis(str(pf), 62), font=FONTS["tiny"], fg=C["text_dim"],
                          bg=C["bg_card"], anchor="w")
        plabel.pack(side="left")
        Tooltip(plabel, str(pf))
        self._link(prow, t_('settings.copy_path'), lambda: self._copy_text(str(pf), t_('settings.path_copied'))).pack(side="right")
        self._link(prow, t_('statusbar.open_folder'), lambda: self._open_path_folder(pf)).pack(side="right", padx=(0, 12))
        self._section(p, t_('settings.window'))
        lang_cb = self._choice(p, t_('settings.interface_language'), self.ui_language, ui_language_choices(), width=26)
        self._ui_lang_combo = lang_cb
        self._ui_restart = self._link(lang_cb.master, t_('settings.restart_now'), self._restart_app)
        Tooltip(lang_cb, t_('settings.interface_language_tip'))
        lang_cb.bind("<<ComboboxSelected>>", lambda e: self._ui_language_changed(), add="+")
        self._link(p, t_('settings.reset_layout_divider_back_to_the'), self.reset_layout,
                   font=FONTS["small"]).pack(anchor="w", padx=20)
        self._check(p, t_('settings.dark_title_bar_matches_the_app'), self.dark_title,
                    t_('settings.draws_the_window_s_title_bar'),
                    command=self._apply_dark_title)
        self._section(p, t_('settings.updates'))
        urow = tk.Frame(p, bg=C["bg_card"])
        urow.pack(fill="x")
        c = tk.Checkbutton(urow, text=t_('settings.check_for_updates_at_start_at'), variable=self.check_updates,
                           font=FONTS["small"], fg=C["text"], bg=C["bg_card"], selectcolor=C["bg_input"],
                           activebackground=C["bg_card"], activeforeground=C["text_bright"], anchor="w",
                           cursor="hand2")
        c.pack(side="left", padx=(16, 0))
        Tooltip(c, t_('settings.asks_github_for_the_latest_release'))
        self._link(urow, t_('settings.check_now'), lambda: self._check_for_updates(manual=True)).pack(side="right", padx=20)
        self._section(p, t_('settings.video_tools_ffmpeg'))
        frow = tk.Frame(p, bg=C["bg_card"])
        frow.pack(fill="x", padx=20)
        self._ff_status = tk.Label(frow, text="", font=FONTS["small"], fg=C["text"], bg=C["bg_card"], anchor="w")
        self._ff_status.pack(side="left", fill="x", expand=True)
        self._ff_tip = Tooltip(self._ff_status, "")
        frow2 = tk.Frame(p, bg=C["bg_card"])
        frow2.pack(fill="x", padx=20, pady=(4, 0))
        self._link(frow2, t_('settings.choose_ffmpeg_exe'), self._choose_ffmpeg, font=FONTS["small"]).pack(side="left")
        if srt_media.CAN_DOWNLOAD:
            self._link(frow2, t_('settings.download_about_p0_0f_mb', p0=srt_media.FFMPEG_SIZE / 1e6),
                       lambda: self._download_ffmpeg(lambda ff: None), font=FONTS["small"]).pack(side="left", padx=(16, 0))
        else:                                    # LX1: no download on Linux / macOS
            tk.Label(frow2, text=t_('ensure_ffmpeg.install_it_with_your_package_manager'), font=FONTS["tiny"],
                     fg=C["text_dim"], bg=C["bg_card"]).pack(side="left", padx=(16, 0))
        self._link(frow2, t_('select_sync_method.check'), self._update_ff_status, font=FONTS["small"]).pack(side="left", padx=(16, 0))
        sa = self._link(frow2, t_('af1.search_again'), self._ffmpeg_search_again, font=FONTS["small"])   # v0.10.2 (AF1)
        sa.pack(side="left", padx=(16, 0))
        Tooltip(sa, t_('af1.search_again_tip'))
        tk.Label(p, text=t_('settings.needed_for_sync_to_the_video'),
                 font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w", justify="left",
                 wraplength=self.px(560)).pack(fill="x", padx=20, pady=(4, 0))
        self._update_ff_status()

        # OUTPUT
        p = page(t_('settings.tab_output'))
        self._section(p, t_('settings.finished_translation'))
        self._check(p, t_('settings.show_a_message_when_a_translation'), self.finish_message,
                    t_('settings.the_message_shows_the_saved_file'))
        self._section(p, t_('settings.file'))
        self._choice(p, t_('settings.output_format'), self.output_format, OUTPUT_FORMATS)
        self._choice(p, t_('convert_tab.encoding'), self.output_enc, OUTPUT_ENCODINGS)
        tk.Label(p, text=t_('settings.utf_8_with_bom_works_with'),
                 font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w", justify="left",
                 wraplength=self.px(560)).pack(fill="x", padx=20, pady=(2, 0))
        self._section(p, t_('settings.right_to_left_targets_hebrew_arabic'))                     # v0.10.1 (RT1)
        self._check(p, t_('settings.add_direction_marks_when_a_right'), self.rtl_on,
                    t_('settings.many_players_show_the_full_stop'))
        self._choice(p, t_('settings.method'), self.rtl_method, RTL_METHODS)
        tk.Label(p, text=t_('settings.smart_wraps_each_line_in_direction'),
                 font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w", justify="left",
                 wraplength=self.px(560)).pack(fill="x", padx=20, pady=(2, 0))
        self._section(p, t_('af4.run_log_section'))                                    # v0.10.2 (AF4)
        self._check(p, t_('af4.run_log_on'), self.run_log_on, t_('af4.run_log_on_tip'))
        self._check(p, t_('af4.run_log_copy'), self.run_log_copy, t_('af4.run_log_copy_tip'))
        self._section(p, t_('settings.sync_check'))
        self._check(p, t_('settings.check_the_timing_when_a_subtitle'), self.sync_check_on_load,
                    t_('settings.compares_it_with_the_context_file'))
        self._section(p, t_('settings.ai_notice'))
        self._check(p, t_('settings.add_a_translated_by_ai_line'), self.notice_on)
        r = tk.Frame(p, bg=C["bg_card"])
        r.pack(fill="x", padx=20, pady=(4, 0))
        tk.Label(r, text=t_('settings.text'), width=16, anchor="w", font=FONTS["small"], fg=C["text_dim"],
                 bg=C["bg_card"]).pack(side="left")
        tk.Entry(r, textvariable=self.notice_text, font=FONTS["small"], bg=C["bg_input"], fg=C["text"],
                 insertbackground=C["text"], relief="flat", highlightbackground=C["border"],
                 highlightthickness=1).pack(side="left", fill="x", expand=True, ipady=2)
        r = tk.Frame(p, bg=C["bg_card"])
        r.pack(fill="x", padx=20, pady=(4, 0))
        tk.Label(r, text=t_('settings.seconds_on_screen'), width=16, anchor="w", font=FONTS["small"], fg=C["text_dim"],
                 bg=C["bg_card"]).pack(side="left")
        tk.Spinbox(r, from_=2, to=10, textvariable=self.notice_secs, width=4, font=FONTS["small"],
                   bg=C["bg_input"], fg=C["text"], buttonbackground=C["bg_mid"], relief="flat",
                   highlightbackground=C["border"], highlightthickness=1).pack(side="left")
        tk.Label(p, text=t_('settings.empty_text_the_built_in_text', p0=notice_text_for(self.target_lang.get(), 'Claude Haiku 5.5')),
                 font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w", justify="left",
                 wraplength=self.px(560)).pack(fill="x", padx=20, pady=(4, 0))

        # REPAIR
        p = page(t_('settings.tab_repair'))
        self._section(p, t_('settings.ad_and_credit_lines'))
        self._check(p, t_('settings.remove_ad_and_credit_lines_when'), self.remove_ads,
                    t_('settings.blocks_such_as_subtitles_by_www'))
        tk.Label(p, text=t_('settings.extra_patterns_one_per_line_plain'), font=FONTS["tiny"],
                 fg=C["text_dim"], bg=C["bg_card"], anchor="w").pack(fill="x", padx=20, pady=(8, 2))
        pat = tk.Text(p, height=6, font=FONTS["mono_sm"], bg=C["bg_input"], fg=C["text"],
                      insertbackground=C["text"], relief="flat", highlightbackground=C["border"],
                      highlightthickness=1)
        pat.pack(fill="x", padx=20)
        pat.insert("1.0", "\n".join(self._ad_extra))

        def save_patterns(_e=None):
            self._ad_extra = [l.strip() for l in pat.get("1.0", "end").splitlines() if l.strip()]
        pat.bind("<KeyRelease>", save_patterns)

        # FILES
        p = page(t_('settings.tab_files'))
        self._section(p, t_('settings.files'))
        for text in (t_('settings.settings_file_config_path', CONFIG_PATH=CONFIG_PATH), self._last_dir_display()):
            tk.Label(p, text=text, font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w",
                     wraplength=self.px(560), justify="left").pack(fill="x", padx=20, pady=2)

        # QUALITY (v0.10.2 · RS1, approved mock-up Q10: a fifth tab)
        p = page(t_('settings.tab_quality'))
        self._build_quality_settings(p)

        def close():
            save_patterns()
            save_config(self._settings_snapshot())
            dlg.destroy()
        dlg.protocol("WM_DELETE_WINDOW", close)
        self._flat_btn(dlg, t_('options.close'), close, primary=True, padx=20, pady=5).pack(side="bottom", pady=12)

    def _build_quality_settings(self, p):
        """Settings → Quality: the three profiles, their limits for the target language and where the numbers
        come from (BBC link, Netflix guides, or your own limits)."""
        C = COLORS
        self._section(p, t_('settings.quality_profile'))
        info = {}
        for key in ("streaming", "bbc", "custom"):
            rb = tk.Radiobutton(p, text=t_(f'quality.profile.{key}'), variable=self.quality_profile, value=key,
                                font=FONTS["small"], fg=C["text"], bg=C["bg_card"], selectcolor=C["bg_input"],
                                activebackground=C["bg_card"], activeforeground=C["text_bright"], anchor="w",
                                cursor="hand2", command=lambda: chosen())
            rb.pack(fill="x", padx=16, pady=(4, 0))
            lim = tk.Label(p, text="", font=FONTS["tiny"], fg=C["text"], bg=C["bg_card"], anchor="w",
                           justify="left", wraplength=self.px(540))
            lim.pack(fill="x", padx=40)
            src = tk.Label(p, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w",
                           justify="left", wraplength=self.px(540))
            src.pack(fill="x", padx=40)
            url = srt_quality.QUALITY_SOURCES[key][1]
            if url:
                self._link(p, t_('settings.quality_open_source'), lambda u=url: webbrowser.open(u)).pack(
                    anchor="w", padx=40)
            info[key] = (lim, src)
        prev = [self.quality_profile.get()]

        def chosen():
            """Mock-up 2: Custom starts from the profile chosen before (its limits for the target language)."""
            now = self.quality_profile.get()
            if now == "custom" and prev[0] != "custom":
                base_p = srt_quality.profile_for(prev[0], self.target_lang.get())
                self._quality_custom = {k: getattr(base_p, k) for k in srt_quality.CUSTOM_KEYS}
                for k, v in custom_vars.items():
                    v.set(str(self._quality_custom[k]))
            prev[0] = now
            refresh()
        self._section(p, t_('settings.quality_custom_limits'))
        grid = tk.Frame(p, bg=C["bg_card"])
        grid.pack(fill="x", padx=20)
        base = srt_quality.profile_for("custom", self.target_lang.get(), self._quality_custom)
        fields = (("cps", t_('settings.quality_cps'), 4, 40, 1), ("max_chars", t_('settings.quality_chars'), 10, 80, 1),
                  ("max_lines", t_('settings.quality_lines'), 1, 4, 1), ("min_ms", t_('settings.quality_min_ms'), 0, 3000, 50),
                  ("max_ms", t_('settings.quality_max_ms'), 0, 20000, 500))
        spins = []
        custom_vars = {}
        for r, (key, label, lo, hi, inc) in enumerate(fields):
            tk.Label(grid, text=label, font=FONTS["small"], fg=C["text_dim"], bg=C["bg_card"], anchor="w").grid(
                row=r, column=0, sticky="w", pady=2)
            var = tk.StringVar(value=str(getattr(base, key)))
            custom_vars[key] = var
            sp = tk.Spinbox(grid, from_=lo, to=hi, increment=inc, textvariable=var, width=7, font=FONTS["small"],
                            bg=C["bg_input"], fg=C["text"], buttonbackground=C["bg_mid"], relief="flat",
                            insertbackground=C["text"], highlightbackground=C["border"], highlightthickness=1)
            sp.grid(row=r, column=1, sticky="w", padx=(12, 0), pady=2)
            _no_wheel(sp)

            def changed(*_a, k=key, v=var, lo=lo, hi=hi):
                try:
                    x = srt_i18n.parse_number(v.get())
                except ValueError:
                    return
                self._quality_custom[k] = max(lo, min(hi, x))
                refresh()
            var.trace_add("write", changed)
            spins.append(sp)
        tk.Label(p, text=t_('settings.quality_used_by'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"],
                 anchor="w", justify="left", wraplength=self.px(560)).pack(fill="x", padx=20, pady=(10, 0))

        def refresh():
            tgt = self.target_lang.get()
            for key, (lim, src) in info.items():
                prof = srt_quality.profile_for(key, tgt, self._quality_custom)
                lim.configure(text=t_('settings.quality_limits_for', lang=lang_ui(tgt).split(' — ')[0],
                                      limits=srt_quality.profile_summary(prof)))
                src.configure(text=srt_quality.profile_source(prof).split(': http')[0])
            on = self.quality_profile.get() == "custom"
            for sp in spins:
                sp.configure(state="normal" if on else "disabled")
            if self.source_blocks:
                self._update_stats()
                self._fill_table()
        refresh()

    def _last_dir_display(self) -> str:
        d = self._last_output_dir
        return t_('last_dir_display.last_output_folder') + (d if d else t_('last_dir_display.none_yet'))

    def _mask_key(self, key: str) -> str:
        k = key.strip()
        if not k:
            return t_('mask_key.no_key_set_click_edit_to')
        if len(k) <= 8:
            return "•" * len(k)
        return k[:7] + " ••••••••••••••••••••• " + k[-4:]

    def _edit_key(self):
        dlg = self._dialog(t_('edit_key.edit_claude_api_key'), 460, 210)
        dlg.resizable(False, False)
        dlg.grab_set()
        tk.Label(dlg, text=t_('edit_key.update_claude_api_key'), font=FONTS["heading"], fg=COLORS["text_bright"],
                 bg=COLORS["bg_card"]).pack(pady=(18, 2))
        tk.Label(dlg, text=t_('edit_key.paste_your_key_stored_locally_sent'),
                 font=FONTS["tiny"], fg=COLORS["text_dim"], bg=COLORS["bg_card"]).pack()
        var = tk.StringVar(value=self._api_key)
        ent = tk.Entry(dlg, textvariable=var, show="•", font=FONTS["mono_sm"], bg=COLORS["bg_input"],
                       fg=COLORS["text"], insertbackground=COLORS["text"], relief="flat",
                       highlightbackground=COLORS["border"], highlightthickness=1, width=48)
        ent.pack(padx=20, pady=(10, 4), ipady=6)
        ent.focus_set()

        def toggle():
            ent.configure(show="" if ent.cget("show") else "•")
            sb2.configure(text=t_('toggle.hide') if not ent.cget("show") else t_('subtitles_tab.show'))
        sb2 = tk.Button(dlg, text=t_('subtitles_tab.show'), font=FONTS["tiny"], bg=COLORS["bg_input"], fg=COLORS["text_dim"],
                        relief="flat", cursor="hand2", command=toggle)
        sb2.pack()

        def save():
            self._api_key = var.get().strip()
            try:
                self.key_display.configure(text=self._mask_key(self._api_key))
            except Exception:
                pass
            save_config({"api_key": self._api_key})
            dlg.destroy()
            self._refresh_catalog(force=True)
        br = tk.Frame(dlg, bg=COLORS["bg_card"])
        br.pack(pady=(10, 0))
        self._flat_btn(br, t_('edit_key.save'), save, primary=True, padx=18).pack(side="left", padx=6)
        self._flat_btn(br, t_('auto_panel.cancel'), dlg.destroy, dim=True, padx=18).pack(side="left", padx=6)
        ent.bind("<Return>", lambda e: save())
        dlg.wait_window()

    # ── Help dialogs ─────────────────────────────────────────────────

    def _show_text_dialog(self, title, text, w=640, h=560):
        dlg = self._dialog(title, w, h)
        dlg.minsize(420, 320)
        txt = scrolledtext.ScrolledText(dlg, font=(MONO, 9), bg=COLORS["bg_dark"], fg=COLORS["text"],
                                        relief="flat", wrap="word", padx=18, pady=14, highlightthickness=0)
        txt.pack(fill="both", expand=True)
        txt.insert("1.0", text)
        txt.tag_configure("hdr", foreground=COLORS["accent"], font=(MONO, 9, "bold"))
        for m in re.finditer(r"^([^\W\d_][^\n]{3,})\n-{3,}", text, re.MULTILINE):     # UI1: Ç, Ã, Ñ… too
            if m.group(1) != m.group(1).upper():
                continue
            line_no = text[:m.start()].count("\n") + 1
            txt.tag_add("hdr", f"{line_no}.0", f"{line_no}.end")
        txt.configure(state="disabled")
        self._flat_btn(dlg, t_('options.close'), dlg.destroy, primary=True, padx=20, pady=5).pack(pady=(0, 14))

    def _show_help(self):
        self._show_text_dialog(t_('help.title', app_title=APP_TITLE), HELP_TEXT, 720, 680)

    def _show_engine_help(self):
        self._show_text_dialog(t_('toolbar.translation_engines'), ENGINE_HELP_TEXT, 640, 560)

    # ── v0.9.1: links, About (X5), updates (X11) ─────────────────────

    def _open_url(self, url: str) -> bool:
        if not url:
            return False
        try:
            return bool(webbrowser.open(url))
        except Exception as e:
            self._log(t_('open_url.could_not_open_url_e', url=url, e=e), "warn")
            return False

    def _copy_text(self, text: str, note: str = None) -> None:
        note = note or t_('copy_text.copied')
        try:
            self.clipboard_clear()
            self.clipboard_append(text)
            self.status_text.set(f"{note}: {text}")
        except tk.TclError:
            pass

    def _open_mail(self, address: str, note_label=None) -> bool:
        """mailto: opens the mail program. Without one (common on Windows) the address is copied instead."""
        try:
            ok = bool(webbrowser.open(f"mailto:{address}"))
        except Exception:
            ok = False
        if not ok:
            self._copy_text(address, t_('open_mail.email_address_copied'))
            if note_label is not None:
                note_label.configure(text=t_('open_mail.no_mail_program_found_address_was', address=address))
        return ok

    def _open_path_folder(self, path: Path):
        if Path(path).exists():
            self._open_folder(str(path))
            return
        folder = Path(path).parent
        try:
            if os.name == "nt":
                os.startfile(str(folder))
            else:
                open_in_file_manager(folder)
        except Exception as e:
            self._log(t_('open_path_folder.could_not_open_the_folder_e', e=e), "warn")

    def _url_label(self, parent, text, action, bg, font=None, copy_text=""):
        """A clickable link: accent colour, hand cursor, underlined on hover, right-click → Copy link."""
        font = font or FONTS["small"]
        lbl = tk.Label(parent, text=text, font=font, fg=COLORS["accent_soft"], bg=bg, cursor="hand2", anchor="w")
        lbl.bind("<Button-1>", lambda e: action())
        lbl.bind("<Enter>", lambda e: lbl.configure(font=font + ("underline",)))
        lbl.bind("<Leave>", lambda e: lbl.configure(font=font))
        if copy_text:
            menu = tk.Menu(lbl, tearoff=False, bg=COLORS["bg_input"], fg=COLORS["text"],
                           activebackground=COLORS["select"], activeforeground=COLORS["text_bright"])
            menu.add_command(label=t_('url_label.copy_link'), command=lambda: self._copy_text(copy_text))
            lbl.bind("<Button-3>", lambda e: menu.tk_popup(e.x_root, e.y_root))
        return lbl

    def _rich_text(self, parent, parts, bg, fg):
        """A read-only sentence that flows like normal text, with clickable words.
        parts: [(text, action or None, text for "Copy link")]."""
        t = tk.Text(parent, font=FONTS["small"], bg=bg, fg=fg, relief="flat", bd=0, highlightthickness=0,
                    wrap="word", height=1, padx=0, pady=0, cursor="arrow")
        link_font = FONTS["small"]
        for k, (text, action, copy) in enumerate(parts):
            if action is None:
                t.insert("end", text)
                continue
            tag = f"link{k}"
            t.insert("end", text, ("link", tag))
            t.tag_bind(tag, "<Button-1>", lambda e, a=action: a())
            t.tag_bind(tag, "<Enter>", lambda e, tg=tag: (t.configure(cursor="hand2"),
                                                          t.tag_configure(tg, underline=True)))
            t.tag_bind(tag, "<Leave>", lambda e, tg=tag: (t.configure(cursor="arrow"),
                                                          t.tag_configure(tg, underline=False)))
            if copy:
                menu = tk.Menu(t, tearoff=False, bg=COLORS["bg_input"], fg=COLORS["text"],
                               activebackground=COLORS["select"], activeforeground=COLORS["text_bright"])
                menu.add_command(label=t_('url_label.copy_link'), command=lambda c=copy: self._copy_text(c))
                t.tag_bind(tag, "<Button-3>", lambda e, m=menu: m.tk_popup(e.x_root, e.y_root))
        t.tag_configure("link", foreground=COLORS["accent_soft"], font=link_font)
        t.configure(state="disabled")

        def fit(_e=None):            # as many lines as the wrapped text needs
            try:
                n = int(t.count("1.0", "end", "displaylines")[0])
                if n != int(str(t.cget("height"))):
                    t.configure(height=max(1, n))
            except (tk.TclError, TypeError):
                pass
        t.bind("<Configure>", fit)
        return t

    def _open_logs_folder(self):
        d = logs_dir()
        try:
            d.mkdir(parents=True, exist_ok=True)
            if os.name == "nt":
                os.startfile(str(d))                         # noqa: S606 (a folder the app owns)
            else:
                open_in_file_manager(d)
        except Exception as e:
            self._log(t_('open_path_folder.could_not_open_the_folder_e', e=e), "warn")

    def _diagnostics(self) -> str:
        ff = None
        try:
            ff = self._ffmpeg()
        except Exception:
            pass
        paths = {"App": str(Path(program_path()) if IS_FROZEN else Path(__file__).resolve()),
                 "Settings file": str(CONFIG_PATH), "Logs": str(logs_dir()),
                 "FFmpeg": ff["ffmpeg"] if ff else "-", "Interface": srt_i18n.language()}
        return diagnostics_text(app_version_info(str(self.tk.call("info", "patchlevel"))), paths,
                                secrets=(self._api_key, os.environ.get("ANTHROPIC_API_KEY", "")))

    def _show_about(self):
        dlg0 = getattr(self, "_about_dlg", None)
        if dlg0 is not None and dlg0.winfo_exists():
            dlg0.lift()
            return
        C = COLORS
        bg = C["bg_card"]
        dlg = self._dialog(t_('toolbar.about_app_name', APP_NAME=APP_NAME), 600, 660)
        dlg.resizable(False, False)
        self._about_dlg = dlg
        body = tk.Frame(dlg, bg=bg)
        body.pack(fill="both", expand=True, padx=26, pady=(20, 0))

        head = tk.Frame(body, bg=bg)
        head.pack(fill="x")
        if 64 in self._icons:
            tk.Label(head, image=self._icons[64], bg=bg).pack(side="left", padx=(0, 16))
        names = tk.Frame(head, bg=bg)
        names.pack(side="left")
        tk.Label(names, text=APP_NAME, font=FONTS["title"], fg=C["text_bright"], bg=bg, anchor="w").pack(anchor="w")
        tk.Label(names, text=t_('about.version_p0', p0=APP_VERSION.lstrip('v')), font=FONTS["small"], fg=C["text_dim"], bg=bg,
                 anchor="w").pack(anchor="w")

        # labels and values in two columns, so they line up in any font
        grid = tk.Frame(body, bg=bg)
        grid.pack(fill="x", pady=(18, 0))
        note = tk.Label(body, text="", font=FONTS["tiny"], fg=C["warning"], bg=bg, anchor="w")
        repo_short = APP_REPO_URL.replace("https://", "")
        rows = [(t_('about.created_by'), tk.Label(grid, text=APP_AUTHORS, font=FONTS["small"], fg=C["text"], bg=bg,
                                        anchor="w")),
                (t_('about.contact'), self._url_label(grid, APP_CONTACT, lambda: self._open_mail(APP_CONTACT, note), bg,
                                            copy_text=APP_CONTACT)),
                (t_('about.github'), self._url_label(grid, repo_short, lambda: self._open_url(APP_REPO_URL), bg,
                                           copy_text=APP_REPO_URL)),
                (t_('about.reddit'), self._url_label(grid, "r/SRTStudio", lambda: self._open_url(APP_REDDIT), bg,
                                           copy_text=APP_REDDIT)),
                (t_('about.licence'), tk.Label(grid, text=APP_LICENCE, font=FONTS["small"], fg=C["text"], bg=bg, anchor="w"))]
        for r, (label, widget) in enumerate(rows):
            tk.Label(grid, text=label, font=FONTS["small"], fg=C["text_dim"], bg=bg, anchor="w").grid(
                row=r, column=0, sticky="w", padx=(0, 18), pady=1)
            widget.grid(row=r, column=1, sticky="w", pady=1)
        self._about_rows = [label for label, _ in rows]

        def sep():
            tk.Frame(body, bg=C["border"], height=1).pack(fill="x", pady=12)
        sep()
        tk.Label(body, text=APP_TAGLINE, font=FONTS["small"], fg=C["text"], bg=bg, anchor="w", justify="left",
                 wraplength=self.px(540)).pack(fill="x")
        sep()
        tk.Label(body, text=t_('about.what_it_does'), font=FONTS["small"] + ("bold",), fg=C["text_bright"], bg=bg,
                 anchor="w").pack(fill="x", pady=(0, 4))
        bl = tk.Frame(body, bg=bg)
        bl.pack(fill="x")
        bl.columnconfigure(1, weight=1)
        for r, text in enumerate(APP_FEATURES):
            tk.Label(bl, text="•", font=FONTS["small"], fg=C["accent_soft"], bg=bg).grid(row=r, column=0,
                                                                                       sticky="nw", padx=(4, 8))
            tk.Label(bl, text=text, font=FONTS["small"], fg=C["text"], bg=bg, anchor="w", justify="left",
                     wraplength=self.px(510)).grid(row=r, column=1, sticky="w", pady=1)
        self._rich_text(body, [(t_('about.the_version_history_is_in_changelog'), None, ""),
                               (t_('about.releases_page'), lambda: self._open_url(APP_REPO_URL + "/releases"),
                                APP_REPO_URL + "/releases"), (".", None, "")],
                        bg, C["text_dim"]).pack(fill="x", pady=(12, 0))
        sep()
        self._rich_text(body, [(t_('about.feedback_and_bug_reports_are_welcome'), None, ""),
                               ("email", lambda: self._open_mail(APP_CONTACT, note), APP_CONTACT), (t_('about.on'), None, ""),
                               ("r/SRTStudio", lambda: self._open_url(APP_REDDIT), APP_REDDIT),
                               (t_('about.or_as_a'), None, ""),
                               (t_('about.github_issue'), lambda: self._open_url(APP_REPO_URL + "/issues"),
                                APP_REPO_URL + "/issues"), (".", None, "")],
                        bg, C["text"]).pack(fill="x")
        note.pack(fill="x", pady=(6, 0))

        bottom = tk.Frame(dlg, bg=bg)
        bottom.pack(side="bottom", fill="x", padx=26, pady=(6, 18))
        self._flat_btn(bottom, t_('about.ok'), dlg.destroy, primary=True, padx=16, pady=5).pack(side="right")
        self._flat_btn(bottom, t_('about.check_for_updates'), lambda: self._check_for_updates(manual=True),
                       padx=12, pady=5).pack(side="right", padx=(0, 8))
        info = app_version_info(str(self.tk.call("info", "patchlevel")))
        vi = tk.Frame(dlg, bg=bg)
        vi.pack(side="bottom", fill="x", padx=26, pady=(10, 0))
        tk.Label(vi, text=info.split(" · ", 1)[1] if " · " in info else info, font=FONTS["tiny"],
                 fg=C["text_dim"], bg=bg).pack(side="left")
        cp = self._link(vi, t_('log_tab.copy'), lambda: self._copy_text(info, t_('about.version_info_copied')), bg=bg)
        cp.pack(side="left", padx=(8, 0))
        Tooltip(cp, t_('about.copy_the_version_details_e_g'))
        dg = self._link(vi, t_('af4.copy_diagnostics'), lambda: self._copy_text(self._diagnostics(),
                                                                                t_('af4.diagnostics_copied')), bg=bg)
        dg.pack(side="left", padx=(12, 0))
        Tooltip(dg, t_('af4.copy_diagnostics_tip'))
        dlg.bind("<Return>", lambda e: dlg.destroy())
        try:
            dlg.update()                 # lets the wrapped sentences find their height first
        except tk.TclError:
            return
        dlg.geometry(f"{self.px(600)}x{max(dlg.winfo_reqheight(), self.px(420))}")

    def _check_for_updates(self, manual: bool = True):
        if getattr(self, "_update_busy", False):
            return
        self._update_busy = True
        if manual:
            self.status_text.set(t_('check_for_updates.checking_for_updates'))

        def work():
            res = check_latest_release()
            self._post(lambda: self._update_result(res, manual))
        threading.Thread(target=work, daemon=True).start()

    # DOWNLOAD AND INSTALL AN UPDATE (v0.10.2 · AF3 / X3) ─────────────────────────────────────
    def _can_install_update(self) -> bool:
        return IS_FROZEN and os.name == "nt"

    def _install_update(self, version: str):
        """Download the release zip (.part, progress, Cancel), check its SHA-256, unpack it next to the running
        folder (never touched), then offer to start it: this window closes first (AF5 order)."""
        if not self._can_install_update():
            messagebox.showinfo(t_('af3.download_install'), t_('af3.from_source'), parent=self)
            return
        C = COLORS
        dlg = self._dialog(t_('af3.download_install'), 460, 140)
        lbl = tk.Label(dlg, text=t_('af3.downloading', version=version, pct=""), font=FONTS["small"], fg=C["text"],
                       bg=C["bg_card"])
        lbl.pack(pady=(20, 10))
        self._upd_cancel = False
        self._flat_btn(dlg, t_('auto_panel.cancel'), lambda: setattr(self, "_upd_cancel", True)).pack()
        running = Path(program_path()).parent
        work = logs_dir().parent / "cache" / "updates"
        ua = f"SRT-Studio/{APP_VERSION}"

        def prog(done, total):
            pct = f"{done * 100 // total} %" if total else f"{done // 1_000_000} MB"
            self._post(lambda: dlg.winfo_exists() and lbl.configure(text=t_('af3.downloading', version=version, pct=pct)))

        def work_():
            try:
                info = srt_update.release_info(ua)
                z = srt_update.download_zip(info, work, ua, progress=prog, cancel=lambda: self._upd_cancel)
                folder = srt_update.safe_unpack(z, srt_update.target_folder(info["version"], running))
                exe = srt_update.new_exe(folder)
                try:
                    z.unlink()
                except OSError:
                    pass
                self._post(lambda: self._update_installed(dlg, info["version"], folder, exe))
            except Exception as e:
                msg = str(e)
                self._post(lambda: (dlg.winfo_exists() and dlg.destroy(),
                                    messagebox.showerror(t_('af3.failed'), msg, parent=self)))
        threading.Thread(target=work_, daemon=True).start()

    def _update_installed(self, dlg, version, folder, exe):
        if dlg.winfo_exists():
            dlg.destroy()
        self._log(t_('af3.installed_title') + f": {folder}", "success")
        if messagebox.askyesno(t_('af3.installed_title'), t_('af3.installed', version=version, folder=str(folder)),
                               parent=self):
            self._start_other_copy([str(exe)], cwd=str(Path(exe).parent))

    def _start_other_copy(self, cmd: list, cwd: str):
        """AF5 order (update or Restart now): this window closes and releases the single-instance lock first,
        then the other copy starts, so it is never swallowed by this window."""
        self._on_close()
        try:
            subprocess.Popen(cmd, cwd=cwd, close_fds=True,
                             creationflags=getattr(subprocess, "CREATE_NEW_PROCESS_GROUP", 0))
        except OSError as e:
            print("start failed:", e)

    def _update_result(self, res: dict, manual: bool):
        self._update_busy = False
        if res["status"] != "error":
            self._last_update_check = datetime.now().strftime("%Y-%m-%d")
            save_config({"last_update_check": self._last_update_check})
        cur = APP_VERSION.lstrip("v")
        if res["status"] == "newer":
            self._log(t_('result.update_available_version_p0_p1', p0=res['version'], p1=res['url']), "accent")
            if manual or res["version"] != self._skipped_version:
                self._show_update_link(res["version"], res["url"])
        elif not manual:
            return
        if not manual:
            return
        C = COLORS
        if res["status"] == "newer":
            self.status_text.set(t_('result.version_p0_is_available', p0=res['version']))

            def skip():
                self._skipped_version = res["version"]
                save_config({"skipped_version": self._skipped_version})
                self._update_link.pack_forget()
            self._message_dialog(t_('about.check_for_updates'), t_('result.a_new_version_is_available'),
                                 [(t_('result.your_version'), cur, C["text"]), (t_('result.new_version'), res["version"], C["success"]),
                                  (t_('ensure_ffmpeg.download'), res["url"], C["text_dim"])],
                                 [(t_('result.skip_this_version'), skip, False), (t_('save_failed.close'), lambda: None, False),
                                  (t_('result.open_download_page'), lambda: self._open_url(res["url"]),
                                   not self._can_install_update())]
                                 + ([(t_('af3.download_install'), lambda: self._install_update(res["version"]), True)]
                                    if self._can_install_update() else []))
        elif res["status"] == "latest":
            self.status_text.set(t_('result.you_have_the_latest_version_cur', cur=cur))
            self._message_dialog(t_('about.check_for_updates'), t_('result.you_have_the_latest_version'),
                                 [(t_('result.your_version'), cur, C["text"]),
                                  (t_('result.latest_release'), res["version"], C["text_dim"])], [("OK", lambda: None, True)])
        elif res["status"] == "none":
            self.status_text.set(t_('result.no_release_published_on_github_yet'))
            self._message_dialog(t_('about.check_for_updates'), t_('result.no_release_published_yet'),
                                 [(t_('result.your_version'), cur, C["text"]),
                                  ("GitHub", t_('result.no_release_has_been_published_on'), C["text_dim"])],
                                 [(t_('result.open_releases_page'), lambda: self._open_url(res["url"]), False),
                                  ("OK", lambda: None, True)])
        else:
            self.status_text.set(t_('result.could_not_check_for_updates'))
            self._message_dialog(t_('about.check_for_updates'), t_('result.could_not_check_for_updates'),
                                 [(t_('result.reason'), res["error"] or t_('result.no_answer'), C["warning"]),
                                  (t_('failed.what_to_do'), t_('result.check_the_internet_connection_or_look'),
                                   C["text"])],
                                 [(t_('result.open_releases_page'), lambda: self._open_url(APP_REPO_URL + "/releases"), False),
                                  ("OK", lambda: None, True)])

    # ── Recent files ─────────────────────────────────────────────────

    def _fill_recent_menu(self):
        m = self._recent_menu
        m.delete(0, "end")
        self._recent = prune_recent(self._recent)
        if not self._recent:
            m.add_command(label=t_('fill_recent_menu.no_recent_files'), state="disabled")
            return
        for p in self._recent:
            m.add_command(label=middle_ellipsis(Path(p).name, 70), command=lambda path=p: self._load_source_file(path))
        m.add_separator()
        m.add_command(label=t_('fill_recent_menu.clear_list'), command=self._clear_recent)

    def _clear_recent(self):
        self._recent = []
        save_config({"recent_files": []})
        if not self.source_blocks:
            self._show_empty_state()

    # ── File handling ────────────────────────────────────────────────

    def _browse(self):
        path = filedialog.askopenfilename(title=t_('browse.open_a_subtitle_or_a_video'),
                                          filetypes=OPEN_ANY_FILETYPES)
        if path:
            self._load_source_file(path)

    def _ctx_action(self):
        if self.context_blocks:
            self._clear_context()
        else:
            path = filedialog.askopenfilename(title=t_('ctx_action.open_context_subtitle_same_film_another'),
                                              filetypes=OPEN_FILETYPES)
            if path:
                self._load_context_file(path)

    def _enable_file_drop(self):
        """v0.10.1 (AF2): files dropped anywhere on the window (WM_DROPFILES; no OLE, no tkinterdnd2)."""
        try:
            self.update_idletasks()
            self._file_drop = FileDrop(hwnd_of(self.winfo_id()))
            self._dnd_ok = self._file_drop.active
            if self._dnd_ok:
                self._drop_after = self.after(DROP_POLL_MS, self._poll_drops)
        except Exception as e:
            self._dnd_ok = False
            self._log(t_('enable_file_drop.drag_and_drop_could_not_be', e=e), "warn")
        self._update_drop_text()

    def _poll_drops(self):
        """v0.10.2 (DR1): every DROP_POLL_MS, outside the window procedure, take one waiting drop and open it (so the
        questions an open can ask never run inside WM_DROPFILES, and the procedure itself never calls tkinter)."""
        self._drop_after = None
        fd = self._file_drop
        if fd is None or not fd.active:
            return
        paths = fd.take()
        try:
            if paths:
                self._on_drop_paths_now(list(paths))
        finally:
            if self._file_drop is fd and fd.active:
                self._drop_after = self.after(DROP_POLL_MS, self._poll_drops)

    def _on_drop_paths_now(self, paths: list):
        """One file → open it (subtitle or video). Several files on Convert / Extract (Several files…) → the list."""
        if len(paths) > 1 and self._tab_index() == self.TAB_CONVERT:
            exts = set(convert_input_exts())
            self._cv_files = [p for p in paths if Path(p).suffix.lower() in exts]
            self._cv_rows = {}
            self._cv_set_mode("many")
            return
        self._on_drop(paths[0])

    def _on_drop(self, path: str):
        p = Path(path)
        if p.suffix.lower() in TEXT_FORMATS or p.suffix.lower() in PICTURE_EXTS or p.suffix.lower() in OPEN_VIDEO_EXTS:
            self._load_source_file(str(p))
        else:
            messagebox.showwarning(t_('drop.not_a_subtitle'), t_('drop.p0_is_not_a_subtitle_file', p0=p.name, p1=', '.join(TEXT_FORMATS)))

    def _read_doc(self, path: str, what: str, source: bool = False):
        """SubDoc or None (the reason has been shown). v0.10.1 (EN1): when the code page is not certain, only the
        SOURCE open asks (or reuses the choice made for the same bytes); other callers use the best reading."""
        doc = self._read_doc_plain(path, what)
        if doc is None or doc.enc_certain:
            return doc
        if not source:
            self._log(t_('read_doc.p0_letters_may_be_read_wrongly', p0=Path(path).name, p1=encoding_display(doc.encoding)), "warn")
            return doc
        enc = self._enc_choices.get(doc.raw_sha) or self._ask_encoding(path, doc)
        if not enc:
            self._log(t_('read_doc.p0_was_not_opened_how_its', p0=Path(path).name), "info")
            return None
        self._enc_choices.pop(doc.raw_sha, None)
        self._enc_choices[doc.raw_sha] = enc
        while len(self._enc_choices) > 200:                     # the newest 200 choices are kept
            self._enc_choices.pop(next(iter(self._enc_choices)))
        save_config({"encoding_choices": self._enc_choices})
        if enc != doc.encoding:
            try:
                doc2 = load_subtitle(path, fps=doc.fps, encoding=enc)
            except Exception as e:
                messagebox.showwarning(t_('read_doc.cannot_open'), f"{Path(path).name}\n\n{e}")
                return None
            doc2.raw_sha = doc.raw_sha
            doc = doc2
        doc.enc_chosen = True
        self._log(t_('read_doc.p0_read_as_p1_your_choice', p0=Path(path).name, p1=encoding_display(enc)), "info")
        return doc

    def _ask_encoding(self, path: str, doc) -> str:
        """The EN1 question (mock-up approved 2026-11-26): the readings that differ, with a line where they differ.
        Returns the chosen code page, or '' when the user closes the file."""
        C = COLORS
        rows = encoding_choices_differ(doc.enc_candidates)
        if len(rows) < 2:
            return doc.encoding
        dlg = self._dialog(t_('ask_encoding.check_how_the_letters_are_read'), 640, 200 + 92 * len(rows))
        choice = tk.StringVar(value=rows[0]["enc"])
        result = {"enc": ""}
        tk.Label(dlg, text=t_('ask_encoding.which_reading_looks_right'), font=FONTS["heading"], fg=C["text_bright"], bg=C["bg_card"],
                 anchor="w").pack(fill="x", padx=20, pady=(16, 4))
        tk.Label(dlg, text=t_('ask_encoding.p0_has_no_encoding_mark_and', p0=Path(path).name), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w",
                 justify="left", wraplength=self.px(590)).pack(fill="x", padx=20)
        for k, r in enumerate(rows):
            box = tk.Frame(dlg, bg=C["bg_input"], highlightbackground=C["accent"] if k == 0 else C["border"],
                           highlightthickness=1)
            box.pack(fill="x", padx=20, pady=(8, 0))
            top = tk.Frame(box, bg=C["bg_input"])
            top.pack(fill="x", padx=8, pady=(6, 2))
            tk.Radiobutton(top, text=r["label"], variable=choice, value=r["enc"], font=FONTS["small"],
                           fg=C["text_bright"], bg=C["bg_input"], selectcolor=C["bg_card"],
                           activebackground=C["bg_input"], activeforeground=C["text_bright"]).pack(side="left")
            words = t_('ask_encoding.p0_common_word_p1', p0=r['words'], p1='s' if r['words'] != 1 else '')
            fit = (t_('ask_encoding.best_fit_words', words=words) if k == 0 and r["words"] else words if r["words"] else t_('ask_encoding.fits_no_language_well'))
            tk.Label(top, text=fit, font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"]).pack(side="right")
            tk.Label(box, text=r.get("preview", ""), font=FONTS["mono"], fg=C["text"], bg=C["bg_card"], anchor="w",
                     padx=8, pady=4).pack(fill="x", padx=8, pady=(0, 8))
        tk.Label(dlg, text=t_('ask_encoding.the_choice_is_kept_for_this'), font=FONTS["tiny"], fg=C["text_dim"],
                 bg=C["bg_card"], anchor="e").pack(fill="x", padx=20, pady=(6, 0))
        br = tk.Frame(dlg, bg=C["bg_card"])
        br.pack(fill="x", padx=20, pady=12)
        br.columnconfigure(0, weight=1)
        self._flat_btn(br, t_('ask_encoding.use_this_reading'), lambda: (result.update(enc=choice.get()), dlg.destroy()),
                       primary=True, bg=C["accent"], padx=16, pady=5).grid(row=0, column=2, sticky="e")
        self._flat_btn(br, t_('ask_encoding.close_the_file'), dlg.destroy, padx=16, pady=5).grid(row=0, column=1, sticky="e",
                                                                                padx=(0, 8))
        self._enc_dlg = dlg
        dlg.grab_set()
        self.wait_window(dlg)
        self._enc_dlg = None
        return result["enc"]

    def _read_doc_plain(self, path: str, what: str):
        """SubDoc or None (the reason has been shown)."""
        try:
            try:
                doc = load_subtitle(path)
            except NeedsFrameRate as e:
                fps = simpledialog.askfloat(t_('convert_tab.frame_rate'), t_('read_doc_plain.e_frame_rate_of_the_video', e=e),
                                            initialvalue=DEFAULT_FPS, minvalue=10, maxvalue=120, parent=self)
                if not fps:
                    return None
                doc = load_subtitle(path, fps=fps)
        except SubtitleError as e:
            messagebox.showwarning(t_('read_doc.cannot_open'), f"{Path(path).name}\n\n{e}")
            return None
        except ImportError:
            messagebox.showwarning(t_('sync_analyse.package_missing'), t_('read_doc_plain.reading_this_format_needs_the_pysubs2'))
            return None
        except Exception as e:
            messagebox.showerror(t_('read_doc.cannot_open'), t_('read_doc_plain.could_not_read_what_e', what=what, e=e))
            return None
        if not doc.blocks:
            messagebox.showwarning(t_('read_doc_plain.no_subtitles_found'),
                                   t_('read_doc_plain.no_subtitle_blocks_were_found_in', what=what, p0=Path(path).name, p1=doc.encoding, p2=doc.label))
            self._log(t_('read_doc_plain.no_subtitle_blocks_found_in_p0', p0=Path(path).name, p1=doc.encoding), "warn")
            return None
        return doc

    def _confirm_names_switch(self) -> bool:
        """Before another subtitle replaces the current one: offer to save unsaved names.
        False = the user cancelled (keep the current file)."""
        terms = self._glossary_terms()
        if not terms or not self.input_path:
            return True
        sidecar = glossary_sidecar_path(self.input_path)
        try:
            saved = parse_glossary(sidecar.read_text(encoding="utf-8")) if sidecar.exists() else []
        except Exception:
            saved = []
        if not names_unsaved(terms, saved):
            return True
        ans = messagebox.askyesnocancel(
            t_('confirm_names_switch.names_list'),
            t_('confirm_names_switch.the_names_list_has_p0_name', p0=len(terms), p1=Path(self.input_path).name, p2=sidecar.name),
            parent=self)
        if ans is None:
            return False
        if ans:
            self._save_glossary_sidecar()
        return True

    def _load_source_file(self, path: str, display: str = None, origin: dict = None):
        """display/origin (S5): a track taken from a video, read from `path` (the extracted copy) but named as
        if it sat next to the video (`display`); origin = {"video", "track", "label"}."""
        if self.is_translating:
            messagebox.showwarning(t_('load_source_file.translation_running'), t_('load_source_file.wait_for_the_translation_to_finish'))
            return
        path = str(path).strip()
        if origin is None and Path(path).suffix.lower() in OPEN_VIDEO_EXTS:
            self._open_video(path, "source")
            return
        doc = self._read_doc(path, t_('load_source_file.the_file'), source=True)
        if not doc:
            return
        shown = display or path
        if not same_file(shown, self.input_path):
            if not self._confirm_names_switch() or not self._confirm_notes_switch():
                return
            self._load_notes_for(shown)                  # v0.10.2 (RS6): each file has its own notes
            self._cols_user = False              # v0.9.1 (X7): automatic column widths again for a new file
            self._set_names("")
            self._names_status.set("")
            if self._names_win is not None:
                self._names_win.title(t_('names_window.names_p0', p0=Path(shown).name))
            self.cost_ledger.clear()
        self.doc = doc
        self.source_blocks = doc.blocks
        self.translated_blocks, self._tr_lines, self._flags, self.qc_issues = [], {}, {}, []
        self._qsnap = None                       # v0.10.2: Undo of a quality fix belongs to one file
        self._repair_log = []
        self._repair_snapshot = None             # v0.10.1 (LY1): Undo of Fix all belongs to one file
        self.input_path = shown
        self._origin = origin
        self._enc_short = encoding_display(doc.encoding, getattr(doc, "enc_chosen", False))
        self._detected_code = detect_language(doc.blocks)
        self.problems = check_subtitle(doc, self._ad_extra, is_srt=doc.is_srt, parse_problems=doc.problems)
        sug = suggest_batch_size(doc.blocks)
        self.batch_size.set(sug)
        if self._detected_code:
            self._set_src_combo(self._detected_code)
        self._recent = push_recent(self._recent, origin["video"] if origin else path)
        save_config({"recent_files": self._recent})
        self._show_open_link(False)
        self._last_cost_lbl.configure(text="")
        self._update_file_info()
        self._sync_reset()
        n_cues = sum(1 for b in doc.blocks for l in b["text_lines"] if is_cue(l))
        what = origin["label"] if origin else Path(path).name
        self._log(t_('load_source_file.loaded_what_p0_p1_blocks_p2', what=what, p0=doc.label, p1=len(doc.blocks), p2=self._enc_short, n_cues=n_cues), "accent")
        lang = lang_ui(self._detected_code) if self._detected_code in _LANG_LABEL else \
            t_('load_source_file.not_detected_pick_it_in_translate')
        self._log(t_('load_source_file.detected_lang_auto_batch_sug', lang=lang, sug=sug), "info" if self._detected_code else "warn")
        if self.problems:
            self._log(t_('load_source_file.source_check_p0_problem_s_see', p0=len(self.problems)), "warn")
        try:                                               # v0.10.2 (RS1): reading speed of the source
            prof = self._qprofile(self._detected_code or self.source_lang.get())
            rep = srt_quality.check(to_quality_blocks(doc.blocks), prof)
            self._source_quality = rep
            self._log(t_('rs1.source_reading', text=reading_summary(rep, prof)), "info")
        except Exception as e:
            self._source_quality = None
            self._log(t_('rs1.check_failed', e=e), "warn")

        sidecar = glossary_sidecar_path(shown)
        if sidecar.exists():
            try:
                n = self._merge_glossary(parse_glossary(sidecar.read_text(encoding="utf-8")))
                self._names_status.set(t_('load_source_file.loaded_p0_n_new_names', p0=sidecar.name, n=n))
                self._log(t_('load_source_file.names_file_p0_n_new_names', p0=sidecar.name, n=n), "info")
            except Exception as e:
                self._log(t_('load_source_file.could_not_read_p0_e', p0=sidecar.name, e=e), "warn")
        elif not self._glossary_terms():
            restored = parse_glossary(saved_names_for(self._saved_glossary, shown))
            if restored:
                self._merge_glossary(restored)
                self._names_status.set(t_('load_source_file.restored_p0_names_from_the_last', p0=len(restored)))
                self._log(t_('load_source_file.names_p0_restored_from_the_last', p0=len(restored)), "info")
        self._filter.set("all")
        self._show_table()
        self._fill_table()
        # v0.10.1 (LY1): opening a file keeps the service tab you are on (someone who syncs stays on Sync)
        self._place_table()
        self._refresh_cost()
        self.status_text.set(t_('load_source_file.check_the_estimate_then_press_start'))

    def _update_file_label(self):
        if not self.input_path:
            return
        name = Path(self.input_path).name
        try:
            import tkinter.font as tkfont
            f = tkfont.Font(font=self.file_label.cget("font"))
            avail = max(80, self.file_label.winfo_width() - 24)
            n = len(name)
            while n > 12 and f.measure(middle_ellipsis(name, n)) > avail:
                n -= 2
            self.file_label.configure(text=middle_ellipsis(name, n))
        except Exception:
            self.file_label.configure(text=middle_ellipsis(name, 48))

    def _update_file_info(self):
        C = COLORS
        if not self.source_blocks:
            return
        if self._tab_index() == self.TAB_CONVERT:     # v0.10.1 (CV1): the preview follows the loaded file
            self.after_idle(self._cv_refresh)
        self.file_label.configure(fg=C["text_bright"])
        origin = getattr(self, "_origin", None)
        self._file_tip.text = (t_('file_info.p0_read_from_the_video_the', p0=origin['label']) if origin else
                               t_('file_info.p0_click_to_open_another_subtitle', p0=self.input_path))
        self._update_file_label()
        for w in self._chips.winfo_children():
            w.destroy()
        lang = lang_ui(self._detected_code) if self._detected_code in _LANG_LABEL else None
        chips = [(self.doc.label, ""), (self._enc_short, ""), (t_('chips.n_blocks', n=len(self.source_blocks)), ""),
                 (lang.split(" — ")[0] if lang else t_('chips.language_unknown'), "" if lang else "warn")]
        if origin:
            chips.insert(0, (t_('file_info.from_p0_track_p1', p0=Path(origin['video']).suffix.lstrip('.').upper(), p1=origin['track']['n']),
                             "ok"))
        qs = getattr(self, "_qscore", None)                 # v0.10.2 (QS1): only after a check has run
        if qs and qs.get("file") == self.input_path:
            chips.append((srt_quality.score_text(qs["score"]), "ok" if qs["score"] >= 75 else "warn"))
        self._chip_widgets = [self._chip(self._chips, text, kind) for text, kind in chips]
        if qs and qs.get("file") == self.input_path:
            w = self._chip_widgets[-1]
            w.configure(cursor="hand2")
            w.bind("<Button-1>", lambda e: self._show_quality())
            Tooltip(w, t_('qs1.chip_tip_translation' if qs.get("kind") == "translation" else 'qs1.chip_tip_source'))
        self._chip_texts = [text for text, _ in chips]        # in the order shown
        self._chips_width = None
        self._flow_chips()
        self._hint.pack_forget()
        self._show_left_state(True)                       # v0.10.1 (LY1)
        self._update_sync_row()
        self._update_repair_row()
        self._update_stats()
        self._update_linked()
        self._update_translation_row()
        self._update_target_track_note()                 # v0.10.2 (UX1)
        self._update_output_line()

    def _update_repair_row(self):
        C = COLORS
        if self._repair_log:
            self._repair_chip.configure(text=t_('overview.repaired'), fg=C["chip_ok_fg"], bg=C["chip_ok_bg"],
                                        highlightbackground=C["chip_ok_bd"])
            self._repair_note.configure(text=t_('repair_row.p0_change_s', p0=len(self._repair_log)))
            self._repair_link.configure(text=t_('left.fix'))
        elif self.problems:
            kinds = {}
            for p in self.problems:
                kinds[p["kind"]] = kinds.get(p["kind"], 0) + 1
            top = ", ".join(f"{n} {k.replace('_', ' ')}" for k, n in list(kinds.items())[:2])
            self._repair_chip.configure(text=t_('overview.p0_found', p0=len(self.problems)), fg=C["warning"], bg=C["chip_warn_bg"],
                                        highlightbackground=C["chip_warn_bd"])
            self._repair_note.configure(text="")
            self._repair_tip_text = top
            self._repair_link.configure(text=t_('left.fix'))
        else:
            self._repair_chip.configure(text=t_('overview.no_problems'), fg=C["chip_ok_fg"], bg=C["chip_ok_bg"],
                                        highlightbackground=C["chip_ok_bd"])
            self._repair_note.configure(text="")
            self._repair_link.configure(text=t_('left.fix'))
        self._update_overview()
        self._update_fix_tab()

    def _load_context_file(self, path: str):
        doc = self._read_doc(path, t_('load_context_file.the_context_file'))
        if not doc:
            return
        for b in doc.blocks:
            b["_ms"] = timestamp_ms(b["timestamp"])
        self.context_blocks = doc.blocks
        self.context_path = path
        self._ctx_label.configure(text=middle_ellipsis(f"{Path(path).name}", 40) + f"  ({len(doc.blocks):,})",
                                  fg=COLORS["success"])
        self._ctx_link.configure(text="✕")
        self._log(t_('load_context_file.context_p0_p1_p2_blocks', p0=Path(path).name, p1=doc.label, p2=len(doc.blocks)), "info")
        self._refresh_cost()

    def _clear_context(self):
        self.context_blocks = []
        self.context_path = ""
        self._ctx_label.configure(text=t_('left.none'), fg=COLORS["text_dim"])
        self._ctx_link.configure(text=t_('left.add'))
        self._refresh_cost()

    # ── Repair (R1) ──────────────────────────────────────────────────

    def _show_repair(self):
        if not self.source_blocks or (not self.problems and not self._repair_log):
            return
        C = COLORS
        dlg = self._dialog(t_('repair.source_check'), 760, 480)
        dlg.minsize(self.px(560), self.px(360))
        head = (t_('repair.the_subtitle_file_has_these_problems') if self.problems and not self._repair_log else
                t_('repair.repair_done_what_was_changed'))
        tk.Label(dlg, text=head, font=FONTS["small"], fg=C["text"], bg=C["bg_card"], anchor="w", justify="left",
                 wraplength=self.px(720)).pack(fill="x", padx=20, pady=(16, 8))
        frame = tk.Frame(dlg, bg=C["bg_card"])
        frame.pack(fill="both", expand=True, padx=20)
        if self._repair_log:
            txt = scrolledtext.ScrolledText(frame, font=FONTS["mono_sm"], bg=C["bg_input"], fg=C["text"],
                                            relief="flat", height=10, highlightthickness=0)
            txt.pack(fill="both", expand=True)
            txt.insert("1.0", "\n".join(self._repair_log))
            txt.configure(state="disabled")
        else:
            tv = ttk.Treeview(frame, columns=("block", "kind", "detail"), show="headings", style="Subs.Treeview")
            for c, w, t in (("block", 70, t_('repair.block')), ("kind", 230, t_('fix_tab.problem')), ("detail", 420, t_('fix_tab.detail'))):
                tv.heading(c, text=t)
                tv.column(c, width=self.px(w), stretch=c == "detail")
            sb = ttk.Scrollbar(frame, orient="vertical", command=tv.yview, style="D.Vertical.TScrollbar")
            tv.configure(yscrollcommand=sb.set)
            sb.pack(side="right", fill="y")
            tv.pack(fill="both", expand=True)
            for p in self.problems:
                blk = self.source_blocks[p["block"]]["id"] if p.get("block") is not None else "–"
                tv.insert("", "end", values=(blk, PROBLEM_LABELS.get(p["kind"], p["kind"]), p["detail"]))
        opts = tk.Frame(dlg, bg=C["bg_card"])
        opts.pack(fill="x", pady=(6, 0))
        if not self._repair_log:
            self._check(opts, t_('fix_tab.remove_ad_and_credit_lines_they'), self.remove_ads)
        br = tk.Frame(dlg, bg=C["bg_card"])
        br.pack(fill="x", padx=20, pady=12)
        if self._repair_log:
            self._flat_btn(br, t_('overview.save_repaired_copy'), lambda: (dlg.destroy(), self._save_repaired_copy()),
                           padx=14, pady=5).pack(side="left")
            self._flat_btn(br, t_('folder_report.close'), dlg.destroy, primary=True, padx=18, pady=5).pack(side="right")
        else:
            self._flat_btn(br, t_('repair.repair'), lambda: (dlg.destroy(), self._repair_now()), primary=True,
                           padx=18, pady=5).pack(side="right")
            self._flat_btn(br, t_('repair.ignore'), dlg.destroy, dim=True, padx=18, pady=5).pack(side="right", padx=(0, 6))

    def _repair_now(self):
        doc = self.doc
        if doc is None or self.is_translating:
            return
        import copy
        self._drop_quality_undo()                       # v0.10.2
        self._repair_snapshot = (copy.deepcopy(self.source_blocks), list(self.problems), set(doc.removed_events),
                                 len(doc.time_maps))
        fixed, log, removed = repair_blocks(self.source_blocks, self.problems, self.remove_ads.get(), doc.is_srt)
        if not doc.is_srt:
            doc.removed_events |= {self.source_blocks[i]["_ev"] for i in removed if "_ev" in self.source_blocks[i]}
        self.source_blocks = fixed
        doc.blocks = fixed
        self._repair_log = log or [t_('repair_now.nothing_needed_changing')]
        self.problems = []
        for line in log:
            self._log(t_('repair_now.repair_line', line=line), "info")
        self._log(t_('repair_now.repair_done_p0_change_s_the', p0=len(log)), "success")
        self._update_file_info()
        self._fill_table()
        self._refresh_cost()

    def _save_repaired_copy(self):
        doc = self.doc
        src = Path(self.input_path)
        out = filedialog.asksaveasfilename(title=t_('save_repaired_copy.save_repaired_subtitle'), initialfile=src.name,
                                           initialdir=str(src.parent), defaultextension=src.suffix,
                                           filetypes=OPEN_FILETYPES)
        if not out:
            return
        try:
            if same_file(out, self.input_path):
                bak = write_backup(src)
                self._log(t_('save_track_as.backup_written_p0', p0=bak.name), "info")
            text = render_subtitle(doc, self.source_blocks, "same")
            enc, note = output_encoding_for(self.output_enc.get(), doc.encoding, text, doc.is_srt)
            write_subtitle_text(text, out, enc)
            if note:
                self._log(note, "warn")
            self._log(t_('save_repaired_copy.repaired_copy_saved_out', out=out), "success")
            self.status_text.set(t_('save_repaired_copy.repaired_copy_saved_p0', p0=Path(out).name))
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), t_('save_track_as.could_not_save_out_e', out=out, e=e))

    # ── Translation ──────────────────────────────────────────────────

    def _resolve_output_path(self):
        default_name = self._output_name()
        ext = Path(default_name).suffix
        if self.same_folder.get():
            return str(Path(self.input_path).parent / default_name)
        output = filedialog.asksaveasfilename(
            title=t_('resolve_output_path.save_translated_file_as'), defaultextension=ext, initialfile=default_name,
            initialdir=self._last_output_dir or str(Path(self.input_path).parent),
            filetypes=[(f"{ext.lstrip('.').upper()} files", f"*{ext}"), (t_('tables.all_files'), "*.*")])
        if not output:
            return None
        self._last_output_dir = str(Path(output).parent)
        return output

    def _start(self, sample: bool):
        if self.is_translating:
            return
        if not self.source_blocks:
            messagebox.showwarning(t_('start.no_file'), t_('start.please_open_a_subtitle_first'))
            return
        engine = self.engine.get()
        if engine == "claude":
            if not self._api_key.strip():
                messagebox.showwarning(t_('auto_detect_names.api_key'), t_('start.no_claude_api_key_set_open'))
                return
            if _try_import("anthropic") is None:
                if ensure_dependencies(self):
                    return
        elif _try_import("requests") is None:
            if ensure_dependencies(self):
                return

        offset = 0
        if sample:
            self.output_path = ""
            offset = pick_sample(self.source_blocks, SAMPLE_BLOCKS, self.sample_from.get())
            blocks = self.source_blocks[offset:offset + SAMPLE_BLOCKS]
        else:
            output = self._resolve_output_path()
            if not output:
                return
            self.output_path = output
            blocks = self.source_blocks

        self.is_translating = True
        self.cancel_flag = False
        self.translated_blocks, self.qc_issues = [], []
        self._tr_lines, self._flags = {}, {}
        self._fill_table()
        self.progress_var.set(0)
        self._show_progress(True)
        self._show_open_link(False)
        self.start_btn.configure(state="disabled")
        self.sample_btn.configure(state="disabled")
        self._set_cancel_state(True)
        self.status_text.set(t_('start.translating'))
        self._job_start("translate", self.TAB_TRANSLATE, determinate=True)     # v0.10.1 (PG1)

        bsize = self._int(self.batch_size, 25, 5, 60)
        model_lbl = self.catalog.model(self.claude_model.get())["display_name"] if engine == "claude" else "MyMemory"
        glossary = self._glossary_terms()
        self._log("═" * 50, "info")
        where = (t_('start.blocks_p0_p1_from_the_p2', p0=offset + 1, p1=offset + len(blocks), p2=t_('action_card.from_the_start') if self.sample_from.get() == "start"
                     else t_('action_card.from_the_middle')) if sample else "")
        self._log(t_('start.run_line', what=t_('start.sample_run') + where if sample else t_('start.starting'),
                     src=lang_ui(self.source_lang.get()), tgt=lang_ui(self.target_lang.get())), "accent")
        self._log(t_('start.engine_model_lbl', model_lbl=model_lbl), "info")
        self._log(t_('start.blocks_p0_batch_bsize_workers_p1', p0=len(blocks), bsize=bsize, p1=self._int(self.workers, 5, 1, 8), p2='translate' if self.translate_cues.get() else 'keep'), "info")
        self._log(t_('start.context_p0_names_p1', p0=Path(self.context_path).name if self.context_blocks and engine == 'claude' else 'none', p1=len(glossary)), "info")
        if not sample:
            self._log(t_('start.output_p0', p0=self.output_path), "info")
        self._log("═" * 50, "info")
        notice_text = notice_text_for(self.target_lang.get(), model_lbl, self.notice_text.get())   # X2: "(MyMemory)"
        # Snapshot every setting on the main thread: Tk variables must not be read from the worker
        run = {
            "engine": engine, "model_id": self.claude_model.get(), "bsize": bsize,
            "n_workers": self._int(self.workers, 5, 1, 8) if engine == "claude" else 1,
            "cues": self.translate_cues.get(),
            "src_code": self.source_lang.get(), "tgt_code": self.target_lang.get(),
            "api_key": self._api_key.strip(), "output_path": self.output_path,
            "ctx": self.context_blocks if engine == "claude" else [],
            "budget": self._qprofile(self.target_lang.get()), "notes": self._notes_text(),   # v0.10.2 RS2/RS6
            "run_log": (self.run_log_on.get(), self.run_log_copy.get()),                      # v0.10.2 AF4
            "file": self.input_path, "offset": offset, "doc": self.doc,
            "estimate": self._run_estimate(blocks, sample, bsize, glossary) if engine == "claude" else None,
            "output_format": self.output_format.get(), "output_encoding": self.output_enc.get(),
            "notice": self.notice_on.get() and not sample, "notice_text": notice_text,
            "notice_secs": self._int(self.notice_secs, 4, 2, 10), "notice_custom": self.notice_text.get(),
            "rtl": (self.rtl_method.get() if self.rtl_on.get() and self.target_lang.get() in RTL_LANGS
                    else "off"),                                                   # v0.10.1 (RT1)
        }
        self._drop_quality_undo()                       # v0.10.2: a new run makes the quality Undo and score stale
        threading.Thread(target=self._worker, args=(blocks, sample, glossary, run), daemon=True).start()

    def _run_estimate(self, blocks, sample, bsize, glossary) -> dict:
        """The estimate to compare with the real cost: the exact one shown for the whole
        file if there is one, otherwise an approximate estimate of exactly these blocks."""
        if not sample and self._last_est.get("method") == "exact":
            return self._last_est
        try:
            return estimate_cost(blocks, self.claude_model.get(), self.catalog, ctx_blocks=self.context_blocks,
                                 glossary=glossary, batch_size=bsize, translate_cues=self.translate_cues.get(),
                                 target_code=self.target_lang.get(),
                                 src_label=_LANG_LABEL.get(self.source_lang.get(), self.source_lang.get()),
                                 tgt_label=_LANG_LABEL.get(self.target_lang.get(), self.target_lang.get()),
                                 budget=self._qprofile(self.target_lang.get()), notes=self._notes_text())
        except Exception:
            return {}

    def _worker(self, blocks: list, sample: bool, glossary: list, run: dict):
        total     = len(blocks)
        engine    = run["engine"]
        src_code, tgt_code = run["src_code"], run["tgt_code"]
        src       = _LANG_LABEL.get(src_code, src_code)
        tgt       = _LANG_LABEL.get(tgt_code, tgt_code)
        model_id  = run["model_id"]
        model     = self.catalog.model(model_id)
        price     = self.catalog.price(model_id)
        bsize     = run["bsize"]
        n_workers = run["n_workers"]
        cues      = run["cues"]
        ctx       = run["ctx"]
        doc       = run["doc"]
        output_path = run["output_path"]
        usage     = UsageTotals()
        errors    = []
        err_objs  = []                     # v0.9.1 (X1): the exceptions behind `errors`
        fatal     = []                     # the first error that retrying cannot fix
        abort     = threading.Event()      # set by a fatal error: the other batches stop
        client    = None
        if engine == "claude":
            client = _anthropic().Anthropic(api_key=run["api_key"], max_retries=3, timeout=180)

        rl = None                                                       # v0.10.2 (AF4): the run log
        if (run.get("run_log") or (False, False))[0]:
            rl = RunLog("sample" if sample else "translate", run.get("file") or "")
            prof = run.get("budget")
            rl.event("start", app=APP_VERSION, engine=engine, model=model_id if engine == "claude" else "",
                     source=src_code, target=tgt_code, blocks=total, batch=bsize, workers=n_workers,
                     cues="translate" if cues else "keep", profile=getattr(prof, "name", ""),
                     context_file="yes" if ctx else "no", names=len(glossary),
                     notes="yes" if run.get("notes") else "no", file=Path(run.get("file") or "").name)
        batches   = [blocks[i:i + bsize] for i in range(0, total, bsize)]
        n_batches = len(batches)
        results   = [None] * n_batches
        done_cnt  = [0]
        lock      = threading.Lock()

        def ctx_for(batch, idx):
            if not ctx:
                return ""
            s = min(timestamp_ms(b["timestamp"])[0] for b in batch)
            e = max(timestamp_ms(b["timestamp"])[1] for b in batch)
            return context_window_text(ctx, s, e, idx / n_batches, (idx + 1) / n_batches)

        refused_src = set()                # v0.10.2 (RS6): RF1 blocks are never context
        opts = {"budget": run.get("budget"), "notes": run.get("notes", "")}

        def translate(batch, idx, attempt=0):
            if engine == "claude":
                lo = idx * bsize
                win = None
                if attempt == 0:           # decision 32: a resend after a bad reply goes without the window
                    win = (context_lines(blocks, lo - CONTEXT_BEFORE, lo, cues, refused_src),
                           context_lines(blocks, lo + len(batch), lo + len(batch) + CONTEXT_AFTER, cues, refused_src))
                res = claude_translate_batch(client, batch, src, tgt, model, glossary,
                                             ctx_for(batch, idx), cues, usage, opts={**opts, "window": win})
                refused_src.update(lo + k for k, b in enumerate(res) if b.get("_refused"))
                return res
            return [{**b, "text_lines": translate_free(b["text_lines"], src_code, tgt_code, cues)}
                    for b in batch]

        def keep_original(batch):
            return [{**b, "text_lines": b["text_lines"][:], "_untranslated": bool(b["text_lines"])} for b in batch]

        def do_batch(idx, batch):
            if self.cancel_flag or abort.is_set():
                return idx, keep_original(batch)
            for attempt in range(3):
                if self.cancel_flag or abort.is_set():
                    return idx, keep_original(batch)
                try:
                    res = translate(batch, idx, attempt)
                    if rl:
                        rl.event("batch", n=idx + 1, of=n_batches, blocks=len(batch), attempt=attempt + 1,
                                 missing=sum(1 for b in res if b.get("_untranslated")),
                                 refused=sum(1 for b in res if b.get("_refused")),
                                 resplit=sum(1 for b in res if b.get("_resplit")))
                    return idx, res
                except Exception as e:
                    is_fatal = _is_fatal(e)
                    if rl:
                        rl.event("batch_error", n=idx + 1, attempt=attempt + 1, error=type(e).__name__,
                                 status=getattr(e, "status_code", None), fatal="yes" if is_fatal else "no")
                    if attempt < 2 and not is_fatal:
                        wait = 2 ** (attempt + 1)
                        self._log(t_('do_batch.batch_p0_attempt_p1_failed_p2', p0=idx + 1, p1=attempt + 1, p2=_err(e), wait=wait), "warn")
                        time.sleep(wait)
                    else:
                        with lock:
                            errors.append(t_('worker.batch_p0_p1', p0=idx + 1, p1=_err(e)))
                            err_objs.append(e)
                            if is_fatal and not fatal:
                                fatal.append(e)
                                abort.set()
                        self._log(t_('do_batch.batch_p0_failed_p1', p0=idx + 1, p1=_err(e))
                                  + (t_('do_batch.stopping_the_run') if is_fatal else t_('do_batch.keeping_originals')), "error")
                        return idx, keep_original(batch)
            return idx, keep_original(batch)

        def progress(n_done, bidx, bres):
            pct = n_done / total * 100
            first = run["offset"] + bidx * bsize
            part = {first + k: list(b["text_lines"]) for k, b in enumerate(bres)}

            def ui():
                self.progress_var.set(pct)
                self._job_progress("translate", pct)          # v0.10.1 (PG1)
                if hasattr(self, "_tr_row_label"):           # v0.10.1 (LY1): STATUS › Translation during a run
                    self._tr_row_label.configure(text=t_('ui.translating_pct_0f', pct=pct), fg=COLORS["accent"])
                self.status_text.set(t_('ui.translating_batch_p0_of_n_batches', p0=done_cnt[0], n_batches=n_batches, n_done=n_done, total=total))
                self.pct_label.configure(text=f"{pct:.0f}%")
                first_tr = not self._tr_lines
                self._tr_lines.update(part)
                if first_tr:
                    self._layout_columns()       # v0.9.1 (X7): the first translations arrived
                for i, lines in part.items():
                    if self.tree.exists(str(i)):
                        vals = list(self.tree.item(str(i), "values"))
                        vals[3] = " / ".join(l for l in lines if l.strip())
                        self.tree.item(str(i), values=vals)
                cost = usage.cost(price) if engine == "claude" else None
                if cost is not None:
                    self._last_cost_lbl.configure(text=t_('ui.cost_so_far_p0', p0=format_usd(cost)))
            self._post(ui)

        pool = concurrent.futures.ThreadPoolExecutor(max_workers=n_workers)
        futs = {pool.submit(do_batch, i, b): i for i, b in enumerate(batches)}
        blocks_done = 0
        try:
            for fut in concurrent.futures.as_completed(futs):
                if self.cancel_flag or abort.is_set():
                    break
                bidx, bres = fut.result()
                results[bidx] = bres
                with lock:
                    done_cnt[0] += 1
                    blocks_done += len(bres)
                if any(b.get("_untranslated") for b in bres):
                    continue                     # v0.9.1: a failed batch is not shown as done
                progress(blocks_done, bidx, bres)
                self._log(t_('worker.batch_p0_3d_n_batches_p1', p0=bidx + 1, n_batches=n_batches, p1=len(bres)), "info")
        finally:
            pool.shutdown(wait=not (self.cancel_flag or abort.is_set()), cancel_futures=True)

        result = {"engine": engine, "sample": sample, "file": run["file"], "model_id": model_id,
                  "model_name": model.get("display_name", model_id), "usage": usage, "price": price,
                  "estimate": run.get("estimate"), "total": total, "ok": False, "cancelled": False,
                  "saved_path": "", "save_error": "", "flagged": 0, "verified": None, "errors": errors,
                  "offset": run["offset"], "translated": 0, "kept": [], "failed": ""}

        def fail(info: dict):
            """v0.9.1 (X1): stop without writing a file or adding the notice."""
            result.update(failed=info["reason"], fail_kind=info["kind"], fail_short=info["short"],
                          fail_advice=info["advice"])
            self._log(t_('fail.translation_failed_p0_p1', p0=info['reason'], p1=info['advice']), "error")
            self._log(t_('fail.nothing_was_saved') + (t_('fail.no_file_written_no_ai_notice') if not sample else "."),
                      "error")
            finish()

        def finish():
            result["cost"] = usage.cost(price) if engine == "claude" else None
            if rl:
                status = ("cancelled" if result.get("cancelled") else "failed" if result.get("failed")
                          else "save_error" if result.get("save_error") else "ok")
                rl.event("end", status=status, reason=result.get("fail_kind"), translated=result.get("translated"),
                         kept=len(result.get("kept") or []), refused=len(result.get("refused") or []),
                         flagged=result.get("flagged"), calls=usage.calls, input=usage.input,
                         output=usage.output, cost=(f"{result['cost']:.4f}" if result.get("cost") is not None
                                                    else None),
                         saved=Path(result.get("saved_path") or "").name)
                if (run.get("run_log") or (False, False))[1] and result.get("saved_path"):
                    rl.copy_next_to(result["saved_path"])
            if engine == "claude":
                self._log(t_('finish.actual_cost_p0', p0=usage.summary(price)), "accent")
                line = estimate_vs_actual(run.get("estimate") or {}, usage, result["cost"])
                if line:
                    self._log(line, "info")
            self._post(lambda: self._done(result))

        if self.cancel_flag:
            self._log(t_('worker.translation_cancelled'), "warn")
            result["cancelled"] = True
            finish()
            return
        if fatal:
            fail(failure_info(fatal[0], engine))
            return

        out_blocks = [blk for br in results if br is not None for blk in br]
        if len(out_blocks) != total:
            self._log(t_('worker.internal_error_p0_of_total_blocks', p0=len(out_blocks), total=total), "error")
            finish()
            return

        # ── Quality control + repair pass ─────────────────────────────
        issues = qc_report(blocks, out_blocks, glossary, cues, tgt_code)
        retry_idx = sorted({i for i, kind, _ in issues                  # v0.10.1 (RF1): a refused block is not resent
                            if kind in ("untranslated", "unchanged", "empty_line", "placeholder", "name", "number",
                                        "wrong_script")                 # v0.10.2 (QC9); QC10 is never resent
                            and not out_blocks[i].get("_refused")})
        if retry_idx and engine == "claude" and client is not None:
            self._log(t_('worker.quality_control_p0_block_s_need', p0=len(retry_idx)), "accent")
            self._post(lambda: self.status_text.set(t_('worker.quality_control_retranslating_p0_block_s', p0=len(retry_idx))))
            for k in range(0, len(retry_idx), 8):
                chunk = retry_idx[k:k + 8]
                sub = [{kk: v for kk, v in blocks[i].items()} for i in chunk]
                try:
                    fixed = claude_translate_batch(client, sub, src, tgt, model, glossary, "", cues, usage,
                                                   opts=opts)        # RS6: the QC pass goes without a window
                    for i, fb in zip(chunk, fixed):
                        if fb.get("_refused"):                    # RF1: refused in the QC pass → keep the first try
                            continue
                        out_blocks[i] = fb
                except Exception as e:
                    self._log(t_('worker.qc_retry_failed_for_blocks_p0', p0=chunk[0] + 1, p1=chunk[-1] + 1, p2=_err(e)), "warn")
            issues = qc_report(blocks, out_blocks, glossary, cues, tgt_code)

        if rl:
            kinds = collections.Counter(k for _i, k, _d in issues)
            rl.event("qc", retried=len(retry_idx), **{k: v for k, v in sorted(kinds.items())})
        # ── v0.9.1 (X1): count what really changed; nothing at all → failed, no file ──
        translatable = [i for i, b in enumerate(blocks)
                        if any(not is_passthrough(l, cues) for l in b["text_lines"])]
        changed = [i for i in translatable if out_blocks[i]["text_lines"] != blocks[i]["text_lines"]]
        kept_idx = [i for i in translatable
                    if out_blocks[i].get("_untranslated") and out_blocks[i]["text_lines"] == blocks[i]["text_lines"]]
        result["translated"] = len(changed)
        result["kept"] = [blocks[i]["id"] for i in kept_idx]
        refused_idx = [i for i in translatable if out_blocks[i].get("_refused")]      # v0.10.1 (RF1)
        result["refused"] = [refused_row(blocks[i]) for i in refused_idx]
        if refused_idx:
            self._log(t_('worker.p0_block_s_kept_in_the', p0=len(refused_idx))
                      + ", ".join(blocks[i]["id"] for i in refused_idx[:30]), "warn")
        if translatable and not changed:
            fail(failure_info(err_objs[0], engine) if err_objs else nothing_translated_info(engine))
            return
        if kept_idx:
            self._log(t_('worker.p0_block_s_kept_in_the_2', p0=len(kept_idx))
                      + ", ".join(result["kept"][:30]) + (" …" if len(kept_idx) > 30 else ""), "warn")

        for b in out_blocks:
            b.pop("_untranslated", None)
            b.pop("_refused", None)
            b.pop("_rtl_lines", None)            # RT1: the source's marks never go into a translation
        issues = [x for x in issues if x[0] not in set(refused_idx)] + [
            (i, "refused", t_('worker.the_model_declined_to_translate_this')) for i in
            refused_idx]                                                  # RF1: one clear kind in the Flagged list
        self.qc_issues = issues
        result["flagged"] = len({i for i, _, _ in issues})
        off = run["offset"]
        flags = {}
        for i, kind, _ in issues:
            flags.setdefault(off + i, []).append(kind)
        tr = {off + k: list(b["text_lines"]) for k, b in enumerate(out_blocks)}

        if issues:
            self._log(t_('worker.qc_report_p0_issue_s_in', p0=len(issues), p1=len({i for i, _, _ in issues})), "warn")
            for i, kind, detail in issues[:40]:
                self._log(f"  [{blocks[i]['id']}] {kind}: {detail}", "warn")
            if len(issues) > 40:
                self._log(t_('worker.and_p0_more_subtitles_table_flagged', p0=len(issues) - 40), "warn")
        else:
            self._log(t_('worker.qc_report_no_issues_found'), "success")

        # ── AI notice (output only, full runs) ────────────────────────
        final_blocks, expected = out_blocks, [dict(b) for b in blocks]
        if run["notice"]:
            final_blocks, where_n = add_ai_notice(out_blocks, run["notice_text"], run["notice_secs"],
                                                  run["notice_custom"])
            if where_n:
                expected, _ = add_ai_notice(expected, run["notice_text"], run["notice_secs"], run["notice_custom"])
                self._log(t_('worker.ai_notice_added_at_the_start' if where_n == "start" else
                             'worker.ai_notice_added_at_the_end', p0=run['notice_text']), "info")
        self.translated_blocks = final_blocks
        self._post(lambda: self._apply_results(tr, flags))

        # ── Save + verify ─────────────────────────────────────────────
        if not sample:
            try:
                rtl = run.get("rtl", "off")              # v0.10.1 (RT1): marks in the written text only
                if rtl != "off":
                    self._log(t_('worker.right_to_left_p0_marks_added', p0=dict(RTL_METHODS).get(rtl, rtl)), "info")
                text = render_subtitle(doc, apply_rtl(final_blocks, rtl), run["output_format"])
                out_is_srt = output_path.lower().endswith(".srt")
                enc, note = output_encoding_for(run["output_encoding"], doc.encoding if doc else "", text, out_is_srt)
                if not out_is_srt and enc == "utf-8-sig" and run["output_encoding"] == "utf-8-sig":
                    enc = "utf-8"            # BOM only for SRT; ASS/VTT readers expect plain UTF-8
                write_subtitle_text(text, output_path, enc)
                if note:
                    self._log(note, "warn")
                self._log(t_('worker.file_saved_output_path_enc', output_path=output_path, enc=enc), "success")
                result["saved_path"] = output_path
            except Exception as e:
                self._log(t_('worker.failed_to_write_e', e=e), "error")
                result["save_error"] = str(e) or e.__class__.__name__
                finish()
                return
            try:
                written = load_subtitle(output_path, fps=doc.fps if doc else None)
                ob = written.blocks
                exp_t = [timestamp_ms(b["timestamp"]) for b in expected]
                tol = 50 if doc and doc.fmt == "microdvd" else 10       # MicroDVD is frame-exact only
                got_t = [timestamp_ms(b["timestamp"]) for b in ob]
                checks = [
                    (t_('worker.block_count'), len(ob) == len(expected)),
                    (t_('worker.all_timings'), len(ob) == len(expected) and all(
                        abs(a[0] - b[0]) <= tol and abs(a[1] - b[1]) <= tol for a, b in zip(exp_t, got_t))),
                    (t_('worker.all_line_counts'), len(ob) == len(expected) and all(
                        len(ob[j]["text_lines"]) == len(expected[j]["text_lines"]) for j in range(len(ob)))),
                ]
                if written.is_srt and doc and doc.is_srt:
                    checks.insert(1, (t_('worker.all_block_numbers'), [b["id"] for b in ob] == [b["id"] for b in expected]))
                ok_all = all(ok for _, ok in checks)
                result["verified"] = ok_all
                self._log(t_('worker.verification'), "accent")
                for nm, ok in checks:
                    self._log(f"  {'✓' if ok else '✗'} {nm}", "success" if ok else "error")
                good = ok_all and not issues and not kept_idx
                self._log(t_('worker.p0_p1_of_total_blocks_translated', p0=t_('worker.success') if good else t_('worker.completed_with_warnings'), p1=len(changed), total=total, p2=t_('worker.verified') if ok_all else t_('worker.check_failed')), "success" if good else "warn")
            except Exception as e:
                self._log(t_('worker.verification_error_e', e=e), "error")
        else:
            self._log(t_('worker.sample_finished_total_blocks_nothing_saved', total=total), "success")

        if errors:
            self._log(t_('worker.p0_batch_error_s', p0=len(errors)), "warn")
            for err in errors[:10]:
                self._log(f"  • {err}", "warn")

        result["ok"] = True
        finish()

    def _apply_results(self, tr: dict, flags: dict):
        self._tr_lines = tr
        self._flags = flags
        self._fill_table()

    def _done(self, result: dict = None):
        result = result or {}
        self.is_translating = False
        # v0.10.1 (PG1): green when done or stopped by the user, red when the run failed or could not save
        self._job_end("translate", ok=not (result.get("failed") or result.get("save_error")))
        self.after_idle(self._update_translation_row)       # "translating… n %" ends with the run (also on Stop)
        self.start_btn.configure(state="normal")
        self.sample_btn.configure(state="normal")
        self._set_cancel_state(False)
        self._show_progress(False)
        if result.get("engine") == "claude" and result.get("usage") is not None:
            if same_file(result.get("file", ""), self.input_path):
                self.cost_ledger.add("sample" if result.get("sample") else "translation",
                                     result["model_id"], result["usage"], result["price"])
            if result.get("ok") and result.get("cost") is not None:
                self._cost_history = push_cost_history(
                    self._cost_history, cost_history_entry(result["model_id"], result.get("total", 0),
                                                           result.get("estimate") or {}, result["usage"],
                                                           result["cost"]))
                save_config({"cost_history": self._cost_history})
        if result.get("engine") == "claude" and result.get("cost") is not None:
            self._last_cost_lbl.configure(text=t_('done.last_run_p0', p0=format_usd(result['cost'])))
        elif result.get("engine") == "free":
            self._last_cost_lbl.configure(text=t_('done.last_run_free'))
        dialog, status = finish_summary(result)
        self.status_text.set(status)
        if result.get("saved_path"):
            self._last_saved = result["saved_path"]
            self._show_open_link(True)
        if (result.get("ok") or result.get("save_error")) and self._tr_lines:
            self._select_table_tab()
            if result.get("sample"):
                first = str(result.get("offset", 0))
                if self.tree.exists(first):
                    self.tree.see(first)
                    self.tree.selection_set(first)
        if dialog == "save_failed":
            self._show_save_failed(result)
        elif dialog == "failed":
            self._show_failed(result)
        elif dialog == "finished" and self.finish_message.get():
            self._show_finished(result)

    # ── Finish messages (v0.8.1) ─────────────────────────────────────

    def _cost_rows(self, result: dict) -> list:
        """[(label, text, colour)] for the cost part of the finish messages."""
        if result.get("engine") != "claude":
            return [(t_('cost_rows.cost'), t_('cost_rows.free_mymemory'), COLORS["text"])]
        u = result["usage"]
        rows = [(t_('cost_rows.cost_of_this_run'),
                 t_('cost_rows.p0_p1_p2_in_p3_out', p0=format_usd(result.get('cost')), p1=result.get('model_name', ''), p2=u.input, p3=u.output, p4=u.cache_read), COLORS["yellow"])]
        est = result.get("estimate") or {}
        if est.get("total_cost") is not None:
            rows.append((t_('cost_rows.estimate_was'), f"~{format_usd(est['total_cost'])}  "
                                         f"({t_('cost_rows.exact_input_count') if est.get('method') == 'exact' else t_('cost_rows.approx')})",
                         COLORS["text_dim"]))
        if same_file(result.get("file", ""), self.input_path) and len(self.cost_ledger.entries) > 1:
            rows.append((t_('cost_rows.total_for_this_subtitle'),
                         f"{format_usd(self.cost_ledger.total())}   ({self.cost_ledger.breakdown()})", COLORS["yellow"]))
        src_text, trusted = price_source_text(self.catalog, result["price"])
        rows.append((t_('cost_rows.prices'), src_text, COLORS["text_dim"] if trusted else COLORS["warning"]))
        return rows

    def _message_dialog(self, title, headline, rows, buttons, w=620):
        dlg = self._dialog(title, w, 120 + 26 * len(rows))
        dlg.resizable(False, False)
        head = tk.Frame(dlg, bg=COLORS["bg_card"])
        head.pack(fill="x", padx=20, pady=(16, 8))
        if 20 in self._icons and title == t_('finished.translation_finished'):
            tk.Label(head, image=self._icons[20], bg=COLORS["bg_card"]).pack(side="left", padx=(0, 10))
        tk.Label(head, text=headline, font=FONTS["heading"], fg=COLORS["text_bright"], bg=COLORS["bg_card"],
                 anchor="w").pack(side="left")
        grid = tk.Frame(dlg, bg=COLORS["bg_card"])
        grid.pack(fill="x", padx=20)
        grid.columnconfigure(1, weight=1)
        for r, (label, text, colour) in enumerate(rows):
            tk.Label(grid, text=label, font=FONTS["tiny"], fg=COLORS["text_dim"], bg=COLORS["bg_card"],
                     anchor="nw").grid(row=r, column=0, sticky="nw", padx=(0, 14), pady=2)
            tk.Label(grid, text=text, font=FONTS["small"], fg=colour, bg=COLORS["bg_card"], anchor="w",
                     justify="left", wraplength=self.px(w - 210)).grid(row=r, column=1, sticky="w", pady=2)
        br = tk.Frame(dlg, bg=COLORS["bg_card"])
        br.pack(side="bottom", fill="x", padx=20, pady=(8, 16))
        for text, cmd, primary in reversed(buttons):
            self._flat_btn(br, text, (lambda c=cmd: (dlg.destroy(), c())), primary=primary, dim=not primary,
                           padx=14, pady=5).pack(side="right", padx=(6, 0))
        dlg.update_idletasks()
        dlg.geometry(f"{self.px(w)}x{max(dlg.winfo_reqheight(), self.px(160))}")
        try:
            if self.state() == "iconic":
                self.deiconify()
            if self.focus_displayof() is None:
                self.bell()
            dlg.lift()
            dlg.focus_force()
        except tk.TclError:
            pass
        return dlg

    # ── CHECK QUALITY (v0.10.2 · RS1, RS3, QC1–QC10, QS1; approved mock-up 1) ─────────────────────────────
    QC_ISSUE_KIND = {"untranslated": "untranslated", "unchanged": "unchanged", "empty_line": "empty",
                     "placeholder": "placeholder", "name": "names", "number": "year", "line_count": "line_count",
                     "refused": "refused", "wrong_script": "wrong_script", "resplit": "resplit"}

    def _quality_subject(self) -> dict:
        """What Check quality looks at: the translation after a full run (with its source scored beside it),
        otherwise the open subtitle."""
        tb = [b for b in (self.translated_blocks or []) if not b.get("_notice")]
        if tb and len(tb) == len(self.source_blocks):
            return {"kind": "translation", "blocks": tb, "lang": self.target_lang.get()}
        return {"kind": "source", "blocks": self.source_blocks, "lang": self._detected_code or self.source_lang.get()}

    def _quality_speech(self):
        """QC8: the speech map of the linked video, when the sync already read it (never reads a video here)."""
        sp = getattr(self, "_last_speech", None)
        vid = getattr(self, "_video_path", "") or ((self._origin or {}).get("video") or "")
        if sp and vid and same_file(sp.get("video", ""), vid):
            return sp["times"]
        return None

    def _quality_check(self, subj=None):
        subj = subj or self._quality_subject()
        prof = self._qprofile(subj["lang"])
        qb = to_quality_blocks(subj["blocks"])
        names = self._glossary_terms()
        if subj["kind"] == "translation":
            extra = [srt_quality.Flag(i, self.QC_ISSUE_KIND[k], 1.0 if k != "resplit" else 0.5, {"text": d})
                     for i, k, d in (self.qc_issues or [])
                     if k in self.QC_ISSUE_KIND and k not in ("resplit", "wrong_script")]   # those two: the module
            for i, k, _d in (self.qc_issues or []):
                if k == "refused" and i < len(qb):
                    qb[i]["_refused"] = True
            for i, b in enumerate(subj["blocks"]):              # _resplit is on the block: the module flags it
                qb[i]["_resplit"] = bool(b.get("_resplit"))
            rep = srt_quality.check(qb, prof, source_blocks=to_quality_blocks(self.source_blocks), names=names,
                                    speech=self._quality_speech(), target_lang=subj["lang"], extra_flags=extra)
            src = srt_quality.check(to_quality_blocks(self.source_blocks),
                                    self._qprofile(self._detected_code or self.source_lang.get()),
                                    speech=self._quality_speech())
        else:
            rep = srt_quality.check(qb, prof, names=names, speech=self._quality_speech())
            src = None
        return subj, prof, qb, rep, src

    def _set_qscore(self, kind: str, score: int):
        old = getattr(self, "_qscore", None)
        new = {"file": self.input_path, "kind": kind, "score": score}
        if old != new:
            self._qscore = new
            self._update_file_info()

    def _show_quality(self):
        """The Check quality report (toolbar, Fix tab link)."""
        if not self.source_blocks:
            messagebox.showwarning(t_('save_glossary_sidecar.no_file'), t_('save_glossary_sidecar.open_a_subtitle_first'))
            return
        if self.is_translating:
            return
        if getattr(self, "_qdlg", None) is not None and self._qdlg.winfo_exists():
            self._qdlg.destroy()
        C = COLORS
        dlg = self._dialog(t_('quality.window_title'), 1000, 680)
        dlg.minsize(self.px(820), self.px(560))
        self._qdlg = dlg
        self._q_before = None
        top = tk.Frame(dlg, bg=C["bg_card"])
        top.pack(fill="x", padx=20, pady=(14, 4))
        r = tk.Frame(top, bg=C["bg_card"])
        r.pack(fill="x")
        tk.Label(r, text=t_('quality.based_on_short'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"]).pack(side="left")
        self._link(r, t_('quality.bbc_guidelines'), lambda: webbrowser.open(srt_quality.BBC_URL),
                   font=FONTS["small"]).pack(side="left", padx=(4, 0))
        self._q_profile_lbl = tk.Label(top, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w",
                                       justify="left")
        self._q_profile_lbl.pack(fill="x")
        mid = tk.Frame(dlg, bg=C["bg_input"], highlightbackground=C["border"], highlightthickness=1)
        mid.pack(fill="x", padx=20, pady=(6, 6))
        left = tk.Frame(mid, bg=C["bg_input"])
        left.pack(side="left", fill="y", padx=12, pady=8)
        self._q_score = tk.Label(left, text="", font=FONTS["heading"], fg=C["text_bright"], bg=C["bg_input"], anchor="w")
        self._q_score.pack(anchor="w")
        self._q_sub = tk.Label(left, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"], anchor="w",
                               justify="left")
        self._q_sub.pack(anchor="w")
        tk.Label(left, text=t_('quality.not_official'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"],
                 anchor="w", justify="left", wraplength=self.px(420)).pack(anchor="w", pady=(4, 0))
        self._q_tips = tk.Frame(mid, bg=C["bg_input"])
        self._q_tips.pack(side="right", fill="both", expand=True, padx=12, pady=8)
        body = tk.Frame(dlg, bg=C["bg_card"])
        body.pack(fill="both", expand=True, padx=20)
        self._q_kinds = ttk.Treeview(body, columns=("kind", "n", "rule"), show="headings", style="Subs.Treeview",
                                     selectmode="browse", height=8)
        for c, w, txt in (("kind", 215, t_('quality.col_check')), ("n", 50, "n"), ("rule", 150, t_('quality.col_rule'))):
            self._q_kinds.heading(c, text=txt, anchor="w")
            self._q_kinds.column(c, width=self.px(w), stretch=c == "rule", anchor="w")
        self._q_kinds.pack(side="left", fill="y")
        self._q_list = ttk.Treeview(body, columns=("num", "time", "kind", "detail"), show="headings",
                                    style="Subs.Treeview", selectmode="extended")
        for c, w, txt in (("num", 56, "#"), ("time", 80, t_('fix_tab.time')), ("kind", 215, t_('quality.col_check')),
                          ("detail", 360, t_('fix_tab.detail'))):
            self._q_list.heading(c, text=txt, anchor="w")
            self._q_list.column(c, width=self.px(w), stretch=c == "detail", anchor="w")
        sb = ttk.Scrollbar(body, orient="vertical", command=self._q_list.yview, style="D.Vertical.TScrollbar")
        self._q_list.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._q_list.pack(side="left", fill="both", expand=True, padx=(8, 0))
        self._q_kinds.bind("<<TreeviewSelect>>", lambda e: self._quality_fill_list())
        self._q_list.bind("<Double-1>", lambda e: self._quality_jump())
        self._q_tip = Tooltip(self._q_list, "")
        self._q_list.bind("<Motion>", self._quality_row_tip, add="+")
        bar = tk.Frame(dlg, bg=C["bg_card"])
        bar.pack(fill="x", padx=20, pady=12)
        self._q_fix_btn = self._flat_btn(bar, "", lambda: self._quality_fix("safe"), primary=True, bg=C["accent"], pady=5)
        self._q_fix_btn.pack(side="left")
        Tooltip(self._q_fix_btn, t_('quality.fix_safe_tip'))
        self._q_read_btn = self._flat_btn(bar, t_('quality.fix_reading_time'), lambda: self._quality_fix("reading"), pady=5)
        self._q_read_btn.pack(side="left", padx=(6, 0))
        Tooltip(self._q_read_btn, t_('quality.fix_reading_tip'))
        self._q_short_btn = self._flat_btn(bar, t_('quality.shorten_ai'), self._shorten_with_ai, pady=5)
        self._q_short_btn.pack(side="left", padx=(6, 0))
        self._q_short_tip = Tooltip(self._q_short_btn, "")
        self._q_undo_btn = self._flat_btn(bar, t_('fix_tab.undo'), self._quality_undo, pady=5)
        self._q_undo_btn.pack(side="left", padx=(6, 0))
        self._flat_btn(bar, t_('options.close'), dlg.destroy, pady=5).pack(side="right")
        self._flat_btn(bar, t_('quality.save_report'), self._quality_save_report, pady=5).pack(side="right", padx=(0, 6))
        self._q_save_btn = self._flat_btn(bar, t_('quality.save_fixed'), self._quality_save_fixed, pady=5)
        self._q_save_btn.pack(side="right", padx=(0, 6))
        self._quality_refresh()

    def _quality_refresh(self):
        dlg = getattr(self, "_qdlg", None)
        if dlg is None or not dlg.winfo_exists():
            return
        subj, prof, qb, rep, src = self._quality_check()
        self._q_state = {"subj": subj, "prof": prof, "qb": qb, "rep": rep, "src": src}
        self._set_qscore(subj["kind"], rep.score)
        C = COLORS
        what = t_('quality.checking_translation') if subj["kind"] == "translation" else t_('quality.checking_source')
        self._q_profile_lbl.configure(text=what + "  ·  " + t_('quality.profile_line',
                                      profile=t_(f'quality.profile.{prof.name}'), limits=srt_quality.profile_summary(prof))
                                      + "\n" + srt_quality.profile_source(prof).split(": http")[0])
        s = srt_quality.score_text(rep.score)
        if self._q_before is not None and self._q_before != rep.score:
            s += f"   ({self._q_before} → {rep.score})"
        self._q_score.configure(text=s, fg=C["success"] if rep.score >= 90 else C["text_bright"] if rep.score >= 75
                                else C["warning"])
        sub = t_('quality.counts_title', flags=len(rep.flags), blocks=rep.n_blocks)
        if src is not None:
            sub += "  ·  " + t_('quality.source_score', score=src.score)
        if not rep.speech:
            sub += "\n" + t_('quality.qc8_not_run')
        if srt_quality.base_lang(prof.lang) not in ("en", ""):
            sub += "\n" + t_('quality.qc6_not_run')
        self._q_sub.configure(text=sub)
        for w in self._q_tips.winfo_children():
            w.destroy()
        tk.Label(self._q_tips, text=t_('quality.tips_title'), font=FONTS["badge"], fg=C["accent"], bg=C["bg_input"],
                 anchor="w").pack(fill="x")
        tips = srt_quality.score_tips(qb, prof, rep, speech=self._quality_speech(),
                                      source_blocks=to_quality_blocks(self.source_blocks) if subj["kind"] == "translation"
                                      else None, names=self._glossary_terms(), target_lang=subj["lang"],
                                      extra_flags=[f for f in rep.flags if f.group == "integrity"
                                                   and f.kind not in ("wrong_script", "numbers_lost")])
        if not tips:
            top = rep.score >= 100 and rep.flags                   # within the grace share: nothing raises the score
            tk.Label(self._q_tips, text=t_('quality.no_tips_top' if top else 'quality.no_tips'), font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_input"],
                     anchor="w").pack(fill="x")
        for action, n, gain in tips:
            row = tk.Frame(self._q_tips, bg=C["bg_input"])
            row.pack(fill="x", pady=2)
            tk.Label(row, text=t_(f'quality.tip.{action}', n=n, gain=gain), font=FONTS["small"], fg=C["text"],
                     bg=C["bg_input"], anchor="w").pack(side="left")
            cmd = self._shorten_with_ai if action == "shorten" else (lambda a=action: self._quality_fix(a))
            self._link(row, t_(f'quality.tip_btn.{action}'), cmd, bg=C["bg_input"], font=FONTS["small"]).pack(side="right")
        counts = rep.counts()
        self._q_kinds.delete(*self._q_kinds.get_children())
        self._q_kinds.insert("", "end", iid="*", values=(t_('quality.all_checks'), len(rep.flags), ""))
        for kind in srt_quality.KIND_GROUP:
            if counts.get(kind):
                self._q_kinds.insert("", "end", iid=kind, values=(srt_quality.kind_name(kind), counts[kind],
                                                                   srt_quality.rule_text(kind, prof)))
        _, safe_counts = srt_quality.safe_fixes(qb, prof, speech=self._quality_speech())
        n_safe = safe_counts["rebreak"] + safe_counts["dots"] + safe_counts["reading"] + safe_counts["gaps"]
        self._q_fix_btn.configure(text=t_('quality.fix_safe', n=n_safe), state="normal" if n_safe else "disabled")
        fast = counts.get("too_fast", 0) + counts.get("too_short", 0)
        self._q_read_btn.configure(state="normal" if fast else "disabled")
        can_shorten = (subj["kind"] == "translation" and self.engine.get() == "claude" and counts.get("too_fast"))
        self._q_short_btn.configure(state="normal" if can_shorten else "disabled")
        self._q_short_tip.text = (t_('quality.shorten_tip') if self.engine.get() == "claude"
                                  else t_('quality.shorten_mymemory'))
        self._q_undo_btn.configure(state="normal" if getattr(self, "_qsnap", None) else "disabled")
        self._q_save_btn.configure(state="normal" if getattr(self, "_qsnap", None) else "disabled")
        self._quality_fill_list()

    def _quality_fill_list(self):
        st_ = getattr(self, "_q_state", None)
        if not st_:
            return
        sel = self._q_kinds.selection()
        kind = sel[0] if sel and sel[0] != "*" else None
        rep, qb = st_["rep"], st_["qb"]
        self._q_list.delete(*self._q_list.get_children())
        self._q_rows = {}
        for n, f in enumerate(rep.flags):
            if kind and f.kind != kind:
                continue
            b = st_["subj"]["blocks"][f.index] if f.index < len(st_["subj"]["blocks"]) else {}
            iid = f"{n}"
            self._q_rows[iid] = f
            self._q_list.insert("", "end", iid=iid, values=(b.get("id", f.index + 1), srt_quality.fmt_time(qb[f.index]["start"])
                                                             if f.index < len(qb) else "", srt_quality.kind_name(f.kind),
                                                             srt_quality.flag_detail(f)))

    def _quality_row_tip(self, event):
        iid = self._q_list.identify_row(event.y)
        f = getattr(self, "_q_rows", {}).get(iid)
        self._q_tip.text = srt_quality.rule_text(f.kind, self._q_state["prof"]) if f else ""

    def _quality_selected_blocks(self):
        return {self._q_rows[i].index for i in self._q_list.selection() if i in getattr(self, "_q_rows", {})} or None

    def _quality_jump(self):
        sel = self._q_list.selection()
        f = self._q_rows.get(sel[0]) if sel else None
        if f is None:
            return
        self._select_table_tab()
        self._filter.set("all")
        self._fill_table()
        if self.tree.exists(str(f.index)):
            self.tree.selection_set(str(f.index))
            self.tree.see(str(f.index))

    def _quality_fix(self, action: str):
        """Fix safe ones / one tip: changes only the app's copy (Undo goes back; Save fixed copy… writes a .bak)."""
        st_ = getattr(self, "_q_state", None)
        if not st_ or self.is_translating:
            return
        qb, prof = st_["qb"], st_["prof"]
        speech = self._quality_speech()
        only = self._quality_selected_blocks() if action == "reading" else None
        if action == "safe":
            new, _counts = srt_quality.safe_fixes(qb, prof, speech=speech)
        elif action == "reading":
            ends, fixed, still = srt_quality.fix_reading_time(qb, prof, only=only, speech=speech)
            new = srt_quality.apply_changes(qb, ends=ends)
            self._log(t_('quality.reading_fixed', fixed=fixed, still=still), "info")
        elif action == "gaps":
            new = srt_quality.apply_changes(qb, ends=srt_quality.close_gaps(qb, prof))
        elif action == "dots":
            new = srt_quality.apply_changes(qb, texts=srt_quality.fix_dots(qb))
        elif action == "rebreak":
            new = srt_quality.apply_changes(qb, texts=srt_quality.rebreak_all(qb, prof))
        else:
            return
        self._quality_apply(new, st_)

    def _quality_apply(self, new: list, st_: dict):
        subj = st_["subj"]
        old_blocks = subj["blocks"]
        changed = []
        out = []
        for i, (b, q, n) in enumerate(zip(old_blocks, st_["qb"], new)):
            nb = b
            if n["end"] != q["end"] or n["lines"] != q["lines"]:
                nb = dict(b, timestamp=make_timestamp(n["start"], n["end"]) if n["end"] != q["end"] else b["timestamp"],
                          text_lines=list(n["lines"]), _qfixed=True)
                changed.append(i)
            out.append(nb)
        if not changed:
            self.status_text.set(t_('quality.nothing_to_fix'))
            return
        if getattr(self, "_qsnap", None) is None:
            self._qsnap = {"kind": subj["kind"], "source": self.source_blocks,
                           "translated": list(self.translated_blocks), "tr_lines": dict(self._tr_lines)}
        self._q_before = st_["rep"].score if self._q_before is None else self._q_before
        if subj["kind"] == "translation":
            it = iter(out)
            self.translated_blocks = [b if b.get("_notice") else next(it) for b in self.translated_blocks]
            for i in changed:
                self._tr_lines[i] = list(out[i]["text_lines"])
        else:
            self.source_blocks = out
            if self.doc is not None:
                self.doc.blocks = out
        self._log(t_('quality.fixed_n', n=len(changed)), "success")
        self.status_text.set(t_('quality.fixed_status', n=len(changed)))
        self._fill_table()
        self._update_stats()
        self._quality_refresh()

    def _drop_quality_undo(self):
        """Another change (a translation run, a sync, Fix all or their Undo) makes the quality Undo and the score
        chip stale: both are dropped, so Undo can never put back an older state over newer work."""
        changed = getattr(self, "_qsnap", None) is not None or getattr(self, "_qscore", None) is not None
        self._qsnap = None
        self._q_before = None
        self._qscore = None
        if changed and self.source_blocks:
            self._update_file_info()

    def _quality_undo(self):
        snap = getattr(self, "_qsnap", None)
        if snap is None:
            return
        self.source_blocks = snap["source"]
        if self.doc is not None:
            self.doc.blocks = snap["source"]
        self.translated_blocks, self._tr_lines = snap["translated"], snap["tr_lines"]
        self._qsnap = None
        self._q_before = None
        self._log(t_('quality.undone'), "info")
        self._fill_table()
        self._update_stats()
        self._quality_refresh()

    def _quality_save_fixed(self):
        """Save the fixed subtitle: the translation over its output file, or the source with a Save dialog; an
        existing file gets a .bak first (decision 6)."""
        snap = getattr(self, "_qsnap", None)
        if snap is None or self.doc is None:
            return
        tr = snap["kind"] == "translation"
        blocks = self.translated_blocks if tr else self.source_blocks
        default = Path(self.output_path) if tr and self.output_path else Path(self.input_path)
        out = filedialog.asksaveasfilename(title=t_('quality.save_fixed'), initialfile=default.name,
                                           initialdir=str(default.parent), defaultextension=default.suffix,
                                           filetypes=OPEN_FILETYPES, parent=self._qdlg)
        if not out:
            return
        try:
            bak = write_backup(out) if Path(out).exists() else None
            fmt = ("srt" if out.lower().endswith(".srt") else "same") if tr else "same"
            rtl = (self.rtl_method.get() if tr and self.rtl_on.get() and self.target_lang.get() in RTL_LANGS
                   else "off")                                         # RT1, as the run's own write
            text = render_subtitle(self.doc, apply_rtl(blocks, rtl) if rtl != "off" else blocks, fmt)
            enc, note = output_encoding_for(self.output_enc.get(), self.doc.encoding, text,
                                            fmt == "srt" or self.doc.is_srt)
            write_subtitle_text(text, out, enc)
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), t_('save_track_as.could_not_save_out_e', out=out, e=e),
                                 parent=self._qdlg)
            return
        if note:
            self._log(note, "warn")
        self._log(t_('quality.saved_fixed', out=out) + (t_('sync_save_copy.backup_p0', p0=bak.name) if bak else ""),
                  "success")
        self.status_text.set(t_('quality.saved_fixed_status', p0=Path(out).name))
        self._last_saved = out

    def _quality_save_report(self):
        st_ = getattr(self, "_q_state", None)
        if not st_:
            return
        base = Path(self.output_path if st_["subj"]["kind"] == "translation" and self.output_path else self.input_path)
        out = filedialog.asksaveasfilename(title=t_('quality.save_report'), initialfile=base.stem + ".quality.txt",
                                           initialdir=str(base.parent), defaultextension=".txt",
                                           filetypes=[(t_('quality.text_files'), "*.txt")], parent=self._qdlg)
        if not out:
            return
        text = srt_quality.report_text(st_["rep"], st_["qb"], base.name,
                                       st_["src"].score if st_["src"] is not None else None)
        try:
            Path(out).write_text(text, encoding="utf-8")
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), str(e), parent=self._qdlg)
            return
        self._log(t_('quality.report_saved', out=out), "success")

    # SHORTEN WITH AI (v0.10.2 · RS4; approved mock-up 3) ───────────────────────────────────
    def _shorten_candidates(self) -> list:
        st_ = getattr(self, "_q_state", None)
        if not st_ or st_["subj"]["kind"] != "translation":
            return []
        refused = {i for i, k, _ in (self.qc_issues or []) if k == "refused"}       # RF1 blocks are never offered
        prof = st_["prof"]
        items = []
        tb = st_["subj"]["blocks"]
        for f in st_["rep"].flags:
            if f.kind != "too_fast" or f.index in refused:
                continue
            i = f.index
            q = st_["qb"][i]
            sec = (q["end"] - q["start"]) / 1000
            cap = int(min(sec * prof.cps, prof.max_lines * prof.max_chars))
            ctx = lambda a, z: [" ".join(visible_text(x).strip() for x in tb[j]["text_lines"] if x.strip())   # noqa: E731
                                for j in range(max(0, a), min(len(tb), z))]
            items.append({"index": i, "key": block_key(len(items) + 1), "src_lines": self.source_blocks[i]["text_lines"],
                          "lines": list(tb[i]["text_lines"]), "sec": sec, "cap": cap,
                          "before": ctx(i - 3, i), "after": ctx(i + 1, i + 4)})
        return items

    def _shorten_with_ai(self):
        """RS4: cost first, then one request per too-fast block, then the review list (only ticked rows change)."""
        if self.engine.get() != "claude":
            messagebox.showinfo(t_('quality.shorten_ai'), t_('quality.shorten_mymemory'), parent=self._qdlg)
            return
        if not self._api_key.strip():
            messagebox.showwarning(t_('auto_detect_names.api_key'), t_('rs4.needs_key'), parent=self._qdlg)
            return
        items = self._shorten_candidates()
        if not items:
            self.status_text.set(t_('rs4.nothing'))
            return
        model_id = self.claude_model.get()
        model_info = self.catalog.model(model_id)
        price = self.catalog.price(model_id)
        src = _LANG_LABEL.get(self.source_lang.get(), self.source_lang.get())
        tgt = _LANG_LABEL.get(self.target_lang.get(), self.target_lang.get())
        glossary, notes = self._glossary_terms(), self._notes_text()
        chars = sum(len(s) + len(u) for s, u in (build_shorten_request(it, src, tgt, glossary, notes) for it in items))
        tin, tout = chars / 3.5, sum(len(" ".join(it["lines"])) for it in items) / 3.5 + 30 * len(items)
        est = None if price["input"] is None else (tin * price["input"] + tout * price["output"]) / 1e6
        if not messagebox.askokcancel(t_('quality.shorten_ai'), t_('rs4.confirm', n=len(items),
                                      model=model_info.get("display_name", model_id),
                                      cost=f"~{format_usd(est)}" if est is not None else t_('cost.price_unknown')),
                                      parent=self._qdlg):
            return
        usage = UsageTotals()
        self._rs4_cancel = False
        prog = self._dialog(t_('quality.shorten_ai'), 420, 130)
        prog.transient(self._qdlg)
        lbl = tk.Label(prog, text=t_('rs4.working', done=0, n=len(items)), font=FONTS["small"], fg=COLORS["text"],
                       bg=COLORS["bg_card"])
        lbl.pack(pady=(18, 8))
        self._flat_btn(prog, t_('auto_panel.cancel'), lambda: setattr(self, "_rs4_cancel", True)).pack()
        self._job_start("shorten", self.TAB_TRANSLATE)
        api_key = self._api_key.strip()
        results = {}
        n_workers = self._int(self.workers, 5, 1, 8)

        def work():
            client = _anthropic().Anthropic(api_key=api_key, max_retries=2, timeout=120)
            done = [0]

            def one(it):
                if self._rs4_cancel:
                    return
                try:
                    results[it["index"]] = claude_shorten_block(client, it, src, tgt, model_info, glossary, usage, notes)
                except Exception as e:
                    results[it["index"]] = {"error": _err(e)}
                done[0] += 1
                self._post(lambda d=done[0]: prog.winfo_exists() and lbl.configure(text=t_('rs4.working', done=d, n=len(items))))
            with concurrent.futures.ThreadPoolExecutor(max_workers=n_workers) as ex:
                list(ex.map(one, items))
            self._post(lambda: self._shorten_done(items, results, usage, price, model_id, prog))
        threading.Thread(target=work, daemon=True).start()

    def _shorten_done(self, items, results, usage, price, model_id, prog):
        self._job_end("shorten", ok=True)
        if prog.winfo_exists():
            prog.destroy()
        cost = self.cost_ledger.add("shorten", model_id, usage, price)
        self._log(t_('rs4.done_log', got=sum(1 for r in results.values() if "lines" in r), n=len(items),
                     declined=sum(1 for r in results.values() if r.get("declined")),
                     cost=format_usd(cost) if cost is not None else t_('cost.price_unknown')),
                  "info" if not self._rs4_cancel else "warn")
        rows = [(it, results.get(it["index"])) for it in items if results.get(it["index"])]
        if rows:
            self._show_shorten_review(rows)

    def _show_shorten_review(self, rows):
        """The review list: source, current, shorter, CPS before → after, a tick per row (all on)."""
        C = COLORS
        st_ = self._q_state
        prof = st_["prof"]
        dlg = self._dialog(t_('rs4.review_title'), 1040, 560)
        self._rs4_dlg = dlg
        tk.Label(dlg, text=t_('rs4.review_head'), font=FONTS["small"], fg=C["text"], bg=C["bg_card"], anchor="w",
                 justify="left").pack(fill="x", padx=20, pady=(14, 6))
        cols = (("on", 34, "✓"), ("num", 50, "#"), ("src", 250, t_('rs4.col_source')), ("cur", 250, t_('rs4.col_current')),
                ("new", 250, t_('rs4.col_shorter')), ("cps", 110, t_('rs4.col_cps')))
        tv = ttk.Treeview(dlg, columns=[c for c, _, _ in cols], show="headings", style="Subs.Treeview", selectmode="browse")
        for c, w, txt in cols:
            tv.heading(c, text=txt, anchor="w")
            tv.column(c, width=self.px(w), stretch=c in ("src", "cur", "new"), anchor="center" if c == "on" else "w")
        tv.tag_configure("over", foreground=C["warning"])
        tv.tag_configure("off", foreground=C["text_dim"])
        tv.pack(fill="both", expand=True, padx=20)
        self._rs4_rows = {}

        def cps(lines, it):
            return srt_quality.chars(lines) / it["sec"] if it["sec"] else 0

        def render(iid):
            it, res, on, lines = self._rs4_rows[iid]
            if lines is None:
                why = t_('rs4.declined') if res.get("declined") else res.get("error", "")
                vals = ("", it["index"] + 1, " / ".join(it["src_lines"]), " / ".join(it["lines"]), why,
                        f"{cps(it['lines'], it):.0f}")
                tv.item(iid, values=vals, tags=("off",))
                return
            after = cps(lines, it)
            vals = ("☑" if on else "☐", it["index"] + 1, " / ".join(it["src_lines"]), " / ".join(it["lines"]),
                    " / ".join(lines), f"{cps(it['lines'], it):.0f} → {after:.0f}")
            tv.item(iid, values=vals, tags=("over",) if after > prof.cps else ())
        for n, (it, res) in enumerate(rows):
            iid = str(n)
            tv.insert("", "end", iid=iid)
            self._rs4_rows[iid] = [it, res, "lines" in res, list(res["lines"]) if "lines" in res else None]
            render(iid)

        def toggle(event):
            iid = tv.identify_row(event.y)
            if iid and tv.identify_column(event.x) == "#1" and self._rs4_rows[iid][3] is not None:
                self._rs4_rows[iid][2] = not self._rs4_rows[iid][2]
                render(iid)
        tv.bind("<Button-1>", toggle, add="+")

        def edit(_e=None):
            sel = tv.selection()
            if not sel or self._rs4_rows[sel[0]][3] is None:
                return
            iid = sel[0]
            it = self._rs4_rows[iid][0]
            ed = self._dialog(t_('rs4.edit_title'), 520, 230)
            ed.transient(dlg)
            txt = tk.Text(ed, height=4, font=FONTS["small"], bg=C["bg_input"], fg=C["text"], insertbackground=C["text"],
                          relief="flat", highlightbackground=C["border"], highlightthickness=1, wrap="none")
            txt.pack(fill="both", expand=True, padx=16, pady=(14, 4))
            txt.insert("1.0", "\n".join(self._rs4_rows[iid][3]))
            info = tk.Label(ed, text="", font=FONTS["tiny"], fg=C["text_dim"], bg=C["bg_card"], anchor="w")
            info.pack(fill="x", padx=16)

            def upd(_e=None):
                lines = txt.get("1.0", "end-1c").split("\n")
                info.configure(text=t_('rs4.edit_info', cps=round(cps(lines, it)), limit=prof.cps, n=len(it["lines"])))
            txt.bind("<KeyRelease>", upd)
            upd()

            def ok():
                lines = txt.get("1.0", "end-1c").split("\n")
                if len(lines) != len(it["lines"]):
                    lines = rewrap(lines, len(it["lines"]))
                self._rs4_rows[iid][3] = lines
                self._rs4_rows[iid][2] = True
                render(iid)
                ed.destroy()
            self._flat_btn(ed, t_('rs4.ok'), ok, primary=True).pack(pady=10)
        tv.bind("<Double-1>", edit)
        bar = tk.Frame(dlg, bg=C["bg_card"])
        bar.pack(fill="x", padx=20, pady=12)

        def accept():
            texts = {r[0]["index"]: r[3] for r in self._rs4_rows.values() if r[2] and r[3] is not None}
            dlg.destroy()
            if texts:
                self._quality_apply(srt_quality.apply_changes(self._q_state["qb"], texts=texts), self._q_state)
        self._rs4_accept = accept
        self._flat_btn(bar, t_('rs4.accept'), accept, primary=True, pady=5).pack(side="left")
        self._flat_btn(bar, t_('rs4.edit'), edit, pady=5).pack(side="left", padx=(6, 0))
        self._flat_btn(bar, t_('rs4.reject'), dlg.destroy, pady=5).pack(side="right")

    # v0.10.2 (RS1): quality profile and the reading-speed figures ────────────────────────────
    def _qprofile(self, lang: str = None):
        """The quality profile (Settings → Quality) with the limits of `lang` (Streaming follows its guide)."""
        var = getattr(self, "quality_profile", None)
        return srt_quality.profile_for(var.get() if var is not None else "streaming",
                                       lang if lang is not None else self.target_lang.get(),
                                       getattr(self, "_quality_custom", {}))

    def _quality_row(self) -> str:
        """QS1 in the finish message: 'Quality 86 · Good · Source 91' (the same check as the report)."""
        try:
            subj, _prof, _qb, rep, src = self._quality_check()
        except Exception as e:
            self._log(t_('rs1.check_failed', e=e), "warn")
            return ""
        if subj["kind"] != "translation":
            return ""
        self._set_qscore("translation", rep.score)
        return srt_quality.score_text(rep.score) + ("  ·  " + t_('quality.source_score', score=src.score)
                                                    if src is not None else "") + "  ·  " + t_('qs1.see_report')

    def _reading_row(self) -> str:
        """The end-of-run reading-speed line: the translation's too-fast blocks and the source's share."""
        if not self.translated_blocks or not self.source_blocks:
            return ""
        try:
            prof = self._qprofile(self.target_lang.get())
            tr = srt_quality.check(to_quality_blocks(self.translated_blocks), prof)
            src = srt_quality.check(to_quality_blocks(self.source_blocks), prof)
            return reading_summary(tr, prof, src)
        except Exception as e:
            self._log(t_('rs1.check_failed', e=e), "warn")
            return ""

    def _show_finished(self, result: dict):
        path = result.get("saved_path", "")
        n_flag = result.get("flagged", 0)
        verified = result.get("verified")
        kept = result.get("kept") or []
        total = result.get("total", 0)
        rows = [(t_('finished.saved'), Path(path).name, COLORS["text_bright"]),
                (t_('finished.folder'), str(Path(path).parent), COLORS["text_dim"]),
                (t_('finished.blocks'), t_('finished.p0_of_total_translated', p0=result.get('translated', total), total=total)
                           + (t_('finished.n_flag_flagged', n_flag=n_flag) if n_flag else t_('finished.none_flagged')) + " · "
                           + (t_('finished.structure_verified') if verified else t_('finished.structure_check_failed_see_log')
                              if verified is False else t_('finished.structure_not_checked')),
                 COLORS["success"] if verified and not n_flag and not kept else COLORS["warning"])]
        if kept:                                                   # v0.9.1 (X1): partial failure
            ids = ", ".join(kept[:12]) + (" …" if len(kept) > 12 else "")
            rows.append((t_('finished.not_translated'), t_('finished.p0_block_s_kept_in_the', p0=len(kept), ids=ids), COLORS["warning"]))
        refused = result.get("refused") or []
        if refused:                                                # v0.10.1 (RF1): apart from failed batches
            src = (lang_ui(self.source_lang.get()) if self.source_lang.get() in _LANG_LABEL
                   else t_('finished.the_original')).split(" — ")[0]
            listing = "\n".join(f"#{r['id']}   {r['time']}   “{r['text']}”" for r in refused[:6])
            more = t_('finished.and_p0_more_flagged', p0=len(refused) - 6) if len(refused) > 6 else ""
            rows.append((t_('finished.kept_in_src', src=src), t_('finished.p0_line_s_the_model_declined', p0=len(refused), listing=listing, more=more), COLORS["warning"]))
        rs = self._reading_row()                                   # v0.10.2 (RS1)
        if rs:
            rows.append((t_('rs1.reading_speed'), rs, COLORS["text"]))
        qrow = self._quality_row()                                 # v0.10.2 (QS1)
        if qrow:
            rows.append((t_('qs1.quality'), qrow, COLORS["text"]))
        rows += self._cost_rows(result)
        buttons = [(t_('statusbar.open_folder'), lambda: self._open_folder(path), False)]
        if n_flag:
            buttons.append((t_('finished.show_flagged_blocks'), self._show_first_flagged, False))
        buttons.append((t_('finished.ok'), lambda: None, True))
        title = t_('finished.translation_finished_with_problems') if kept else t_('finished.translation_finished')
        self._message_dialog(title, title, rows, buttons)

    def _show_failed(self, result: dict):
        """v0.9.1 (X1): the run stopped; no file was written. Always shown (not tied to the finish-message option)."""
        rows = [(t_('failed.what_happened'), result.get("failed", ""), COLORS["error"]),
                (t_('failed.what_to_do'), result.get("fail_advice", ""), COLORS["text"]),
                (t_('finished.saved'), t_('failed.nothing_no_file_was_written') if not result.get("sample") else t_('failed.nothing_sample_run'),
                 COLORS["text_dim"])]
        rows += self._cost_rows(result)
        buttons = []
        if result.get("fail_kind") == "key":
            buttons.append((t_('failed.open_settings'), self._show_settings, False))
        buttons += [(t_('failed.show_log'), lambda: self.notebook.select(self.TAB_LOG), False), (t_('finished.ok'), lambda: None, True)]
        self._message_dialog(t_('failed.translation_failed'), t_('failed.translation_failed_2'), rows, buttons)

    def _show_save_failed(self, result: dict):
        rows = [(t_('save_failed.could_not_save'), self.output_path, COLORS["text_bright"]),
                (t_('save_failed.reason'), result.get("save_error", ""), COLORS["error"])]
        rows += self._cost_rows(result)
        rows.append((t_('save_failed.your_translation'), t_('save_failed.is_still_in_the_app_the'), COLORS["text"]))
        self._message_dialog(t_('save_failed.translation_not_saved'), t_('save_failed.the_translation_could_not_be_saved'), rows,
                             [(t_('save_failed.save_as'), self._save_translation_as, True), (t_('save_failed.close'), lambda: None, False)])

    def _save_translation_as(self):
        if not self.translated_blocks:
            return
        default_name = (Path(self.output_path).name if self.output_path else self._output_name())
        ext = Path(default_name).suffix or ".srt"
        out = filedialog.asksaveasfilename(title=t_('resolve_output_path.save_translated_file_as'), defaultextension=ext,
                                           initialfile=default_name,
                                           initialdir=str(Path(self.input_path).parent) if self.input_path else "",
                                           filetypes=[(f"{ext.lstrip('.').upper()} files", f"*{ext}"),
                                                      (t_('tables.all_files'), "*.*")])
        if not out:
            return
        try:
            fmt = "srt" if out.lower().endswith(".srt") else "same"
            text = render_subtitle(self.doc, self.translated_blocks, fmt)
            enc, _ = output_encoding_for(self.output_enc.get(), self.doc.encoding if self.doc else "", text,
                                         fmt == "srt")
            write_subtitle_text(text, out, enc)
        except Exception as e:
            messagebox.showerror(t_('save_glossary_sidecar.save_failed'), t_('save_track_as.could_not_save_out_e', out=out, e=e))
            return
        self.output_path = out
        self._last_saved = out
        self._last_output_dir = str(Path(out).parent)
        self._show_open_link(True)
        self._log(t_('save_translation_as.file_saved_out', out=out), "success")
        self.status_text.set(t_('save_translation_as.saved_p0', p0=Path(out).name))

    def _open_folder(self, path: str):
        if not path:
            return
        try:
            if os.name == "nt":
                subprocess.Popen(["explorer", "/select,", str(Path(path))])
            else:
                open_in_file_manager(Path(path).parent)
        except Exception as e:
            self._log(t_('open_path_folder.could_not_open_the_folder_e', e=e), "warn")

    def _show_first_flagged(self):
        self._select_table_tab()
        self._filter.set("flagged")
        kids = self.tree.get_children()
        if kids:
            self.tree.selection_set(kids[0])
            self.tree.see(kids[0])

    def _cancel(self):
        self.cancel_flag = True
        self.status_text.set(t_('cancel.cancelling'))

    # ── Logging ──────────────────────────────────────────────────────

    def _log(self, message, tag="info", src=None):
        stamp = time.strftime('%H:%M:%S')
        message = scrub_secrets(str(message))    # v0.10.1 (LG1): never an API key in the Log

        def _ins():
            rec = {"time": stamp, "src": src or log_source(message, getattr(self, "_jobs", {})), "tag": tag,
                   "msg": message, "run": self._log_run}
            self._log_records.append(rec)
            t = self.log_text
            t.configure(state="normal")
            if len(self._log_records) > LOG_CAP:                         # the oldest lines go
                drop = len(self._log_records) - LOG_CAP
                del self._log_records[:drop]
                self._render_log()
                t.configure(state="normal")
            elif log_line_passes(rec, self._log_mode, self._log_run):
                self._log_insert(rec)
            t.see("end")
            t.configure(state="disabled")
            if tag in ("warn", "error"):
                self._update_log_pills()
            self._log_note(tag)                  # v0.10.1 (PG1): the Log tab's dot
        self._post(_ins)


# ═══════════════════════════════════════════════════════════════════════
# ERROR HELPERS
# ═══════════════════════════════════════════════════════════════════════

def _err(e: Exception) -> str:
    msg = getattr(e, "message", None) or str(e)
    status = getattr(e, "status_code", None)
    return f"HTTP {status}: {msg}" if status else msg


def _is_fatal(e: Exception) -> bool:
    """Errors that will not get better by retrying (bad key, bad request, refusal)."""
    if isinstance(e, (BatchRefused, FreeLimitReached)):
        return True
    status = getattr(e, "status_code", None)
    return status in (400, 401, 403, 404, 413, 422)


# ═══════════════════════════════════════════════════════════════════════
# ENTRY POINT
# ═══════════════════════════════════════════════════════════════════════

def _prepare_probe_root(root):
    """v0.9.1 (X3): the hidden root that owns the "Install dependencies" question gets the app name and icon and
    is kept on top, so the question is not hidden behind other windows."""
    root.title(APP_NAME)
    try:
        ico = asset_path("icon.ico")
        if os.name == "nt" and ico.exists():
            root.iconbitmap(default=str(ico))
        root.attributes("-topmost", True)
    except tk.TclError:
        pass


def main():
    files = [a for a in sys.argv[1:] if not a.startswith("-")]
    si = SingleInstance()                                    # v0.10.2 (AF5): one window per profile
    folder = instance_folder()
    if si.already:
        post_to_inbox(folder, files)
        for _try in range(10):                               # the first one may still be starting
            if bring_window_forward(folder):
                si.release()
                return                                       # the running window opens the files
            time.sleep(0.5)
        take_inbox(folder)                                   # no window answered (a crash left the mutex?)
    _set_dpi_awareness()
    root_probe = tk.Tk()
    root_probe.withdraw()
    _prepare_probe_root(root_probe)
    missing = ensure_dependencies(root_probe)
    root_probe.destroy()
    install_error_hooks()                                   # v0.10.2 (AF4)
    app = App()
    app._attach_instance(si, folder)
    if files:
        app.after(400, lambda: app._open_paths(files))
    if missing:
        app._log(t_('main.missing_packages_p0_install_with_python', p0=', '.join(missing), p1=' '.join(missing)), "warn")
    app.mainloop()


if __name__ == "__main__":
    main()

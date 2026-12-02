"""v0.10.1 · NB1 (the Nuitka exe) and LX1 (Linux): the platform parts that a Windows test run can still check."""
import ast
import importlib.util
import os
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import srt_i18n as i18n  # noqa: E402
import srt_media  # noqa: E402

pytest.importorskip("tkinter")


def _app_path() -> pathlib.Path:
    repo = ROOT / "srt_studio.py"
    return repo if repo.exists() else next(p for p in sorted(ROOT.glob("srt_studio_v*.py")))


def _load_app(name, compiled=False):
    """A separate copy of the app module; compiled=True defines __compiled__ first, as Nuitka does."""
    spec = importlib.util.spec_from_file_location(name, _app_path())
    mod = importlib.util.module_from_spec(spec)
    if compiled:
        mod.__dict__["__compiled__"] = object()
    spec.loader.exec_module(mod)
    return mod


@pytest.fixture(scope="module")
def app_mod():
    return sys.modules.get("srt_translator") or _load_app("srt_platform_app")


# ── NB1: the Nuitka exe is an exe too ─────────────────────────────────

def test_nuitka_build_counts_as_frozen(app_mod, monkeypatch):
    nb = _load_app("srt_platform_nuitka", compiled=True)
    assert nb.IS_COMPILED and nb.IS_FROZEN
    assert not app_mod.IS_COMPILED and not app_mod.IS_FROZEN          # running from source here
    assert nb.APP_DIR == pathlib.Path(sys.executable).parent
    asked = []
    monkeypatch.setattr(nb.messagebox, "askyesno", lambda *a, **k: asked.append(a) or True)
    monkeypatch.setattr(nb, "_try_import", lambda name: None)          # every package "missing"
    assert nb.ensure_dependencies(None) == [p[0] for p in nb.REQUIRED_PACKAGES] and not asked   # never pip in an exe
    line = nb.app_version_info("8.6.15")
    assert ("Windows exe" if os.name == "nt" else "Linux build") in line and "running from source" not in line


def test_restart_now_starts_the_real_program(app_mod, monkeypatch):
    """NB1: under Nuitka sys.executable names a python.exe that does not exist (v0.10.1 build); Restart now must start
    the real program file: the exe alone when compiled, [python, the app file] from source."""
    import types
    nb = _load_app("srt_platform_nuitka2", compiled=True)
    fake_exe = "C:/no/such/folder/python.exe"
    started = []
    for mod in (nb, app_mod):
        monkeypatch.setattr(mod.sys, "executable", fake_exe if mod is nb else sys.executable)
        monkeypatch.setattr(mod.subprocess, "Popen", lambda cmd, **kw: started.append(cmd))
        me = types.SimpleNamespace(_jobs={}, is_translating=False, _on_close=lambda: None)
        me._start_other_copy = lambda cmd, cwd, m=mod, s=me: m.App._start_other_copy(s, cmd, cwd)   # v0.10.2 AF5
        mod.App._restart_app(me)
    compiled_cmd, source_cmd = started
    assert len(compiled_cmd) == 1 and compiled_cmd[0] != fake_exe and os.path.isfile(compiled_cmd[0])
    assert compiled_cmd[0] == nb.program_path()
    assert source_cmd == [sys.executable, str(_app_path().resolve())]
    assert app_mod.program_path() == sys.executable


# ── LX1: colour fonts on old Tk (MediaClinic v0.20.2 LX2) ───────────────

def test_colour_fonts_skipped_only_where_tk_crashes(app_mod, tmp_path):
    f = app_mod.x11_skip_colour_fonts
    conf = tmp_path / "fonts.conf"
    conf.write_text("<fontconfig/>", encoding="utf-8")
    env = {}
    path = f(env, "linux", "8.6.12", str(conf), str(tmp_path))
    assert path and env["FONTCONFIG_FILE"] == path
    text = pathlib.Path(path).read_text(encoding="utf-8")
    assert str(conf) in text and "<patelt name=\"color\"><bool>true</bool>" in text
    assert f({}, "linux", "8.6.14", str(conf), str(tmp_path)) is None          # fixed Tk: nothing changes
    assert f({}, "win32", "8.6.12", str(conf), str(tmp_path)) is None
    assert f({}, "darwin", "8.6.12", str(conf), str(tmp_path)) is None
    assert f({"FONTCONFIG_FILE": "own.conf"}, "linux", "8.6.12", str(conf), str(tmp_path)) is None
    assert f({"SRT_STUDIO_COLOR_EMOJI": "1"}, "linux", "8.6.12", str(conf), str(tmp_path)) is None
    assert f({"SRT_STUDIO_COLOR_EMOJI": "0"}, "linux", "8.6.14", str(conf), str(tmp_path))
    assert f({}, "linux", "8.6.12", str(tmp_path / "missing.conf"), str(tmp_path)) is None
    assert app_mod._tk_version_tuple("8.6.12") == (8, 6, 12) and app_mod._tk_version_tuple("8.6b1") == (8, 6, 0)
    if sys.platform == "win32":
        assert app_mod._FC_SKIP_COLOUR_FILE is None and app_mod.MONO == "Consolas"


# ── LX1: language and number marks from the Linux locale ────────────────

def test_linux_language_from_the_locale_variables(monkeypatch):
    monkeypatch.setattr(i18n.os, "name", "posix")
    for var in ("LC_ALL", "LC_MESSAGES", "LANG"):
        monkeypatch.delenv(var, raising=False)
    assert i18n.windows_ui_language() == ""
    monkeypatch.setenv("LANG", "pt_BR.UTF-8")
    assert i18n.windows_ui_language() == "pt_BR" and i18n.resolve_language(None) == "pt-BR"
    monkeypatch.setenv("LC_MESSAGES", "es_MX.UTF-8")
    assert i18n.resolve_language(None) == "es"
    monkeypatch.setenv("LC_ALL", "C")                                  # "C" means no language: the next one counts
    assert i18n.resolve_language(None) == "es"


def test_region_marks_are_two_different_characters():
    dec, th = i18n.region_marks()
    assert len(dec) == 1 and th and dec != th


# ── LX1: FFmpeg and folders ────────────────────────────────────────────

def test_ffmpeg_download_only_on_windows():
    assert srt_media.CAN_DOWNLOAD == (os.name == "nt")
    assert (srt_media._creation_flags() == 0) == (os.name != "nt")          # POSIX Popen refuses any flags


def test_open_in_file_manager_uses_xdg_open(app_mod, monkeypatch, tmp_path):
    calls = []
    monkeypatch.setattr(app_mod.subprocess, "Popen", lambda cmd, **kw: calls.append((cmd, kw)))
    monkeypatch.setattr(app_mod.sys, "platform", "linux")
    app_mod.open_in_file_manager(tmp_path)
    assert calls[0][0] == ["xdg-open", str(tmp_path)] and calls[0][1].get("start_new_session")
    monkeypatch.setattr(app_mod.sys, "platform", "darwin")
    app_mod.open_in_file_manager(tmp_path)
    assert calls[1][0][0] == "open"


def test_linux_launcher_script():
    sh = ROOT / "SRT Studio.sh"
    data = sh.read_bytes()
    assert data.startswith(b"#!/usr/bin/env sh\n") and b"\r" not in data       # LF only, or sh fails
    text = data.decode("utf-8")
    assert "srt_studio.py" in text and "srt_studio_v*.py" in text and "requirements.txt" in text


# ── CI runs Python 3.10: every file must parse there ─────────────────────

_SKIP = {"__pycache__", "archive", ".git", "venv", ".venv", "build", "dist"}


@pytest.mark.parametrize("path", sorted(p for p in ROOT.rglob("*.py") if not _SKIP & set(p.relative_to(ROOT).parts)),
                         ids=lambda p: p.name)
def test_files_parse_as_python_310(path):
    ast.parse(path.read_bytes().decode("utf-8"), str(path), feature_version=(3, 10))

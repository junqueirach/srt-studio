"""v0.10.2 · AF4: error log (rotation), callback errors logged, diagnostics without keys, run logs without subtitle
text or key; a failed run still leaves its log. Everything in a temp logs folder (SRT_STUDIO_LOGS_DIR)."""
import importlib.util
import pathlib
import sys

import pytest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
tk = pytest.importorskip("tkinter")


def _load():
    repo = ROOT / "srt_studio.py"
    path = repo if repo.exists() else sorted(ROOT.glob("srt_studio_v*.py"))[-1]
    spec = importlib.util.spec_from_file_location("srt_translator", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules["srt_translator"] = mod
    spec.loader.exec_module(mod)
    return mod


st = _load()


@pytest.fixture
def logs(tmp_path, monkeypatch):
    monkeypatch.setenv(st.ENV_LOGS, str(tmp_path / "logs"))
    return tmp_path / "logs"


def test_app_log_rotates_and_masks_keys(logs, monkeypatch):
    monkeypatch.setattr(st, "APP_LOG_MAX", 300)
    for k in range(40):
        st.write_app_log(f"line {k} sk-ant-api03-SECRETSECRETSECRET")
    files = sorted(p.name for p in logs.iterdir())
    assert "app.log" in files and "app.log.1" in files and len(files) <= 1 + st.APP_LOG_KEEP
    assert "SECRETSECRET" not in "".join(p.read_text(encoding="utf-8") for p in logs.iterdir())


def test_a_forced_callback_error_is_logged(logs):
    root = tk.Tk()
    root.withdraw()
    try:
        app = st.App.__new__(st.App)              # only the hook: no window built
        app._log = lambda *a, **k: None
        try:
            raise ValueError("boom in a callback")
        except ValueError:
            st.App.report_callback_exception(app, *sys.exc_info())
    finally:
        root.destroy()
    text = (logs / "app.log").read_text(encoding="utf-8")
    assert "Tk callback" in text and "ValueError: boom in a callback" in text


@pytest.mark.filterwarnings("ignore::pytest.PytestUnhandledThreadExceptionWarning")
def test_thread_errors_are_logged(logs):
    import threading
    old = threading.excepthook, sys.excepthook
    try:
        st.install_error_hooks()
        t = threading.Thread(target=lambda: 1 / 0, name="worker-x")
        t.start()
        t.join()
    finally:
        threading.excepthook, sys.excepthook = old
    assert "thread worker-x" in (logs / "app.log").read_text(encoding="utf-8")


def test_diagnostics_have_no_key(logs):
    st.write_app_log("an error line")
    fake = "sk-ant-FAKE-test-key-0000-abcdef"
    text = st.diagnostics_text("SRT Studio 0.10.2", {"Settings file": "C:/x/.srt_studio_config.json"},
                               secrets=(fake, "plainkeywithoutprefix123"))
    assert "an error line" in text and "Settings file" in text and "Python" in text
    assert fake not in text and "plainkeywithoutprefix123" not in text


def test_run_log_lines_and_prune(logs):
    rl = st.RunLog("translate", "C:/films/Some Film.en.srt")
    rl.event("start", engine="claude", blocks=12, key="sk-ant-api03-SECRETSECRETSECRET")
    rl.event("batch", n=1, of=2, missing=0)
    rl.event("end", status="failed", reason="key")
    text = rl.path.read_text(encoding="utf-8")
    assert "start engine=claude blocks=12" in text and "end status=failed reason=key" in text
    assert "SECRETSECRET" not in text and rl.path.name.endswith("translate Some Film.en.log")
    out = logs.parent / "Some Film.pt-BR.srt"
    out.write_text("x", encoding="utf-8")
    assert rl.copy_next_to(str(out)).name == "Some Film.pt-BR.srt.log"
    for k in range(5):
        (logs / "runs" / f"old {k}.log").write_text("x", encoding="utf-8")
    st.prune_run_logs(logs / "runs", keep=3)
    assert len(list((logs / "runs").glob("*.log"))) == 3

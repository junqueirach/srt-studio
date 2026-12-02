"""UI1: every test runs the English interface with '.' and ',' as number marks, whatever the Windows language,
region or config say (set before the app module is imported, which fixes the language of its tables)."""
import os

os.environ.setdefault("SRT_STUDIO_UI_LANG", "en")
os.environ.setdefault("SRT_STUDIO_NUMBER_MARKS", ".,")

# v0.10.2 (AF4): the error log and run logs of a test run go to a temp folder, never to ~/.srt_studio/logs
import tempfile  # noqa: E402

os.environ.setdefault("SRT_STUDIO_LOGS_DIR", tempfile.mkdtemp(prefix="srt_studio_test_logs_"))

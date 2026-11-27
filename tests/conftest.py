"""UI1: every test runs the English interface with '.' and ',' as number marks, whatever the Windows language,
region or config say (set before the app module is imported, which fixes the language of its tables)."""
import os

os.environ.setdefault("SRT_STUDIO_UI_LANG", "en")
os.environ.setdefault("SRT_STUDIO_NUMBER_MARKS", ".,")

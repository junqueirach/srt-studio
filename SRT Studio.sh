#!/usr/bin/env sh
# SRT Studio for Linux (and macOS): runs the app from source (v0.10.1, LX1).
# Needs Python 3.10 or newer with Tk, plus the packages in requirements.txt.
#   Debian / Ubuntu:  sudo apt install python3-tk python3-venv ffmpeg xdg-utils
#   (FFmpeg: sync to the video and subtitles inside MKV / MP4; xdg-utils opens folders.)
#   then, once:       python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
# Settings go to ~/.srt_studio_config.json ; FFmpeg comes from the system (no download on Linux).
cd "$(dirname "$0")" || exit 1

PY=python3
[ -x .venv/bin/python ] && PY=.venv/bin/python

if ! "$PY" -c "import tkinter" 2>/dev/null; then
    echo "Tk for Python is missing. Debian / Ubuntu: sudo apt install python3-tk (Fedora: python3-tkinter)."
    exit 1
fi
if ! "$PY" -c "import requests, anthropic, pysubs2, numpy, webrtcvad" 2>/dev/null; then
    echo "Python packages are missing. Once:  python3 -m venv .venv && .venv/bin/pip install -r requirements.txt"
    exit 1
fi

if [ -f srt_studio.py ]; then
    MAIN=srt_studio.py
else
    MAIN=$(ls srt_studio_v*.py 2>/dev/null | sort -V | tail -n 1)
fi
if [ -z "$MAIN" ]; then
    echo "srt_studio.py was not found next to this script."
    exit 1
fi
exec "$PY" "$MAIN" "$@"

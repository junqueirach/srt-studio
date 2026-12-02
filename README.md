# SRT Studio

**Translate, fix, sync and convert subtitle files (SRT, ASS, WebVTT and more), and take subtitles straight from MKV/MP4 videos.**
Interface in English, Portuguese (Brazil) and Spanish · Windows and Linux. Formerly *SRT Translator* (renamed in v0.9.0).

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Platforms](https://img.shields.io/badge/platform-Windows%20%7C%20Linux-lightgrey) [![CI](https://github.com/junqueirach/srt-studio/actions/workflows/ci.yml/badge.svg)](https://github.com/junqueirach/srt-studio/actions/workflows/ci.yml) ![Version](https://img.shields.io/badge/version-0.10.2-brightgreen)

<p align="center"><img src="docs/screenshots/srt-studio.png" alt="SRT Studio: the Sync tab finds that a Spanish subtitle appears 1.0 s late against an English one" width="900"></p>

**Download for Windows:** get `SRT-Studio-<version>-win64.zip` (about 46 MB) from the [latest release](https://github.com/junqueirach/srt-studio/releases/latest). Unzip it, open the `SRT Studio` folder and double-click `SRT Studio.exe`. No Python needed. Each download has a `.sha256` file next to it to check it (PowerShell: `Get-FileHash SRT-Studio-<version>-win64.zip`). For the Claude engine you need your own API key (see Quick start).

> **Windows SmartScreen:** the file is not code-signed, so Windows may show "Windows protected your PC". Click **More info**, then **Run anyway**. You can also run the app from source (see Quick start) and read every line of the code first. From v0.10.1 the Windows exe is built with Nuitka (the Python code compiled to C), which antivirus programs flag far less often than the former PyInstaller build.

**Download for Linux:** get `SRT-Studio-<version>-linux-x64.tar.gz` from the same release (built on Ubuntu 22.04: it runs on that release and newer distributions; check it with `sha256sum -c` and its `.sha256` file), then `tar -xzf SRT-Studio-<version>-linux-x64.tar.gz` and start `SRT Studio/SRT Studio`. Or run it from source with the launcher:

```
sudo apt install python3-tk python3-venv ffmpeg xdg-utils     # Debian / Ubuntu (Fedora: python3-tkinter)
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./"SRT Studio.sh"
```

On Linux FFmpeg comes from the system (no download), drag and drop is not available (use **Open…**), and the title bar follows the desktop theme. Settings go to `~/.srt_studio_config.json` as on Windows. macOS: run from source the same way (not tested; no Mac to test on).

## How it works

<p align="center"><img src="docs/screenshots/how-it-works.png" alt="Open, check / fix / sync, translate, save or convert" width="900"></p>

1. Open a subtitle (**Open…**, Ctrl+O, **Recent ▾**, or drop it on the window on Windows), or a video with **Sub from video…** and pick one of its subtitle tracks. The left side shows the file (format, encoding, blocks, language), **At a glance** statistics and its **Status**: sync, source check and translation.
2. The **Overview** tab has a card per service with its state and the next step. If the source check found problems, the **Fix** tab lists them by kind: **Fix all**, **Undo**, **Save repaired copy…**. If the timing is off, the **Sync** tab fixes it (see *Sync* below).
3. On the **Translate** tab pick the target language, the provider and, for Claude, the model. Check the cost estimate; optionally run a 20-block **Sample** (from the busiest dialogue in the middle, or from the start).
4. Press **Start translation** (it becomes **■ Stop** while it runs). Blocks are translated in parallel batches, checked, repaired if needed and saved as `Movie.pt-BR.srt` (or `.ass`, `.vtt`… in the source's own format). A finish message shows the real cost and any line the model declined (kept in the original and marked ⚑).
5. **Convert / Extract** saves the subtitle in another format, converts several files at once, or takes subtitle tracks out of a video.

<p align="center"><img src="docs/screenshots/srt-studio-overview.png" alt="The Overview tab: one card per service above the subtitles table" width="900"></p>

## What it does

- **Quality check** with a friendly score (e.g. *Quality 86 · Good*): reading speed, line length and line breaks, time on screen, gaps, dots and dashes, numbers, sound labels and lyrics, and after a translation the translation checks; based on the [BBC Subtitle Guidelines](https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles), with the limits of the Netflix style guide of each language. **Fix safe ones** (line breaks, dots, short gaps, reading time: start times never move) and **Shorten with AI…** for blocks still too fast, after a review list
- **Translation that fits the screen**: each block is sent with its time on screen and a character budget, with 5 source lines before and 3 after it as context, and your **Notes for the translator** (setting, style, register)
- **Interface in English, Portuguese (Brazil) and Spanish** (follows the Windows language or the Linux locale; Settings → General → Interface language)
- **Windows and Linux**: a Windows exe and a Linux download; on both it can also run from source
- **Convert / Extract**: save a subtitle as SRT, ASS, SSA, WebVTT, MicroDVD, MPL2, TMP, TTML or JSON with a preview of what a format cannot keep; convert many files at once (more formats through FFmpeg); take subtitle tracks out of a video in any format
- **Old encodings**: files in old Windows code pages (Central European, Cyrillic, Greek, Turkish, Hebrew, Arabic) are read correctly; when the app is not sure it shows the possible readings and asks
- **Right-to-left output** for Hebrew and Arabic translations (direction marks: Smart, Basic players, Off)
- **Every text subtitle format**: SRT, ASS/SSA (styles, positions and comments kept), WebVTT, MicroDVD, SAMI, TTML, MPL2/TMP. Output in the same format or always SRT. Picture subtitles (PGS `.sup`, VobSub) need OCR and are not supported
- **Source check and repair**: text without a timing line (kept, never dropped), unreadable or reversed timings, zero durations, overlaps, wrong order, bad numbering, and ad or credit lines such as "Subtitles by … www.OpenSubtitles.org". Repair works in memory; *Save repaired copy…* writes a `.bak` first when it replaces the original
- **Sync**: fix subtitles that appear too early or too late, drift (another frame rate) or were made for another cut of the film, automatically against another subtitle that is in sync (any language), against the **video's audio**, or against a subtitle track inside a video; or by hand (offset, frame rate, two points). Check one file or a whole folder. See *Sync* below
- **Subtitles inside videos**: open an MKV, MP4, MOV, WEBM or AVI and pick a text subtitle track to translate, to use as the sync reference or to save as a file (ASS tracks stay ASS). The video is never changed
- **"Translated by AI" notice**: a short block in the target language at the start of the output (on by default, text and duration configurable)
- **32 languages**, detected by alphabet first (Thai, Cyrillic, Greek, Hebrew, Arabic, Devanagari, Hangul, Kana, Han) and then by common words; "language ?" instead of a wrong guess
- Two engines: **Claude** (best quality, bring your own key) and **MyMemory** (free, for testing)
- **Structure-preserving**: timings and line counts are never touched, only text is translated, and the saved file is read back and verified
- **Live model list and live pricing** from Anthropic, cached for offline use, plus a local `pricing.json` override
- **Real cost** of every run from the API usage, next to the estimate, with the total for the subtitle (runs, samples, name detection)
- **Hearing-impaired cues**, **name preservation** (with auto-detect), optional **context file** (same film in another language)
- Output encoding: UTF-8 with BOM (default), UTF-8 without BOM, or the same as the source
- **Logs and diagnostics**: errors go to `~/.srt_studio/logs/app.log` (Help ▾ → Open logs folder); About → Copy diagnostics for a bug report (API keys masked); a run log for each translation and sync
- **One window**: starting the app again brings the open window forward and opens the file there
- **Updates** (Windows exe): Check for updates can download and install the new version next to the current one, with its SHA-256 checked

## Quick start

```
python srt_studio.py
```

The first run offers to install the packages the app needs if they are missing (`requests`, `anthropic`, `pysubs2` for formats other than SRT, `numpy` for sync, `webrtcvad-wheels` for sync to the audio). Drag and drop is built into Windows (no extra package since v0.10.1). Or install them yourself:

```
pip install -r requirements.txt
```

Sync to the video, subtitles inside videos and some Convert formats also need **FFmpeg**. It is not bundled. On Windows, the first time a feature needs it, the app offers to download it (about 81 MB, checked against a fixed SHA-256, stored in `~/.srt_studio/tools/ffmpeg`) or lets you choose an `ffmpeg.exe` you already have. On Linux it uses the system's FFmpeg (`sudo apt install ffmpeg`). A copy on the PATH is found by itself.

For the Claude engine you need an API key from [console.anthropic.com](https://console.anthropic.com). Enter it in **⚙ Settings** or set the `ANTHROPIC_API_KEY` environment variable. The key is kept in `~/.srt_studio_config.json`, outside this repository, and is sent only to `api.anthropic.com`. On the first start after the rename, the settings of SRT Translator (`~/.srt_translator_config.json`) are imported once; the old file is left as it was.

## The window

| Part | What it does |
|---|---|
| Toolbar | **Open…**, **Recent ▾** (last 8 files), **Sub from video…** (opens Convert / Extract on a video), **Check quality** (the quality report), **⚙ Settings**, **Help ▾** (Help, Translation engines, Check for updates…, Open logs folder, About). Click the logo for **About** (author, contact, GitHub, Reddit, licence). A thin **progress line** under the toolbar shows a long job (blue, green when done, red on a failure). |
| Left side | Only the subtitle you work on: **SUBTITLE** (file name, format / encoding / blocks / language labels), **AT A GLANCE** (length, words, average reading speed, blocks too fast, longest line, overlaps and short gaps, italic and sound labels, speakers), **STATUS** (sync, source check, translation, each with a link to its tab) and **LINKED FILES** (video, reference, context). Before a file is open: Open…, Sub from video…, the recent files and what the app does. |
| Divider | Drag it to make either side wider. When the window is resized, both sides keep their proportion. Double-click it, or Settings → General → Reset layout, to go back to the default. |
| Overview tab | A card per service (Sync, Fix, Translate, Convert / Extract) with its state and the next step, above the **Subtitles table** (number, time, source, translation, ⚑ flag; Show *All / Flagged / Repaired / Synced*, search; the strip below shows the selected block in full). |
| Translate tab | Languages (⇅ swaps them), engine and model (★ = recommended; hover for details), **Options** summary with **Edit…**, **Names** (Edit list…, Detect), **Notes for the translator** (up to 500 characters, saved as `Movie.notes.txt` next to the subtitle), estimated cost (**↻ exact**), **Start translation** (it becomes **■ Stop** during a run), **Sample** from the middle or the start; the Subtitles table beside it. |
| Sync tab | Methods on the left: **Automatic** (To another subtitle, To the video — its text track first, then the audio —, Sub from video), **Check** (Check sync, Check a folder…) and **Fine-tune** (Shift, Frame rate, Two points). On the right: one verdict with a **Fix it** button, the facts (offset, speed, cuts, match before → after), a preview of the new times and a timeline. **Apply** changes the times in the app, **Save synced copy…** writes a file (a `.bak` first when it replaces the original), **Undo sync** restores the times the file had, **Report…** shows what changed. |
| Fix tab | The source check: problems by kind (ad and credit lines, broken blocks, overlaps…), **Fix all**, **Undo**, **Save repaired copy…**. |
| Convert / Extract tab | **This subtitle** in another format (SRT, ASS, SSA, WebVTT, MicroDVD, MPL2, TMP, TTML, JSON) with a preview and a **Lost or changed** list; **Several files…** at once (also LRC, SubViewer, SCC, Spruce STL and more through FFmpeg); **Extract from a video**: tick its subtitle tracks and save them in any format. The original is never changed. |
| Names | Translate → Names → **Edit list…**: one name per line; **Detect** (Claude); a `Movie.names.txt` next to the subtitle is loaded automatically. The list belongs to one subtitle. |
| Log tab | Each line with its time and source; Show *All / Warnings / Errors / This run only*; **Copy** and **Save log…**. A dot on the tab blinks while lines arrive (amber / red after a warning / error). |
| Status bar | What is happening, the percentage of a run, the last cost, and **Open folder** after a saved run. |
| Finish message | The saved file, flagged blocks, structure check, the cost of the run next to the estimate, the total for this subtitle and where the prices came from. If saving fails, it says why, shows the cost and offers **Save as…**. Can be turned off in Settings → Output. |
| Failure message | When a run cannot work (API key rejected, model not found, no connection, MyMemory daily limit) it stops at once: **no file is written and no AI notice is added**, and a *Translation failed* message says what happened and what to do. When only some batches fail, the file is saved and the message counts only the blocks that really changed; the others are named and marked ⚑. |
| Languages | The interface is in **English, Portuguese (Brazil) and Spanish**: Settings → General → Interface language (*Same as Windows* by default; a change applies after **Restart now**). Numbers and month names follow the Windows region. The subtitles, the prompts and the AI notice are never affected. |
| Settings | **General**: API key, models and prices, the optional `pricing.json` (found / not present, Open folder), interface language, reset layout, dark title bar, check for updates at start (off by default), **video tools** (where FFmpeg is; Choose, Download, Check). **Output**: finish message, output format, encoding, AI notice, sync check when a file is opened. **Repair**: remove ad and credit lines, extra patterns. **Files**: where the settings file is. **Quality**: the profile (Streaming, BBC (English) or Custom) with its limits and where they come from. **Output** also has the run log switches; **video tools** has *Search again*. |
| Keyboard | Ctrl+O open · Ctrl+Enter start · Esc stop a run · Ctrl+1 … 6 tabs · Ctrl+S save the log (Log tab) · F1 Help. |
| Old encodings | Files in old Windows code pages (Central European, Cyrillic, Greek, Turkish, Hebrew, Arabic) are read correctly; when the app is not sure it asks, showing the possible readings. |
| Right-to-left | Settings → Output: direction marks for Hebrew and Arabic translations (Smart, Basic players, Off). |

## Quality control

After every run each block is compared with its source:

- text identical to the source (likely untranslated)
- missing or empty lines, lost formatting tags
- names from the preserve list that disappeared

- letters of another alphabet in the translation (e.g. Arabic letters in Hebrew; names from the list are allowed)

Blocks with these problems are sent back to Claude once, in small groups. Whatever remains is listed in the Log and marked ⚑ in the Subtitles table. A batch whose output was cut off by the token limit is split in half and retried automatically. A line the model declines to translate no longer stops the run: the batch is sent again, then split down to that line; if it is still declined it stays in the original language, is marked ⚑ and is listed in the finish message.

### Quality check

<p align="center"><img src="docs/screenshots/quality-check.png" alt="The quality report: Quality 95 · Excellent, what would raise the score, the checks by kind and each flagged block" width="900"></p>

**Check quality** (toolbar, or the link on the Fix tab) checks the open subtitle, or the translation after a run
(with the source's score beside it). It is based on the
[BBC Subtitle Guidelines](https://www.bbc.co.uk/accessibility/forproducts/guides/subtitles), and every flag names
its rule (e.g. *BBC 3.4 Break at natural points*). The limits come from the profile in Settings → Quality:

| Profile | Limits | Source |
|---|---|---|
| **Streaming** (default) | the subtitle language's characters per second (English and Arabic 20, Hindi 22, Korean 12, Chinese 9, Japanese 4, most others 17), 42 characters per line (Chinese and Korean 16, Japanese 13, Thai 35), 2 lines, 5/6 s to 7 s on screen, gaps of 2 frames or at least half a second | the [Netflix Timed Text Style Guides](https://partnerhelp.netflixstudios.com/hc/en-us/sections/22463232153235-Timed-Text-Style-Guides) of each language |
| **BBC (English)** | 160–180 words per minute, at least 0.3 s per word, 37 characters per line, 2 lines, gaps of 0 or at least 1 s | the BBC Subtitle Guidelines |
| **Custom** | your own limits | — |

The checks: too fast to read, too short or too long on screen, line too long, too many lines, line breaks that
split an article from its noun and the like (English, with short lists for Portuguese, Spanish, French and German),
short gaps, dots and speaker dashes, numbers (English style; a number of the source missing in the translation),
sound-label and lyric style, sync with speech (only when the video's speech map has been read by a sync), and for a
translation: wrong alphabet, lines re-split by the app, and the translation checks above.

**The score** (0–100: Excellent, Good, Fair, Needs a look) is SRT Studio's own summary of these checks, not an
official BBC score. It counts the share of blocks with an issue per group (reading speed 35, layout 20, timing 20,
style 10, translation 15), forgives the first 10 % of blocks in each group, reaches the full group penalty at 50 %,
and counts slightly-over blocks, short gaps and style issues half. Up to three tips say what would raise it most.

**Fix safe ones** re-breaks lines (the same words), fixes `..` endings and mixed ellipsis styles, closes short gaps and
gives too-fast blocks the free time after them. Start times never move and words never move between blocks. The
changes are in the app only: **Undo** goes back, **Save fixed copy…** writes the file (a `.bak` first when it
replaces one). **Shorten with AI…** (Claude) sends only the blocks still too fast, one request each with the BBC
editing rules; you see the cost first and accept, edit or reject each shorter text in a review list. **Save report…**
writes the whole report as text.

## Models and pricing

The app does not hardcode the model list. On start, and whenever you press ↻, it reads `GET /v1/models` and shows every current Claude model with its context size. The list is cached in the settings file so the app also opens offline.

Prices are resolved in this order:

1. `pricing.json` next to the app, if present (see `pricing.example.json`)
2. the official pricing page, downloaded once a day and cached
3. a built-in table, used only when both fail (the finish message then says the price may be out of date)

`pricing.json` format, prices in dollars per million tokens, keys are model family and version:

```json
{
  "haiku 5.5":  {"input": 0.10, "output": 0.50},
  "sonnet 5.5": {"input": 2.00, "output": 10.00}
}
```

Typical cost, measured on a 903-block, 90-minute documentary translated to Brazilian Portuguese with Claude Haiku 5.5: about two cents. Thinking is turned off, or effort set to low, on every model so no reasoning tokens are billed.

## Sync

The Sync tab compares timing only (when text is on screen), so the reference can be in any language.

- **To another subtitle**: a subtitle that is in sync with your video. The app finds a constant offset, a different speed (frame rate), cuts and inserted scenes (another version of the film) and uneven timing, and shows one verdict with a **Fix it** button. When the reference shares the line timing (the same file, or a translation that kept it), each line is aligned to its counterpart.
- **To the video**: if the video has a text subtitle track (any language), the subtitle is synced to that track, which is usually exact. Otherwise the app finds where people speak in the audio track (the centre channel of 5.1 sound, where film dialogue is) and matches the subtitle to it; reading the audio takes about 20–60 s for a film and is kept for the next time. The result says which was used, and a tick box keeps the audio.
- **Sub from video**: a subtitle track inside an MKV or MP4 used as the reference.
- **Check sync / Check a folder…**: the same comparison, status only; nothing is changed.
- **Shift, Frame rate, Two points**: by hand, with a live preview.

A reference that does not belong to the film gives "? Cannot tell" instead of a wrong fix, and a fix with low confidence is never written without asking.

**Known limits** (measured on real films):

- Against the video's audio, offset and speed are found reliably (every measured case), and land within about 0.15 s of the subtitle's own timing (−0.14 to +0.09 s on 14 subtitles of 8 films). A missing or extra scene is found in about 6 of 10 cases (v0.10.1: 1 in 42), uneven timing (an offset that changes every few minutes) only in about 1 of 10, because speech detection also reacts to music and effects. For another version of the film, or for uneven timing, sync to a subtitle of that version: it finds a missing scene in 9 of 10 cases and fixes uneven timing in 2 of 3.
- Two good subtitles of the same film can themselves differ in places (measured: 0.3 s for ten minutes). Synced to each other, the result is "uneven timing", and the subtitle follows the reference there.
- Small random errors of single lines (±0.15–0.3 s) cannot be told apart from normal differences when the reference is a subtitle in another language; two good subtitles of the same film already differ by about 0.06–0.14 s per line.
- Picture subtitle tracks (PGS, VobSub) are listed but need text recognition (OCR), which is not supported.

## Hearing-impaired subtitles

Cue lines written as `[door slams]`, `(laughs)` or `APPLAUSE` are translated and keep their bracket or capital style. Untick *Translate hearing-impaired cues* (Options) to leave them untouched. Lines made only of punctuation, numbers or music notes are never sent for translation.

## Development

```
pip install -r requirements.txt pytest pyflakes
python -m pytest tests -v
python tools/make_icon.py        # rebuilds assets/icon.ico and icon-small.ico from the drawing (needs Pillow)
```

`tests/test_sync.py` tests the sync engine on synthetic films (offsets, frame rates, cuts, intros, jitter), `tests/test_media.py` the FFmpeg helpers (download with a fake server, cancel, checksum, probe, track extraction). `tests/test_core.py` covers parsing (all formats), repair, the AI notice, language detection, naming, cues, tags, the glossary, the pricing parser, the cost estimate and ledger, the batch protocol with a fake client, quality control and, with a window, the tabs and dialogs. `tests/test_quality.py` covers the quality checks, the score and the safe fixes, `tests/test_prompt_v0102.py` the translation prompt (budgets, context window, notes) and Shorten with AI with a fake client, `tests/test_af4.py` the logs and diagnostics, `tests/test_af3_af5.py` the update install and the single window. `tests/test_i18n.py` checks the three interface languages (every text has a key, placeholders match, nothing left untranslated), `tests/test_lint.py` runs pyflakes, and `tests/test_platform.py` the Windows exe and Linux parts (and that every file parses with Python 3.10). No API key or network is needed. Some tests use the local `test media` folder when it exists and are skipped otherwise. GitHub Actions runs the whole suite on Ubuntu with Python 3.10 and 3.12 under a virtual display, and builds the Linux download.

## Project facts

- Built in small steps, from a command-line script (`archive/versions/srt_translator R0 (no GUI).py`) to the GUI in v0.6.0, the quality-control release v0.7.0, the one-screen redesign in v0.8.0, the fixes in v0.8.1, in v0.9.0 the new name, layout and icon, all text subtitle formats, source repair and the AI notice, in v0.9.1 honest failure reports, the About window and a polished window, in v0.10.0 sync (to a subtitle, to the video's audio, to a track inside a video) and subtitles taken straight from videos, and in v0.10.1 the new layout with one tab per service, Convert / Extract, the interface in English, Portuguese and Spanish, old encodings, right-to-left output, a Nuitka-built Windows exe and the Linux version, and in v0.10.2 the quality check with its score, translation that fits the screen (time and character budget per block, context lines, notes), a sharper sync to the audio, logs and diagnostics, one window, and updates installed from the app
- `web-prototype/` holds an early React version of the interface
- Changes per version are in [CHANGELOG.md](CHANGELOG.md)
- The app is split into `srt_studio.py` (the window), `srt_sync.py` (timing and the matching engine, no window code), `srt_media.py` (FFmpeg), `srt_quality.py` (the quality checks, score and safe fixes, no window code), `srt_update.py` (download and unpack of a new version), `srt_i18n.py` (interface languages, number marks) and `srt_i18n_catalog.py` (the texts in English, Portuguese and Spanish)
- Tested on Windows and, from v0.10.1, on Linux: GitHub Actions runs every test on Ubuntu with Python 3.10 and 3.12, and builds the Linux download on Ubuntu 22.04

## Third-party software

- **FFmpeg** (downloaded on demand, never bundled): the LGPL build `n8.1.3` from [BtbN/FFmpeg-Builds](https://github.com/BtbN/FFmpeg-Builds), licensed under the **GNU LGPL v2.1 or later**. Its licence file is kept next to it in `~/.srt_studio/tools/ffmpeg`. FFmpeg is a trademark of Fabrice Bellard; see [ffmpeg.org](https://ffmpeg.org/legal.html).
- **webrtcvad** (speech detection, MIT), **numpy** (BSD), **pysubs2** (MIT), **anthropic** (the Claude SDK, MIT), **requests** (Apache 2.0). Drag and drop uses Windows' own `WM_DROPFILES` (since v0.10.1; tkinterdnd2 is no longer used).
- The Windows exe is built with **Nuitka** (Apache 2.0); the Linux download with **PyInstaller** (GPL with an exception that allows any licence for the built program). The anthropic SDK ships inside the exe as plain Python files.

---

## Community and contact

- **Reddit:** [r/SRTStudio](https://www.reddit.com/r/SRTStudio/) — questions, ideas, show your results
- **Bugs and requests:** [GitHub issues](https://github.com/junqueirach/srt-studio/issues)
- **Email:** junqueira.ch@gmail.com
- **New versions:** [Releases](https://github.com/junqueirach/srt-studio/releases) (the app can check for you: Help ▾ › Check for updates…)

The same links are in the app under Help ▾ › About SRT Studio.

## How this was built

Built with **Claude (Anthropic)** as the coding partner. I wrote the requirements and the revision prompts, tested every build on real data, and decided what to fix next. The `archive/versions/` folder keeps every earlier release so the iteration history is visible.

**Security note:** the app stores any API keys you enter in a local settings file outside this repository. `.gitignore` excludes config and settings files so keys are never committed.

## Contributing and security

See [CONTRIBUTING.md](CONTRIBUTING.md) and [SECURITY.md](SECURITY.md). Bug reports and ideas are welcome through the issue templates.

## Licence

MIT. See [LICENSE](LICENSE).

## Author

Luiz Junqueira - [junqueira.ch](https://www.junqueira.ch) - [LinkedIn](https://www.linkedin.com/in/luizjunqueira/)

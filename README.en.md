# Focus Guard

[![Release](https://img.shields.io/github/v/release/moseleee/FocusGuard.svg)](https://github.com/moseleee/FocusGuard/releases/latest)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Platform](https://img.shields.io/badge/platform-Windows%2010%20%7C%2011-0078D6.svg)](#)
[![Python](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](#)
[![No Network](https://img.shields.io/badge/network-none-brightgreen.svg)](#)

[中文说明](README.md) · **English**

> A local focus guard for Windows. It reads nothing but the title and process name of the foreground window — switch to anything else for more than 5 seconds and a topmost card appears in the middle of the screen to pull you back.

**No screenshots · No OCR · No network · No uploads · No telemetry**

Windows 10 / 11 · Python 3.10+ (source only) · MIT License

The interface is bilingual: switch between 中文 and English with the globe button in the header.

---

## Why it exists

Most focus tools either ask you to check in manually (easy to fool yourself) or screenshot your screen and run OCR (expensive for privacy, prone to false positives). This one takes a third path:

**It reads three pieces of metadata from the Windows foreground window** — process name, window title, full executable path. That is enough to tell "Word" from "a video site", and it never touches a single pixel of your screen.

The trade-off: it cannot distinguish a lecture video from an anime episode on the same website. Hence the `Count this as study` (这一刻算学习) button — one click when it guesses wrong, the rule is written to `config.json`, and it gets more accurate the longer you use it.

---

## Features

| Feature | What it does |
| --- | --- |
| Four-layer classification | self-exemption → focus mode → exact whitelist → title/site content rules |
| Distraction reminder | after the threshold (5 s by default) a topmost red card and a chime appear; switch back or dismiss and it disappears |
| Focus mode | lock onto one window; leaving it counts as distraction; if the target closes, judging pauses with a notice |
| Correction | `Count this as study` (这一刻算学习) writes the current window into your rules; `Manage rules` (管理规则) lists and deletes them |
| Pomodoro | off by default; focus/break cycles rotate automatically and completed rounds are counted |
| Temporary pass | 5 / 10 / 15 / 30 min presets plus custom 1–180 min; resumes automatically when time is up |
| Session tags | built-in 论文 / 复习 / 阅读 / 尽调 (paper / revision / reading / due diligence), fully editable; filter and stack statistics by tag |
| My data | session list (edit / delete / backfill), weekly / monthly / all-time totals, 30-day bar chart, CSV export |
| Six themes | Warm Paper / Amber Lantern / Sepia Parchment / Mint / Mist Blue / Night; applied instantly and remembered |
| Backdrop | One illustration per theme drawn behind the content; cards float above it and it takes no layout height — scroll to the bottom to see the whole desk |
| Card opacity | 50%–100% (default 70%), how much of the backdrop shows through the cards |
| Tunable | Seven collapsible groups: distraction threshold (3 / 5 / 8 / 10 s or custom), alert cooldown, daily pomodoro goal, sound, minimize after start, font size, clock elapsed / remaining, card opacity |
| Bilingual UI | Chinese / English switch; timers and records survive the switch; full guide in both languages |
| Log redaction | process name only by default; window titles are written as `[title hidden]` |
| Log rotation | over the size limit the log is archived to `.1` / `.2` / `.3`, three kept |
| Built-in manual | 16 chapters compiled into the EXE, so one exe file is self-documenting |

<img src="docs/screenshots/main-warm-en.png" width="440" alt="Focus Guard main window">

*Warm theme, card opacity 70%, illustration behind the whole window*

Interface layout (text sketch; the annotated version is chapter 3 of `使用说明.html`, in Chinese):

```
┌──────────────────────────────────────────────────┐
│ Focus Guard · local only · no screenshots        │
│                [🌐 EN ▾] │ Settings My data Guide│
├──────────────────────────────────────────────────┤
│ ●Watching  streak 12:30       24:31  24 │ 0 │ 0  │
│ streak     [Pause] [This counts as study] ●●○○   │
│ ─────────────────────────────────────────────    │
│ Pomodoro  ☐ cycles  Focus[25]m  Break[5]m        │
│ current window / verdict (two small lines)        │
├──────────────────────────────────────────────────┤
│ Quick pause  5 10 15 30 min  custom[20]  start   │
├──────────────────────────────────────────────────┤
│ Session tag  Thesis Review Reading ＋new manage  │
├──────────────────────────────────────────────────┤
│ Detection  Smart  Focus mode            Rules     │
│ Target: none  Lock  Change  Clear                 │
├──────────────────────────────────────────────────┤
│ running 00:12 · threshold 5 s · every 2 s v1.2.0 │
└──────────────────────────────────────────────────┘
```

**Language** is the globe button in the header, not a settings row. The **pomodoro and its lengths** sit under the clock, because they are part of the timer. **Theme and log privacy** live in the **Settings** popup, which can be dragged anywhere. There is no separate Exit button — the window's ✕ does that.

---

## Screenshots

**Main window** — warm on the left, dark on the right. The illustration sits at the very bottom of the window and the cards float on it; how much shows through is up to *Card opacity*.

<img src="docs/screenshots/main-warm-en.png" width="300" alt="Warm theme"> <img src="docs/screenshots/main-dark-en.png" width="300" alt="Dark theme">

**Settings** — seven collapsible groups: distraction threshold and cooldown, pomodoro, alerts, startup, interface, appearance (six themes, backdrop art, card opacity), privacy.

<img src="docs/screenshots/settings-en.png" width="300" alt="Settings">

**My data** — today and this week, a daily stacked chart, and the session table (editable, back-fill, CSV export).

<img src="docs/screenshots/data-en.png" width="600" alt="My data">

**Distraction alert** — a topmost card in the middle of the screen once you stay away past the threshold.

<img src="docs/screenshots/alert-en.png" width="400" alt="Distraction alert">

---

## Quick start

### Option 1: run the EXE

1. Download `FocusGuard.exe` from [Releases](https://github.com/moseleee/FocusGuard/releases/latest) (or build it yourself, see below)
2. Put it in a **writable** folder (not `Program Files`)
3. Double-click

Data is written next to the EXE by default; if that folder is read-only it falls back to `%LOCALAPPDATA%\FocusGuard`.

> A one-file EXE has to unpack itself on first launch, so expect 2–3 seconds without any window. Antivirus software occasionally flags PyInstaller binaries — add an exception, or just run from source.

### Option 2: run from source

```bash
git clone https://github.com/moseleee/FocusGuard.git
cd FocusGuard
pip install pillow          # optional; without it the banner degrades
python focus_guard.py
```

For a console-free window use `pythonw.exe focus_guard.py`, or double-click `start_focus_guard.bat` (it skips the Microsoft Store stub of Python).

### Self-test

```bash
python focus_guard.py --selftest
```

It checks theme palettes, config sanitising, session I/O, midnight-spanning display, CSV escaping, log redaction, classification rules and manual parsing — all inside a temporary directory. **It never touches real data** and prints `N passed` at the end.

The EXE has no console; run it with `--selftest` and the result is written to `selftest.txt` next to the executable.

---

## How classification works

`classify()` runs top-down and returns on the first hit:

| Layer | Rule | Result |
| --- | --- | --- |
| 0 | No foreground window (locked screen / switching), desktop or shell UI | ignored — no timing, no popup |
| 1 | Foreground PID equals this process; or a console/launcher process with a trusted path | exempt |
| 2 | Focus mode: same window → study; different → distraction; target closed → pause with a notice |
| 3 | Matches a path / process / title keyword learned from `Count this as study` | study |
| 4a | Matches the built-in whitelist (Word, PDF readers, IDEs, Anki…) with a trusted path | study |
| 4b | Browser or document reader whose title matches a course/document keyword, or a `Chapter N` pattern | study |
| 5 | Everything else | distraction; popup once the threshold is exceeded |

Design details:

- **Path trust check** — the whitelist matches full paths only, so a copy of `winword.exe` sitting in `%TEMP%` does not count.
- **Content keywords only apply to browsers and known readers** — otherwise any program could rename its title and pretend to be study.
- **Self-exemption by PID** — PIDs cannot be forged, so it will never pop a reminder over itself.
- **Pause means frozen** — while paused there is no judging, no timing, no popups, and the clock stops too.

---

## Privacy

| Does it | Explanation |
| --- | --- |
| Screenshot | ❌ no screenshots, no recording |
| OCR / content recognition | ❌ reads the window title string only |
| Connect to the network | ❌ no network requests at all |
| Upload / telemetry | ❌ no account, no usage reports |
| Log window titles | ⚠️ redacted by default, process name only; can be turned off in Settings → Privacy |

Redaction is the default because window titles often carry paper titles, client names or file names. The log keeps entries like `WINWORD.EXE`.

---

## Data files

Everything lives next to the program (next to the EXE in packaged mode) as plain JSON / CSV — editable by hand, easy to back up.

| File | Contents | Advice |
| --- | --- | --- |
| `config.json` | threshold, theme, tags, learned rules, window size, privacy and rotation settings | back it up |
| `sessions.json` | focus sessions (time, duration, distraction, pomodoro, tag, note) | back it up |
| `focus_log.csv` | distraction / return event stream, opens in Excel | optional |
| `app.log` | runtime trace (no console under `pythonw`) | deletable |
| `error.log` | uncaught exception stack traces | check when it crashes |

---

## Configuration

Everything exposed in the UI is reachable from the top-right corner (language button, Settings popup) or the timer card (pomodoro). For keys without a UI entry, quit the app and edit `config.json`:

| Key | Default | Meaning |
| --- | --- | --- |
| `threshold` | `5` | seconds away from the study window before a popup |
| `poll` | `2` | foreground polling interval (seconds) |
| `pomo_enabled` | `false` | enable Pomodoro cycles |
| `pomo_focus_min` | `25` | focus minutes per round |
| `pomo_break_min` | `5` | break minutes per round |
| `privacy_process_only` | `true` | log process name only (hide window titles) |
| `log_max_kb` | `512` | rotate a log file once it exceeds this size |
| `theme` | `"warm"` | `warm` / `dark` / `mint` / `blue` |
| `lang` | `"zh"` | `zh` / `en` |
| `tags` | 4 defaults | session tags (max 30, each ≤16 characters) |

Break it and the app rebuilds defaults on the next start.

---

## Building the EXE

```bash
python -m venv .venv-build
.venv-build\Scripts\python -m pip install pyinstaller pillow
```

Then double-click `build_exe.bat`, or run:

```bash
.venv-build\Scripts\python -m PyInstaller --noconfirm --clean --onefile --windowed ^
  --name FocusGuard --icon focus_guard.ico ^
  --add-data "assets/banner.png;assets" --add-data "assets/tomato_badge.png;assets" ^
  --hidden-import manual --hidden-import PIL.Image --hidden-import PIL.ImageTk ^
  --hidden-import PIL._tkinter_finder focus_guard.py
```

The result is `dist/FocusGuard.exe` (about 18.5 MB). The build script first regenerates `manual.py` / `manual_en.py` from the HTML sources.

---

## Project layout

```
FocusGuard/
├── focus_guard.py        main program (single file, ~6300 lines)
├── i18n.py               UI strings (Chinese / English) and language switching
├── manual.py             built-in manual, Chinese (generated, do not edit)
├── manual_en.py          built-in manual, English (generated, do not edit)
├── 使用说明.html          full manual (16 chapters, annotated UI, printable)
├── guide_en.html         English guide (assembled by tools/build_guide_en.py)
├── docs/guide_body_en.html  body source of the English guide
├── tools/
│   ├── sync_manual.py    HTML → manual.py / manual_en.py sync script
│   ├── build_guide_en.py reuses the Chinese layout to build the English guide
│   ├── shoot_screenshots.py  regenerates the images in docs/screenshots/
│   └── ui_clip_test.py / ui_lang_test.py  text-clipping and language regression tests
├── assets/
│   ├── banner.png        header illustration
│   ├── tomato_badge.png  pomodoro badge
│   └── backgrounds/      backdrop illustration per theme (required at runtime)
├── docs/
│   └── screenshots/      Chinese and English UI shots used by the README and releases
├── .github/workflows/    CI: selftest and compile check on every push
├── focus_guard.ico       application icon
├── start_focus_guard.bat source launcher (no console, skips the Store stub)
├── build_exe.bat         one-click EXE build
├── requirements.txt      runtime dependency (Pillow, optional)
└── CHANGELOG.md
```

Generated at runtime: `config.json`, `sessions.json`, `focus_log.csv`, `app.log`, `error.log` — all excluded by `.gitignore`.

---

## FAQ

**Why not screenshot + AI recognition?**
The privacy cost and the false-positive cost are both too high, and screenshotting is a non-starter when you handle confidential or client material. The metadata approach is coarse, but explainable, correctable and upload-free.

**Can it tell a lecture from an anime on the same site?**
Not on the same website. Teach it once with `Count this as study`; the rule goes into `config.json`.

**Nothing happens when I press Start?**
The app starts **paused** on purpose — press `Start` (开始专注) first. Auto-timing from launch tends to accumulate fake data.

**Does closing the window show a report?**
No. The X button and `Quit` both exit silently; the session is written to `sessions.json` right away. Sessions shorter than 15 seconds are not recorded.

**Cross-platform?**
No. Classification calls Win32 APIs (`GetForegroundWindow` and friends) through `ctypes`; Windows only.

**Antivirus complains?**
A common false positive for one-file PyInstaller builds. Add an exception, or run from source.

---

## License

[MIT](LICENSE)

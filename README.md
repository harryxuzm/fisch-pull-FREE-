# Fisch Pull

Free, open-source pixel-based harpoon macro for Windows 64-bit. Current version: **1.3.4** (Windows build in progress; the v1.3.3 download below still has Diagnostics).

## [Download v1.3.3 — installer ZIP (~70 MB)](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/46397118133/artifacts/15367916974)

No Python required. GitHub requires sign-in for this download.

1. Download **FischPull-Installer.zip**, then right-click it → **Extract All**.
2. Close any running Fisch Pull instance.
3. Run **FischPull-Setup-1.3.3.exe** and open the desktop shortcut.
4. Select your equipped harpoon, switch to Roblox, and press **F3**.

[Portable + installer bundle](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/46397118133/artifacts/15368346258) · [Verified Windows build](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/46397118133)

For the portable app, extract the combined bundle and open **FischPull.exe**. Downloads expire on **28 February 2027**.

## Harpoon presets

| Preset | Targets |
| --- | --- |
| Halibut Harpoon Gun | Green PULL buttons |
| Great Dream Waker | White PULL! and dim/bright green CURSE! buttons; CURSE first |
| Crystal Crasher | Gold/orange PULL! buttons, including numbered buttons |

The app remembers your selection. Switching presets stops the macro and clears pending targets. The editable hover delay applies before clicking; changes save automatically. The app starts stopped.

| Default key | Action |
| --- | --- |
| F3 | Start |
| F4 | Stop |
| F5 | Select scan area |
| F6 | Rescan current button |
| F7 | Save diagnostic snapshot |
| Esc | Quit |

Start and stop keys are editable in Settings.

## Latest changes and validation

Version 1.3.4 removes the Diagnostics page and its buttons, displays Settings directly without tabs, and makes the default window 30 pixels shorter. Harpoon recognition, clicking behavior, and hotkeys are unchanged.

All **36 Windows tests** and the packaged-app startup check passed. Recorded-button tests cover the reported CURSE cluster; live gameplay still needs user confirmation. These checks do not guarantee performance on every PC.

## Update history

Historical entries describe what changed in each release. The latest behavior and download are listed above.

### v1.3.4 — REMOVED DIAGNOSTICS PAGE

- Removed the Diagnostics page and its three buttons.
- Hid the tab strip so Settings is always visible; reduced the default window height by 30 pixels.

### v1.3.3 — FIXED DIM CURSE BUTTONS AND CURSE PRIORITY

- Added recognition for dim green CURSE borders and adjacent CURSE buttons missed in the reported clip.
- Great Dream Waker now handles CURSE before PULL and keeps their tracking, validation, and retry state separate.

### v1.3.2 — FIXED DREAM WAKER AND CRYSTAL TRACKING/CLICK CONSISTENCY

- Fixed the reproduced track-without-click case caused by slow background scans.
- Fresh local button checks keep positions current, prevent older scans from pulling targets backward, and prefer the nearest matching button. Halibut retains its existing rules.
- Reduced Dream Waker detector work while preserving the detection results across the 354-frame report.

### v1.3.1 — GREAT DREAM WAKER NOW HITS CURSE

- Enabled clicking both PULL! and CURSE! in the Dream Waker preset, superseding the original CURSE exclusion.
- Added CURSE lettering/rim checks and tests for simultaneous PULL and CURSE buttons.

### v1.3.0 — ADDED GREAT DREAM WAKER AND SMOOTHER TRACKING

- Added Great Dream Waker recognition for dark PULL! buttons with white lettering and gray/cyan outlines, including buttons crossed by glow effects.
- Separated capture from the shared tracking lock and added target-identity, hover-delay, and cursor-jitter checks.
- Added the smaller installer-only ZIP alongside the combined portable/installer bundle.

### v1.2.1 — FIXED HARPOON PRESET STATUS AND NUMBERED CRYSTAL BUTTONS

- Added Crystal Crasher's numbered PULL! (2) layout and red-failure rejection tests.
- Made status text, preset descriptions, and preview colors follow the selected harpoon.

### v1.2.0 — ALSO ADDED A MENU TO SELECT WHAT HARPOON GUN U WANT TO USE

- Added the compact, saved harpoon selector for Halibut and Crystal Crasher.
- Switching presets selects the corresponding detector, stops the macro, and clears pending targets. The existing delay and hotkeys remain editable.

### v1.1.0 — ADDED CRYSTAL CRASHER

- Added gold/orange PULL! recognition using circular-rim and lettering checks, with fresh center validation before clicking.
- Retained the green PULL detector and added recorded-button regression tests.

### v1.0.0 — INITIAL WINDOWS APP

- Added the portable Windows EXE, installer, and desktop shortcut so users do not need Python.
- Added version display, persistent settings/migration, and manual update discovery.

### Repository updates

- Made the repository public and added the MIT license, complete source ZIP, and one-file source reading copy.
- Added current download links and a separate developer build guide; removed 10 outdated download artifacts while retaining v1.3.3.
- Made the source exporter read the app version automatically.

See [CHANGELOG.md](CHANGELOG.md) for the detailed technical notes and validation limits for each release.

## Source code

Licensed under [MIT](LICENSE): you can inspect, modify, build, and redistribute the code. Dependencies retain their own licenses.

- [Download all source code](https://github.com/harryxuzm/fisch-pull-FREE-/archive/refs/heads/main.zip)
- [Read all source in one text file](FischPull_FULL_SOURCE.txt) — a reading copy, not a runnable script
- [Browse application modules](src/)
- [Build and developer instructions](BUILDING.md)

## Settings and updates

Settings, presets, diagnostics, snapshots, and result templates are stored in **%LOCALAPPDATA%\FischPull**. Known settings/templates from the former **FischPullApp** folder are copied on first launch without overwriting existing settings. Uninstalling leaves user data intact.

Caught/lost counters require previously saved result templates. Fresh installations without templates cannot count results automatically.

**Check for updates** opens a newer stable GitHub Release when one is available; it does not install updates automatically. No GitHub Release has been published yet, so the current download is hosted in Actions and update checks cannot discover a release until one is published.

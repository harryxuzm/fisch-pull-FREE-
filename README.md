# Fisch Pull

Free, open-source pixel-based harpoon macro for Windows 64-bit. Current version: **1.3.4**.

## [Download v1.3.4 — installer ZIP (~70 MB)](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/48302285139/artifacts/16284801368)

No Python required. GitHub requires sign-in for this download.

1. Download **FischPull-Installer.zip**, then right-click it → **Extract All**.
2. Close any running Fisch Pull instance.
3. Run **FischPull-Setup-1.3.4.exe** and open the desktop shortcut.
4. Select your equipped harpoon, switch to Roblox, and press **F3**.

[Portable + installer bundle](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/48302285139/artifacts/16284561360) · [Verified Windows build](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/48302285139)

For the portable app, extract the combined bundle and open **FischPull.exe**. Downloads expire on **9 March 2027**.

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

Version 1.3.4 simplifies the interface by removing the Diagnostics panel and displaying Settings directly. The default window height is reduced from 680 to 650 pixels.

All **36 Windows tests** and the packaged-app startup check passed. Recorded-button tests cover the reported CURSE cluster; live gameplay still needs user confirmation. These checks do not guarantee performance on every PC.

## Update history

What was added or fixed, newest first.

### v1.3.4 — Smaller menu

- Removed the Diagnostics page and its buttons.
- Settings now opens directly, and the window is 30 pixels shorter.

### v1.3.3 — Missed CURSE buttons fixed

- Added detection for dim green CURSE buttons and CURSE buttons next to each other.
- Great Dream Waker now clicks CURSE before PULL.
- Fixed tracking and retry state getting mixed up between PULL and CURSE.

### v1.3.2 — Tracking and clicking fixes

- Fixed cases where Dream Waker and Crystal Crasher tracked a button but did not click it during slow scans.
- Stopped older scans from moving the tracked position backward.
- Improved tracking of moving buttons and reduced Dream Waker processing time.

### v1.3.1 — CURSE support

- Added clicking on green CURSE buttons in Great Dream Waker mode.
- Both PULL and CURSE use your selected delay.

### v1.3.0 — Great Dream Waker added

- Added the Great Dream Waker preset for white PULL buttons with gray or cyan borders.
- Reduced tracking stalls and small cursor movements.
- Added a smaller installer-only download.
- This version skipped CURSE buttons; CURSE support was added in v1.3.1.

### v1.2.1 — Preset display and numbered buttons fixed

- Added support for Crystal Crasher PULL buttons with a number underneath, such as PULL! (2).
- Made the status message, button description, and preview colors match the selected harpoon.

### v1.2.0 — Harpoon selection menu added

- Added a menu to choose Halibut or Crystal Crasher.
- Saved the selected harpoon for the next session.
- Changing harpoons stops the macro and clears pending clicks.

### v1.1.0 — Crystal Crasher added

- Added support for gold and orange Crystal Crasher PULL buttons.
- Added checks for the button border and PULL text before clicking.

### v1.0.0 — First Windows release

- Added the Windows app, installer, and desktop shortcut.
- Added green PULL detection, saved settings, and a manual update checker.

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

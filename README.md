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

Historical entries describe what changed in each release. The latest behavior and download are listed above.

### v1.3.4 — Compact settings interface

- Removed the Diagnostics panel and its preview, report, and snapshot controls.
- Replaced tabbed navigation with direct access to Settings and reduced the default window height by 30 pixels.

### v1.3.3 — CURSE detection and target priority

- Improved recognition of dim green CURSE borders and adjacent CURSE buttons.
- Prioritized CURSE targets over PULL and maintained separate tracking, validation, and retry state for each button type.

### v1.3.2 — Tracking and click reliability improvements

- Resolved a condition where slower background scans prevented clicks on tracked targets.
- Updated target positions using fresh local checks, rejected outdated scan results, and selected the nearest matching button.
- Reduced Dream Waker image-processing work while preserving detection results across the 354-frame regression recording.

### v1.3.1 — Great Dream Waker CURSE support

- Enabled clicking both PULL! and CURSE! in the Dream Waker preset, superseding the original CURSE exclusion.
- Added CURSE lettering/rim checks and tests for simultaneous PULL and CURSE buttons.

### v1.3.0 — Great Dream Waker support and tracking improvements

- Added Great Dream Waker recognition for dark PULL! buttons with white lettering and gray/cyan outlines, including buttons crossed by glow effects.
- Separated capture from the shared tracking lock and added target-identity, hover-delay, and cursor-jitter checks.
- Added the smaller installer-only ZIP alongside the combined portable/installer bundle.

### v1.2.1 — Preset feedback and numbered button support

- Added Crystal Crasher's numbered PULL! (2) layout and red-failure rejection tests.
- Made status text, preset descriptions, and preview colors follow the selected harpoon.

### v1.2.0 — Harpoon preset selection

- Introduced a compact harpoon selector with saved preferences for Halibut and Crystal Crasher.
- Applied the corresponding detector when switching presets and cleared pending targets before the next session.

### v1.1.0 — Crystal Crasher support

- Added gold/orange PULL! recognition using circular-rim and lettering checks, with fresh center validation before clicking.
- Retained the green PULL detector and added recorded-button regression tests.

### v1.0.0 — Initial Windows release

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

# Fisch Pull

Free, open-source pixel-based harpoon macro for Windows 64-bit. Current version: **1.3.3**.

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

Version 1.3.3 recognizes the dim CURSE outlines missed by earlier builds and prioritizes CURSE before PULL. Button types stay separate during tracking and final click validation.

All **36 Windows tests** and the packaged-app startup check passed. Recorded-button tests cover the reported CURSE cluster; live gameplay still needs user confirmation. These checks do not guarantee performance on every PC.

See [CHANGELOG.md](CHANGELOG.md) for release history.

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

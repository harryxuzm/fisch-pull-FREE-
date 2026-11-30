# Fisch Pull 1.3.3

**v1.3.3 — FIXED DIM CURSE BUTTONS AND CURSE PRIORITY**

Great Dream Waker now recognizes both dim and bright green CURSE! buttons from the missed-click recording. It handles CURSE before PULL when both are available, with your full configured delay and a fresh check of the same button type before clicking. Halibut and Crystal retain their current ordering.

The v1.3.3 Windows build passed all 36 tests and the packaged-app startup check. Tests cover the exact dim CURSE cluster and CURSE-first input ordering. Live gameplay still needs user confirmation.

**v1.3.2 — FIXED DREAM WAKER AND CRYSTAL TRACKING/CLICK CONSISTENCY**

Dream Waker and Crystal Crasher now use a fresh local button image to keep tracking and hover timing alive when the background scan is slow. Moving-button positions no longer get overwritten by older scan results; local checks favor the nearest button and allow more movement inside the crop. Your full delay is retained, and stale/missing button images still cannot click. Halibut retains its working rules. Dream Waker continues to hit both PULL! and CURSE!.

The v1.3.2 Windows build passed all 32 tests and the packaged-app startup check. Tests reproduce and verify the stale-scan click block and target rewinds. Live gameplay still needs user confirmation.

**v1.3.1 — GREAT DREAM WAKER NOW HITS CURSE**

Great Dream Waker now clicks **both PULL! and CURSE!**, using matching text and rim checks plus your configured hover delay. Select the Great Dream Waker preset. Halibut and Crystal Crasher keep their own button recognition. This supersedes the v1.3.0 CURSE exclusion described in the historical notes below.

The v1.3.1 Windows build passed all 25 tests and its packaged-app startup check. Both PULL and CURSE recognition are covered by recorded-button tests; live gameplay still needs user testing.

**v1.3.0 — ADDED GREAT DREAM WAKER AND SMOOTHER TRACKING**

Choose **Great Dream Waker** for dark PULL! buttons with white text and gray/cyan rims and green CURSE! buttons (enabled in v1.3.1). Halibut and Crystal Crasher remain separate presets. Capture no longer blocks the shared tracking lock, small cursor jitter is ignored, and target changes are checked before clicking. Your configured hover delay still applies in full.

The v1.3.0 Windows build passed all 24 tests, including native menu, target-race, jitter, and hover-delay checks, plus the packaged-app startup self-test. Recognition was checked against your clip; live Dream Waker gameplay still needs testing.

**v1.2.1 — FIXED HARPOON PRESET STATUS AND NUMBERED CRYSTAL BUTTONS**

The status and menu description now follow your selected gun. Crystal Crasher supports both regular gold PULL! and numbered PULL! (2) buttons from the bug-report clip, while rejecting red failure buttons. Select the gun you have equipped; switching stops pending clicks until you start again.

The v1.2.1 Windows build passed all 17 tests, including the native menu/status test, and its packaged-app startup self-test. Recognition was verified with the supplied clips; live Roblox input still needs user testing.

**v1.2.0 — ALSO ADDED A MENU TO SELECT WHAT HARPOON GUN U WANT TO USE**

Choose **Halibut Harpoon Gun** (green PULL) or **Crystal Crasher** (gold PULL!) from the saved **Harpoon gun** dropdown above Start/Stop. The app remembers your choice. Changing guns stops the macro and clears pending targets; press your Start hotkey when ready. The existing delay applies to either gun. New installations default to Halibut. Future supported guns can be added to the preset registry in `src/harpoon_presets.py` with a corresponding detector route.

The v1.2.0 Windows build passed all 14 tests, including the native preset dropdown test, and its packaged-app startup self-test.

**v1.1.0 — ADDED CRYSTAL CRASHER**

Recognizes the gold PULL! buttons and orange glow shown in the supplied Crystal Crasher clip. Uses the same hover delay and hotkeys as green PULL buttons. Requires a circular gold rim and matching lettering, with a fresh check before each click. See [CHANGELOG.md](CHANGELOG.md) for validation and limits.

The v1.1.0 Windows build passed all ten tests and its packaged-app startup self-test. Crystal Crasher recognition was checked against the supplied clip; live gameplay still needs user testing.

## Full open source

**[Read all source code in one file](FischPull_FULL_SOURCE.txt)** — open in Notepad or VS Code. This reading copy includes the app, tests, and build scripts; use the repository layout to run or build it.

Fisch Pull's application source is available under the [MIT License](LICENSE).
You may inspect, use, modify, fork, and redistribute it, including commercially,
while keeping the license and copyright notice. Third-party dependencies keep
their own licenses.

**[Download the full source code ZIP](https://github.com/harryxuzm/fisch-pull-FREE-/archive/refs/heads/main.zip)**

The source ZIP contains all application modules in [src/](src/), dependency lists,
tests, the Windows build script, PyInstaller configuration, installer script, and
GitHub Actions build workflow. The EXE is built from these files. You can read
the code directly on GitHub or build it yourself using the instructions below.
The former single-file FischPull.pyw has been split into readable Python modules.

- [App entry point](src/main.py)
- [Pixel detection and input](src/fisch_tracking.py)
- [Menu, tracking, and hover delay](src/fisch_auto.py)
- [Saved settings](src/fisch_menu.py)
- [Recovery and snapshots](src/fisch_recovery.py)
- [Update checker](src/release_updates.py)
- [Windows build workflow](.github/workflows/build-windows.yml)

## [⬇ Download Fisch Pull v1.3.3 for Windows (installer only, ~70 MB)](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/46397118133/artifacts/15367916974)

**Windows 64-bit · No Python required · Includes desktop shortcut**

1. Click **Download Fisch Pull for Windows** above. Sign into GitHub if prompted.
2. Right-click **FischPull-Installer.zip** in your Downloads folder → **Extract All**.
3. Close any old Fisch Pull macro, then open **FischPull-Setup-1.3.3.exe** in the extracted folder.
4. Launch **Fisch Pull** from the desktop shortcut. Default keys: **F3 start**, **F4 stop**.

For a portable copy, download the [combined portable + installer ZIP](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/46397118133/artifacts/15368346258), extract it, and open **FischPull.exe** instead.

[View the successful Windows build](https://github.com/harryxuzm/fisch-pull-FREE-/actions/runs/46397118133)

The repository and source code are public. GitHub requires sign-in to download Actions artifacts.
This build passed 36 code checks and a packaged-app dependency/GUI startup self-test;
the existing green-button gameplay was confirmed by the publisher. Crystal Crasher still needs live testing. The artifact expires on **28 February 2027**.
A direct installer download without GitHub sign-in and the app's update checker need a published public GitHub Release.
The update checker opens the release page; it does not automatically install updates.

---

## Developer build instructions

Windows x64 release project, prepared from the publisher's working FischPull.pyw.
The original green detector, configured hover duration, hotkeys, retry logic, and counting behavior are retained. Version 1.3.0 installs a revised scan/click runtime for lock separation, stable association, and cursor jitter suppression.
This project extracts the four embedded modules into ordinary source files; future
releases are built from these files instead of running a chain of patch scripts.

## Build once on the publisher PC

1. Install Python 3.13 x64 from python.org if it is not already installed.
2. Double-click build_windows.cmd. It uses an isolated .build-env folder.
3. The portable app is dist/FischPull.exe. Test it before sharing.
4. End users only download/open the EXE; they do not install Python or packages.

To build an installer too, install Inno Setup from jrsoftware.org, then run:

    .build-env\Scripts\python.exe build_release.py --installer

The installer adds Start Menu and desktop shortcuts without requiring administrator
rights. Build the release on Windows; PyInstaller cannot produce a Windows executable
from this Linux development environment.

## Optional GitHub build

Put this project into your own GitHub repository. A push to main or a release/ branch
starts a build. You can also use Actions → Build Windows release → Run workflow. Download the FischPull-Windows artifact after it succeeds.
The workflow only produces artifacts. It does not publish a release.

## Update discovery

The app displays version 1.3.3 and a Check for updates button. It makes no startup
network requests. Checking stops the macro before performing a read-only release check.

Before a public build, set src/release_config.json to:

    {"repository": "YOUR-USERNAME/YOUR-REPOSITORY"}

Alternatively build with:

    .build-env\Scripts\python.exe build_release.py --repository YOUR-USERNAME/YOUR-REPOSITORY --installer

The GitHub workflow fills in its own repository automatically. If hosting is unset,
the app explains that updates are not configured and continues to work offline.

For the next release, change src/app_version.py to 1.0.1, build, test, then publish a
stable GitHub Release tagged v1.0.1 with the EXE/installer and SHA256SUMS.txt attached.
Users of older versions can check and open the official release download page.
Checksums detect file corruption; they are not a replacement for publisher signing.
This version does not silently download/install programs or promise a signed updater.
A future automatic installer should use publisher-authenticated update metadata and
verify the downloaded file before replacement.

## Data and migration

Settings, snapshots, calibration templates and diagnostics live in:

    %LOCALAPPDATA%\FischPull

The first launch copies known settings/templates from %LOCALAPPDATA%\FischPullApp
without overwriting existing new settings. Original files and app are not deleted.
No publisher settings, result templates or screenshots are included in the release.
Uninstalling the application leaves user data intact.

The app starts stopped. Its existing user hotkeys are preserved (F3/F4 defaults).
A single-instance guard also prevents opening the old macro and new app together.

## Release readiness

The Windows build also runs a frozen-app dependency/GUI initialization check with
--self-test. This check does not start scanning or inject mouse input.

Python unit tests verify read-only update discovery, semantic versions, bounded
responses, safe release URLs, migration and preservation of every original function
and class. Native Windows GUI, input, frozen-app startup and installer behavior still
need a Windows test. Do not call the EXE tested until those checks have passed.
Unsigned Windows downloads can show publisher/SmartScreen warnings. Publisher code
signing is separate from the app build; do not instruct users to disable protection.

## Project files

- src/fisch_*.py: preserved macro modules
- src/main.py: release launcher and legacy single-instance compatibility
- src/app_paths.py: persistent data and one-time migration
- src/release_updates.py: version check; never executes downloaded code
- src/release_ui.py: version label and update button
- FischPull.spec: PyInstaller packaging
- build_windows.cmd: double-click publisher build
- installer.iss: optional per-user installer
- SOURCE_PROVENANCE.json: uploaded-source hash and original function digests

## Existing counting limitation

The working app only counts recognized result-message templates, and its teaching
controls were removed at the publisher's request. Existing local templates migrate;
fresh users without templates have inactive caught/lost counters. Main PULL automation
does not need those templates. Restore a calibration setup or remove the counters
before advertising automatic counting to new users.

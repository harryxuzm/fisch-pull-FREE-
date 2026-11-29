# Fisch Pull 1.0.0

Windows x64 release project, prepared from the publisher's working FischPull.pyw.
The detector, hover timing, hotkeys, retry logic and counting behavior are preserved.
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

The app displays version 1.0.0 and a Check for updates button. It makes no startup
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

# Building Fisch Pull

## Requirements

- Windows 64-bit and Python 3.13 x64.
- Inno Setup 6 or 7 when building the installer.
- Dependencies listed in requirements.txt and requirements-build.txt.

## Build on Windows

Double-click **build_windows.cmd**. It creates an isolated **.build-env**, installs build dependencies, runs the checks, and builds **dist\FischPull.exe**. End users do not need Python.

To build the installer too, install Inno Setup, then run this in Command Prompt from the project folder:

```bat
.build-env\Scripts\python.exe build_release.py --installer
```

The builder reads the version from **src/app_version.py** and passes it to the installer. It runs the tests, packages the EXE, performs **--self-test**, and writes **dist\SHA256SUMS.txt** and **dist\BUILD_DEPENDENCIES.txt**. The self-test initializes dependencies and Tk; it does not start the macro or inject mouse input.

The installer adds desktop and Start Menu shortcuts under the current user without requiring administrator rights.

## GitHub Actions

Pushes to main and release/**, or a manual **Actions → Build Windows release → Run workflow**, trigger the Windows build. Successful runs provide:

- **FischPull-Installer**: smaller ZIP containing only the setup EXE.
- **FischPull-Windows**: portable EXE, setup EXE, checksums, and dependency versions.

The workflow builds artifacts; it does not publish a GitHub Release. Actions downloads require GitHub sign-in and expire according to artifact retention.

## Preparing a new release

1. Update **src/app_version.py** to a higher stable semantic version and update **CHANGELOG.md**.
2. Run the build and test the presets in Roblox on Windows.
3. Publish a stable GitHub Release with a matching v-prefixed tag and attach the installer, portable EXE, checksums, and relevant dependency/license notices.
4. Update the README download links and validation notes to the tested build.
5. Regenerate the one-file reading copy:

```bat
py tools\export_source.py
```

The exporter reads the current app version automatically. It includes text source, tests, configuration, and documentation; PNG regression fixtures remain in **tests/fixtures/**.

## Update discovery

**src/release_config.json** currently points to **harryxuzm/fisch-pull-FREE-**. To host a fork, set its repository to your owner/repository, or pass **--repository OWNER/REPO** to build_release.py. The workflow supplies its repository automatically.

The update checker reads the latest public stable GitHub Release only when requested, stops the macro during the check, and asks before opening the official release page. It neither downloads nor runs an installer. A repository without a published Release has no release for the checker to discover.

## Source layout

| Path | Purpose |
| --- | --- |
| src/main.py | Windows launcher and module wiring |
| src/harpoon_presets.py | Saved preset registry and menu |
| src/compact_ui.py | Settings-only layout without the Diagnostics page |
| src/crystal_crasher.py | Crystal detection and preset-specific final validation |
| src/dream_waker.py | Dream Waker PULL/CURSE detection |
| src/tracking_runtime.py | Current tracking, hover, and input runtime |
| src/fisch_*.py | Original green detector, menu, recovery, and panel modules |
| src/app_paths.py | User data and legacy migration |
| src/release_*.py | Version controls and manual update discovery |
| tests/ | Detector, input-ordering, timing, GUI, and release regression tests |
| SOURCE_PROVENANCE.json | Original uploaded-source hash and function fingerprints used by integrity checks |
| FischPull.spec / installer.iss | EXE and installer packaging |

The original function fingerprints are retained deliberately; the launcher installs the newer detector/runtime extensions. The one-file source text is a reading copy; build from the repository layout.

## Verification limits

Automated checks cover recorded buttons, target identity, stale capture handling, hover timing, preset switching, update discovery, and user-data migration. Passing tests and frozen-app startup do not establish live Roblox click registration or installer behavior on every PC. Test the actual gameplay before describing a release as confirmed working.

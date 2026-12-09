# Changelog

What was added or fixed in each version, newest first. Older entries describe how the app worked at that time.

## v1.3.4 — Smaller menu

- Removed the Diagnostics page and its buttons.
- Settings now opens directly, and the window is 30 pixels shorter.

## v1.3.3 — Missed CURSE buttons fixed

- Added detection for dim green CURSE buttons and CURSE buttons next to each other.
- Great Dream Waker now clicks CURSE before PULL.
- Fixed tracking and retry state getting mixed up between PULL and CURSE.

## v1.3.2 — Tracking and clicking fixes

- Fixed cases where Dream Waker and Crystal Crasher tracked a button but did not click it during slow scans.
- Stopped older scans from moving the tracked position backward.
- Improved tracking of moving buttons and reduced Dream Waker processing time.

## v1.3.1 — CURSE support

- Added clicking on green CURSE buttons in Great Dream Waker mode.
- Both PULL and CURSE use your selected delay.

## v1.3.0 — Great Dream Waker added

- Added the Great Dream Waker preset for white PULL buttons with gray or cyan borders.
- Reduced tracking stalls and small cursor movements.
- Added a smaller installer-only download.
- This version skipped CURSE buttons; CURSE support was added in v1.3.1.

## v1.2.1 — Preset display and numbered buttons fixed

- Added support for Crystal Crasher PULL buttons with a number underneath, such as PULL! (2).
- Made the status message, button description, and preview colors match the selected harpoon.

## v1.2.0 — Harpoon selection menu added

- Added a menu to choose Halibut or Crystal Crasher.
- Saved the selected harpoon for the next session.
- Changing harpoons stops the macro and clears pending clicks.

## v1.1.0 — Crystal Crasher added

- Added support for gold and orange Crystal Crasher PULL buttons.
- Added checks for the button border and PULL text before clicking.

## v1.0.0 — First Windows release

- Added the Windows app, installer, and desktop shortcut.
- Added green PULL detection, saved settings, and a manual update checker.

## Testing note

Automated tests and recorded-button checks do not guarantee live gameplay performance on every PC. See the README for the current build and validation status.

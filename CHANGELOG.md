# Changelog

Entries describe the changes introduced in each release. See [README.md](README.md) for current behavior and downloads.

## v1.3.4 — Compact settings interface

- Removed the Diagnostics panel and its detector preview, report, and snapshot controls from the main menu.
- Replaced tabbed navigation with direct access to Settings.
- Reduced the default window height from 680 to 650 pixels.
- Included the compact UI module in the packaged-app import and startup check. Snapshot capture remains available through F7.

## v1.3.3 — CURSE detection and target priority

- Extended CURSE detection to dim green outlines that fell below the previous brightness threshold, while retaining lettering, circular-border, and interior checks.
- Improved recognition of adjacent CURSE buttons using text-seeded circle detection.
- Prioritized CURSE over PULL in Great Dream Waker mode to process available CURSE targets before completing a round.
- Preserved button type during tracking and final validation, and assigned release/retry state to the target that received the click.
- Retained chronological target selection for Halibut and Crystal Crasher.
- Added regression coverage for dim-button clusters, multiple scales, preset isolation, final validation, and CURSE-first input order.

Validation: automated and recorded-video checks passed; live gameplay confirmation remains pending.

## v1.3.2 — Tracking and click reliability improvements

- Resolved a condition where background scans older than the 90 ms freshness limit prevented clicks on otherwise valid tracked targets.
- Used fresh local images to maintain Dream Waker and Crystal Crasher targets during slower background scans. Missing or stale local images remain ineligible for clicking.
- Prevented older full-frame results from overwriting newer local target positions.
- Expanded the local capture area for moving buttons and selected the nearest matching target rather than a brighter neighboring button.
- Preserved the configured hover duration during continuous tracking. Lost validation, manual cursor departure, or a large position change restarts the delay.
- Reduced Dream Waker processing work by sharing HSV conversion and using native range masks. Detection output matched v1.3.1 across all 354 frames of the regression recording. Average processing time in the development environment decreased from approximately 59 ms to 35 ms; results vary by PC.
- Retained Halibut's existing detection, association, and click-timing rules.
- Added regression tests for moving targets, slow scans, outdated positions, local jumps, and stale or missing images.

Validation: automated checks passed; live gameplay confirmation remains pending.

## v1.3.1 — Great Dream Waker CURSE support

- Enabled both white PULL! and green CURSE! targets in the Great Dream Waker preset, replacing the CURSE exclusion introduced in v1.3.0.
- Added dedicated CURSE checks for lettering, a green circular border, and a dark interior.
- Applied the configured hover delay and fresh pre-click validation to both button types.
- Updated preset descriptions and added regression tests for multiple scales, simultaneous targets, and final click validation.

## v1.3.0 — Great Dream Waker support and tracking improvements

- Added a saved Great Dream Waker preset for dark PULL! buttons with white lettering and gray/cyan outlines. This initial release excluded CURSE targets and filled success flashes; CURSE support followed in v1.3.1.
- Added text-seeded circle detection for buttons intersected by glow effects.
- Moved capture and recognition outside the shared tracking lock and verified focus, generation, freshness, and target identity before clicking.
- Maintained target identity during small movements, treated larger jumps as new targets, and suppressed cursor jitter of up to two pixels within the verified center.
- Preserved the configured continuous hover delay and restarted it after validation loss.
- Added recorded-button fixtures and deterministic coverage for timing, lock availability, target association, and stop/preset changes during capture.
- Introduced a smaller installer-only download alongside the combined portable/installer bundle.

Validation: recorded-video recognition and automated checks do not establish live gameplay performance.

## v1.2.1 — Preset feedback and numbered button support

- Added recognition for the shifted PULL! lettering on Crystal Crasher's numbered PULL! (2) buttons.
- Updated status text, preset descriptions, and preview styling to reflect the selected harpoon.
- Retained session stopping and pending-target clearance when switching presets.
- Added recorded numbered-button and red-failure fixtures, together with preset-status regression coverage.

Validation: recognition was checked against both supplied recordings; live input confirmation remains pending.

## v1.2.0 — Harpoon preset selection

- Introduced a compact harpoon dropdown for Halibut Harpoon Gun and Crystal Crasher.
- Saved the selected preset between sessions, with Halibut as the default for new installations.
- Routed detection and final click validation through the selected preset.
- Stopped the macro and cleared pending targets when changing presets.
- Added a preset registry for future harpoon support and tests for persistence, invalid settings, detector isolation, save failures, and the native Windows dropdown.

## v1.1.0 — Crystal Crasher support

- Added recognition for Crystal Crasher's gold/orange PULL! buttons.
- Validated the circular border and lettering before clicking the center of a freshly captured target.
- Integrated the new detector with the existing hover delay, tracking, hotkeys, and retry behavior.
- Retained green PULL detection and added regression coverage for recorded buttons, scaled images, gray decoys, blank circles, and unrelated gold text.

Validation: ten tests passed, and all 349 frames of the supplied recording were replayed with no detections before or after the minigame. These results validate recognition rather than live input registration.

## v1.0.0 — Initial Windows release

- Introduced the portable Windows executable and installer with desktop shortcuts.
- Added green PULL detection, persistent settings, and migration from the previous application folder.
- Added version display and manual update discovery.

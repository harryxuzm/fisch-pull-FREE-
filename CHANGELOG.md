# Changelog

Historical entries describe behavior at the time of each release. Current downloads and behavior are documented in [README.md](README.md).

## v1.3.4 — REMOVED DIAGNOSTICS PAGE

- Removed the Diagnostics page and its detector-preview, report, and snapshot buttons from the main menu.
- Shows Settings directly without a notebook tab strip and reduces the default window height from 680 to 650 pixels.
- Keeps Settings, harpoon presets, existing hotkeys, and minigame behavior intact. F7 remains available for snapshots.
- Keeps the compact UI module covered by the packaged-app import/startup self-test.

## v1.3.3 — FIXED DIM CURSE BUTTONS AND CURSE PRIORITY

- The missed-click recording contains dim green CURSE outlines below the previous brightness threshold. Dream Waker now accepts dim and bright green rims while retaining CURSE lettering, circular-rim, and dark-fill checks.
- Recognizes touching/adjacent CURSE buttons using the existing text-seeded circle checks.
- Dream Waker prioritizes CURSE over PULL so PULL cannot finish the round before available CURSE buttons are handled. Both still use the full configured hover delay.
- Carries button kind through tracking and fresh local validation to avoid merging or switching PULL and CURSE. Release/retry attribution follows the actual selected target.
- Halibut and Crystal retain their existing chronological selection order.
- Adds the exact dim-button cluster and tests for multi-scale recognition, final validation, preset isolation, and actual CURSE-first input ordering.

Live gameplay still needs user confirmation.

## v1.3.2 — FIXED DREAM WAKER AND CRYSTAL TRACKING/CLICK CONSISTENCY

- Reproduced track-without-click when the full-frame scan is older than the 90 ms click gate. Dream Waker and Crystal now use a fresh local image to renew the target while the background scan is slow. A missing or stale local image still cannot click.
- Local verification updates the target position; older full-frame results cannot pull it backward. The local crop is larger to accommodate moving buttons, and it chooses the nearest matching button instead of a brighter neighbor.
- Keeps the full configured delay while following small continuous motion; lost validation, manual cursor departure, or a large local jump restarts the delay.
- Reuses HSV conversion and native range masks in Dream Waker. All 354 frames of the latest report produce the same detection output as v1.3.1; measured average processing on this environment dropped from about 59 ms to 35 ms. This is not a performance guarantee for other PCs.
- Halibut keeps its existing detector, target association, and click freshness/hover rules.
- Adds moving-button crops and tests for slow scans, target rewinds, local jumps, stale/missing images, and nearest-button selection.

Live gameplay confirmation is still required.

## v1.3.1 — GREAT DREAM WAKER NOW HITS CURSE

- Great Dream Waker now clicks both white PULL! and green CURSE! buttons, as requested. This supersedes the v1.3.0 CURSE exclusion.
- CURSE requires its own green circular rim, dark interior, and matching lettering; arbitrary green background remains excluded.
- Both button types use the same configured hover delay and fresh pre-click validation. Halibut and Crystal Crasher presets remain separate.
- Updated the preset description and regression tests for CURSE at multiple scales, simultaneous PULL/CURSE, and final click validation.

## v1.3.0 — ADDED GREAT DREAM WAKER AND SMOOTHER TRACKING

- Adds a saved Great Dream Waker preset: recognizes white PULL! lettering on dark gray/cyan-rimmed buttons from the supplied clip. Rejects CURSE! decoys and filled success flashes.
- Handles glow outlines crossing a PULL button using text-seeded circle checks.
- Moves capture and recognition outside the shared click/scan lock, then rechecks generation, focus, freshness, and target identity before clicking.
- Keeps target identity during small movement, treats large jumps as new buttons, and suppresses <=2px cursor jitter while remaining within the verified center.
- Preserves the configured continuous hover delay; losing validation restarts it. No system timer changes.
- Adds recorded Dream Waker fixtures and deterministic tests for timing, lock availability, stop/preset races, and target association.
- Adds a smaller installer-only download alongside the combined installer/portable bundle.

Recorded-video recognition and automated tests do not replace live gameplay testing.

## v1.2.1 — FIXED HARPOON PRESET STATUS AND NUMBERED CRYSTAL BUTTONS

- Crystal Crasher now recognizes the shifted PULL! text on numbered PULL! (2) buttons shown in the bug-report clip, in addition to the original layout.
- Status messages use the currently selected harpoon and button color instead of always saying green PULL. A description below the menu and the live preview colors/labels update with each selection.
- Preset switching still stops the session and clears pending targets; each preset uses its own detector and fresh click validation.
- Added recorded numbered-button and red-failure crops plus live preset-status regression tests.
- Recognition verified against both supplied clips; live input still needs user testing.

## v1.2.0 — ALSO ADDED A MENU TO SELECT WHAT HARPOON GUN U WANT TO USE

- Added a compact Harpoon gun dropdown above Start/Stop with Halibut Harpoon Gun and Crystal Crasher.
- Saves the selected gun in the user data folder and restores it next time. New users default to Halibut.
- Routes detection and final click validation to the selected gun only. Changing guns stops the macro and clears pending clicks.
- Keeps the existing delay and hotkeys; changing a preset never starts a session.
- Added a preset registry so future supported harpoons can be registered alongside their detector routes.
- Added tests for saved choices, invalid settings, detector isolation, failed saves, and the native Windows dropdown.

## v1.1.0 — ADDED CRYSTAL CRASHER

- Recognizes Crystal Crasher's gold PULL! buttons and their orange glow state using the supplied gameplay clip.
- Checks both the circular gold rim and PULL! lettering, then verifies a fresh match before clicking at its center.
- Uses the existing hover delay, moving-button tracking, hotkeys, and retry behavior.
- Keeps the original green PULL detector unchanged.
- Adds button-crop regression tests, including scaled buttons, gray decoys, blank circles, and unrelated gold text.

Validation: ten tests pass; replayed all 349 frames of the supplied clip with no detections before the minigame or after its finish. Recorded video validates recognition, not live Roblox input or every possible game background. Live Crystal Crasher play still needs user testing.

## v1.0.0

Initial Windows installer and portable release with green PULL detection and manual update checking.

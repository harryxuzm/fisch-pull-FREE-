# Changelog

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

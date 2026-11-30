# Changelog

## v1.1.0 — ADDED CRYSTAL CRASHER

- Recognizes Crystal Crasher's gold PULL! buttons and their orange glow state using the supplied gameplay clip.
- Checks both the circular gold rim and PULL! lettering, then verifies a fresh match before clicking at its center.
- Uses the existing hover delay, moving-button tracking, hotkeys, and retry behavior.
- Keeps the original green PULL detector unchanged.
- Adds button-crop regression tests, including scaled buttons, gray decoys, blank circles, and unrelated gold text.

Validation: ten tests pass; replayed all 349 frames of the supplied clip with no detections before the minigame or after its finish. Recorded video validates recognition, not live Roblox input or every possible game background. Live Crystal Crasher play still needs user testing.

## v1.0.0

Initial Windows installer and portable release with green PULL detection and manual update checking.

# Editorial, color and sound workflow / Монтаж, цвет и звук

Original practical notes for a repeatable post-production process; not a substitute for a calibrated display, hands-on listening or the relevant software manuals.

## Color / Цвет

1. **Identify the signal.** Check actual camera profile, primaries, transfer and range; do not assume every Sony clip is S-Log3. Use a proper input transform when needed and an explicit display/output transform. Avoid applying a display LUT twice.
2. **Balance before the look.** Set exposure and white balance shot by shot using image context, waveform and RGB parade. Establish stable neutrals, preserve highlight texture and keep important shadow information. Use vectorscope to investigate skin hues; skin diversity and lighting matter more than forcing every subject onto a line.
3. **Match shots.** Choose an anchored reference shot for each lighting setup, compare adjacent cuts at the same viewing transform. Match perceived brightness and color continuity before introducing a stylized palette.
4. **Build the look.** For teal/orange, separate cool environments and warm subjects selectively. For burgundy/gold, support existing warm practicals and muted red decor, retaining clean skin. For vintage/film, shape contrast and highlight roll-off first; add restrained halation/grain only when motivated. These are decisions, not fixed numerical prescriptions.
5. **Check the export.** Inspect unclipped channels, unintended orange skin, excessive saturation, color-space metadata and consistency on a second display. Recheck stabilization for wobble, crop and warping. The Media Audit utility detects clues from decoded sampled pixels, but cannot infer correct color management, face colors, or measured IRE.

## Editing / Монтаж

- Start with a clear emotional hook, then alternate action, reaction and environmental context. Use wide, medium and close shots intentionally.
- Cut on meaningful gestures, gaze or movement; musical accents support the story rather than requiring a cut on every beat.
- Choose camera takes with clean focus and stable geometry. Slow motion requires appropriate source cadence; avoid interpolating every frame by default.
- Use optics and Time Trail sparingly on motivated motion. Do not repeat the same effect on every transition.
- Compare a clean cut to any effect-heavy revision, and retain editable originals.

## Sound / Звук

- Prioritize understandable dialogue. Separate dialogue, music, ambiences and effects so each is editable.
- Use close Foley and lower room tone to suggest depth; use a riser, transitional whoosh and impact only when a transition is meant to land on an accent.
- Check integrated loudness and true peak against your actual delivery specification. A social mix around -16 to -14 LUFS and <= -1 dBTP can be a useful starting point, not a universal mandate. Listen on speakers and a phone at matched loudness.
- Verify cuts, fades, changes in ambience and left/right balance. Never include a copyrighted song or purchased effect pack in sample assets unless you have permission to redistribute it.

## References for learning

- Blackmagic Design, official training: https://www.blackmagicdesign.com/products/davinciresolve/training
- FFmpeg filter documentation (loudnorm): https://ffmpeg.org/ffmpeg-filters.html#loudnorm
- ITU-R BS.1770 (loudness measurement): https://www.itu.int/rec/R-REC-BS.1770

These notes summarize original workflow decisions. Refer to the official documents for standards and software specifics.

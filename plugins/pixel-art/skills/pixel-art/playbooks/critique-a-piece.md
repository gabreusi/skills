# Playbook: critique a piece (any source, no pipeline needed)

For one pixel-art image the user wants judged: what works, what does not, against the library's rules.
Output: a short report. It writes nothing to the library (to add rules: `study-a-piece.md`; to fix the
piece: `refine-my-image.md`). `S`, `PY` as in `icon-by-hand.md`; `L` = `PY <skill>/../pixel-art-library/scripts/lib.py`,
prefixed with `PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA}`. Expected cost: about 40k tokens (one judge call).

1. **Inputs.** The image, and its work folder if it has one (then read the intent and display scale in
   `state.md` / `brief.md`). Ask the user only what you cannot see: what it is for and the scale it is
   shown at (default `defaults.display_scale`). The report goes to `W/critique.md`, or with no work
   folder to `<image stem>.critique.md` beside the image; views go to `C` = `<user scope>/cache/critique/<stem>/`.
2. **One pixel per art pixel.** Upscaled: `PY S/refs.py unscale <image> --out C/a-1x.png`; else copy it to
   `C/a-1x.png`. Neutral names from here on: the judge must not read the intent from a file name.
3. **Measure and detect.** `PY S/study.py measure C/a-1x.png`, `PY S/check.py C/a-1x.png` (the PNG alone,
   or with `--manifest` for a manual piece), and `PY S/consolidate.py merge C/a-1x.png --out C/merged.png`
   for its near-duplicate count only. Keep the lines that name a place.
4. **Rules.** One `L query --kind <k> --size <long side> --colors <after merge> [--view ..] [--material ..] --budget-tokens 2000`;
   keep at most 8 rule ids whose SCOPE and NOT FOR fit the piece, with their one-line rules.
5. **Views.** `PY S/view.py C/a-1x.png --zoom 8 --out C/a-zoom.png` (grid by default); for each flagged area,
   `view.py --tiles 16` tiles at 32x.
6. **Judge.** `pixel-art-judge`, task `critique`: `C/a-1x.png`, `C/a-zoom.png`, the tiles, the detector lines,
   the rule ids and the display scale. It answers with a keep list and at most 3 defects, or `NOTHING TO FIX`.
7. **Verify each defect** before reporting it: `PY S/view.py C/a-1x.png --ascii --crop <box>` and the
   detector lines must show it. Drop a defect the letters do not show (a critic can see faults that are
   not there) and say so in one line. Claims about noise, widths or values are counted by code, not read
   off the letters by eye. Do not add defects of your own to reach three.
8. **Report** (at most about 30 lines):
   ```
   # Critique: <what it is>, <date>
   Read: <the judge's two sentences>
   What works: <keep list, one line each>
   Defects: <none: "Nothing needs changing: <reason>". Otherwise, ranked, each:>
   1. <part> at box x,y,w,h — rule <id or none>: <the rule in one line> — evidence: <detector line or what the
      32x tile shows> — seen at <scale>x — you could: <the target, as a shape or value relation>
   Measured: <subject size, colours raw/after merge, outline, single pixels per 100 px>
   Dropped: <findings the ASCII did not confirm, if any>
   ```
9. **Offer, do not do:** fix the defects (`refine-my-image.md`), or study what works (`study-a-piece.md`).
   A whole-form defect (silhouette, pose, proportion) is a redesign, not a patch: say so.

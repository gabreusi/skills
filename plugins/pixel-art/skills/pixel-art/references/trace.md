# Reference tracing and the code mannequin

## When
- An element the library has no rule for (its query prints GAP or THIN for kind, material or motion).
- Too complex to draw from rules: a human body of 40 px or more in a pose other than standing, an
  animal in motion, hands seen large, a specific machine or vehicle.
- Animation of a figure: one mannequin pose per key frame keeps proportions across frames.

## Sources, in order
1. An image the user supplied. Record it first: `python <skill>/scripts/refs.py add <work> <img>
   --subject "..." --origin "..." [--licence ...]` (copies it to `refs/`, adds a line to `sources.md`).
2. **The code mannequin** or a primitive 3D render (`pixkit.sdf`). Licence-free; record
   "code mannequin, no external reference" in `sources.md`.
3. A web image, only if the brief allows fetching. Search for photos, 3D renders or anatomy and
   object references under public domain, CC0 or CC BY; open the source page and confirm the
   licence there. **Ask the user before downloading**, naming the file, source URL, size and licence.
   Save it in `refs/` of the work folder (never in a repo) and add a line to `sources.md`:
   `file | source URL | author | licence | what was taken (pose, proportion, light)`.
Never trace a drawing, painting or pixel art by another artist: it copies their work.

## Mannequin
```
python <skill>/scripts/trace.py mannequin --pose pose.json --height 80 --heads 6.5 \
    --size 96x96 --anchor 48,92 --view side --out refs/pose-a
```
Writes `ref.png` (grey, k times), `ref-1x.png` (reduced), `ref-8x.png` (grid), `joints.png`
(labelled joints) and `keys.json` (joints in target pixels). Pose keys (degrees): `lean`, `twist`,
`head`; `shoulder_n/f`, `elbow_n/f`, `wrist_n/f`, `abduct_n/f`; `hip_n/f`, `knee_n/f`, `ankle_n/f`,
`abduct_leg_n/f`; `x`, `y`; `ground` (default true: lowest foot on y=0). `_n` = near side.
Flexion: 0 = hanging, positive = forward; knee positive bends the shin back; elbow positive bends
the forearm forward. Heads: 7.5 realistic, 6-6.5 heroic game figure, 4-5 stylised, 2.5-3 chibi.
Iterate the pose on `joints.png` until the silhouette (`ref-1x.png`) shows the action, then build
the layer in make.py (methods.md) with materials per part (clothes, skin, hair as extra spheres or
capsules on the same Scene). Exaggerate: action poses read better with more lean and wider limbs
than a photo would show.

## Photo or supplied image
```
python <skill>/scripts/trace.py prep refs/photo.jpg --crop x,y,w,h --mask border --bands 4 --parts 3 --out refs/trace
python <skill>/scripts/trace.py fit refs/trace --height 64 --k 8
```
`prep` writes crop, grid (rulers to read key points and polygon vertices), mask, bands, parts and
`trace.npz`; use `--mask poly --poly "x,y x,y ..."` when the border flood fails. `fit` shows the
bands at the target height (`fit-1x.png`, `fit-8x.png`) and writes the hi-res array for make.py.

## Rebuild and clean
1. Paste the hi-res bands (or the mannequin render) into a `scale=k` layer; mark the head and hands
   `mandatory` (or a separate small layer with higher `priority`).
2. Map bands to roles per material (`trace.to_roles(bands, ramp, parts, {1: skin, 2: cloth})`).
3. Export and look at 1x and 8x. Then clean in sources: dump the layer with `grid.to_ascii`, edit it
   as a hand-grid layer (silhouette steps, 1-px eyes and fingers, outline policy, strays), or use
   overrides for a few pixels.
4. Score: `python <skill>/scripts/trace.py score out/layers/figure-mask.png refs/trace/fit-mask.png`
   (or the mannequin's reduced mask). Below 0.75 the pose drifted: compare and fix.

## Failure signatures
Noise clusters and speckle (raise `--smooth`, fewer bands), blurred silhouette (redraw it by hand),
too many colours (fewer bands, one ramp per material), lost highlights (place them by hand), a
realistic reference flattening a stylised design (exaggerate proportions), pose drift in cleanup
(score it).

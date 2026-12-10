# pixkit adapter API (one short example per method)

All examples assume `from pixkit import Roles, Piece, draw, organic, noise, shade, grid, trace, raster, fields, gesture`
and a `piece = Piece(W, H, roles, name=..., kind="scene"|"sprite"|"tile", frames=1)`.
A layer: `L = piece.layer(name, z=.., method="<library id>", source="make.py:fn", tags={...})`.
`L.buf` is an (H, W) int array of role ids (0 = empty); `L.fill(mask, "role")`, `L.paste(arr, x, y)`.
`scale=k` makes a k-times layer reduced by the raster core (weighted dominant vote) with its group;
`priority` (vote weight), `mandatory=True` + `min_cov` keep thin parts (eyes, hands); `symmetric`.
Outline: `L.outline = {"mode": "inner"|"outer", "role": "ink" or None for selout, "steps": 1}`.

## hand-grid / frame-by-frame
```python
arr = grid.from_ascii('''
  ..oo..
  .obbo.
  obbbbo
''', {"o": "ink", "b": "slime.2"}, roles, mirror=None)
L.paste(arr, 10, 20)                      # top-left at (10, 20)
text, legend = grid.to_ascii(L.buf, roles, crop=(x, y, w, h))   # dump for hand edits
piece.override(x, y, "slime.3")           # per-pixel fix before the lock; after it, patches/ (scripts/patch.py)
```
Frames: `L = piece.layer("hero", animated=True)`; `L.paste(arr_f, x, y, frame=f)`;
`grid.shift(arr, dx, dy)`, `grid.flip_x(arr)`.

## index-buffer (masks, polygons, bands)
```python
m = draw.polygon(H, W, [(0, 40), (30, 34), (64, 42), (64, 64), (0, 64)])
L.buf[:] = draw.ramp_bands(m, field=-yy.astype(float), roles_ids=roles.ramps["ground"], seam=1.5, seed=2)
top, left, right = draw.iso_box(H, W, x=20, y=10, w=8, d=6, h=10)   # 2:1 iso faces
draw.line / draw.polyline (Bresenham, 8-connected), draw.rect, draw.ellipse (man-made only)
```

## stroke-organic, stamp-cluster
```python
trunk = organic.stroke(H, W, [(30, 63), (31, 45), (28, 30)], w0=5, w1=2, jitter=0.6, seed=1)
tips = []; roots = organic.branch(H, W, base=(30, 60), angle=180, length=14, w0=3, depth=2, seed=4, tips=tips)
rock = organic.blob(H, W, cx, cy, r=9, wobble=0.25, seed=3, flat_bottom=True)
canopy, parts = organic.lobes(H, W, cx, cy, r=16, n=5, seed=2)   # shade each part as its own mass
for x, y, s in organic.scatter(ground_mask, spacing=6, seed=5):
    t = organic.tuft(rng, h=int(4 * s)); ...                     # vary every stamp
edge = organic.perturb(mask, amp=1.5, scale=6, seed=7)           # make a tool-made edge organic
```

## brush and gestures (stroke-organic at native size and at scale k)
```python
from pixkit.brush import Brush, stroke, despeckle
from pixkit import gesture, fields
L.stroke(gesture.arc((10, 60), (40, 20), bend=0.2), Brush("round", size=5, pressure="out", jitter=0.4, seed=1), "bark.1")
L.stroke(path, Brush("flat", size=6, thickness=2, angle=0, seed=2), "dirt.2")          # chisel, terrain tops
for i, pl in enumerate(gesture.scribble(mass, direction=20, density=0.35, seed=3)):    # texture inside a mass
    L.stroke(pl, Brush("cluster", size=3, seed=i), "moss.2", mode="lock")              # 2-4 px clusters, no specks
for k, x in enumerate(xs):                                                             # blades: one flick each
    L.stroke(gesture.flick((x, y0), angle=lean[k], length=7, seed=k), Brush("line", pressure="rise"),
             ["grass.1", "grass.2", "grass.3"])                                        # dark root, lit tip
stroke(H_arr, [(x, y)], Brush("round", size=2 * r * 1.3), r, op="max")                 # paint height (a lump)
despeckle(L.buf, region=touched)                                                       # lone pixels -> neighbours
```
Tips: `round`, `flat` (angle, thickness), `cluster`, `line` (1 px, 8-connected, no doubled corners; `pressure`
picks the ramp step). Modes: `paint`, `erase`, `lock` (only on existing content), `over=<role>`. Gestures:
`arc`, `flick` (seeded: ten flicks, ten blades), `strand(root, flow, length, curl)`, `scribble`, `contour(mask,
inset, side)` (one side of the silhouette: crescents), `walk(start, target, turn_every, wander)`, `follow(field)`.
Above ~64 px paint round/flat tips in a scale-k layer; at native size use `cluster` for masses and `line` for
blades, strands, twigs and cracks (a `cluster` blade is a 2-px wedge). `organic.stroke/branch` run on the brush;
`branch(..., leader=True, wdecay=0.85, wander=3)` is a pine, `droop=30` a willow, the default an oak.

## fields (procedural forms; every function returns a field, labels, points or paths)
```python
f = noise.warp((H, W), scale=16, amount=6, seed=1)          # bent fBm: threshold for rock and coast outlines
r = noise.ridged((H, W), scale=24, octaves=4, seed=1)       # crests: ridges, veins, cracked earth
v = fields.flow((H, W), scale=16, seed=2)                    # unit vectors (curl: no pile-ups); trace / follow
cells = fields.voronoi(mask, spacing=6, relax=2, spread=0.5, seed=1)   # labels, seeds, 1-px borders (cracks)
nrm, per = fields.facet_normals(cells.labels, tilt=(15, 55), outward=0.7, up=0.35, seed=1)   # one normal a face
lumps = fields.pack(mask, sizes=((1, 9, 11), (3, 5, 7), (8, 2.5, 4)), overlap=0.3, seed=3)  # (x, y, r) back to front
lines = fields.iso(height, [0.3, 0.45, 0.6])                 # [(level, (N, 2) x, y path)]: 1-px strata paths
h2, info = fields.erode(height, drops=4000, seed=1)          # gullies, fans: 96 px and up only
acc, recv = fields.drainage(h2, sea=0.2)                     # rivers on top-down maps (acc > threshold)
```
Pick seeds by eye: render 12 and `view.py --sheet out/rock-s*-1x.png --out seeds.png`. Every distribution has
a size spread (`spread`, `sizes`); equal cells, circles or tufts read as a tool.

## lit layers and the scene light (heightmap-light for whole pieces; ~48 px and up)
```python
from pixkit.lighting import Light, Point
roles.variant("rock", "warm", toward=(60, 20))               # what a warm key picks: same values, other hue
piece.light = Light(key=((-1, -1, 1.2), "warm", 0.85), sky=(0.12, None), occlusion=0.5, bounce=0.25,
                    points=[Point(x=118, y=70, z=10, radius=34, intensity=0.4, steps=3, shift="warm")])
piece.material("leaf", half_lambert=True)                    # soft wrap for leaves, cloth, clouds
R = piece.layer("rock", z=2, lit=True, shading="region")     # one tone per face (also smooth, raw)
R.fill_lit(rock_mask, "rock", normal=nrm, region=cells.labels, height=shade.height_dome(rock_mask, profile="round", height=9))
C = piece.layer("cloud", z=1, lit=True); C.stack = False     # floats: its height does not sit on the sky
stroke(C.height, [(x, y)], Brush("round", size=2 * r * 1.3), r, op="max"); C.fill_lit(C.height > 0, "cloud")
lit = piece.layer("crate", scale=8, lit=True); lit.set_channels(res.to_channels({"wood": "wood"}, roles))
piece.export("out/", maps=True)                              # + <name>_n.png (OpenGL; convention="dx")
```
One light per piece; a lit layer without `piece.light` raises. Light is resolved on the native grid after
the raster vote, per ramp: the darkest step is kept for contact (cast-shadow contact, or `occlusion` >= 0.5
painted in the channel), a clean pass removes lone pixels and 1-px slivers, `terminator="toothed"` asks for a
sparse toothed terminator. A coloured key moves the upper steps to `ramp@shift`, never tints RGB; a bounce
uses `ramp@<material below>` when defined; point lights keep the top step for emitters. Below ~48 px light
is a per-pixel decision: hand-draw it (`shade_mask` or ASCII). `piece.lit_scene[frame][layer]` holds
`shadow`, `contact`, `occlusion` and `normal` arrays (and `_height`, `_owner` for the stack). Material
`edges` are thresholds on the level in [0, 1] and turn the contact rule off; `contact=False` frees the
darkest step for faces. `variant(toward=(hue, deg))` rotates hue the shorter way: for a blue rock with a
warm key give `hue=` directly. A colour cap is yours to keep: every variant adds a ramp. Relight finished art (or PixelLab output):
`scripts/relight.py apply img.png --ramps manifest.json|auto --light dusk|night|torch --at x,y|JSON`.

## heightmap-light, 3d-prerender
```python
L.buf[:] = shade.shade_mask(rock, roles.ramps["stone"], light=(-1, -1, 1.2))   # one mask, its own light
sc = Scene(); sc.box((0, 5, 0), (8, 5, 6), "wood", round=0.8); sc.cylinder((0, 13, 0), 3, 3, "metal")
res = sc.render(W, H, k=8, view="iso", anchor=(W / 2, H - 8), light=(-1, 1, 0.6))   # camera-space light
L = piece.layer("crate", scale=8, method="3d-prerender"); L.buf[:] = res.to_roles({"wood": roles.ramps["wood"], "metal": roles.ramps["metal"]})
```
Views: side, front, three-quarter, iso (2:1), top-down, back, or (yaw, pitch). Shadows are cast.
`res.mask(name)`, `res.lam` (N.L), `res.depth` for custom shading.

## recipes (worked as text; every number is a decision, change it)
Blind evaluation 2026-12-08 (old tools vs these, same brief, judge in both orders): the new route won
the cloud at 32, 64 and 128 and the terrain strip at 128; it lost the rock and the tree at every size,
the terrain at 32 and 64, and a 160x96 lit scene. Use the routes below accordingly.
**Cloud** (routed, all sizes): `fields.pack(base, sizes=((1, R, R*1.2), (3, R*.5, R*.7), (6, R*.3, R*.4)),
overlap=0.3)` inside a flat-bottomed mass (`form/small-cloud-flat-base`); paint each lump with
`stroke(C.height, [(x, y)], Brush("round", size=2.6 * r), r, op="max")`, lower lumps raised a little so
they sit in front; let the height fall off toward the base so the underside faces down;
`material("cloud", half_lambert=True)` and set its `edges` if the front comes out one flat top step;
`C.stack = False`; key from above-left: the light makes the crescents (`form/cloud-light-crescents-low-color`).
**Terrain strip** (routed at 128 px and up; at 32-64 the old route won: `draw.ramp_bands` strata and hand
tufts): top edge by `gesture.walk`; strata as bands of a `noise.warp` field with seams drawn from
`fields.iso` (`for level, path in fields.iso(...)`) by the `line` tip; grass blades as `gesture.flick` with
`Brush("line", pressure="rise")`, lean from `fields.flow`, lengths 3-8, uneven spacing
(`texture/ground-field-base-plus-tufts`, `form/no-cloned-wedge-blades`); never a column-height profile.
**Rock** (not routed): random `fields.voronoi` facets read as a mosaic and lost at every size. What won:
an angular silhouette and a few large planes designed by hand (top, front, side, 6-9 faces), each with
a chosen normal. Where two faces meet, the edge shows: a 1-px highlight on the lit face's side of every
ridge that faces the light, a dark line where a face turns away; faces that merely change tone with no edge
read as paint. Keep the outline and these edge highlights before adding anything else. Cracks are few `line`
strokes that start at an edge or a face boundary and run with the stone; a crack floating in the middle of a
face means nothing. To light designed faces with the scene light: one
`fill_lit(face_mask, "rock", normal=n, region=k)` per face, `shading="region"`, `material("rock",
contact=False)`; a coloured key only on the lit faces (a variant that flips hue face by face reads as
patchwork). Voronoi chips only inside large planes at 128 px and up.
**Moss, snow or lichen on a rock**: never one band parallel to the outline. Build it from clumps with the
brush (`Brush("cluster", ...)`), each clump rising above the surface and hanging lower at its middle, lit on
top and shaded under, with the rock's darker tone beneath to seat it; give the growth as many tones and as
much shape as the rock it sits on (library: `texture/moss-cap-on-up-planes`).
**Tree** (not routed): packed height-dome lumps read as smooth bubbles on a wobbly `branch` trunk and
lost at every size to blob masses with fractal leaf texture banded by `shade.lambert` /
`draw.ramp_bands`, a stroked trunk and a Y fork (hand ASCII at 32). Keep that route.
**Scene**: the lit scene lost on composition (horizon, depth) rather than light; lit layers are an option
for scenes, not the default. With a point light, give it its own variant (`@lamp`) and keep the key below
full on the faces it should light, or its spill vanishes.

## reference-trace and the mannequin (see trace.md)
```python
man = Mannequin(height=80, heads=6.5)
sc, J = man.scene(pose, materials={"head": "skin", "hand": "skin", "torso": "shirt", "thigh": "pants", ...})
res = sc.render(W, H, k=6, view="side", anchor=(48, 92))
fig = piece.layer("figure", scale=6, method="reference-trace", tags={"figure"}, mandatory=True)
fig.buf[:] = res.to_roles({"skin": roles.ramps["skin"], "shirt": roles.ramps["shirt"], ...})
keys = Mannequin.project(J, "side", (48, 92))    # joints in target px: place eyes, hands by hand
d = __import__("numpy").load("refs/trace/trace.npz"); hi = trace.fit(d["bands"][y0:y1, x0:x1], height=60, k=8)
L.paste(trace.to_roles(hi, roles.ramps["skin"]), x * 8, y * 8)          # in a scale-8 layer
```

## vector-raster (SVG)
```python
from pixkit.adapters import from_svg
from_svg("figure.svg", piece, k=8, z0=10)   # one layer per top-level <g id>, fills "@role.name"
```
`<g id="eyes" data-mandatory="1" data-priority="4" data-tags="figure">`. Rendering is crisp, so each
pixel decodes to exactly one role. Good for clean graphic characters and props 24-128 px.

## parametric-spec (pxl.py)
```python
from pixkit.adapters import from_pxl
from_pxl("potion.yaml", piece, "potion", x=0, y=0, z=5)   # roles potion.<palette index>
```
A pxl.py spec: `style`, `canvas`, `palette`, `regions` (ASCII), `legend`, `materials` (ramp of
palette indices + volume sphere/cylinder/box/heightmap), `light`, `outline`, `dither`, `overrides`,
`frames`. Start from a file in `examples/`; `python scripts/pxl.py render spec.yaml -o out/` alone
also validates hardware limits (`validate --png`). Best for round or faceted items with one light.

## procedural
`noise.value_noise((H, W), scale=8, seed)`, `noise.fractal(...)`, `noise.poisson((H, W), r, seed, mask)`;
`noise.warp`, `noise.ridged` and `fields.*` above.
Stars: poisson points, 2-3 brightness roles, tag the layer `allow_isolated`.

## tile-assembly
Draw the tile in a buffer with wrap-around (`np.roll` to test seams), export a 3x3 repeat
(`np.tile`) as its own piece and look at it at 1x for seams and visible repeats; `kind="tile"`.

## construction (head, bust, hair)
```python
from pixkit import head as headkit, hair as hairkit
from pixkit.curves import shape, ribbon, cast_down, far_side
hd = headkit.construct("anime", r=26, chin_row=99, W=128, H=128)   # or "classic"; ratios by name: cut=, chin=, eye_h=
L.fill(hd.head, "skin.2"); L.fill(hd.neck, "skin.2"); L.fill(hd.torso, "blouse.1")   # masks; landmarks: hd.eye_l, hd.nose, hd.mouth...
headkit.stamp(L.buf, headkit.features(hd, mouth="lips"), roles)     # eyes, brows, nose, mouth, blush, mirrored
hair, front = hairkit.long_hair(hd, fringe="swept")                 # or bob_hair; paint hair.back, hair.ends, hair.front by hair.tone
k, m = hair.add_lock([(x0, y0), (x1, y1), (x2, y2)], width=10, peak=0.6, blunt=0.6)   # then hair.shade(hd)
collar = shape(H, W, [(57, 99), (46, 101), (33, 107), (45, 127), (63.5, 119)])        # a mass through points
headkit.guide(hd, "out/guide-4x.png")                               # the construction sketch, for looking
```
Start from `templates/bust.py`; recipe `playbooks/bust-by-construction.md`. Guides are data, never paint.

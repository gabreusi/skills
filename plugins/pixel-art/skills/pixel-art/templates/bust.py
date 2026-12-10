"""make.py for a front-view bust built from constructions. Copy to the work folder as make.py and edit.

Run:  PYTHONPATH=<skill>/scripts <python> make.py
The head, neck and shoulders come from pixkit.head (ball, cross, cuts, guide lines), the hair from
pixkit.hair (root point, back mass, cap, locks, computed light). This file renders a finished example.
Yours is the character: the palette, the hairstyle (back mass and lock tables), the fringe, the eyes'
colours, the clothes, the background. Keep the construction calls and the mirroring; change the rest.
Recipe: playbooks/bust-by-construction.md.
"""
import numpy as np
from PIL import Image
from pixkit import Roles, Piece, head as headkit, hair as hairkit
from pixkit.curves import shape, grow, shift, cast_down

W = H = 128
LIGHT = "left"

# ---- 1. construction: pick the preset, change ratios only by name; then look at out/guide-4x.png ----
hd = headkit.construct("anime", r=26, chin_row=99, W=W, H=H)
print(hd.describe())

# ---- 2. roles: every colour of the piece. Ramps run dark to light. ----
roles = Roles()


def ramp(name, hexes):
    roles.ramps[name] = [roles.add(f"{name}.{i}", 0, hex=h, ramp=name, step=i) for i, h in enumerate(hexes)]


roles.add("bg", 0, hex="#93a5ad")
ramp("hair", ["#2a1a1c", "#4b2c26", "#8d5738", "#d19a62"])       # shadow, base, sheen, sheen core
ramp("skin", ["#b8826f", "#dba994", "#f1cfb8"])                  # line, shadow, base
ramp("iris", ["#1d4a52", "#2a7478", "#3f9f96", "#7fd0b4"])
ramp("blouse", ["#c6cedd", "#eef1f6"])
ramp("navy", ["#2b3960", "#44578c"])
ramp("red", ["#8e2630", "#c23b3b"])
for name, hx in (("lashtip", "#6d4a50"), ("sclera", "#d9dde6"), ("eyewhite", "#ffffff"),
                 ("mouth", "#9c5560"), ("lip", "#e48f98"), ("blush", "#f0b9ab")):
    roles.add(name, 0, hex=hx)

piece = Piece(W, H, roles, name="bust", kind="sprite")
mirror = lambda m: m[:, ::-1]                      # about the face axis: left and right stay equal
left_half = np.arange(W)[None, :] <= int(hd.cx)

# ---- 3. hair structure (replace long_hair with your own style built the same way) ----
hair, front = hairkit.long_hair(hd, fringe="swept", light=LIGHT)      # or bob_hair; fringe: swept | straight | curtain | your table
TONE = {hairkit.SH: "hair.0", hairkit.BASE: "hair.1", hairkit.HL: "hair.2", hairkit.CORE: "hair.3"}


def paint_hair(layer, where):
    for tone, role in TONE.items():
        layer.fill((hair.tone == tone) & where, role)


# ---- 4. layers, back to front ----
L = piece.layer("bg", z=0, method="index-buffer", source="make.py")
L.fill(np.ones((H, W), bool), "bg")

L = piece.layer("hair_back", z=10, method="construction", source="pixkit.hair", tags={"figure"})
paint_hair(L, hair.back)

# clothes: draw the left half from through-points and mirror it
collar_half = shape(H, W, [(57, 99), (46, 101), (33, 107), (37, 119), (45, 127), (60, 127), (63.5, 119), (60, 108)]) & left_half
collar = (collar_half | mirror(collar_half)) & grow(hd.torso, 1)
vneck = shape(H, W, [(57, 99), (63.5, 116), (70, 99), (63.5, 97)])
knot_half = shape(H, W, [(63.5, 116), (55, 112), (53, 121), (63.5, 119)]) & left_half
tails_half = shape(H, W, [(62, 119), (57, 127), (61, 127), (63.5, 121)]) & left_half
knot = knot_half | mirror(knot_half)

# the neck runs under the clothes; `opening` is where the clothes leave skin bare (a V here)
opening = vneck & hd.torso
L = piece.layer("neck", z=15, method="construction", source="pixkit.head", tags={"figure"})
L.fill(hd.neck | opening, "skin.2")
L.fill(cast_down(hd.head, hd.neck | opening, dy=4) | opening, "skin.1")      # the chin's shadow; the opening lies in the collar's shade

L = piece.layer("body", z=20, method="construction", source="pixkit.head torso", tags={"figure"})
L.fill(hd.torso & ~opening, "blouse.1")
L.fill(cast_down(collar, hd.torso, dy=2) & ~opening, "blouse.0")

L = piece.layer("hair_ends", z=24, method="construction", source="pixkit.hair", tags={"figure"})
paint_hair(L, hair.ends)

L = piece.layer("collar", z=26, method="vector-raster", source="make.py through-points", tags={"figure"})
L.fill(collar, "navy.0")
L.fill(collar & ~shift(collar, 0, -3) & shift(collar, 0, -2) & ~vneck, "blouse.1")     # the stripe
L.fill(collar & ~shift(collar, 0, 1) & ~vneck, "navy.1")                               # lit top edge
L.fill(knot | tails_half | mirror(tails_half), "red.1")
L.fill((knot & ~shift(knot, 0, -2)) | (np.isin(np.arange(W), (63, 64))[None, :] & knot), "red.0")

L = piece.layer("head", z=30, method="construction", source="pixkit.head", tags={"figure"})
L.fill(hd.head, "skin.2")
L.fill(cast_down(front, hd.head, dy=2) & hd.head, "skin.1")         # the fringe's shadow on the forehead

L = piece.layer("face", z=40, method="hand-grid", source="pixkit.head.features", tags={"figure"})
headkit.stamp(L.buf, headkit.features(hd, mouth="lips", light=LIGHT), roles,
              legend={"k": "hair.0", "p": "hair.0", "b": "hair.1"})      # lashes and pupil share the hair's darkest tone

L = piece.layer("hair_front", z=50, method="construction", source="pixkit.hair", tags={"figure"})
paint_hair(L, hair.front)

# ---- 5. export, then the construction sketch alone and over the finished piece ----
piece.apply_patches("patches")
piece.export("out")
headkit.guide(hd, "out/guide-4x.png")
headkit.guide(hd, "out/check-4x.png", final=np.asarray(Image.open("out/bust-1x.png").convert("RGB")))

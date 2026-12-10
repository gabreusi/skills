"""A front-view head and bust built the way drawing tutorials build it: ball, cross, cuts, guide lines.

The steps are the tutorial's, each one arithmetic on one unit, the ball's radius r:
  1. the ball: a circle of radius r for the cranium;
  2. the cross: a vertical centre line and the brow line through the ball's centre;
  3. the side cuts: a ball is wider than a head, so its sides are cut at `cut` * r from the centre;
  4. the guide lines: hairline 2/3 r above the brow line; `classic` puts the nose line 2/3 r below it
     and the chin one more third below the nose, the eyes a third of the way from brow to nose, the
     face five eyes wide; `anime` keeps ball and cross, shortens the drop to the chin, and hangs the
     eyes directly below the line at half the head's height, the nose halfway from that line to the
     chin, the mouth a little above halfway from nose to chin;
  5. the jaw: the sides run straight down to the eyes, then curve in to the chin;
  6. features on their guide lines; 7. hair (pixkit.hair); 8. the guides are erased: they are data,
     never paint. `guide()` draws them on a separate image, alone or over the finished piece.

The maker does not compute a proportion. It picks a preset, may change a named ratio, looks at the
guide image and draws on the landmarks. Values no tutorial states (an anime eye's size and spacing,
the anime chin drop, how far hair stands off the skull) are marked `choice` in PRESETS.
Why: ../../../../DESIGN.md section 14.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from PIL import Image, ImageDraw

# Half-widths of neck base, trapezius and shoulders by row below the chin, for r = 26: a young woman
# seen from the front, arms down. The shoulder line is close to a quarter circle.
_SHOULDER = [19.5, 22.5, 24.5, 29.5, 34.5, 36.5, 39.5, 41.5, 43.5, 44.5, 45.5, 46.5, 47.5, 48.5, 49.5, 49.5,
             50.5, 51.5, 51.5, 52.5, 52.5, 52.5, 53.5, 53.5, 53.5, 54.5, 54.5, 54.5, 54.5]

PRESETS = {
    # lengths in units of r, measured down from the brow line (the ball's centre)
    "classic": dict(cut=0.745, chin=4 / 3, hairline=-2 / 3, nose=2 / 3, eye_centre=2 / 9, eye_w=0.298, eye_h=0.13, eye_gap=0.298,
                    mouth=2 / 3 + 0.45 * 2 / 3, chin_hw=0.20, jaw=(3.0, 0.5), neck_hw=0.42, neck_len=0.3, hair_off=0.12),
    "anime": dict(cut=0.84, chin=1.45,                      # choice: a rounder face, a shorter drop
                  hairline=-2 / 3, nose=None, eye_centre=None, mouth=None,
                  eye_w=0.54, eye_h=0.46, eye_gap=0.38,      # choice: large eyes, less than an eye apart
                  chin_hw=0.07, jaw=(2.5, 0.78),             # a small, almost pointed chin; full cheeks
                  neck_hw=0.30, neck_len=0.0,                # choice: slender neck, shoulders right under the chin
                  hair_off=0.18),                            # choice: hair 0.18 r over the skull
}


@dataclass
class Head:
    W: int
    H: int
    preset: str
    r: float
    cx: float                 # the face axis, between two pixel columns
    cut: float                # half-width of the head at the brow line, px
    crown: int                # top row of the hair
    skull_top: int
    hairline: float
    brow_line: float          # the ball's centre
    half_line: float          # half the head's height (skull top to chin)
    brow: int                 # row of the eyebrows
    eye_top: int
    eye_bottom: int
    eye_l: tuple              # (x, y, w, h) of the viewer's left eye
    eye_r: tuple
    nose: tuple               # (x, y)
    mouth: tuple              # (x, y): the mouth line, centred on the axis
    ear: tuple                # (top row, bottom row)
    chin: int
    head: np.ndarray = field(repr=False, default=None)      # skin of skull and face
    neck: np.ndarray = field(repr=False, default=None)
    torso: np.ndarray = field(repr=False, default=None)     # trapezius, shoulders, chest to the bottom edge
    pit: tuple = None         # (x, y) the notch between the collarbones: necklines are centred on it
    shoulder_l: tuple = None  # (x, y) the top of each shoulder's round, where an arm begins
    shoulder_r: tuple = None
    armpit_l: tuple = None    # (x, y) where each arm leaves the chest
    armpit_r: tuple = None
    neck_hw: int = 0          # half-width of the neck, px
    arm_l: np.ndarray = field(repr=False, default=None)     # the upper arms as they hang (part of torso)
    arm_r: np.ndarray = field(repr=False, default=None)
    chest: np.ndarray = field(repr=False, default=None)     # the torso between the arms
    half_width: dict = field(repr=False, default_factory=dict)   # row -> half-width of the head, px

    def describe(self) -> str:
        return "\n".join([
            f"{self.preset} head, ball r={self.r:g}; canvas {self.W}x{self.H}; face axis x={self.cx}",
            f"rows: hair crown {self.crown}, skull top {self.skull_top}, hairline {self.hairline:.0f}, brow line {self.brow_line:.0f}, "
            f"half line {self.half_line:.0f}, eyebrows {self.brow}, eyes {self.eye_top}-{self.eye_bottom}, nose {self.nose[1]}, "
            f"mouth {self.mouth[1]}, chin {self.chin}",
            f"eye boxes x,y,w,h: left {self.eye_l}, right {self.eye_r}; ears rows {self.ear[0]:.0f}-{self.ear[1]:.0f}",
            f"face {2 * self.half_width[self.eye_top]} px wide at the eyes; widths from the eyes down: "
            + " ".join(f"{y}:{2 * self.half_width[y]}" for y in range(self.eye_top, self.chin + 1, 3)),
            f"body: neck {2 * self.neck_hw} px wide; collarbone notch (pit) {self.pit}; shoulder tops {self.shoulder_l} and {self.shoulder_r}; "
            f"armpits {self.armpit_l} and {self.armpit_r}; the arms hang outside x={self.armpit_l[0]} and x={self.armpit_r[0]}",
        ])


def construct(preset: str = "anime", r: float = 26.0, chin_row: int = 99, W: int = 128, H: int = 128,
              shoulders: float = 0.92, **over) -> Head:
    """Build the head and bust. `r` sets the size (the skull is 2 r wide before the cuts), `chin_row`
    where the chin lands, `shoulders` the shoulder width (0.85 narrow .. 1.0 broad). Any key of the
    preset may be overridden by name, e.g. construct("anime", eye_h=0.4, cut=0.8). `neck_len` (in r)
    is the neck's visible length; leave it alone for clothes (a hood or a collar sits ON the
    shoulders and hides the neck's foot; lowering the shoulders only makes a long neck).
    The neck mask runs under the clothes: paint it below the clothes' layers and leave an opening.
    The body's landmarks (`pit`, `shoulder_l/r`, `armpit_l/r`) and masks (`arm_l/r`, `chest`) say where
    a garment's parts go: a neckline round the pit, a sleeve over an arm, a seam from shoulder to armpit."""
    p = dict(PRESETS[preset]); p.update(over)
    cx = W / 2 - 0.5
    brow_line = chin_row - p["chin"] * r
    top = brow_line - r
    row = lambda u: brow_line + u * r
    half = (top + chin_row) / 2
    if p["eye_centre"] is None:                           # anime: the eyes hang below the half line
        eye_top = half
        nose = (half + chin_row) / 2 if p["nose"] is None else row(p["nose"])
        mouth = (nose + chin_row) / 2 - 0.05 * r if p["mouth"] is None else row(p["mouth"])
        brow = eye_top - 0.13 * r
        ear = (half, nose)
    else:                                                 # classic: the eye line a third from brow to nose
        eye_top = row(p["eye_centre"]) - p["eye_h"] * r / 2
        nose, mouth, brow = row(p["nose"]), row(p["mouth"]), brow_line - 0.02 * r
        ear = (brow_line, nose)
    cut = p["cut"] * r
    a, b = p["jaw"]
    y_side = int(round(eye_top))
    hw = {}
    for y in range(int(np.ceil(top)), chin_row + 1):
        if y <= brow_line:
            v = min(np.sqrt(max(r * r - (y + 0.5 - brow_line) ** 2, 0.0)), cut)
        elif y <= y_side:
            v = cut
        else:
            t = (y - y_side) / (chin_row - y_side)
            v = max(cut * (1 - t ** a) ** b, p["chin_hw"] * r * (1.0 if y < chin_row else 0.8))
        hw[y] = max(1, int(round(v)))
    head = np.zeros((H, W), bool)
    for y, v in hw.items():
        if 0 <= y < H:
            head[y, int(cx + 0.5 - v):int(cx + 0.5 + v)] = True
    nh = max(3, int(round(p["neck_hw"] * r)))
    neck = np.zeros((H, W), bool)
    sh_top = chin_row + 1 + int(round(p["neck_len"] * r))        # where the shoulders start
    neck[chin_row - int(0.25 * r):min(H, sh_top + int(0.45 * r)), int(cx + 0.5 - nh):int(cx + 0.5 + nh)] = True
    neck &= ~head
    torso = np.zeros((H, W), bool)
    s = r / 26.0
    for y in range(sh_top, H):
        v = int(round(_SHOULDER[min(int((y - sh_top) / s), len(_SHOULDER) - 1)] * shoulders * s))
        torso[y, max(0, int(cx + 0.5 - v)):min(W, int(cx + 0.5 + v))] = True
    # the body under the clothes: collarbone notch, shoulder tops, armpits, the arms as they hang
    c0 = int(cx + 0.5)
    sh_x, sh_y = int(round(33 * shoulders * s)), sh_top + int(round(6 * s))
    ap_x, ap_y = int(round(30 * shoulders * s)), sh_top + int(round(18 * s))
    xs_ = np.arange(W)[None, :]; ys_ = np.arange(H)[:, None]
    arm_l = torso & (xs_ < c0 - ap_x) & (ys_ >= sh_y)
    arm_r = torso & (xs_ >= c0 + ap_x) & (ys_ >= sh_y)
    ew, eh = int(round(p["eye_w"] * r)), max(2, int(round(p["eye_h"] * r)))
    xl = int(round(cx + 0.5 - p["eye_gap"] * r / 2 - ew)); xr = int(round(cx + 0.5 + p["eye_gap"] * r / 2))
    et = int(round(eye_top))
    return Head(W=W, H=H, preset=preset, r=r, cx=cx, cut=cut, crown=int(round(top - p["hair_off"] * r)), skull_top=int(np.ceil(top)),
                hairline=row(p["hairline"]), brow_line=brow_line, half_line=half, brow=int(round(brow)), eye_top=et, eye_bottom=et + eh - 1,
                eye_l=(xl, et, ew, eh), eye_r=(xr, et, ew, eh), nose=(int(cx + 0.5), int(round(nose)) - 1),
                mouth=(int(cx + 0.5), int(round(mouth))), ear=ear, chin=chin_row, head=head, neck=neck, torso=torso, half_width=hw,
                pit=(c0, sh_top + int(round(4 * s))), shoulder_l=(c0 - sh_x, sh_y), shoulder_r=(c0 + sh_x - 1, sh_y),
                armpit_l=(c0 - ap_x, ap_y), armpit_r=(c0 + ap_x - 1, ap_y), neck_hw=nh, arm_l=arm_l, arm_r=arm_r,
                chest=torso & ~arm_l & ~arm_r)


def guide(h: Head, path: str, final: np.ndarray | None = None, z: int = 4) -> None:
    """The construction sketch: ball, cross, side cuts and guide lines, over the bare masks or over a
    finished piece (`final`: an (H, W, 3) image) to check it. For looking only; never part of the art."""
    if final is None:
        base = np.full((h.H, h.W, 3), 235, np.uint8)
        base[h.torso] = (214, 218, 226); base[h.arm_l | h.arm_r] = (196, 202, 214)
        base[h.neck] = (226, 204, 190); base[h.head] = (240, 216, 200)
    else:
        base = (np.asarray(final)[..., :3].astype(float) * 0.45 + 255 * 0.55).astype(np.uint8)
    im = Image.fromarray(base).resize((h.W * z, h.H * z), Image.NEAREST)
    d = ImageDraw.Draw(im)
    X = lambda v: (v + 0.5) * z
    cx, cy, r = h.cx, h.brow_line, h.r
    d.ellipse([X(cx - r), X(cy - r), X(cx + r), X(cy + r)], outline=(40, 90, 200), width=2)
    d.line([X(cx), X(cy - r - 4), X(cx), X(h.chin + 3)], fill=(200, 40, 40))
    d.line([X(cx - r - 3), X(cy), X(cx + r + 3), X(cy)], fill=(200, 40, 40))
    for sx in (-1, 1):
        d.line([X(cx + sx * h.cut), X(cy - r * 0.75), X(cx + sx * h.cut), X(h.eye_top)], fill=(40, 150, 60), width=2)
    for name, y, col in (("hairline", h.hairline, (150, 90, 20)), ("half", h.half_line, (150, 40, 160)), ("nose", h.nose[1] + 1, (20, 130, 130)),
                         ("mouth", h.mouth[1], (20, 130, 130)), ("chin", h.chin, (0, 0, 0)), ("brow line", cy, (200, 40, 40))):
        if name != "brow line":
            d.line([X(cx - r - 3), X(y), X(cx + r + 3), X(y)], fill=col)
        d.text((X(cx + r + 4), X(y) - 5), name, fill=col)
    for (x, y, w, hh) in (h.eye_l, h.eye_r):
        d.rectangle([x * z, y * z, (x + w) * z - 1, (y + hh) * z - 1], outline=(150, 40, 160))
    for name, pt in (("pit", h.pit), ("shoulder", h.shoulder_l), ("shoulder", h.shoulder_r), ("armpit", h.armpit_l), ("armpit", h.armpit_r)):
        d.ellipse([X(pt[0]) - 4, X(pt[1]) - 4, X(pt[0]) + 4, X(pt[1]) + 4], outline=(200, 60, 0), width=2)
        d.text((X(pt[0]) + 6, X(pt[1]) - 5), name, fill=(200, 60, 0))
    for a, b in ((h.pit, h.shoulder_l), (h.pit, h.shoulder_r)):                      # the collarbones
        d.line([X(a[0]), X(a[1]), X(b[0]), X(b[1])], fill=(200, 60, 0))
    for ap in (h.armpit_l, h.armpit_r):                                             # where each arm leaves the chest
        d.line([X(ap[0]), X(ap[1]), X(ap[0]), X(h.H - 1)], fill=(200, 60, 0))
    im.save(path)


# ---------------------------------------------------------------- features (anime, for r about 24-28)
# Letters: e lid crease, k lash, m lash tip and lower lash, s sclera in the lid's shadow, w eye white,
# 0-3 iris dark to light, p pupil, c catchlight, b eyebrow, n nose shadow, o mouth line, l lip, h blush.
LEGEND = {"e": "skin.1", "k": "ink", "m": "lashtip", "s": "sclera", "w": "eyewhite", "0": "iris.0", "1": "iris.1", "2": "iris.2",
          "3": "iris.3", "p": "ink", "c": "eyewhite", "b": "brow", "n": "skin.1", "o": "mouth", "l": "lip", "h": "blush"}
EYE_LARGE = """
....eeeeeee...
..kkkkkkkkkk..
.kkkkkkkkkkkk.
kks00000000sk.
mks00111100ss.
.kw111pp111ww.
.kw112pp211ww.
..w122pp221ww.
..w22233222w..
...w2333332w..
....w33333w...
.....mmmmm....
""".strip().split("\n")
# mouth forms, left half (the right half is its mirror). A curve with lifted ends reads as an emoji smile,
# two dashes with a shadow under them as a moustache, a bare line as too little: `lips` is the default.
MOUTHS = {"lips": [".oo", "..l"], "line": [".oo"]}


def features(h: Head, mouth: str = "lips", blush: bool = True, light: str = "left"):
    """The face's parts as stamps: a list of (rows, x, y, flip). `flip` mirrors a stamp about the face
    axis, so both sides are the same pixel for pixel; only the catchlights stay on the light's side.
    Paint them with `stamp()`. The eye grid is 14 x 12: use it when the eye box is that size (the
    anime preset at r = 26), otherwise draw your own grid into `h.eye_l` and mirror it the same way."""
    ex, ey, ew, eh = h.eye_l
    if (ew, eh) != (14, 12):
        raise ValueError(f"eye box is {ew}x{eh}; EYE_LARGE is 14x12: draw your own eye grid for this size")
    out = []
    for flip in (False, True):
        out.append((EYE_LARGE, ex, ey, flip))
        out.append((["....bbbbbbbb..", ".bbb.........."], ex, ey - 3, flip))
        if blush:
            out.append((["..hhhhh..", ".hhhhhhh.", "..hhhhh.."], ex - 1, ey + eh + 1, flip))
        out.append((MOUTHS[mouth], int(h.cx) - 2, h.mouth[1], flip))
    out.append((["n", "n"], int(h.cx) + 1, h.nose[1] - 1, False))
    near, far = ((4, 4), (5, 4), (4, 5), (5, 5), (8, 9)), ((8, 4), (9, 4), (8, 5), (9, 5), (5, 9))
    a, b = (near, far) if light == "left" else (far, near)
    out += [(["c"], ex + i, ey + j, False) for i, j in a] + [(["c"], ex + i, ey + j, True) for i, j in b]
    return out


def stamp(buf: np.ndarray, stamps, roles, legend=None) -> None:
    """Write stamps into a layer buffer (`L.buf`) as role ids. `legend` maps letters to role names;
    the default is LEGEND, so the piece needs roles named skin.1, ink, lashtip, sclera, eyewhite,
    iris.0-3, brow, mouth, lip, blush (or pass your own names)."""
    leg = dict(LEGEND); leg.update(legend or {})
    H, W = buf.shape
    rgb255 = lambda rid: (lambda c: c * 255 if c.max() <= 1.0 else c)(np.array(roles.rgb(rid)[:3], float))
    ink = rgb255(roles.id(leg["k"]))
    for rid in range(1, len(roles.names)):                # lashes that sit on a hair tone vanish under a fringe
        name = roles.names[rid]
        if name != leg["k"] and name.startswith("hair") and np.abs(rgb255(rid) - ink).sum() < 24:
            print(f"note: the lash colour '{leg['k']}' is almost '{name}'; use one role for both or move them apart")
    for rows, x, y, flip in stamps:
        for j, line_ in enumerate(rows):
            for i, ch in enumerate(line_):
                if ch == ".":
                    continue
                xx = W - 1 - (x + i) if flip else x + i
                if 0 <= y + j < H and 0 <= xx < W:
                    buf[y + j, xx] = roles.id(leg[ch])

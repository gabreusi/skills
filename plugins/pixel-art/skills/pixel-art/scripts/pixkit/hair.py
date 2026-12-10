"""Hair as structure first and light second, for a head from pixkit.head.

Tutorials build hair in this order, and so does this module:
  1. a root point (the parting) from which every strand flows, like a fountain;
  2. a back mass drawn outside the head's shape, ending in separate locks;
  3. a cap that stands off the skull (hair is never flat against it), split into strand groups
     that radiate from the root point;
  4. locks in front: the fringe, the locks that frame the cheeks, the locks over the shoulders.
     A lock is a leaf: a hidden root, widest past its middle, a round or thin end. Locks differ in
     width, length and curve; a row of equal spikes or of straight tapers reads as triangles.
Every hair pixel then knows its lock, how far along it it is (t) and where across it (u), and
`shade()` computes the light from that: one sheen band that follows the dome and breaks into spikes
down the strands, a shadow where a lock lies over another, the far side and the back in shadow.
Nothing is random: variation comes from the tables a maker writes. `long_hair()` and `bob_hair()` are
worked styles to start from; a new style is a new back mass and a new lock table placed from the head's
landmarks. The Hair object keeps the bookkeeping: `hair.back`, `hair.ends`, `hair.front` are the masks to paint.
Why: ../../../../DESIGN.md section 14.
"""
from __future__ import annotations

import numpy as np

from .curves import grow, shape, spline

SH, BASE, HL, CORE = 1, 2, 3, 4          # tones: shadow, base, sheen, sheen core


def leaf(t, root=0.45, peak=0.42, blunt=0.85):
    """Width profile of a lock, 0..1 along it: `root` at the start, 1 at `peak`, 0 at the tip.
    `blunt` under about 0.6 keeps the lock wide almost to its end and closes it round (a clump);
    1 and above thins it early (a wisp); about 0.3 gives the flat end of a straight-cut fringe."""
    up = root + (1 - root) * np.sin(np.pi / 2 * np.clip(t / peak, 0, 1))
    down = np.cos(np.pi / 2 * np.clip((t - peak) / (1 - peak), 0, 1)) ** blunt
    return np.where(t < peak, up, down)


class Hair:
    def __init__(self, H, W):
        self.H, self.W = H, W
        self.lock = np.zeros((H, W), int)        # 0 = no hair, else lock id; a later lock lies on top
        self.t = np.zeros((H, W))                # 0 root .. 1 tip
        self.u = np.zeros((H, W))                # -1 .. 1 across the lock, towards +x on screen
        self.wpx = np.zeros((H, W))              # the lock's width here, px
        self.kind = np.zeros((H, W), int)        # 1 back, 2 cap, 3 lock
        self.n = 0
        self.tone = None
        self._behind = set()                     # ids of locks that hang behind the figure (the back mass's ends)
        self._order = []                         # ids of the locks in front, in the order they were added

    # what to paint where: `back` under the figure, `ends` over the shoulders and under the clothes'
    # upper layers, `front` over the face
    @property
    def back(self):
        return self.kind == 1

    @property
    def ends(self):
        return np.isin(self.lock, list(self._behind)) & (self.kind == 3)

    @property
    def front(self):
        return (self.kind >= 2) & ~self.ends

    def _put(self, m, t, u, w, kind):
        self.n += 1
        self.lock[m] = self.n; self.t[m] = t[m]; self.u[m] = u[m]; self.wpx[m] = w[m]; self.kind[m] = kind
        return self.n

    def add_back(self, mask):
        """The mass behind the head (a mask, e.g. from curves.shape). Returns its lock id."""
        z = np.zeros((self.H, self.W))
        return self._put(mask, z, z, np.full((self.H, self.W), 99.0), 1)

    def add_cap(self, mask, part, sectors):
        """The hair over the skull. Strands radiate from `part` (x, y); `sectors` are the angles in
        degrees (0 = right, 90 = down, 180 = left) where one strand group ends and the next begins.
        Uneven sectors look grown, even ones look combed. Returns the first lock id."""
        ys, xs = np.nonzero(mask)
        ang = np.degrees(np.arctan2(ys - part[1], xs - part[0]))
        ang = np.where(ang < -90, ang + 360, ang)
        r = np.hypot(xs - part[0], ys - part[1])
        edges = np.array([-90.0] + sorted(sectors) + [270.0])
        idx = np.clip(np.searchsorted(edges, ang, side="right") - 1, 0, len(edges) - 2)
        a0, a1 = edges[idx], edges[idx + 1]
        mid = np.radians((a0 + a1) / 2)
        u = (ang - a0) / (a1 - a0) * 2 - 1
        u = np.where(np.sin(mid) > 0.2, -u, np.where(np.cos(mid) > 0, u, -u))
        first = self.n + 1
        for i in range(len(edges) - 1):
            sel = idx == i
            if not sel.any():
                continue
            m = np.zeros((self.H, self.W), bool); t = np.zeros((self.H, self.W)); uu = t.copy(); ww = t.copy()
            m[ys[sel], xs[sel]] = True
            t[ys[sel], xs[sel]] = r[sel] / max(r.max(), 1)
            uu[ys[sel], xs[sel]] = u[sel]
            ww[ys[sel], xs[sel]] = np.radians(a1[sel] - a0[sel]) * r[sel]
            self._put(m, t, uu, ww, 2)
        return first

    def add_lock(self, pts, width, root=0.45, peak=0.42, blunt=0.85, behind=False):
        """A lock along the smooth curve through `pts` (root first, tip last), `width` px at its
        widest; `root`, `peak`, `blunt` shape it (see leaf). `behind=True` for an end of the back
        mass (it hangs behind the head and over the shoulders). Returns (lock id, mask)."""
        c = spline(pts, n=40)
        seg = np.linalg.norm(np.diff(c, axis=0), axis=1)
        tt = np.concatenate([[0], np.cumsum(seg)]) / seg.sum()
        tan = np.gradient(c, axis=0)
        tan /= np.maximum(np.linalg.norm(tan, axis=1, keepdims=True), 1e-9)
        w = np.maximum(width * leaf(tt, root, peak, blunt), 1.0)
        x0, y0 = np.maximum(np.floor(c.min(0) - width).astype(int), 0)
        x1 = min(int(np.ceil(c[:, 0].max() + width)), self.W - 1); y1 = min(int(np.ceil(c[:, 1].max() + width)), self.H - 1)
        ys, xs = np.mgrid[y0:y1 + 1, x0:x1 + 1]
        P = np.stack([xs, ys], -1).astype(float)
        d2 = ((P[:, :, None, :] - c[None, None]) ** 2).sum(-1)
        k = d2.argmin(-1)
        d = np.sqrt(d2.min(-1))
        rel = P - c[k]
        side = tan[k][..., 0] * rel[..., 1] - tan[k][..., 1] * rel[..., 0]
        box = (slice(y0, y1 + 1), slice(x0, x1 + 1))

        def full(a, dtype=float):
            z = np.zeros((self.H, self.W), dtype); z[box] = a
            return z
        m = full(d <= w[k] / 2, bool)
        # u towards +x on screen: for a lock that flows down the screen, the flow's right is the screen's left
        u = np.clip(-np.sign(side) * d / np.maximum(w[k] / 2, 0.5), -1, 1) * np.sign(tan[k][..., 1] + 1e-9)
        k_id = self._put(m, full(tt[k]), full(u), full(w[k]), 3)
        (self._behind.add if behind else self._order.append)(k_id)
        return k_id, m

    def shade(self, head, light="left", band=0.2, sag=6.0, thick=6.5, offsets=None, low_band=None):
        """Tones (SH, BASE, HL, CORE) for every hair pixel, from the structure.
        - The back mass is in the head's shadow except on the light's side.
        - A lock lying over another casts a 1-px shadow on it (2 px on the far half); a lock has no
          outline of its own.
        - One sheen band: its centre is `band` of the head's height below the crown and `sag` px
          lower at the sides, so it follows the dome. In each lock it breaks into spikes that point
          down the strands and closes at the lock's edges. `thick` is its size on the lit side.
          Neighbouring locks are staggered by a fixed cycle; `offsets` (lock id -> px) replaces it.
        - `low_band`: the row of a second, smaller sheen where long side locks bulge (lit side only).
        - A dark strand line runs along the far third of every wide lock.
        Highlights can only appear where the band crosses a lock, so none lands where light cannot."""
        H, W = self.H, self.W
        ys, xs = np.mgrid[0:H, 0:W].astype(float)
        hair = self.lock > 0
        sgn = 1 if light == "left" else -1
        hx = np.where(hair.any(0))[0]
        frac = (xs - hx.min()) / max(hx.max() - hx.min(), 1)
        lit = np.clip(1.12 - 0.95 * (frac if sgn > 0 else 1 - frac), 0.12, 1.0)
        tone = np.zeros((H, W), int)
        tone[hair] = BASE
        tone[(self.kind == 1) & (lit < 0.78)] = SH

        def toward(n):
            z = np.zeros_like(self.lock)
            if sgn > 0:
                z[:, n:] = self.lock[:, :-n]
            else:
                z[:, :-n] = self.lock[:, n:]
            return z
        up = np.zeros_like(self.lock); up[1:] = self.lock[:-1]
        over = (toward(1) > self.lock) | ((toward(2) > self.lock) & (lit < 0.6)) | ((up > self.lock) & (self.kind >= 2))
        tone[hair & over] = SH
        d_dark = np.abs((self.u * sgn - 0.33) * self.wpx / 2)
        tone[(self.kind == 3) & (self.wpx >= 7) & (d_dark < 0.5) & (self.t > 0.42) & (self.t < 0.9)] = SH
        if offsets is None:
            cyc = [0, 0, 1, -1, 2, -2, 0, 1, 0, -1, 1, -1, 2, 0, -2, 1]
            offsets = {k: cyc[i % len(cyc)] for i, k in enumerate(self._order)}
        off = np.zeros((H, W))
        for k, v in offsets.items():
            off[self.lock == k] = v
        nsub = np.maximum(1, np.round(self.wpx / 5.5))
        tri = 1 - np.abs(((self.u + 1) / 2 * nsub) % 1 - 0.5) * 2
        close = np.clip((1 - np.abs(self.u)) * 3.0, 0, 1)

        def sheen(yc, size, need):
            dy = ys - (yc + off)
            g = np.maximum(lit, 0.45)
            top = -size * g * (0.5 + 0.3 * (1 - tri))
            bot = size * g * (0.1 + 1.25 * tri ** 1.4) * close
            m = (self.kind >= 2) & (dy >= top) & (dy <= bot) & (close > 0.35) & (lit > need) & (tone != SH)
            return m, m & (dy >= top * 0.45) & (dy <= bot * 0.4) & (lit > max(need, 0.62)) & (tri > 0.35)

        height = head.chin - head.crown + 1
        m, core = sheen(head.crown + band * height + sag * ((xs - head.cx) / 30.0) ** 2, thick, 0.2)
        tone[m] = HL; tone[core] = CORE
        if low_band is not None:
            m, _ = sheen(low_band + 0 * xs, thick * 0.6, 0.62)
            tone[m & (self.kind == 3) & (self.wpx >= 6)] = HL
        for _ in range(2):                                   # no specks: a lone shadow or sheen pixel returns to its neighbours' tone
            for tv in (SH, HL, CORE):
                mm = tone == tv
                nb = np.zeros((H, W), int)
                for dy_ in (-1, 0, 1):
                    for dx_ in (-1, 0, 1):
                        if dy_ or dx_:
                            nb[max(dy_, 0):H + min(dy_, 0), max(dx_, 0):W + min(dx_, 0)] += mm[max(-dy_, 0):H + min(-dy_, 0), max(-dx_, 0):W + min(-dx_, 0)]
                tone[mm & (nb == 0)] = BASE if tv != CORE else HL
        self.tone = tone
        return tone


# Fringe styles: each lock is (root dx, tip dx, tip dy, width, peak, blunt). dx is from the face axis in
# units of the head's half-width; tip dy is in px from the top of the eyes (negative = above them).
FRINGE = {
    "swept": [(-0.40, -1.17, 3, 10, .6, .62), (0.09, 1.17, 3, 11, .6, .62), (-0.30, -0.96, 1, 12, .6, .6), (0.0, 0.91, -1, 12, .6, .6),
              (-0.26, -0.61, 2, 5, .5, 1.1), (-0.17, -0.52, 0, 9, .58, .65), (-0.09, 0.43, 1, 5, .5, 1.1), (-0.13, 0.26, -2, 10, .58, .65)],
    "straight": [(-0.42, -1.05, 2, 8, .7, .3), (0.42, 1.05, 2, 8, .7, .3), (-0.34, -0.82, -3, 9, .75, .25), (0.34, 0.82, -3, 9, .75, .25),
                 (-0.26, -0.55, -3, 9, .75, .25), (0.26, 0.57, -4, 9, .75, .25), (-0.12, -0.27, -4, 9, .75, .25), (0.14, 0.30, -3, 9, .75, .25),
                 (0.0, 0.02, -3, 9, .75, .25)],
    "curtain": [(-0.10, -1.12, 7, 11, .6, .62), (0.10, 1.12, 7, 11, .6, .62), (-0.08, -0.86, 0, 11, .6, .6), (0.08, 0.86, 0, 11, .6, .6),
                (-0.05, -0.52, -7, 8, .55, .7), (0.05, 0.55, -8, 8, .55, .7)],
}


def fringe_locks(hair, head, style="swept", part_dy=6):
    """Add a fringe from FRINGE (or pass your own table as `style`). Each lock leaves the root row
    sideways first and then falls, so it sweeps away from the parting. Returns (lock ids, mask)."""
    table = FRINGE[style] if isinstance(style, str) else style
    y0 = head.crown + part_dy
    ids, mask = [], np.zeros((hair.H, hair.W), bool)
    for rdx, tdx, tdy, w, pk, bl in table:
        rx, tx, ty = head.cx + rdx * head.cut, head.cx + tdx * head.cut, head.eye_top + tdy
        pts = [(rx + (tx - rx) * (1 - (1 - t) ** 1.6), y0 + (ty - y0) * t) for t in (0, 0.35, 0.7, 1.0)]
        k, m = hair.add_lock(pts, w, peak=pk, blunt=bl)
        ids.append(k); mask |= m
    return ids, mask


def long_hair(head, fringe="swept", light="left"):
    """A worked style: long hair past the shoulders with a fringe, every point placed from the
    head's landmarks so the hair follows the face. Returns (hair, front): `front` is the mask of
    cap, side locks and fringe (what lies over the face); hair.tone holds the tones.
    Read this function before writing a style of your own: it is the pattern to follow."""
    H, W, cx, hw = head.H, head.W, head.cx, head.cut
    crown, chin, et = head.crown, head.chin, head.eye_top
    ec = (head.eye_top + head.eye_bottom) / 2
    L = lambda dx, y: (cx - dx, y)                         # a point dx px left of the axis
    R = lambda dx, y: (cx + dx, y)
    hair = Hair(H, W)
    # back mass: 7-8 px beyond the cheek, ending above the shoulders' outer edge; the two sides differ a little
    hair.add_back(shape(H, W, [(cx, crown), L(12, crown + 1), L(hw - 2, crown + 6), L(hw + 5, crown + 17), L(hw + 7, ec), L(hw + 8, chin - 10),
                               L(hw + 5, chin + 3), L(hw - 5, chin + 8), R(hw - 5, chin + 9), R(hw + 6, chin + 3), R(hw + 9, chin - 11),
                               R(hw + 7, ec), R(hw + 5, crown + 17), R(hw - 3, crown + 5), R(12, crown + 0.5)]))
    ends = [([L(hw + 6, chin - 20), L(hw + 11, chin + 1), L(hw + 15, chin + 16)], 9), ([L(hw + 4, chin - 9), L(hw + 8, chin + 10), L(hw + 7, chin + 26)], 8),
            ([L(hw - 2, chin - 3), L(hw, chin + 10), L(hw - 4, chin + 20)], 7),
            ([R(hw + 7, chin - 19), R(hw + 12, chin), R(hw + 17, chin + 12)], 9), ([R(hw + 4, chin - 8), R(hw + 9, chin + 11), R(hw + 6, chin + 24)], 8),
            ([R(hw - 2, chin - 2), R(hw + 1, chin + 11), R(hw - 4, chin + 18)], 7)]
    for pts, w in ends:
        hair.add_lock(pts, w, root=0.8, peak=0.35, behind=True)
    # cap: the hair's thickness over the skull, a parting left of the centre, more volume on its far side
    ys = np.arange(H)[:, None]
    cap = grow(head.head, head.skull_top - crown) & (ys <= et - 14) & (ys >= crown)
    cap |= shape(H, W, [R(-5, crown + 2), R(3, crown - 1), R(14, crown + 1), R(hw, crown + 8), R(7, crown + 8)])
    cap &= ~shape(H, W, [L(6, crown - 2), L(3.5, crown + 3), L(1.5, crown - 2)])
    hair.add_cap(cap, (cx - 4.5, crown + 5.0), sectors=[-38, 8, 34, 57, 78, 97, 118, 143, 170, 205])
    for pts, w in (([L(hw + 1, et - 17), L(hw + 4, ec), L(hw + 3, chin - 2), L(hw + 6, chin + 15)], 9),      # over each shoulder
                   ([R(hw + 1, et - 17), R(hw + 5, ec + 1), R(hw + 3, chin - 1), R(hw + 7, chin + 13)], 9),
                   ([L(hw - 1, et - 12), L(hw, ec + 2), L(hw - 3, chin - 12)], 6),                            # framing each cheek
                   ([R(hw - 1, et - 12), R(hw + 1, ec + 1), R(hw - 3, chin - 13)], 6)):
        hair.add_lock(pts, w)
    fringe_locks(hair, head, fringe)
    hair.shade(head, light=light, offsets=dict(zip(hair._order, [0, 0, 0, 0, 1, -1, 2, -2, 0, 1, 0, -1, 1, -1])), low_band=ec + 12)
    return hair, hair.front


def bob_hair(head, fringe="straight", light="left"):
    """A second worked style: a bob that ends at the jaw and turns in under it. Same pattern as
    long_hair: back mass, its ends (`behind=True`), the cap, side locks, a fringe, then shade.
    Returns (hair, front)."""
    H, W, cx, hw = head.H, head.W, head.cx, head.cut
    crown, chin, et = head.crown, head.chin, head.eye_top
    ec = (head.eye_top + head.eye_bottom) / 2
    L = lambda dx, y: (cx - dx, y)
    R = lambda dx, y: (cx + dx, y)
    hair = Hair(H, W)
    hair.add_back(shape(H, W, [(cx, crown), L(12, crown + 1), L(hw - 2, crown + 6), L(hw + 6, crown + 17), L(hw + 9, ec + 2), L(hw + 9, chin - 13),
                               L(hw + 3, chin - 1), L(hw - 7, chin + 3), R(hw - 7, chin + 3), R(hw + 4, chin - 1), R(hw + 10, chin - 14),
                               R(hw + 9, ec + 2), R(hw + 6, crown + 17), R(hw - 3, crown + 5), R(12, crown + 0.5)]))
    for pts, w in (([L(hw + 8, chin - 24), L(hw + 9, chin - 9), L(hw + 2, chin + 3)], 9), ([L(hw + 2, chin - 15), L(hw + 3, chin - 4), L(hw - 4, chin + 4)], 8),
                   ([R(hw + 9, chin - 23), R(hw + 10, chin - 9), R(hw + 3, chin + 2)], 9), ([R(hw + 2, chin - 14), R(hw + 4, chin - 4), R(hw - 3, chin + 5)], 8)):
        hair.add_lock(pts, w, root=0.8, peak=0.45, blunt=0.55, behind=True)
    ys = np.arange(H)[:, None]
    cap = grow(head.head, head.skull_top - crown) & (ys <= et - 14) & (ys >= crown)
    cap |= shape(H, W, [R(-5, crown + 2), R(3, crown - 1), R(14, crown + 1), R(hw, crown + 8), R(7, crown + 8)])
    cap &= ~shape(H, W, [L(6, crown - 2), L(3.5, crown + 3), L(1.5, crown - 2)])
    hair.add_cap(cap, (cx - 4.5, crown + 5.0), sectors=[-38, 8, 34, 57, 78, 97, 118, 143, 170, 205])
    for pts, w, bl in (([L(hw + 1, et - 17), L(hw + 5, ec), L(hw + 5, chin - 13), L(hw - 1, chin - 3)], 10, 0.55),      # each side turns in at the jaw
                       ([R(hw + 1, et - 17), R(hw + 6, ec + 1), R(hw + 5, chin - 12), R(hw, chin - 2)], 10, 0.55),
                       ([L(hw - 1, et - 12), L(hw, ec + 2), L(hw - 3, chin - 15)], 6, 0.85),                            # a wisp on each cheek
                       ([R(hw - 1, et - 12), R(hw + 1, ec + 1), R(hw - 3, chin - 16)], 6, 0.85)):
        hair.add_lock(pts, w, peak=0.55, blunt=bl)
    fringe_locks(hair, head, fringe)
    hair.shade(head, light=light)
    return hair, hair.front

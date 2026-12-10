"""stroke-organic and stamp-cluster: organic forms that do not look tool-made.

    m = stroke(H, W, [(10, 60), (14, 40), (22, 20)], w0=5, w1=1.5, jitter=0.8, seed=3)  # a trunk
    (stroke and branch run on brush.py; for pressure, tips, modes and height use the brush)
    m = blob(H, W, cx, cy, r=12, wobble=0.25, lobes=5, seed=1)                        # a bush, a slime
    canopy = lobes(H, W, cx, cy, r=18, n=5, seed=2)                                    # 3-5 lobes
    for x, y, s in scatter(mask, spacing=6, seed=4): ...                               # varied repeats

Rules (library `form/`, `silhouette/`): no constant widths, no perfect ellipses, no identical
repeats; every repeated stamp varies in size, shape and value.
"""
import numpy as np
from .noise import poisson


def _resample(pts, step=0.5):
    from .brush import resample
    return resample(pts, step)


def stroke(H, W, pts, w0=3.0, w1=1.0, jitter=0.6, width_noise=0.25, seed=0, m=None, smooth=True):
    """A stroke along a polyline: the path is displaced sideways by smooth noise, the width tapers
    from w0 to w1 with noise. Returns a boolean mask. A thin wrapper over brush.stroke with a
    round tip; use the brush directly for pressure curves, other tips, modes and height."""
    from .brush import Brush, stroke as brush_stroke, resample
    m = np.zeros((H, W), bool) if m is None else m
    if len(resample(pts, 0.5)[0]) < 2:
        return m
    b = Brush("round", size=w0, size_end=w1, jitter=jitter, width_noise=width_noise, seed=seed, spacing=0.5)
    brush_stroke(m, pts, b, True)
    return m


def branch(H, W, base, angle, length, w0, seed=0, depth=3, spread=28, decay=0.68, m=None, jitter=0.6,
           segments=4, tips=None, leader=False, droop=0.0, wdecay=None, brush=None, wander=9.0, _level=0):
    """Recursive branching (trees, roots, coral). angle in degrees, 0 = up, positive = right.
    Returns the mask; tip points are appended to `tips` if given (to hang foliage).

    Tree types come from per-level rules, not from a different function:
      oak (default): 2-3 children spread around the parent's angle, length x decay per level;
      pine: leader=True keeps one child on the parent's line (the trunk goes on) and throws the
        others out wide and short, wdecay=0.8 keeps the trunk thick;
      willow: droop=30 bends segments toward the ground, more at each level (the trunk stays up);
      wander: degrees of random turn per segment (pine leaders: ~3).
    `brush` replaces the round stroke (e.g. Brush("line") for 1-px twigs at native size)."""
    rng = np.random.default_rng(seed)
    m = np.zeros((H, W), bool) if m is None else m
    pts = [base]
    a = np.radians(angle)
    x, y = base
    for i in range(segments):
        a += np.radians(rng.normal(0, wander if not (leader and _level == 0) else min(wander, 3.0)))
        if droop and _level:
            a = (a + np.pi) % (2 * np.pi) - np.pi
            down = np.pi if a >= 0 else -np.pi
            a += np.radians(droop) * _level / segments * np.sign(down - a) * min(1.0, abs(down - a))
        x, y = x + np.sin(a) * length / segments, y - np.cos(a) * length / segments
        pts.append((x, y))
    w1 = max(w0 * (decay if wdecay is None else wdecay), 1.0)
    if brush is None:
        stroke(H, W, pts, w0, w1, jitter=jitter, seed=seed, m=m)
    else:
        from .brush import stroke as brush_stroke
        brush_stroke(m, pts, brush, True)
    if depth > 0 and length * decay >= 2:
        k = rng.integers(2, 4)
        if leader:
            k = 3                                   # the leader and one branch to each side
        for j in range(k):
            if leader and j == 0:
                da = rng.normal(0, 4)
                ln = length * rng.uniform(0.8, 0.9)
            elif leader:
                side = 1 if j % 2 else -1
                da = side * rng.uniform(55, 80)
                ln = length * rng.uniform(decay - 0.25, decay - 0.1)
            else:
                da = rng.uniform(-spread, spread) + (spread * (j - (k - 1) / 2))
                ln = length * rng.uniform(decay - 0.1, decay + 0.08)
            branch(H, W, (x, y), np.degrees(a) + da, ln, w1 if not (leader and j) else max(w1 * 0.6, 1.0),
                   seed + 17 * (j + 1), depth - 1, spread, decay, m, jitter, segments, tips,
                   leader, droop, wdecay, brush, wander, _level + (0 if (leader and j == 0) else 1))
    elif tips is not None:
        tips.append((x, y))
    return m


def blob(H, W, cx, cy, r, wobble=0.2, lobes=5, seed=0, squash=1.0, flat_bottom=False):
    """A closed organic form: radius varies with angle by a few random harmonics (no ellipse).
    For forms that are legitimately round (bushes, slimes, a lump of a cloud). Not for rocks: a
    rock is planes, so build it from a polygon or a noise.warp threshold cut into faces by
    fields.voronoi + fields.facet_normals; a blob rock reads as a tool-made form."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H, 0:W] + 0.5
    dx, dy = xx - cx, (yy - cy) / squash
    th = np.arctan2(dy, dx)
    rr = np.ones_like(th)
    for k in range(2, lobes + 3):
        rr += wobble / (k - 1) * rng.uniform(0.3, 1.0) * np.sin(k * th + rng.uniform(0, 2 * np.pi))
    mask = np.hypot(dx, dy) <= r * rr
    if flat_bottom:
        mask &= yy <= cy + r * 0.5 * squash
    return mask


def lobes(H, W, cx, cy, r, n=5, seed=0, spread=0.7, wobble=0.25):
    """A canopy or cloud: n blobs of varied radius clustered around a centre, top-heavy.
    Returns (mask, list of (x, y, r) per lobe) so each lobe can be shaded as its own mass."""
    rng = np.random.default_rng(seed)
    m = np.zeros((H, W), bool)
    parts = []
    for i in range(n):
        a = rng.uniform(0, 2 * np.pi)
        d = r * spread * np.sqrt(rng.random())
        x, y = cx + np.cos(a) * d * 1.2, cy + np.sin(a) * d * 0.7 - r * 0.1
        rr = r * rng.uniform(0.45, 0.75)
        b = blob(H, W, x, y, rr, wobble=wobble, seed=seed + 31 * i)
        m |= b
        parts.append((x, y, rr))
    parts.sort(key=lambda p: p[1])      # back (higher) lobes first
    return m, parts


def tuft(rng, h=5, blades=3, lean=0.0):
    """A small grass or leaf tuft as a mask (h tall); blades lean and differ in height."""
    w = h + 2
    m = np.zeros((h, w), bool)
    for b in range(blades):
        bh = int(max(2, h - rng.integers(0, max(h // 2, 1) + 1)))
        x0 = w // 2 + int(round((b - (blades - 1) / 2) * 1.2))
        l = lean + rng.uniform(-0.6, 0.6)
        for i in range(bh):
            x = int(round(x0 + l * i * 0.5))
            if 0 <= x < w:
                m[h - 1 - i, x] = True
    return m


def scatter(mask, spacing=6, seed=0, scale=(0.7, 1.3)):
    """Blue-noise placements inside a mask with a per-item scale; yields (x, y, s)."""
    rng = np.random.default_rng(seed + 999)
    pts = poisson(mask.shape, spacing, seed=seed, mask=mask)
    for x, y in pts:
        yield int(x), int(y), float(rng.uniform(*scale))


def perturb(mask, amp=1.5, scale=6, seed=0):
    """Displace a mask's boundary by smooth noise (turns a tool-made edge organic)."""
    from .noise import value_noise
    H, W = mask.shape
    dx = (value_noise((H, W), scale, seed) - 0.5) * 2 * amp
    dy = (value_noise((H, W), scale, seed + 1) - 0.5) * 2 * amp
    yy, xx = np.mgrid[0:H, 0:W]
    sy = np.clip(np.round(yy + dy).astype(int), 0, H - 1)
    sx = np.clip(np.round(xx + dx).astype(int), 0, W - 1)
    return mask[sy, sx]

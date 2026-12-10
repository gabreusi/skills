"""Gestures: motions described in a few numbers, returned as polylines for brush.stroke. The agent
says "a flick leaning left from here" instead of listing coordinates; a seed varies each repeat
within bounds so ten flicks are ten different blades (library `form/no-cloned-wedge-blades`).

    arc((10, 50), (40, 20), bend=0.25)                 # a bent stroke; bend < 0 bends the other way
    flick((x, 60), angle=-8, length=7, seed=k)         # a blade, tuft leaf or twig (0 = up)
    strand((20, 10), flow_field, length=24, curl=0.4, seed=3)   # a hair lock, a vine
    scribble(mask, direction=20, density=0.35, seed=1)          # list of polylines filling a mass
    contour(mask, inset=1, side=(-1, -1))              # list of polylines inside the lit edge
    walk((0, 30), (63, 26), turn_every=4, wander=0.5, seed=2)   # a terrain top, a root
    follow(field, (5, 40), length=30)                  # fields.flow -> a path along it

All return (N, 2) float arrays of x, y (scribble and contour: lists of them). Angles in degrees,
0 = up, positive = clockwise (right), as organic.branch.
"""
import numpy as np
from .noise import noise1d


def _dir(angle):
    a = np.radians(angle)
    return np.array([np.sin(a), -np.cos(a)])


def arc(a, b, bend=0.0, n=None):
    """A quadratic curve from a to b; its middle is pushed sideways by bend x length (right of the
    a->b direction for bend > 0)."""
    a, b = np.asarray(a, np.float64), np.asarray(b, np.float64)
    d = b - a
    L = np.hypot(*d)
    n = n or max(3, int(L) + 1)
    nrm = np.array([-d[1], d[0]]) / max(L, 1e-9)
    c = (a + b) / 2 - nrm * bend * L
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * a + 2 * (1 - t) * t * c + t * t * b


def flick(base, angle=0.0, length=6.0, seed=0, lean=12.0, vary=0.35, curve=0.35, n=None):
    """A short curved stroke from `base` (the root) outward: grass blades, tuft leaves, twigs,
    fur tips. With a seed it varies length (+-vary), lean (+-lean degrees) and the curl of its
    end (up to curve x length), so repeats differ."""
    rng = np.random.default_rng(seed)
    L = max(1.0, length * (1 + rng.uniform(-vary, vary)))
    ang = angle + rng.uniform(-lean, lean)
    bend = rng.uniform(0.3, 1.0) * curve * rng.choice([-1, 1])
    n = n or max(3, int(L * 2))
    t = np.linspace(0, 1, n)
    a0 = np.radians(ang)
    a = a0 + np.radians(bend * 90) * t ** 1.6          # the tip curls more than the root
    step = L / (n - 1)
    d = np.stack([np.sin(a), -np.cos(a)], -1) * step
    pts = np.vstack([[0, 0], np.cumsum(d[:-1], 0)]) + np.asarray(base, np.float64)
    return pts


def strand(root, flow=0.0, length=16.0, curl=0.3, seed=0, step=1.0):
    """A strand from `root` along a flow: an angle in degrees, or a (H, W, 2) field from
    fields.flow. `curl` adds a smooth turning that grows toward the end (hair locks curl at the
    tips, vines spiral)."""
    rng = np.random.default_rng(seed)
    n = max(2, int(length / step))
    turn = (noise1d(n + 1, scale=max(3, n // 3), seed=seed) - 0.5) * 2
    sign = rng.choice([-1, 1])
    x, y = map(float, root)
    pts = [(x, y)]
    heading = None
    for i in range(n):
        if isinstance(flow, np.ndarray):
            from .fields import _bilinear
            H, W = flow.shape[:2]
            v = _bilinear(flow, min(max(x, 0), W - 1e-3), min(max(y, 0), H - 1e-3))
            base = np.degrees(np.arctan2(v[0], -v[1]))
        else:
            base = float(flow)
        t = i / n
        ang = base + (turn[i] * 25 + sign * 120 * t ** 2) * curl
        if heading is not None:                          # smooth the heading (no kinks)
            diff = (ang - heading + 180) % 360 - 180
            ang = heading + diff * 0.5
        heading = ang
        d = _dir(ang) * step
        x, y = x + d[0], y + d[1]
        pts.append((x, y))
    return np.asarray(pts)


def scribble(mask, direction=0.0, density=0.4, seed=0, wobble=0.6):
    """Hatching runs that fill a mass: parallel back-and-forth lines across `mask` at `direction`
    degrees (0 = horizontal), 1/density pixels apart, each wobbling by smooth noise. Returns a
    list of polylines, one per run inside the mask (paint them with a cluster or flat tip)."""
    m = np.asarray(mask, bool)
    H, W = m.shape
    ys, xs = np.nonzero(m)
    if not len(xs):
        return []
    rng = np.random.default_rng(seed)
    a = np.radians(direction)
    u = np.array([np.cos(a), np.sin(a)])             # along the run
    v = np.array([-u[1], u[0]])                      # across runs
    P = np.stack([xs + 0.5, ys + 0.5], -1)
    pu, pv = P @ u, P @ v
    gap = max(1.0, 1.0 / max(density, 1e-3))
    out = []
    k = 0
    for off in np.arange(pv.min() + gap * rng.uniform(0.2, 0.8), pv.max(), gap):
        s = np.arange(pu.min() - 1, pu.max() + 1, 0.5)
        if not len(s):
            continue
        wob = (noise1d(len(s), scale=max(4, len(s) // 4), seed=seed + 31 * k) - 0.5) * 2 * wobble
        pts = s[:, None] * u + (off + wob)[:, None] * v
        if k % 2:
            pts = pts[::-1]
        k += 1
        ix, iy = np.floor(pts[:, 0]).astype(int), np.floor(pts[:, 1]).astype(int)
        inside = (ix >= 0) & (ix < W) & (iy >= 0) & (iy < H)
        inside[inside] = m[iy[inside], ix[inside]]
        out += [pts[a:b] for a, b in _runs(inside) if b - a >= 3]
    return out


def _runs(flags):
    out, start = [], None
    for i, f in enumerate(flags):
        if f and start is None:
            start = i
        elif not f and start is not None:
            out.append((start, i))
            start = None
    if start is not None:
        out.append((start, len(flags)))
    return out


def contour(mask, inset=1.0, side=(-1.0, -1.0), span=70.0):
    """The silhouette followed inside at `inset` pixels, kept only on `side` (a direction (x, y),
    y down: (-1, -1) = upper left, the side facing a top-left key): the crescent of a cloud lobe,
    the lit rim of a lump, a shadow edge on the far side. `span` (degrees) is how far around
    from `side` the run reaches. Returns a list of polylines."""
    from .morph import distance
    from .fields import _chain, _segments
    m = np.asarray(mask, bool)
    if not m.any():
        return []
    d = distance(np.pad(m, 1))[1:-1, 1:-1]
    ys, xs = np.nonzero(m)
    c = np.array([xs.mean() + 0.5, ys.mean() + 0.5])
    s = np.asarray(side, np.float64)
    s = s / max(np.linalg.norm(s), 1e-9)
    cos = np.cos(np.radians(span))
    out = []
    for poly in _chain(_segments(d, float(inset) + 0.5)):
        r = poly - c
        rn = r / np.maximum(np.linalg.norm(r, axis=1, keepdims=True), 1e-9)
        keep = rn @ s >= cos
        out += [poly[a:b] for a, b in _runs(keep) if b - a >= 2]
    return out


def walk(start, target, turn_every=4, wander=0.5, seed=0, step=1.0, max_steps=None):
    """A random walk biased toward a target: straight runs of about `turn_every` steps, then a turn
    of up to wander x 90 degrees off the bearing to the target (the terrain top or root sketched in
    methods/stroke-organic.md). Ends at the target."""
    rng = np.random.default_rng(seed)
    p = np.asarray(start, np.float64)
    goal = np.asarray(target, np.float64)
    pts = [p.copy()]
    total = np.hypot(*(goal - p))
    max_steps = max_steps or int(total / step * 3) + 10
    heading = None
    run = 0
    for _ in range(max_steps):
        to = goal - p
        dist = np.hypot(*to)
        if dist <= 2.5 * step:                        # close: finish straight, no overshoot
            break
        bearing = np.degrees(np.arctan2(to[0], -to[1]))
        if heading is None or run <= 0:
            heading = bearing + rng.uniform(-1, 1) * wander * 90
            run = max(1, int(round(turn_every * rng.uniform(0.5, 1.5))))
        diff = (bearing - heading + 180) % 360 - 180
        if abs(diff) > 80:                            # never walk away from the goal
            heading = bearing - np.sign(diff) * 80
        p = p + _dir(heading) * step
        pts.append(p.copy())
        run -= 1
    pts.append(goal)
    return np.asarray(pts)


def follow(field, start, length=20.0, step=1.0, sign=1.0):
    """A path along a flow field (fields.flow) for `length` pixels."""
    from .fields import trace
    return trace(field, start, steps=max(1, int(length / step)), step_len=step, sign=sign)

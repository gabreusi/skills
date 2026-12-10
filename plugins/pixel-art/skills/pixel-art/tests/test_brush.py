"""Phase 2: the brush engine (pixkit/brush.py) and gestures (pixkit/gesture.py)."""
import numpy as np
from PIL import Image

import selfcheck
from pixkit import gesture, organic, raster, fields, Piece, Roles
from pixkit.brush import Brush, stroke, despeckle
from pixkit.detect import Context, double


def test_stroke_is_seeded():
    path = gesture.arc((4, 40), (40, 6), bend=0.3)
    outs = []
    for seed in (3, 3, 4):
        b = np.zeros((48, 48), np.int32)
        stroke(b, path, Brush("round", size=6, pressure="taper", jitter=0.5, width_noise=0.3, seed=seed), 2)
        outs.append(b)
    assert np.array_equal(outs[0], outs[1]) and not np.array_equal(outs[0], outs[2])
    c = [np.zeros((48, 48), np.int32) for _ in range(2)]
    for b in c:
        stroke(b, path, Brush("cluster", size=3, scatter=0.4, seed=9), 5)
    assert np.array_equal(*c)


def test_lock_paints_only_inside_existing_content():
    b = np.zeros((48, 48), np.int32)
    m = organic.blob(48, 48, 24, 24, 15, seed=1)
    b[m] = 3
    for tip in ("round", "flat", "cluster", "line"):
        t = b.copy()
        for pl in gesture.scribble(np.ones((48, 48), bool), 30, 0.3, seed=2):
            stroke(t, pl, Brush(tip, size=4, seed=1), 7, mode="lock")
        assert (t[~m] == 0).all()
        assert (t[m] == 7).any()


def test_over_touches_only_that_role():
    b = np.zeros((40, 40), np.int32)
    b[:, :20] = 2
    b[:, 20:] = 4
    for tip in ("round", "cluster", "line"):
        t = b.copy()
        stroke(t, [(2, 20), (38, 20)], Brush(tip, size=6, seed=2), 9, mode="over", over=4)
        changed = t != b
        assert changed.any()
        assert (b[changed] == 4).all()


def test_cluster_tip_leaves_no_isolated_pixels():
    for seed in range(6):
        b = np.zeros((48, 48), np.int32)
        m = organic.blob(48, 48, 24, 24, 18, seed=seed)
        b[m] = 2
        for k, pl in enumerate(gesture.scribble(m, 15 * seed, 0.35, seed=seed)):
            stroke(b, pl, Brush("cluster", size=3, scatter=0.3, seed=seed * 100 + k), 3 + k % 2, mode="lock")
        despeckle(b)
        assert raster.isolated_count(b) == 0


def _rgba(buf, pal):
    a = np.zeros(buf.shape + (4,), np.uint8)
    for v, c in pal.items():
        a[buf == v] = (*c, 255)
    return a


def test_line_tip_is_clean_and_passes_stray_as_lines(tmp_path):
    pal = {1: (40, 70, 30), 2: (90, 140, 60), 3: (170, 210, 110)}
    b = np.zeros((40, 64), np.int32)
    rng = np.random.default_rng(1)
    strokes = [(gesture.flick((x, 38), rng.uniform(-25, 25), 9, seed=k), Brush("line", pressure="rise"), [1, 2, 3])
               for k, x in enumerate(np.sort(rng.uniform(3, 60, 12)))]
    strokes += [(gesture.walk((0, 4 + 7 * k), (63, 3 + 7 * k), 5, 0.6, seed=k), Brush("line"), 2) for k in range(4)]
    strokes += [(gesture.strand((20 + 6 * k, 30), -15 + 8 * k, 20, curl=0.6, seed=k), Brush("line"), 2) for k in range(4)]
    for path, brush, val in strokes:
        alone = np.zeros_like(b)
        stroke(alone, path, brush, val)
        assert double(Context(_rgba(alone, pal))) == []        # no doubled L-corner in one stroke
        stroke(b, path, brush, val)
    rgba = _rgba(b, pal)
    # every painted pixel has an 8-neighbour painted (8-connected strokes)
    m = b > 0
    from pixkit.morph import shift, N8
    nb = np.zeros_like(m)
    for dy, dx in N8:
        nb |= shift(m, dy, dx, False)
    assert not (m & ~nb).any()
    Image.fromarray(rgba).save(tmp_path / "g.png")
    hexes = ['"#%02x%02x%02x"' % c for c in pal.values()]
    (tmp_path / "ad.md").write_text("```selfcheck\nnames: {grass: [" + ", ".join(hexes) + "]}\n"
                                    "stray: {lines: [grass]}\n```\n")
    _, flags = selfcheck.run(tmp_path / "g.png", selfcheck.read_rules(tmp_path / "ad.md"))
    assert flags["stray"] == []


def test_line_pressure_picks_ramp_steps():
    b = np.zeros((20, 20), np.int32)
    stroke(b, [(10, 19), (10, 1)], Brush("line", pressure="rise"), [1, 2, 3])
    col = b[:, 10]
    assert col[18] == 1 and col[2] == 3


def test_ten_flicks_are_ten_shapes():
    shapes = set()
    for seed in range(10):
        b = np.zeros((32, 32), bool)
        stroke(b, gesture.flick((16, 30), 0, 10, seed=seed), Brush("line"), True)
        ys, xs = np.nonzero(b)
        base = (xs[ys.argmax()], ys.max())                # align on the root
        shapes.add(tuple(sorted(zip((xs - base[0]).tolist(), (ys - base[1]).tolist()))))
    assert len(shapes) == 10


def test_contour_keeps_the_requested_side():
    m = organic.blob(48, 48, 24, 24, 16, seed=3)
    ys, xs = np.nonzero(m)
    c = np.array([xs.mean() + 0.5, ys.mean() + 0.5])
    for side in [(-1, -1), (1, 0), (0, 1)]:
        b = np.zeros((48, 48), np.int32)
        for pl in gesture.contour(m, 1, side, span=60):
            stroke(b, pl, Brush("line"), 1)
        py, px = np.nonzero(b)
        assert len(px)
        assert (((np.stack([px + 0.5, py + 0.5], -1) - c) @ np.asarray(side, float)) > 0).all()


def test_walk_reaches_target_and_follow_follows():
    p = gesture.walk((0, 20), (60, 12), turn_every=4, wander=0.7, seed=3)
    assert np.allclose(p[-1], (60, 12))
    f = fields.flow((40, 40), 12, seed=1)
    q = gesture.follow(f, (20, 20), length=15)
    assert len(q) > 5


def test_height_dome_max_does_not_pile_up():
    h = np.zeros((40, 40))
    stroke(h, [(10, 20), (30, 20)], Brush("round", size=10), 4.0, op="max", profile="dome")
    assert 3.9 < h.max() <= 4.0 + 1e-9
    h2 = h.copy()
    stroke(h2, [(20, 20)], Brush("round", size=10), 2.0, op="add")
    assert h2.max() > h.max()


def test_layer_stroke_resolves_role_names():
    r = Roles()
    r.ramp("grass", L=[0.3, 0.5, 0.7], hue=130, chroma=0.1)
    p = Piece(24, 24, r)
    L = p.layer("g")
    L.stroke([(12, 23), (12, 4)], Brush("line", pressure="rise"), ["grass.0", "grass.1", "grass.2"])
    assert set(np.unique(L.buf)) == {0, *r.ramps["grass"]}
    before = L.buf.copy()
    changed = L.stroke([(0, 8), (23, 8)], Brush("round", size=5), "grass.0", over="grass.1")
    assert changed.any() and (before[changed] == r.id("grass.1")).all()
    assert (L.buf[changed] == r.id("grass.0")).all() and (L.buf[~changed] == before[~changed]).all()

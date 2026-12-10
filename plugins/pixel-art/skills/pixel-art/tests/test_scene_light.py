"""Phase 4: scene-wide light effects (cast shadow between layers, occlusion, bounce, point lights)."""
import numpy as np

from pixkit import Piece, Roles, organic, shade, raster
from pixkit.lighting import Light, Point, cast_shadow, occlusion, unit


def test_point_reserve_keeps_three_step_ramps_usable():
    r = Roles()
    r.ramp("leaf", L=[0.3, 0.5, 0.7], hue=130, chroma=0.1)
    N = 40
    p = Piece(N, N, r)
    p.light = Light(key=((-1, -1, 1.2), None, 0.85), points=[Point(x=30, y=30, radius=10)])
    m = organic.blob(N, N, 20, 20, 15, wobble=0.0, seed=1)
    p.layer("l", lit=True).fill_lit(m, "leaf", height=shade.height_dome(m, profile="round"))
    comp, _ = p.compose()
    assert len(np.unique(comp[m])) >= 2


def _roles():
    r = Roles()
    r.ramp("ground", L=[0.18, 0.3, 0.42, 0.55, 0.68], hue=120, chroma=0.08)
    r.ramp("rock", L=[0.2, 0.32, 0.45, 0.58, 0.72], hue=260, chroma=0.03)
    r.variant("rock", "ground", hue=120, chroma=0.05)
    return r


def _scene(light, W=64, H=48):
    r = _roles()
    p = Piece(W, H, r)
    p.light = light
    g = np.zeros((H, W), bool)
    g[30:] = True
    p.layer("ground", z=0, lit=True).fill_lit(g, "ground", normal=(0, -0.7, 0.7), height=0.0)
    rock = organic.blob(H, W, 32, 26, 8, wobble=0.05, seed=2, flat_bottom=True)
    p.layer("rock", z=1, lit=True).fill_lit(rock, "rock", height=shade.height_dome(rock, profile="round", height=8))
    return p, r, g, rock


def test_vectorised_shadow_matches_the_per_pixel_march():
    def loop(heights, mask, direction):
        h, w = heights.shape
        res = np.zeros((h, w), bool)
        lx, ly, lz = unit(direction)
        pl = max(abs(lx), abs(ly))
        sx, sy, sz = lx / pl, ly / pl, lz / pl
        for y, x in zip(*np.where(mask)):
            for step in range(1, max(w, h) * 2 + 1):
                xx, yy = int(np.floor(x + sx * step + .5)), int(np.floor(y + sy * step + .5))
                if not (0 <= xx < w and 0 <= yy < h):
                    break
                if mask[yy, xx] and heights[yy, xx] > heights[y, x] + sz * step + .05:
                    res[y, x] = True
                    break
        return res
    rng = np.random.default_rng(0)
    for _ in range(12):
        H, W = rng.integers(5, 30, 2)
        h = rng.random((H, W)) * rng.uniform(1, 10)
        m = rng.random((H, W)) > 0.3
        d = (rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(0.2, 2))
        assert np.array_equal(loop(h, m, d), cast_shadow(h, m, d))


def test_object_shadow_falls_opposite_the_key_and_only_there():
    for key in [(-1, -0.6, 0.8), (1, -0.6, 0.8)]:
        p, r, g, rock = _scene(Light(key=(key, None, 0.85)))
        p.compose()
        sh = p.lit_scene[0]["ground"]["shadow"]
        assert sh.any()
        ys, xs = np.nonzero(sh)
        rxs = np.nonzero(rock)[1]
        if key[0] < 0:                                          # key from the left
            assert xs.min() >= rxs.min() and xs.max() > rxs.max()
        else:
            assert xs.max() <= rxs.max() and xs.min() < rxs.min()
        assert not (sh & ~g).any()


def test_contact_gets_the_darkest_step_and_open_shadow_does_not():
    p, r, g, rock = _scene(Light(key=((-1, -0.6, 0.8), None, 0.85)))
    comp, _ = p.compose()
    sc = p.lit_scene[0]["ground"]
    darkest = r.ramps["ground"][0]
    assert (comp[sc["contact"]] == darkest).all()
    open_shadow = sc["shadow"] & ~sc["contact"]
    if open_shadow.any():
        assert (comp[open_shadow] != darkest).mean() > 0.5
    lit_ground = g & ~sc["shadow"]
    assert not (comp[lit_ground] == darkest).any()


def test_occlusion_is_zero_on_open_flat_ground_and_rises_in_a_crevice():
    h = np.zeros((20, 20))
    m = np.ones((20, 20), bool)
    assert np.allclose(occlusion(h, m), 0)
    h[:, 12:] = 6.0
    o = occlusion(h, m)
    assert o[10, 11] > 0.1 and o[10, 3] == 0


def test_point_light_bands_decrease_with_distance():
    r = _roles()
    N = 64
    p = Piece(N, N, r)
    p.light = Light(key=((0, 0, 1), None, 0.0), ambient=0.1,
                    points=[Point(x=32, y=32, z=6, radius=28, intensity=0.9, steps=4)])
    p.layer("floor", lit=True).fill_lit(np.ones((N, N), bool), "ground")
    comp, _ = p.compose()
    order = {rid: i for i, rid in enumerate(r.ramps["ground"])}
    for dx, dy in [(1, 0), (0, 1), (-1, 0), (1, 1)]:
        steps = [order[int(comp[32 + dy * t, 32 + dx * t])] for t in range(0, 30) if 0 <= 32 + dy * t < N and 0 <= 32 + dx * t < N]
        assert all(a >= b for a, b in zip(steps, steps[1:]))
        assert steps[0] > steps[-1]
    assert raster.isolated_count(comp) == 0


def test_bounce_never_lifts_shadow_above_the_lit_side():
    p, r, g, rock = _scene(Light(key=((-1, -0.6, 0.8), None, 0.85), bounce=0.6))
    comp, _ = p.compose()
    order = {}
    for name in ("rock", "rock@ground"):
        for i, rid in enumerate(r.ramps[name]):
            order[rid] = i
    sel = rock & np.isin(comp, list(order))
    steps = np.vectorize(order.get)(comp[sel])
    from pixkit.lighting import normals_from_height
    n = normals_from_height(shade.height_dome(rock, profile="round", height=8), inside=rock)[sel]
    cast = p.lit_scene[0]["rock"]["shadow"][sel]
    lit = ((n @ unit((-1, -0.6, 0.8))) > 0.3) & ~cast
    shadow = ((n @ unit((-1, -0.6, 0.8))) <= 0.15) | cast         # the key does not reach
    assert steps[shadow].max() <= steps[lit].min()
    assert np.isin(comp[rock], r.ramps["rock@ground"]).any()       # the ground's hue bounced in

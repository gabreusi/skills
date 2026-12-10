"""One synthetic image that must trigger and one that must not, per check.py detector."""
import numpy as np
import pytest

from pixkit.detect import Context, DETECTORS
from pixkit.color import oklch_to_srgb


def grey(L):
    return tuple(int(v) for v in np.round(oklch_to_srgb(L, 0, 0)))


def col(L, C, h):
    return tuple(int(v) for v in np.round(oklch_to_srgb(L, C, h)))


def canvas(W, H, c=None):
    a = np.zeros((H, W, 4), np.uint8)
    if c is not None:
        a[..., :3] = c
        a[..., 3] = 255
    return a


def put(a, mask, c):
    a[mask, :3] = c
    a[mask, 3] = 255


def flags(name, rgba, **kw):
    ctx = Context(rgba, **{k: v for k, v in kw.items() if k in ("kind", "figure", "ground")})
    return DETECTORS[name](ctx)


def triangle(h, w):
    m = np.zeros((h, w), bool)
    for y in range(h):
        half = int(round((y + 1) * w / (2 * h)))
        m[y, w // 2 - half:w // 2 + half] = True
    return m


def scatter_shapes(shapes):
    a = canvas(80, 40, grey(0.2))
    x = 2
    for s in shapes:
        h, w = s.shape
        sub = np.zeros((40, 80), bool)
        sub[30 - h:30, x:x + w] = s
        put(a, sub, col(0.45, 0.1, 140))
        x += w + 4
    return a


def test_repeat_triggers_on_clones():
    a = scatter_shapes([triangle(12, 10)] * 4)
    assert flags("repeat", a)


def test_repeat_quiet_on_varied_shapes():
    a = scatter_shapes([triangle(12, 10), triangle(9, 8), triangle(14, 12), triangle(7, 10)])
    assert not flags("repeat", a)


def noise_scene(W=96, H=96, seed=0):
    rng = np.random.default_rng(seed)
    pal = [grey(v) for v in (0.25, 0.35, 0.45, 0.55)]
    idx = rng.integers(0, 4, (H // 2, W // 2)).repeat(2, 0).repeat(2, 1)
    a = canvas(W, H, (0, 0, 0))
    for i, c in enumerate(pal):
        put(a, idx == i, c)
    return a


def test_void_triggers_on_empty_region():
    a = noise_scene()
    m = np.zeros((96, 96), bool); m[20:70, 20:70] = True
    put(a, m, grey(0.3))
    f = flags("void", a)
    assert f and f[0].box[0] >= 15 and f[0].box[2] <= 60


def test_void_quiet_on_even_detail():
    assert not flags("void", noise_scene())


def test_stray_triggers_on_lone_pixel():
    a = canvas(32, 32, grey(0.4))
    a[10, 12, :3] = grey(0.8)
    f = flags("stray", a)
    assert f and f[0].box[:2] == (12, 10)


def test_stray_quiet_on_cluster():
    a = canvas(32, 32, grey(0.4))
    a[10:12, 12:14, :3] = grey(0.8)
    assert not flags("stray", a)


def unlit_scene(near):
    a = canvas(96, 96, grey(0.2))
    s = np.zeros((96, 96), bool); s[4:7, 4:7] = True
    put(a, s, col(0.9, 0.12, 95))
    b = np.zeros((96, 96), bool)
    if near:
        b[8:18, 8:18] = True
    else:
        b[78:90, 78:90] = True
    put(a, b, grey(0.78))
    return a


def test_unlit_triggers_far_from_source():
    assert flags("unlit", unlit_scene(near=False), kind="scene")


def test_unlit_quiet_next_to_source():
    assert not flags("unlit", unlit_scene(near=True), kind="scene")


def pool_scene(patch_L):
    a = canvas(96, 96, grey(0.5))
    sky = np.zeros((96, 96), bool); sky[:30] = True
    put(a, sky, grey(0.15))
    s = np.zeros((96, 96), bool); s[40:44, 40:44] = True
    put(a, s, col(0.92, 0.12, 85))
    p = np.zeros((96, 96), bool); p[46:52, 36:48] = True
    put(a, p, col(patch_L, 0.09, 65))
    return a


def test_pool_triggers_when_darker_than_ground():
    assert flags("pool", pool_scene(0.40), kind="scene")


def test_pool_quiet_when_lighter():
    assert not flags("pool", pool_scene(0.66), kind="scene")


def figure_scene(fig_L):
    a = canvas(48, 48, grey(0.40))
    f = np.zeros((48, 48), bool); f[14:38, 18:28] = True
    put(a, f, col(fig_L, 0.03, 30))
    return a, f


def test_separation_triggers_when_values_merge():
    a, f = figure_scene(0.44)
    assert flags("separation", a, figure=f)


def test_separation_quiet_with_contrast():
    a, f = figure_scene(0.75)
    assert not flags("separation", a, figure=f)


def stair_shape(runs):
    H = sum(runs) + 4
    a = canvas(40, H)
    m = np.zeros((H, 40), bool)
    x, y = 30, 2
    for r in runs:
        for _ in range(r):
            m[y, x:36] = True
            y += 1
        x -= 1
    m[y:, x:36] = True
    put(a, m, grey(0.5))
    return a


def test_jaggy_triggers_on_irregular_run():
    f = flags("jaggy", stair_shape([3, 3, 3, 1, 3, 3, 3]))
    assert f


def test_jaggy_quiet_on_regular_runs():
    assert not flags("jaggy", stair_shape([3, 3, 3, 3, 3, 3, 3]))


def test_double_triggers_on_l_corners():
    a = canvas(24, 24)
    for i in range(2, 18):
        a[i, i, :3] = (20, 20, 30); a[i, i, 3] = 255
        a[i, i + 1, :3] = (20, 20, 30); a[i, i + 1, 3] = 255
    assert flags("double", a)


def test_double_quiet_on_clean_line():
    from pixkit.draw import line
    a = canvas(24, 24)
    put(a, line(24, 24, 2, 2, 20, 11), (20, 20, 30))
    assert not flags("double", a)


def test_near_dup_triggers():
    a = canvas(32, 32, (100, 120, 140))
    a[:, 16:, :3] = (101, 121, 142)
    assert flags("near-dup", a)


def test_near_dup_quiet_on_distinct():
    a = canvas(32, 32, (100, 120, 140))
    a[:, 16:, :3] = (160, 120, 90)
    assert not flags("near-dup", a)


def disc(field):
    a = canvas(48, 48)
    yy, xx = np.mgrid[0:48, 0:48] + 0.5
    m = (xx - 24) ** 2 + (yy - 24) ** 2 <= 18 ** 2
    v = field(xx, yy, m)
    for i, L in enumerate((0.3, 0.45, 0.6, 0.75)):
        put(a, m & (v == i), col(L, 0.08, 150))
    return a


def test_pillow_triggers_on_concentric_bands():
    def f(xx, yy, m):
        d = 18 - np.hypot(xx - 24, yy - 24)
        return np.clip((d / 4.6).astype(int), 0, 3)
    assert flags("pillow", disc(f))


def test_pillow_quiet_on_directional_light():
    def f(xx, yy, m):
        t = ((48 - xx) + (48 - yy)) / 96.0       # lit from the top left
        return np.clip((t * 4).astype(int), 0, 3)
    assert not flags("pillow", disc(f))

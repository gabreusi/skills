"""Phase 1: field algorithms (noise.warp, noise.ridged, fields.*) and the seed contact sheet."""
import numpy as np
import pytest
from PIL import Image

from pixkit import fields, noise, organic, imaging


def _blob(n=64, r=24, seed=1):
    return organic.blob(n, n, n / 2, n / 2, r, seed=seed)


def test_warp_and_ridged_are_seeded_and_bounded():
    for fn in (lambda s: noise.warp((48, 40), 12, 5, seed=s), lambda s: noise.ridged((48, 40), 16, 4, seed=s)):
        a, b, c = fn(3), fn(3), fn(4)
        assert a.shape == (48, 40)
        assert np.array_equal(a, b) and not np.array_equal(a, c)
        assert a.min() >= 0 and a.max() <= 1


def test_warp_bends_the_plain_fractal():
    plain = noise.fractal((64, 64), 16, 3, seed=2)
    bent = noise.warp((64, 64), 16, 0.0, 3, seed=2)
    assert np.allclose(plain, bent, atol=1e-9)          # no displacement = the same field
    assert not np.allclose(plain, noise.warp((64, 64), 16, 6.0, 3, seed=2))


def test_flow_is_unit_and_trace_stays_inside():
    v = fields.flow((40, 50), 12, seed=1)
    assert v.shape == (40, 50, 2)
    assert np.allclose(np.linalg.norm(v, axis=-1), 1, atol=1e-6)
    for curl in (True, False):
        f = fields.flow((40, 50), 12, seed=2, curl=curl)
        for start in [(1, 1), (25, 20), (48, 38)]:
            p = fields.trace(f, start, steps=200, step_len=1.0)
            assert (p[:, 0] >= 0).all() and (p[:, 0] < 50).all()
            assert (p[:, 1] >= 0).all() and (p[:, 1] < 40).all()
            assert np.array_equal(p, fields.trace(f, start, steps=200, step_len=1.0))


def test_voronoi_covers_the_mask_and_lloyd_evens_cells():
    m = _blob()
    c0 = fields.voronoi(m, spacing=7, relax=0, seed=1)
    c3 = fields.voronoi(m, spacing=7, relax=3, seed=1)
    for c in (c0, c3):
        assert np.array_equal(c.labels > 0, m)
        assert set(np.unique(c.labels[m])) == set(range(1, c.n + 1))
        assert not (c.borders & ~m).any()
    assert c3.areas().std() < c0.areas().std()
    assert np.array_equal(c3.labels, fields.voronoi(m, spacing=7, relax=3, seed=1).labels)
    spread = fields.voronoi(m, spacing=7, relax=2, seed=1, spread=0.8)
    assert spread.areas().std() > c3.areas().std()      # size spread on request


def test_facet_normals_one_per_cell_and_top_faces_up():
    m = _blob()
    c = fields.voronoi(m, spacing=7, relax=2, seed=1)
    nrm, per = fields.facet_normals(c.labels, seed=2, up=0.8)
    assert nrm.shape == m.shape + (3,)
    assert np.allclose(np.linalg.norm(per, axis=-1), 1)
    for i in range(1, c.n + 1):
        assert np.allclose(nrm[c.labels == i], per[i])
    ys = np.array([c.seeds[i - 1][1] for i in range(1, c.n + 1)])
    top = per[1:][ys < np.median(ys)]
    bottom = per[1:][ys >= np.median(ys)]
    assert top[:, 1].mean() < bottom[:, 1].mean()      # y down: up-facing has ny < 0


def test_pack_no_overlap_inside_mask_and_sizes_spread():
    m = organic.blob(80, 80, 40, 42, 32, squash=0.7, seed=3)
    P = fields.pack(m, seed=5)
    assert len(P) >= 6
    for i, (x, y, r) in enumerate(P):
        assert not (fields.disk(m.shape, x, y, r) & ~m).any()
        for (a, b, s) in P[i + 1:]:
            assert np.hypot(x - a, y - b) >= r + s - 1e-9
    rs = sorted(r for _, _, r in P)
    assert rs[-1] > 2 * rs[0]                          # one large, many small
    assert [p[1] for p in P] == sorted(p[1] for p in P)  # back (top) to front
    assert P == fields.pack(m, seed=5)


def test_iso_lines_are_8_connected_without_corners():
    f = noise.warp((64, 64), 16, 5, seed=4)
    lines = fields.iso(f, [0.35, 0.5, 0.65])
    assert lines
    for lv, p in lines:
        d = np.abs(np.diff(p, axis=0))
        assert (d.max(1) == 1).all()                    # consecutive pixels are 8-neighbours
        if len(p) > 2:                                  # no removable L-corner pixel
            skip = np.abs(p[2:] - p[:-2]).max(1)
            assert (skip > 1).all()


def test_erode_conserves_material_and_is_seeded():
    h = noise.ridged((72, 72), 24, 3, seed=2) * 0.6 + noise.fractal((72, 72), 24, 3, seed=2) * 0.4
    h2, info = fields.erode(h, drops=600, seed=1)
    assert info["eroded"] > 0
    assert abs(info["eroded"] - info["deposited"] - info["carried"]) < 1e-6
    assert abs((h.sum() - h2.sum()) - info["carried"]) < 1e-6
    assert np.array_equal(h2, fields.erode(h, drops=600, seed=1)[0])


def test_drainage_accumulates_downhill():
    yy, xx = np.mgrid[0:24, 0:24]
    h = (24 - yy) / 24 + 0.01 * np.abs(xx - 12)          # a slope toward the bottom, a valley in x=12
    acc, recv = fields.drainage(h)
    assert acc[-2, 12] > acc[2, 12]
    assert acc.sum() >= 24 * 24


def test_seed_sheet_labels_every_candidate():
    ims = [Image.new("RGBA", (8, 8), (i * 20, 0, 0, 255)) for i in range(12)]
    s = imaging.sheet(ims, [f"s{i}" for i in range(12)], z=4, cols=6)
    assert s.width > 6 * 32 and s.height > 2 * 32


def test_noise_accepts_float_scales():
    assert noise.value_noise((10, 12), 2.5, seed=1).shape == (10, 12)
    assert noise.warp((16, 16), 5.5, 3, seed=1).shape == (16, 16)
    assert noise.ridged((16, 16), 7.7, seed=1).shape == (16, 16)
    assert np.array_equal(noise.fractal((16, 16), 8.0, seed=2), noise.fractal((16, 16), 8, seed=2))

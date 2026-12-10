"""Phase 3: lit layers resolved by one scene light on the native grid (pixkit/lighting.py)."""
import numpy as np
import pytest

from pixkit import Piece, Roles, fields, organic, shade, raster, sdf
from pixkit.lighting import Light


def _roles():
    r = Roles()
    r.ramp("rock", L=[0.2, 0.33, 0.46, 0.6, 0.74], hue=250, chroma=0.03)
    r.variant("rock", "warm", hue_delta=40, chroma_scale=1.5)
    r.ramp("slime", L=[0.25, 0.4, 0.55, 0.7, 0.82], hue=150, chroma=0.12)
    r.ramp("sky", L=[0.85], hue=230, chroma=0.04)
    return r


def _sphere(N):
    return organic.blob(N, N, N / 2, N / 2, N * 0.4, wobble=0.0, seed=1)


def _rock(N, seed=2):
    m = organic.blob(N, N, N / 2, N * 0.55, N * 0.42, squash=0.75, wobble=0.15, seed=4)
    c = fields.voronoi(m, spacing=max(3, N / 6), relax=2, seed=seed, spread=0.5)
    nrm, _ = fields.facet_normals(c.labels, seed=seed)
    return m, c, nrm


def test_lit_layer_needs_a_light():
    p = Piece(16, 16, _roles())
    p.layer("s", lit=True).fill_lit(_sphere(16), "slime")
    with pytest.raises(ValueError, match="piece.light"):
        p.native()


def test_two_lit_layers_share_the_key():
    r = _roles()
    p = Piece(64, 32, r)
    p.light = Light(key=((1, -1, 1.0), None, 0.85))
    m = organic.blob(32, 32, 16, 16, 12, wobble=0.0, seed=1)
    for i, name in enumerate(("a", "b")):
        L = p.layer(name, lit=True, z=i)
        mm = np.zeros((32, 64), bool)
        mm[:, i * 32:(i + 1) * 32] = m
        L.fill_lit(mm, "slime", height=shade.height_dome(mm, profile="round"))
    comp, _ = p.compose()
    assert np.array_equal(comp[:, :32], comp[:, 32:])       # same light, same steps
    lit_right = comp[16, 24] > comp[16, 8]                    # a key from the right lights the right
    assert lit_right


def test_quantisation_uses_only_the_layer_ramp_and_coloured_light_switches_ramp():
    r = _roles()
    table = r.table().copy()
    N = 48
    m = _sphere(N)
    for shift, allowed in ((None, set(r.ramps["rock"])), ("warm", set(r.ramps["rock"]) | set(r.ramps["rock@warm"]))):
        p = Piece(N, N, r)
        p.light = Light(key=((-1, -1, 1.2), shift, 0.85))
        p.layer("s", lit=True).fill_lit(m, "rock.2", height=shade.height_dome(m, profile="round"))
        comp, _ = p.compose()
        used = set(np.unique(comp[m]).tolist())
        assert used <= allowed
        if shift:
            assert used & set(r.ramps["rock@warm"])               # lit pixels moved ramp
            assert used & set(r.ramps["rock"])                    # the shadow side did not
    assert np.array_equal(r.table(), table)                        # no colour value changed


@pytest.mark.parametrize("N", [32, 64, 128])
def test_terminator_pass_leaves_no_isolated_pixels(N):
    r = _roles()
    p = Piece(N, N, r)
    p.light = Light(key=((-1, -1, 1.2), "warm", 0.85), sky=(0.1, None))
    m = _sphere(N)
    p.layer("sphere", lit=True).fill_lit(m, "slime", height=shade.height_dome(m, profile="round"))
    comp, _ = p.compose()
    assert raster.isolated_count(comp) == 0
    p2 = Piece(N, N, r)
    p2.light = Light(key=((-1, -1, 1.2), "warm", 0.85), sky=(0.1, None))
    rm, c, nrm = _rock(N)
    p2.layer("rock", lit=True, shading="region").fill_lit(rm, "rock", normal=nrm, region=c.labels)
    comp2, _ = p2.compose()
    assert raster.isolated_count(comp2) == 0
    assert len(np.unique(comp2[rm])) >= 3


def test_region_shading_is_one_tone_per_face():
    r = _roles()
    N = 64
    rm, c, nrm = _rock(N)
    p = Piece(N, N, r)
    p.light = Light(key=((-1, -1, 1.2), None, 0.85))
    p.layer("rock", lit=True, shading="region").fill_lit(rm, "rock", normal=nrm, region=c.labels)
    comp, _ = p.compose()
    for i in range(1, c.n + 1):
        u, cnt = np.unique(comp[c.labels == i], return_counts=True)
        assert cnt.max() >= 0.95 * cnt.sum()          # one tone per face; a junction pixel may differ


def test_channel_reduction_keeps_the_voted_material():
    r = _roles()
    k, N = 4, 24
    p = Piece(N, N, r)
    p.light = Light(key=((-1, -1, 1.2), None, 0.85))
    L = p.layer("blob", lit=True, scale=k)
    big = organic.blob(N * k, N * k, N * k / 2, N * k / 2, N * k * 0.4, wobble=0.0, seed=1)
    left = big.copy()
    left[:, N * k // 2:] = False
    L.fill_lit(left, "rock.1", height=7.0)
    L.fill_lit(big & ~left, "slime.3", height=3.0)
    nat = p.native(search=False)[0]["blob"]
    ch = p.lit_channels[0]["blob"]
    rock = np.isin(nat, r.ramps["rock"] + r.ramps["rock@warm"])
    slime = np.isin(nat, r.ramps["slime"])
    assert rock[:, :N // 2 - 1].any() and not rock[:, N // 2 + 1:].any()
    assert slime[:, N // 2 + 1:].any() and not slime[:, :N // 2 - 1].any()
    assert np.allclose(ch["height"][rock], 7.0) and np.allclose(ch["height"][slime], 3.0)


def test_sdf_channels_feed_a_lit_layer():
    r = _roles()
    sc = sdf.Scene()
    sc.sphere((0, 8, 0), 7, "stone")
    k, N = 4, 24
    res = sc.render(W=N, H=N, k=k, view="side", anchor=(12, 20))
    ch = res.to_channels({"stone": "rock"}, r)
    assert ch["material"].shape == (N * k, N * k)
    hit = ch["material"] > 0
    assert np.allclose(np.linalg.norm(ch["normal"][hit], axis=-1), 1, atol=1e-6)
    ys, xs = np.nonzero(hit)
    top = ys.min()
    assert ch["normal"][top, xs[ys == top][0], 1] < -0.5     # the top of a sphere faces up (y down)
    p = Piece(N, N, r)
    p.light = Light(key=((-1, -1, 1.2), None, 0.85))
    p.layer("ball", lit=True, scale=k).set_channels(ch)
    comp, _ = p.compose()
    assert set(np.unique(comp[comp > 0])) <= set(r.ramps["rock"])
    assert comp[8, 8] > comp[16, 16]                          # lit at the upper left


def test_shade_mask_is_unchanged_and_round_dome_is_flat_on_top():
    m = _sphere(32)
    h = shade.height_dome(m, profile="round")
    cy, cx = 16, 16
    assert abs(h[cy, cx] - h[cy, cx + 1]) < 0.5 and h[cy, cx] > h[cy, 3]

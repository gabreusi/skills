"""Phase 5: normal-map export and relighting (pixkit/relight.py, scripts/relight.py)."""
import json

import numpy as np
import pytest
from PIL import Image

import relight as relight_cli
from pixkit import Piece, Roles, organic, shade
from pixkit import relight as rl
from pixkit.lighting import Light, normal_map


def _roles():
    r = Roles()
    r.ramp("slime", L=[0.25, 0.4, 0.55, 0.7, 0.82], hue=150, chroma=0.12)
    return r


def _ball(tmp_path, N=48):
    r = _roles()
    p = Piece(N, N, r, name="ball")
    p.light = Light(key=((-1, -1, 1.2), None, 0.85))
    m = organic.blob(N, N, N / 2, N / 2, N * 0.4, wobble=0.0, seed=1)
    p.layer("s", lit=True).fill_lit(m, "slime", height=shade.height_dome(m, profile="round"))
    man = p.export(str(tmp_path / "ball"), maps=True)
    return p, man, m


def test_flat_lit_layer_gives_a_uniform_normal_map(tmp_path):
    r = _roles()
    p = Piece(16, 16, r, name="flat")
    p.light = Light()
    p.layer("f", lit=True).fill_lit(np.ones((16, 16), bool), "slime", height=0.0)
    man = p.export(str(tmp_path), maps=True)
    nm = np.asarray(Image.open(tmp_path / man["maps"]["normal"]))
    assert (nm[..., :3] == (128, 128, 255)).all() and (nm[..., 3] == 255).all()


def test_green_flips_with_the_convention(tmp_path):
    n = np.zeros((4, 4, 3))
    n[..., 1] = -0.6                 # facing up (y down)
    n[..., 2] = 0.8
    gl, dx = normal_map(n, convention="gl"), normal_map(n, convention="dx")
    assert (gl[..., 1] > 128).all() and (dx[..., 1] < 128).all()
    assert np.array_equal(gl[..., 0], dx[..., 0]) and np.array_equal(gl[..., 2], dx[..., 2])
    assert (gl[..., 1].astype(int) + dx[..., 1] == 255).all()
    p, man, m = _ball(tmp_path)
    nm, _ = p.maps(0, "gl")
    top = np.nonzero(m)[0].min() + 2
    assert nm[top, 24, 1] > 150                              # the top of the ball faces up: green


def test_estimate_on_a_shade_mask_sphere_has_x_signs_by_half():
    r = _roles()
    N = 48
    m = organic.blob(N, N, 24, 24, 19, wobble=0.0, seed=1)
    img = r.table()[shade.shade_mask(m, r.ramps["slime"])]
    est = rl.estimate(img, rl.ramps_auto(img))
    xs = np.nonzero(m)[1]
    nx = est["normal"][..., 0][m]
    assert (nx[xs < 20] < 0).all() and (nx[xs > 28] > 0).all()
    assert any("rounded forms" in w for w in est["warnings"])


def test_estimate_refuses_small_images():
    img = np.zeros((16, 16, 4), np.uint8)
    img[4:12, 4:12] = (100, 200, 100, 255)
    with pytest.raises(ValueError, match="24 px"):
        rl.estimate(img, rl.ramps_auto(img))


def test_apply_with_the_original_light_reproduces_the_input(tmp_path):
    p, man, m = _ball(tmp_path)
    rgba = np.asarray(Image.open(tmp_path / "ball" / man["image"]).convert("RGBA"))
    ramps = rl.ramps_from_manifest(man, rgba)
    out, _ = rl.apply(rgba, ramps, p.light)
    key = lambda a: (a[..., 0].astype(int) << 16) | (a[..., 1].astype(int) << 8) | a[..., 2]
    step = {k: v[1] for k, v in ramps.items()}
    s0 = np.vectorize(step.get)(key(rgba)[m])
    s1 = np.vectorize(lambda k: step.get(k, -9))(key(out)[m])
    assert np.abs(s0 - s1).max() <= 1
    assert np.array_equal(out[~m], rgba[~m])


def test_cli_dusk_adds_a_warm_variant_only(tmp_path, capsys):
    p, man, m = _ball(tmp_path)
    src = tmp_path / "ball" / man["image"]
    out = tmp_path / "dusk.png"
    relight_cli.main(["apply", str(src), "--ramps", str(tmp_path / "ball" / "manifest.json"), "--light", "dusk",
                      "--out", str(out)])
    a = np.asarray(Image.open(out).convert("RGBA"))
    assert (a[..., 3] > 0).sum() == m.sum()
    relight_cli.main(["estimate", str(src), "--ramps", "auto", "--out", str(tmp_path / "est"), "--convention", "dx"])
    assert (tmp_path / "est_n.png").exists()
    assert "rounded forms" in capsys.readouterr().out

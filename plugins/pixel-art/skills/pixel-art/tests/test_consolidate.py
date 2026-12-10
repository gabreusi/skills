"""Palette consolidation: merge below the JND, opt-in cap, lock and map for an asset set."""
import json

import numpy as np
from PIL import Image

import consolidate as cli
from pixkit import consolidate as C
from pixkit.detect import NEAR_DUP_JND


def noisy(seed=0, base=6, size=32):
    """`base` distinct colours, each with small RGB jitter: many near-duplicates."""
    rng = np.random.default_rng(seed)
    pal = rng.integers(30, 220, (base, 3))
    pick = rng.integers(0, base, (size, size))
    rgb = np.clip(pal[pick] + rng.integers(-2, 3, (size, size, 3)), 0, 255)
    a = np.concatenate([rgb, np.full((size, size, 1), 255)], axis=2).astype(np.uint8)
    a[:2, :2] = 0
    return a


def ncolors(a):
    return len(C.colors_of(a)[0])


def test_merge_never_increases_colours_and_invents_none():
    for seed in range(5):
        a = noisy(seed)
        out, rep = C.merge(a)
        assert rep["after"] <= rep["before"] == ncolors(a)
        assert ncolors(out) == rep["after"] < rep["before"]
        before = {tuple(c) for c in C.colors_of(a)[0].tolist()}
        assert {tuple(c) for c in C.colors_of(out)[0].tolist()} <= before
        assert rep["largest"]["d"] < NEAR_DUP_JND
        assert np.array_equal(out[:2, :2], a[:2, :2])          # transparency untouched


def test_clean_image_is_unchanged():
    a = np.zeros((8, 8, 4), np.uint8)
    for i, c in enumerate([(20, 20, 30), (200, 40, 40), (40, 160, 60), (230, 220, 200)]):
        a[i * 2:i * 2 + 2] = c + (255,)
    out, rep = C.merge(a)
    assert np.array_equal(out, a) and rep["merges"] == [] and rep["before"] == rep["after"] == 4


def test_cap_is_opt_in_and_respected():
    a = noisy(3, base=10)
    _, soft = C.merge(a)
    out, hard = C.merge(a, max_colors=4)
    assert soft["after"] > 4 and hard["after"] == 4 == ncolors(out)
    assert hard["largest"]["d"] >= NEAR_DUP_JND


def test_different_alpha_never_merges():
    a = np.zeros((2, 2, 4), np.uint8)
    a[0, 0] = (100, 100, 100, 255)
    a[0, 1] = (100, 100, 100, 128)
    out, rep = C.merge(a, max_colors=1)
    assert rep["after"] == 2


def test_lock_and_map_share_one_palette(tmp_path):
    a, b = noisy(1), noisy(1)[::-1].copy()
    pal, rep = C.lock([a, b])
    assert len(pal) == rep["after"] <= rep["before"]
    out, mrep = C.map_to_palette(a, pal)
    assert {C._hex(c) for c in C.colors_of(out)[0]} <= set(pal)
    again, rep2 = C.map_to_palette(out, pal)
    assert np.array_equal(again, out) and rep2["moved"] == []      # already on the palette


def test_cli_merge_lock_map(tmp_path, capsys):
    a = noisy(2)
    src = tmp_path / "a.png"
    Image.fromarray(a, "RGBA").save(src)
    assert cli.main(["merge", str(src), "--out", str(tmp_path / "m.png")]) == 0
    out = capsys.readouterr().out
    assert "colours:" in out and "largest merge" in out
    pj = tmp_path / ".pixel-art/palettes/set.json"
    assert cli.main(["lock", str(src), "--out", str(pj)]) == 0
    assert json.loads(pj.read_text())["colors"]
    assert cli.main(["map", str(src), "--palette", str(pj), "--out", str(tmp_path / "p.png")]) == 0

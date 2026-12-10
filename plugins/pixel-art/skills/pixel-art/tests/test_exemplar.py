"""scripts/exemplar.py: owner-accepted pieces kept as letter grids in the user scope."""
import numpy as np
from PIL import Image

import exemplar
from pixkit import Roles, grid


def _piece(path):
    im = np.zeros((6, 8, 4), np.uint8)
    im[1:5, 1:4] = (40, 20, 10, 255)        # a dark block
    im[2:4, 4:7] = (200, 180, 140, 255)     # a light part beside it
    im[2, 2] = (120, 60, 30, 255)
    Image.fromarray(im, "RGBA").save(path)
    return im


def test_add_load_roundtrip(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXEL_ART_HOME", str(tmp_path / "home"))
    im = _piece(tmp_path / "p.png")
    d = exemplar.add(tmp_path / "p.png", "block", None)
    assert d == tmp_path / "home" / "exemplars" / "block" and (d / "NOTES.md").exists()
    text, legend = exemplar.load("block")
    assert list(legend) == ["a", "b", "c"] and legend["a"] == "#28140a"            # darkest first
    roles = Roles()
    for ch, hx in legend.items():
        roles.add(f"c.{ch}", 0, hex=hx)
    arr = grid.from_ascii(text, {ch: f"c.{ch}" for ch in legend}, roles)
    assert arr.shape == (6, 8) and (arr > 0).sum() == (im[..., 3] > 0).sum()
    assert arr[2, 2] == roles.id("c.b") and arr[0, 0] == 0
    assert exemplar.main(["list"]) == 0


def test_alone_cuts_one_object_out_of_its_setting(tmp_path, monkeypatch):
    monkeypatch.setenv("PIXEL_ART_HOME", str(tmp_path / "home"))
    _piece(tmp_path / "p.png")
    out = tmp_path / "alone.png"
    exemplar.alone(tmp_path / "p.png", ["#c8b48c"], None, out, 8)
    a = np.array(Image.open(out).convert("RGB"))
    cols = {tuple(c) for c in a.reshape(-1, 3)}
    assert (200, 180, 140) in cols and (40, 20, 10) not in cols                    # the block is gone, the part stays

import numpy as np
import pytest

from pixelart import palette as pal
from pixelart.errors import SpecError


def test_oklab_roundtrip():
    colors = pal.load("db32")
    back = pal.from_oklab(pal.to_oklab(colors))
    assert np.max(np.abs(back.astype(int) - np.array(colors))) <= 1


def test_nearest_is_exact_and_ties_pick_first():
    colors = pal.load("nes")
    assert list(pal.nearest(colors[:20], colors)) == [pal.nearest([c], colors)[0] for c in colors[:20]]
    # NES has duplicate blacks at 13,14,15,...: the first one wins (ALG-02 tie rule)
    assert pal.nearest([(0, 0, 0)], colors)[0] == 13


def test_ramp_is_monotonic_in_lightness():
    ramp = pal.ramp("#1a1030", "#f0e090", 5, hue_shift=20)
    L = pal.to_oklab([pal.rgb(c) for c in ramp])[:, 0]
    assert np.all(np.diff(L) > 0)


@pytest.mark.parametrize("system,color,word", [
    ("snes", "#ffffff", 0x7FFF), ("snes", "#ff0000", 0x001F), ("mega-drive", "#ffffff", 0x0EEE),
    ("master-system", "#ffffff", 0x3F), ("snes", "#0000ff", 0x7C00)])
def test_hardware_words(system, color, word):
    assert pal.pack(color, system) == word


def test_quantize_levels_are_canonical():
    c = np.array([255, 128, 1])
    assert list(pal.quantize_rgb(c, 3)) == [255, 146, 0]


@pytest.mark.parametrize("ext", [".gpl", ".hex", ".pal"])
def test_palette_text_roundtrip(tmp_path, ext):
    colors = pal.load("db16")
    path = tmp_path / ("p" + ext)
    pal.export(colors, path)
    assert pal.read_text(path) == colors


def test_every_palette_file_has_provenance():
    import json
    for p in (pal.ROOT / "palettes").glob("*.json"):
        d = json.loads(p.read_text())
        for key in ("name", "author", "source", "license", "colors"):
            assert key in d, (p.name, key)
        assert pal.load(p.stem)


def test_bad_color_rejected():
    with pytest.raises(SpecError):
        pal.rgb("#12345")


DB32_LOSPEC = (  # https://lospec.com/palette-list/dawnbringer-32.hex, fetched 2026-11-18
    "000000 222034 45283c 663931 8f563b df7126 d9a066 eec39a fbf236 99e550 6abe30 37946e "
    "4b692f 524b24 323c39 3f3f74 306082 5b6ee1 639bff 5fcde4 cbdbfc ffffff 9badb7 847e87 "
    "696a6a 595652 76428a ac3232 d95763 d77bba 8f974a 8a6f30").split()


def _colodore(index):
    """Pepto's published colodore compose()/convert() (revision 'mc', 50/100/50)."""
    import math
    levels = {0: 0, 6: 8, 9: 8, 11: 10, 2: 10, 4: 12, 8: 12, 12: 15, 14: 15, 5: 16, 10: 16,
              15: 20, 3: 20, 7: 24, 13: 24, 1: 32}
    angles = {4: 2, 2: 4, 10: 4, 8: 5, 9: 6, 7: 7, 5: 10, 13: 10, 3: 12, 6: 15, 14: 15}
    sector, screen = 360 / 16, 1 / 5
    sat, k = 50 * (1 - screen), 1 + screen
    u = v = 0.0
    if index in angles:
        a = math.radians(sector / 2 + angles[index] * sector)
        u, v = math.cos(a) * sat, math.sin(a) * sat
    y, u, v = 8 * levels[index] * k, u * k, v * k
    out = []
    for c in (y + 1.140 * v, y - 0.396 * u - 0.581 * v, y + 2.029 * u):
        c = max(min(c, 255), 0)
        c = 255 ** (1 - 2.8) * c ** 2.8
        c = 255 ** (1 - 1 / 2.2) * c ** (1 / 2.2)
        out.append(int(math.floor(c + 0.5)))
    return tuple(out)


def test_db32_matches_lospec_reference():
    assert [pal.hexcolor(c).lstrip("#").lower() for c in pal.load("db32")] == DB32_LOSPEC


def test_c64_matches_colodore_model():
    assert [tuple(c) for c in pal.load("c64-pepto")] == [_colodore(i) for i in range(16)]

"""ASCII patch tool: round trip, refusals, persistent patches on a Piece, recolor and ramp-shift."""
import numpy as np
import pytest
from PIL import Image

import patch as cli
from pixkit import Piece, Roles
from pixkit import patch as P


def sprite(seed=0, n=12, size=24):
    rng = np.random.default_rng(seed)
    pal = rng.integers(0, 256, (n, 4), dtype=np.uint8)
    pal[:, 3] = 255
    a = pal[rng.integers(0, n, (size, size))]
    a[:3, :3] = 0                                   # some transparency
    return a


def edit(text, x, y, sym):
    """Change one grid symbol in a patch text (absolute image coordinates)."""
    out = []
    p = P.parse(text)
    x0 = p.box[0] - len(p.rows[0][2])
    for line in text.splitlines():
        if line[:1] in "er" and line[1:6].strip() == str(y):
            prefix, grid = line[:7], line[7:]
            flat = grid.replace("|", "")
            i = x - x0
            flat = flat[:i] + sym + flat[i + 1:]
            lw, w = len(p.rows[0][2]), p.box[2]
            line = prefix + flat[:lw] + "|" + flat[lw:lw + w] + "|" + flat[lw + w:]
        out.append(line)
    return "\n".join(out) + "\n"


def test_round_trip_is_identity():
    a = sprite()
    text = P.dump(a, (4, 5, 10, 8), margin=2)
    out, changed = P.apply(a, P.parse(text))
    assert changed == [] and np.array_equal(out, P.as_rgba(a))


def test_round_trip_at_the_edge_and_with_margin_zero():
    a = sprite()
    for box, m in (((0, 0, 6, 6), 2), ((18, 18, 6, 6), 3), ((5, 5, 4, 4), 0)):
        out, changed = P.apply(a, P.parse(P.dump(a, box, m)))
        assert changed == [] and np.array_equal(out, P.as_rgba(a))


def test_one_edit_changes_one_pixel():
    a = sprite()
    p = P.parse(P.dump(a, (4, 5, 10, 8)))
    sym = next(s for s, c in p.legend.items() if s != "." and c != tuple(a[7, 6]))
    out, changed = P.apply(a, P.parse(edit(P.dump(a, (4, 5, 10, 8)), 6, 7, sym)))
    assert changed == [(6, 7)] and tuple(out[7, 6]) == p.legend[sym]


def test_refuses_a_changed_image():
    a = sprite()
    text = P.dump(a, (4, 5, 10, 8))
    b = a.copy()
    b[20, 20] = (1, 2, 3, 255)                      # outside the region
    with pytest.raises(P.PatchError, match="image changed"):
        P.apply(b, P.parse(text))
    out, _ = P.apply(b, P.parse(text), check_image=False)   # region-only check: still applies


def test_refuses_unknown_symbol():
    a = sprite(n=4)
    text = P.dump(a, (4, 5, 10, 8))
    assert " Z " not in text
    with pytest.raises(P.PatchError, match="not in the legend"):
        P.apply(a, P.parse(edit(text, 6, 7, "Z")))


def test_refuses_change_in_margin():
    a = sprite()
    text = P.dump(a, (4, 5, 10, 8), margin=2)
    p = P.parse(text)
    sym = next(s for s, c in p.legend.items() if s != "." and c != tuple(a[5, 2]))
    with pytest.raises(P.PatchError, match="outside the editable box"):
        P.apply(a, P.parse(edit(text, 2, 5, sym)))           # left margin column
    sym = next(s for s, c in p.legend.items() if s != "." and c != tuple(a[3, 6]))
    with pytest.raises(P.PatchError, match="outside the editable box"):
        P.apply(a, P.parse(edit(text, 6, 3, sym)))           # margin row above


def test_refuses_a_broken_grid():
    a = sprite()
    text = P.dump(a, (4, 5, 10, 8))
    lines = text.splitlines()
    i = next(n for n, ln in enumerate(lines) if ln.startswith("e "))
    with pytest.raises(P.PatchError, match="rows"):
        P.apply(a, P.parse("\n".join(lines[:i] + lines[i + 1:]) + "\n"))
    bad = lines[:i] + [lines[i][:-1]] + lines[i + 1:]                 # a row one symbol short
    with pytest.raises(P.PatchError, match="widths"):
        P.apply(a, P.parse("\n".join(bad) + "\n"))


def test_too_many_colours_asks_for_consolidation():
    rng = np.random.default_rng(1)
    a = rng.integers(0, 256, (16, 16, 4), dtype=np.uint8)
    a[..., 3] = 255
    with pytest.raises(P.TooManyColors, match="Consolidate"):
        P.dump(a, (0, 0, 12, 12))


def test_legend_names_roles_and_palette_extras():
    a = np.zeros((6, 6, 4), np.uint8)
    a[2:4, 2:4] = (200, 10, 10, 255)
    text = P.dump(a, (1, 1, 4, 4), 1, names={"#c80a0aff": "cape.2"}, extras=["#00ff00", "#c80a0a"])
    assert "#c80a0aff 4 cape.2" in text and "+ b #00ff00ff 0 palette" in text
    assert text.count("#c80a0aff") == 1


def piece_with_box():
    roles = Roles()
    roles.ramp("m", L=[0.3, 0.5, 0.7])
    pc = Piece(12, 12, roles, name="t")
    L = pc.layer("body", z=0)
    L.buf[2:10, 2:10] = roles.id("m.1")
    return pc, roles


def render(pc):
    comp, _ = pc.compose(0)
    return pc.roles.table("color")[comp]


def test_persistent_patch_survives_rerender_and_goes_stale(tmp_path):
    pc, roles = piece_with_box()
    pc.native()
    img = render(pc)
    extras = [roles.table("color")[roles.id("m.2")]]
    text = P.dump(img, (4, 4, 3, 3), 1, extras=extras)
    sym = next(s for s, c in P.parse(text).legend.items() if c == tuple(extras[0]))
    d = tmp_path / "patches"
    d.mkdir()
    (d / "01-light.txt").write_text(edit(text, 5, 5, sym))
    pc2, _ = piece_with_box()                                   # a re-render from the same sources
    rep = pc2.apply_patches(str(d), log=lambda *_: None)
    assert rep == [("01-light.txt", "applied", 1)]
    assert tuple(render(pc2)[5, 5]) == tuple(extras[0])
    pc3, roles3 = piece_with_box()                              # the sources changed under the patch
    pc3.get("body").buf[4, 4] = roles3.id("m.0")
    rep = pc3.apply_patches(str(d), log=lambda *_: None)
    assert rep == [("01-light.txt", "stale", 0)]
    assert tuple(render(pc3)[5, 5]) != tuple(extras[0])


def test_cli_dump_apply_and_compare_images(tmp_path, capsys):
    a = sprite()
    src, pt, out = tmp_path / "s.png", tmp_path / "p.txt", tmp_path / "o.png"
    Image.fromarray(a, "RGBA").save(src)
    assert cli.main(["dump", str(src), "--box", "4,5,10,8", "--out", str(pt), "--finding", "F1: test"]) == 0
    assert "characters" in capsys.readouterr().out and "finding: F1: test" in pt.read_text()
    assert cli.main(["apply", str(src), str(pt), "--out", str(out)]) == 0
    assert "changed 0 px" in capsys.readouterr().out
    assert (tmp_path / "o.box-32x.png").exists() and (tmp_path / "o.full-4x.png").exists()
    assert np.array_equal(np.asarray(Image.open(out)), P.as_rgba(a))
    Image.fromarray(np.zeros_like(a), "RGBA").save(src)
    assert cli.main(["apply", str(src), str(pt), "--out", str(out)]) == 2


def test_recolor_and_ramp_shift():
    a = np.zeros((8, 8, 4), np.uint8)
    ramp = [(40, 20, 20, 255), (90, 45, 40, 255), (150, 80, 70, 255)]
    a[:, :4] = ramp[1]
    a[:, 4:] = ramp[0]
    out, n = P.recolor(a, "#5a2d28", "#ffffff", box=(0, 0, 2, 8))
    assert n == 16 and tuple(out[0, 0]) == (255, 255, 255, 255) and tuple(out[0, 2]) == ramp[1]
    out, n, unmapped = P.ramp_shift(a, 1, {"r": ramp}, box=(0, 0, 8, 2))
    assert n == 16 and tuple(out[0, 0]) == ramp[2] and tuple(out[0, 5]) == ramp[1] and not unmapped
    out, n, _ = P.ramp_shift(a, 5, {"r": ramp}, box=(0, 0, 2, 1))
    assert tuple(out[0, 0]) == ramp[2]                           # clamped at the light end
    inferred = P.ramps_from_colors(ramp + [(30, 160, 40, 255)])
    assert any(r == ramp for r in inferred.values())


def test_ramp_shift_saves_a_persistent_patch(tmp_path):
    a = np.zeros((8, 8, 4), np.uint8)
    a[2:6, 2:6] = (90, 45, 40, 255)
    src = tmp_path / "s.png"
    Image.fromarray(a, "RGBA").save(src)
    rj = tmp_path / "r.json"
    rj.write_text('{"r": ["#28140f", "#5a2d28", "#965046"]}')
    pt = tmp_path / "patches/01-light.txt"
    assert cli.main(["ramp-shift", str(src), "--box", "2,2,2,2", "--steps", "1", "--ramps", str(rj),
                     "--out", str(tmp_path / "o.png"), "--patch-out", str(pt)]) == 0
    out, changed = P.apply(a, P.parse(pt.read_text()))
    assert len(changed) == 4 and tuple(out[2, 2]) == (150, 80, 70, 255)

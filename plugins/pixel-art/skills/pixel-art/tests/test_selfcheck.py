import numpy as np
from PIL import Image

import selfcheck

K, D, M, R = (13, 10, 20), (43, 36, 56), (69, 58, 90), (255, 31, 45)
PAL = {"K": K, "D": D, "M": M, "R": R}


def _png(tmp_path, rows, name="p.png"):
    h, w = len(rows), len(rows[0])
    a = np.zeros((h, w, 4), np.uint8)
    for y, r in enumerate(rows):
        for x, ch in enumerate(r):
            if ch in PAL:
                a[y, x] = (*PAL[ch], 255)
    Image.fromarray(a).save(tmp_path / name)
    return tmp_path / name


def _rules(tmp_path, block):
    p = tmp_path / "art-direction.md"
    p.write_text("# Art direction\n\n```selfcheck\n" + block + "```\n")
    return selfcheck.read_rules(p)


NAMES = 'names: {ink: "#0d0a14", body: "#2b2438", lit: "#453a5a", eye: "#ff1f2d"}\n'


def test_symmetric_sprite_passes_with_light_side_group(tmp_path):
    png = _png(tmp_path, ["..KKKK..", ".KMMDDK.", "KMRMDRDK", ".KMMDDK.", "..KKKK.."])
    rules = _rules(tmp_path, NAMES + "symmetry: {axis: x, same: [[lit, body]]}\nmax_colors: 4\n")
    _, flags = selfcheck.run(png, rules)
    assert flags["symmetry"] == [] and flags["max_colors"] == []


def test_asymmetry_and_strays_are_located(tmp_path):
    png = _png(tmp_path, ["..KKKK..", ".KDDDDK.", "KDRDDDDK", ".KDDDDK.", "..KKKK.."])
    rules = _rules(tmp_path, NAMES + "symmetry: {axis: x}\nstray: {outline: ink}\n")
    _, flags = selfcheck.run(png, rules)
    assert any("2,2" in f for f in flags["symmetry"])
    assert any(f.split()[2] == "2,2,1,1" for f in flags["stray"])     # lone eye pixel


def test_value_relations_and_brightest(tmp_path):
    png = _png(tmp_path, ["KKKK", "KMDK", "KRDK", "KKKK"])
    rules = _rules(tmp_path, NAMES + "lighter: [[lit, body], [body, lit]]\nbrightest: eye\n")
    _, flags = selfcheck.run(png, rules)
    assert len(flags["lighter"]) == 1 and "body" in flags["lighter"][0]
    assert flags["brightest"] == []


def test_thin_band_and_l_corners(tmp_path):
    png = _png(tmp_path, ["KDK", "KDK", "KDK", "KDK", "KKK"])
    rules = _rules(tmp_path, NAMES + "thin_band: {outline: ink, min_run: 4}\nl_corners: ink\n")
    _, flags = selfcheck.run(png, rules)
    assert len(flags["thin_band"]) == 1 and "4 px long" in flags["thin_band"][0]
    assert flags["l_corners"]                                       # the bottom corners double


def test_plates_and_margin(tmp_path):
    png = _png(tmp_path, ["KKK", "KDK", "KKK"])
    rules = _rules(tmp_path, NAMES + 'plates: ["#0d0a14", "#c8c8cc"]\nmargin: 1\n')
    _, flags = selfcheck.run(png, rules)
    assert len(flags["plates"]) == 1 and "#0d0a14" in flags["plates"][0]
    assert flags["margin"]


def test_cli_exit_codes(tmp_path, capsys):
    png = _png(tmp_path, [".KK.", "KDDK", ".KK."])
    _rules(tmp_path, NAMES + "symmetry: {axis: x}\n")
    assert selfcheck.main([str(png), "--rules", str(tmp_path / "art-direction.md"), "--ascii"]) == 0
    out = capsys.readouterr().out
    assert "legend:" in out and "summary: symmetry=0" in out


def test_names_must_be_colours_and_same_groups_merge(tmp_path):
    import pytest
    png = _png(tmp_path, ["KMDK"])
    with pytest.raises(SystemExit):
        selfcheck.run(png, _rules(tmp_path, "names: {ink: ink}\nstray: {outline: ink}\n"))
    rules = _rules(tmp_path, NAMES + "symmetry: {axis: x, same: [[lit, body], [body, eye]]}\n")
    png = _png(tmp_path, ["KMRK"], "q.png")                        # lit vs eye: linked through body
    _, flags = selfcheck.run(png, rules)
    assert flags["symmetry"] == []


def test_stray_lines_accepts_diagonal_strokes_and_lit_tips(tmp_path):
    # a 45-degree 1-px blade with a lit tip (M) on a darker stem (D); one lone D speck at the right
    rows = ["...M....", "..D.....", ".D......", "D.....D."]
    png = _png(tmp_path, rows)
    names = 'names: {ink: "#0d0a14", grass: ["#2b2438", "#453a5a"]}\n'
    _, flags = selfcheck.run(png, _rules(tmp_path, names + "stray: {outline: ink}\n"))
    assert len(flags["stray"]) == 5                                  # every blade pixel and the speck
    _, flags = selfcheck.run(png, _rules(tmp_path, names + "stray: {outline: ink, lines: [grass]}\n"))
    assert [f.split()[2] for f in flags["stray"]] == ["6,3,1,1"]     # only the speck is left

"""study.py measure: synthetic pieces with known grid, colours, outline and clusters."""
import json

import numpy as np
from PIL import Image

import study


def sprite(scale=1, outline=True):
    a = np.zeros((16, 16, 4), np.uint8)
    a[3:13, 3:13] = (200, 120, 60, 255)          # body, one warm colour
    a[3:8, 3:13] = (230, 160, 90, 255)            # lit top half, same hue family
    a[8, 8] = (250, 240, 200, 255)                # one single highlight pixel
    if outline:
        a[2, 2:14] = a[13, 2:14] = (20, 12, 16, 255)
        a[2:14, 2] = a[2:14, 13] = (20, 12, 16, 255)
    return np.kron(a, np.ones((scale, scale, 1), np.uint8)) if scale > 1 else a


def test_measure_unscales_and_reads_outline(tmp_path):
    p = tmp_path / "s.png"
    Image.fromarray(sprite(scale=4)).save(p)
    m = study.measure(p)
    assert m["grid"] == "block 4, brought to 1x" and m["subject"]["long_side"] == 12
    assert m["colours"]["raw"] == 4 and m["outline"]["dark_outline"] is True
    assert m["outline"]["top_colours"][0]["colour"] == "#140c10"
    assert m["clusters"]["single_pixels"] == 1
    assert m["value"]["top_minus_bottom_L"] > 0          # lit from above


def test_measure_without_outline_and_on_opaque_background(tmp_path, capsys):
    a = sprite(outline=False)
    a[a[..., 3] == 0] = (40, 90, 160, 255)            # opaque blue background, keyed from the border
    p = tmp_path / "o.png"
    Image.fromarray(a).save(p)
    q = tmp_path / "s.png"
    Image.fromarray(sprite()).save(q)
    out = tmp_path / "m.json"
    assert study.main(["measure", str(p), str(q), "--json", str(out)]) == 0
    text = capsys.readouterr().out
    assert "border colour #285aa0 keyed out" in text and "no dark outline" in text
    assert "== all 2 pieces" in text and "dark outline on 1 of 2" in text
    assert len(json.loads(out.read_text())) == 2

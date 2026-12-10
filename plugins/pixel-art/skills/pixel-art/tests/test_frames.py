"""Consistency across frames and directions, and the video export (plab.motion, plab.video)."""
import json

import numpy as np
import pytest
from PIL import Image

from plab import motion as M
from plab import video as V


def clip(n=8, size=24):
    """A body that holds still and a 'leg' block that moves one column per frame."""
    frames = []
    for i in range(n):
        a = np.zeros((size, size, 4), np.uint8)
        a[2:14, 6:18] = (90, 90, 110, 255)            # still torso
        a[4, 8] = (230, 200, 160, 255)                # still face pixel
        x = 6 + (i % 4) * 2
        a[15:22, x:x + 3] = (60, 40, 30, 255)         # moving leg
        frames.append(a)
    return frames


def test_still_clip_has_no_flicker_even_with_motion():
    r = M.flicker(clip())
    assert r["events"] == 0 and r["still_px"] > 100


def test_a_fix_on_one_frame_only_is_flicker():
    f = clip()
    f[3] = f[3].copy()
    f[3][6, 10] = (200, 60, 60, 255)                  # changed in one frame, inside the still torso
    r = M.flicker(f)
    assert r["events"] == 1 and r["visible"] == 1 and r["per_frame"][3] == 1
    assert r["boxes"][0]["box"][:2] == [10, 6]


def test_sub_jnd_change_counts_but_is_not_visible():
    f = clip()
    f[2] = f[2].copy()
    f[2][6, 10] = (91, 90, 110, 255)
    r = M.flicker(f)
    assert r["events"] == 1 and r["visible"] == 0


def test_propagate_copies_a_still_fix_and_skips_frames_where_the_area_moves():
    f = clip()
    before = f[0]
    after = before.copy()
    after[6, 10] = (200, 60, 60, 255)                 # fix in the still torso
    new, rep = M.propagate(before, after, f[1:])
    assert all(r["applied"] for r in rep)
    assert M.flicker([after] + new)["events"] == 0
    leg_after = before.copy()
    leg_after[18, 7] = (255, 0, 0, 255)               # fix on the moving leg of frame 0
    _, rep2 = M.propagate(before, leg_after, f[1:])
    assert not rep2[0]["applied"] and "moves" in rep2[0]["why"]
    assert rep2[3]["applied"]                         # frame 4 has the leg where frame 0 has it


def test_drift_counts_colours_far_from_the_reference():
    f = clip(4)
    g = f[1].copy()
    g[2:14, 6:18] = (140, 60, 60, 255)
    r = M.drift([f[0], g, f[2]])
    assert r["images"][0]["new_colors"] == 0 and r["images"][2]["new_colors"] == 0
    assert r["images"][1]["new_colors"] == 1 and r["images"][1]["new_px_share"] > 0.5


def test_export_writes_frames_sheets_gif_and_timing(tmp_path):
    clips = {"walk-south": [Image.fromarray(a) for a in clip(8)], "walk-east": [Image.fromarray(a) for a in clip(6)]}
    rep = V.export(clips, tmp_path, "knight", scale=4, ms=100)
    assert (tmp_path / "frames/1x/walk-south/knight-walk-south-0007.png").exists()
    big = Image.open(tmp_path / "frames/4x/walk-east/knight-walk-east-0005.png")
    assert big.size == (96, 96)
    js = json.loads((tmp_path / "sheets/knight-all-sheet.json").read_text())
    assert [t["name"] for t in js["meta"]["frameTags"]] == ["walk-south", "walk-east"]
    assert js["meta"]["frameTags"][1] == {"name": "walk-east", "from": 8, "to": 13, "direction": "forward", "repeat": "0"}
    one = json.loads((tmp_path / "sheets/knight-walk-south-sheet.json").read_text())
    assert len(one["frames"]) == 8 and one["frames"][0]["duration"] == 100
    gif = Image.open(tmp_path / "gif/knight-walk-south-4x.gif")
    assert gif.n_frames == 8 and gif.info["duration"] == 100
    t = json.loads((tmp_path / "timing.json").read_text())
    assert t["video_frames_per_art_frame"]["30 fps"] == 3.0 and rep["clips"]["walk-east"]["frames"] == 6
    assert (tmp_path / "knight-contact-4x.png").exists()


def test_export_refuses_frame_times_gif_cannot_store(tmp_path):
    with pytest.raises(ValueError, match="multiple of 10"):
        V.export({"a": [Image.fromarray(x) for x in clip(3)]}, tmp_path, "k", ms=15)


def test_cli_flicker_and_propagate(tmp_path, capsys):
    import frames
    f = clip()
    paths = []
    for i, a in enumerate(f):
        p = tmp_path / f"k-f{i}-1x.png"
        Image.fromarray(a).save(p)
        paths.append(str(p))
    after = f[0].copy()
    after[6, 10] = (200, 60, 60, 255)
    Image.fromarray(after).save(tmp_path / "k-f0-1x.png")
    assert frames.main(["flicker", str(tmp_path / "k-f*-1x.png")]) == 0
    assert "flicker events 1" in capsys.readouterr().out
    Image.fromarray(f[0]).save(tmp_path / "before.png")
    frames.main(["propagate", "--before", str(tmp_path / "before.png"), "--after", str(tmp_path / "k-f0-1x.png"),
                 "--frames", *paths[1:]])
    capsys.readouterr()
    frames.main(["flicker", str(tmp_path / "k-f*-1x.png")])
    assert "flicker events 0" in capsys.readouterr().out

import json

import numpy as np
import pytest
from PIL import Image

import rounds


def _render(work, value):
    out = work / "out"
    out.mkdir(exist_ok=True)
    a = np.zeros((8, 8, 4), np.uint8)
    a[2:6, 2:6] = (value, value, value, 255)
    Image.fromarray(a).save(out / "p-1x.png")
    (work / "make.py").write_text(f"# version {value}\n")


def test_snapshot_is_immutable_and_first_is_best(tmp_path):
    _render(tmp_path, 100)
    rounds.snapshot(tmp_path, 1, "p")
    assert rounds.state(tmp_path)["best"] == 1
    assert (tmp_path / "rounds/r1/make.py").read_text() == "# version 100\n"
    with pytest.raises(SystemExit):
        rounds.snapshot(tmp_path, 1, "p")


def test_accept_needs_both_orders(tmp_path):
    _render(tmp_path, 100)
    rounds.snapshot(tmp_path, 1, "p")
    _render(tmp_path, 200)
    rounds.snapshot(tmp_path, 2, "p")
    d, inv = rounds.pair(tmp_path, 2, "p", seed=1)
    assert (d / "first.png").exists() and (d / "second.png").exists()
    # one vote for the candidate, one for the best: rejected, best stays r1
    assert rounds.decide(tmp_path, 2, inv[2], inv[1]) is False
    assert rounds.state(tmp_path)["best"] == 1
    # a tie is not a win
    assert rounds.decide(tmp_path, 2, inv[2], "tie") is False
    # both votes: accepted
    assert rounds.decide(tmp_path, 2, inv[2], inv[2]) is True
    assert rounds.state(tmp_path)["best"] == 2


def test_restore_rolls_back_sources(tmp_path):
    _render(tmp_path, 100)
    rounds.snapshot(tmp_path, 1, "p")
    _render(tmp_path, 200)
    rounds.restore(tmp_path, 1)
    assert (tmp_path / "make.py").read_text() == "# version 100\n"


def test_restore_of_an_image_only_unit_restores_the_image(tmp_path):
    (tmp_path / "out").mkdir()
    Image.new("RGBA", (8, 8), (10, 0, 0, 255)).save(tmp_path / "out/p-1x.png")
    rounds.snapshot(tmp_path, 1, "p")
    Image.new("RGBA", (8, 8), (200, 0, 0, 255)).save(tmp_path / "out/p-1x.png")
    rounds.restore(tmp_path, 1)
    assert Image.open(tmp_path / "out/p-1x.png").getpixel((0, 0))[0] == 10


def test_snapshot_keeps_every_frame_of_a_clip(tmp_path):
    (tmp_path / "out").mkdir()
    for f in ["p-1x.png", "p-f0-1x.png", "p-f1-1x.png", "p-f11-1x.png", "p-fx-1x.png"]:
        Image.new("RGBA", (4, 4)).save(tmp_path / "out" / f)
    rounds.snapshot(tmp_path, 1, "p")
    kept = sorted(f.name for f in (tmp_path / "rounds/r1/out").iterdir())
    assert kept == ["p-1x.png", "p-f0-1x.png", "p-f1-1x.png", "p-f11-1x.png"]


def test_gate_writes_neutral_files(tmp_path):
    _render(tmp_path, 100)
    rounds.snapshot(tmp_path, 1, "p")
    d = rounds.gate(tmp_path, 1, "p")
    assert sorted(f.name for f in d.iterdir()) == ["C.png", "S.png", "V.png"]
    key = json.loads((tmp_path / "rounds/best.json").read_text())
    assert key["best"] == 1


def test_judge_tiles_are_large_enough(tmp_path):
    im = Image.new("RGBA", (16, 16), (200, 0, 0, 255))
    t = rounds._tile(im)
    assert t.width - 16 - 16 - 8 >= rounds.MIN_LONG_SIDE    # the zoomed copy is >= 512 px wide


def test_view_ascii_and_tiles(tmp_path):
    import view
    a = np.zeros((20, 20, 4), np.uint8); a[5, 5] = (255, 0, 0, 255); a[6, 5] = (0, 0, 255, 255)
    im = Image.fromarray(a)
    txt = view.ascii_dump(im, (4, 4, 4, 4))
    assert "a" in txt and "b" in txt and "legend: a=#ff0000  b=#0000ff" in txt
    tiles = view.write_tiles(im, 16, 32, tmp_path / "t")
    assert len(tiles) == 4 and tiles[0][1][0] >= 16 * 32


def test_refs_add_records_source(tmp_path):
    import refs
    src = tmp_path / "x.png"
    Image.new("RGB", (64, 64), (200, 200, 200)).save(src)
    out = refs.save(tmp_path, "Old Knight!", src.read_bytes(), dict(origin="the user's sketch", seed=3))
    assert out.name == "old-knight-3.png" and out.exists() and out.parent.name == "refs"
    assert "from: the user's sketch" in (tmp_path / "sources.md").read_text()


def test_rounds_with_different_names_can_be_paired(tmp_path):
    for n, v in ((1, "a"), (2, "b")):
        out = tmp_path / "out"; out.mkdir(exist_ok=True)
        Image.new("RGBA", (8, 8), (n * 50, 0, 0, 255)).save(out / f"k-{v}-1x.png")
        rounds.snapshot(tmp_path, n, f"k-{v}")
    d, inv = rounds.pair(tmp_path, 2, None, seed=3)
    assert (d / "first.png").exists()
    assert rounds.state(tmp_path)["names"] == {"1": "k-a", "2": "k-b"}


def _patch(work, name, finding):
    d = work / "patches"
    d.mkdir(exist_ok=True)
    (d / name).write_text(f"# pixel-art patch v1\nfinding: {finding}\nbox: 0,0,1,1\n")


def test_rejected_round_moves_its_patches_and_logs_findings(tmp_path):
    _render(tmp_path, 100)
    _patch(tmp_path, "01-keep.txt", "F1: stray")
    rounds.snapshot(tmp_path, 1, "p")
    _patch(tmp_path, "02-tip.txt", "F2: horn tip blunt")
    _render(tmp_path, 200)
    rounds.snapshot(tmp_path, 2, "p", note="refine round 1")
    assert (tmp_path / "rounds/r2/patches/02-tip.txt").exists()
    d, inv = rounds.pair(tmp_path, 2, "p", seed=3)
    assert rounds.decide(tmp_path, 2, inv[1], inv[1]) is False
    assert not (tmp_path / "patches/02-tip.txt").exists()
    assert (tmp_path / "patches/rejected/r2-02-tip.txt").exists()
    assert (tmp_path / "patches/01-keep.txt").exists()
    rows = rounds.findings(tmp_path)
    assert rows == [(2, "rejected", "02-tip.txt", "F2: horn tip blunt")]
    hist = rounds.state(tmp_path)["history"]
    assert any(h.get("note") == "refine round 1" for h in hist)


def test_restore_keeps_rejected_and_ship_copies_best(tmp_path):
    _render(tmp_path, 100)
    rounds.snapshot(tmp_path, 1, "p")
    _patch(tmp_path, "03-x.txt", "F1: x")
    rounds.restore(tmp_path, 1)
    assert not (tmp_path / "patches/03-x.txt").exists()
    assert (tmp_path / "patches/rejected/restore-r1-03-x.txt").exists()
    dst = rounds.ship(tmp_path)
    assert (dst / "p-1x.png").exists() and (dst / "ROUND.txt").read_text() == "r1\n"


def test_ship_takes_the_latest_snapshot_when_no_judgement_was_run(tmp_path):
    """Judging is on request: a maker's own later snapshot is the piece."""
    _render(tmp_path, 100)
    rounds.snapshot(tmp_path, 1, "p")
    _render(tmp_path, 180)
    rounds.snapshot(tmp_path, 2, "p")
    assert rounds.state(tmp_path)["best"] == 1                       # nothing judged r2 the best
    dst = rounds.ship(tmp_path)
    assert (dst / "ROUND.txt").read_text() == "r2\n"
    assert (rounds.ship(tmp_path, 1) / "ROUND.txt").read_text() == "r1\n"


def test_refs_unscale_exact_and_refuses_mixed_blocks(tmp_path):
    import refs
    rng = np.random.default_rng(0)
    small = rng.integers(0, 4, (6, 5)).astype(np.uint8) * 60
    a = np.zeros((6, 5, 4), np.uint8); a[..., 0] = small; a[..., 3] = 255
    big = np.kron(a, np.ones((4, 4, 1), np.uint8))
    big = np.pad(big, ((3, 1), (2, 2), (0, 0)))                     # an offset border
    Image.fromarray(big).save(tmp_path / "big.png")
    assert refs.unscale(tmp_path / "big.png", tmp_path / "s.png") == 4
    back = np.asarray(Image.open(tmp_path / "s.png"))
    assert back.shape == a.shape and (back == a).all()
    big[5, 5, 0] ^= 1                                               # one smoothed pixel
    Image.fromarray(big).save(tmp_path / "bad.png")
    with pytest.raises(SystemExit):
        refs.unscale(tmp_path / "bad.png", tmp_path / "t.png")


def test_base_round_and_pair_crops_of_patched_area(tmp_path):
    _render(tmp_path, 100)
    rounds.snapshot(tmp_path, 1, "p")                       # blockout
    _render(tmp_path, 150)
    rounds.snapshot(tmp_path, 2, "p", base=True)            # first full render
    assert rounds.state(tmp_path)["best"] == 2
    d = tmp_path / "patches"; d.mkdir()
    (d / "01-a.txt").write_text("# pixel-art patch v1\nfinding: F1\nbox: 2,2,3,3\nmargin: 2\n")
    _render(tmp_path, 200)
    rounds.snapshot(tmp_path, 3, "p")
    d, inv = rounds.pair(tmp_path, 3, "p", seed=2)
    crops = sorted(f.name for f in d.glob("*-crop.png"))
    assert len(crops) == 2
    assert Image.open(d / crops[0]).size == (7 * 32, 7 * 32)      # box 2,2,3,3 plus a 2-px margin


def test_snapshot_refuses_without_render_and_leaves_nothing(tmp_path):
    with pytest.raises(SystemExit):
        rounds.snapshot(tmp_path, 1, "p")
    assert not (tmp_path / "rounds/r1").exists()
    (tmp_path / "out-thumb").mkdir()
    a = np.zeros((4, 4, 4), np.uint8); a[1:3, 1:3] = (9, 9, 9, 255)
    Image.fromarray(a).save(tmp_path / "out-thumb/p-1x.png")
    rounds.snapshot(tmp_path, 1, "p", out_dir="out-thumb")
    assert (tmp_path / "rounds/r1/out/p-1x.png").exists()

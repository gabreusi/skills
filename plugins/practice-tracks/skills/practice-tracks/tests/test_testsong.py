import json

import numpy as np
import soundfile as sf


def test_truth_matches_the_files(song):
    folder, truth = song
    assert json.loads((folder / "truth.json").read_text()) == truth
    assert [c["name"] for c in truth["chords"]] == ["Am", "F", "C", "G"] * 2
    assert truth["bpm"] == 100 and truth["key"] == "A minor"
    info = sf.info(folder / "mix.wav")
    assert abs(info.duration - (truth["duration"] + 1.0)) < 0.01


def test_stems_add_up_to_the_mix(song):
    folder, _ = song
    mix, _ = sf.read(folder / "mix.wav")
    total = sum(sf.read(folder / f"gt_{s}.wav")[0] for s in ("guitar", "bass", "vocals", "drums"))
    assert np.allclose(mix, total, atol=4 / 2**15)  # 16-bit WAV: each file rounds by up to 1/2**15


def test_same_seed_same_song(tmp_path):
    from testsong import make_song
    make_song(tmp_path / "a", bars=1)
    make_song(tmp_path / "b", bars=1)
    a, _ = sf.read(tmp_path / "a" / "mix.wav")
    b, _ = sf.read(tmp_path / "b" / "mix.wav")
    assert np.array_equal(a, b)

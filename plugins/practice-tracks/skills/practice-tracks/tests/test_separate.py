import os
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

import separate
from song import Song


def test_estimate_scales_with_length_and_cores(monkeypatch):
    monkeypatch.setattr(os, "cpu_count", lambda: 4)
    e = separate.estimate(100, "six", dev="cpu")
    assert e["seconds"] == 80 and e["practical"] and e["download_mb"] == 53
    monkeypatch.setattr(os, "cpu_count", lambda: 8)
    assert separate.estimate(100, "six", dev="cpu")["seconds"] == 45
    assert not separate.estimate(100, "vocals", dev="cpu")["practical"]
    assert separate.estimate(100, "vocals", dev="cuda")["practical"]


@pytest.mark.slow
def test_separate_six_then_cached(tmp_path, monkeypatch):
    """Runs Demucs on a 4-bar test song (about 15 s on 4 cores). Set PRACTICE_TRACKS_TEST_MODELS to a folder
    that already holds htdemucs_6s to skip the 53 MB download."""
    from testsong import make_song
    models = os.environ.get("PRACTICE_TRACKS_TEST_MODELS")
    if models:
        monkeypatch.setattr(separate, "models_dir", lambda: Path(models))
    monkeypatch.setenv("PRACTICE_TRACKS_OUT", str(tmp_path / "out"))
    make_song(tmp_path / "song", bars=4)
    s = Song.from_audio(tmp_path / "song" / "mix.wav")
    r = separate.separate(s, "six")
    assert not r["cached"] and set(r["files"]) == {"vocals", "drums", "bass", "guitar", "piano", "other"}
    total = sum(sf.read(str(s.path(f)))[0] for f in r["files"].values())
    mix, _ = sf.read(str(s.audio))
    n = min(len(total), len(mix))
    # The stems add back up to the song. Demucs keeps less of this synthetic sound than of real music:
    # 0.92 here, 0.9987 on the CC-BY song of the research (research/practice-tracks/README.md).
    assert np.corrcoef(total[:n].ravel(), mix[:n].ravel())[0, 1] > 0.85
    again = separate.separate(Song.load(s.folder), "six")
    assert again["cached"] and again["files"] == r["files"]

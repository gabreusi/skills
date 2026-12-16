import shutil

import numpy as np
import pytest
import soundfile as sf

import practice
from song import SR, Song

STEMS = ("guitar", "bass", "vocals", "drums")


@pytest.fixture
def songdir(song, tmp_path, monkeypatch):
    """The test song with its true stems registered as if separated (no model run)."""
    monkeypatch.setenv("PRACTICE_TRACKS_OUT", str(tmp_path / "out"))
    folder, truth = song
    s = Song.from_audio(folder / "mix.wav")
    stems = s.path("stems/six")
    stems.mkdir(parents=True, exist_ok=True)
    for st in STEMS:
        shutil.copy(folder / f"gt_{st}.wav", stems / f"{st}.wav")
    s.data["stems"]["six"] = {"model": "truth", "files": {st: f"stems/six/{st}.wav" for st in STEMS}}
    s.save()
    return s, folder, truth


def mono(path):
    x, sr = sf.read(str(path))
    assert sr == SR
    return x.mean(axis=1) if x.ndim == 2 else x


def corr(a, b):
    n = min(len(a), len(b))
    return float(np.corrcoef(a[:n], b[:n])[0, 1])


def test_parse_time():
    assert practice.parse_time("80") == 80
    assert practice.parse_time("1:20.5") == 80.5
    assert practice.parse_time("0:01:20") == 80
    assert practice.parse_time(None) is None
    with pytest.raises(ValueError):
        practice.parse_time("1m20")


def test_without_guitar_is_the_rest(songdir):
    s, folder, _ = songdir
    r = practice.build(s, without=["guitar"], fmt="wav")
    rest = sum(mono(folder / f"gt_{x}.wav") for x in ("bass", "vocals", "drums"))
    assert corr(mono(r["path"]), rest) > 0.999
    assert r["file"] == "practice/no-guitar.wav"


def test_only_guitar(songdir):
    s, folder, _ = songdir
    r = practice.build(s, only=["guitar"], fmt="wav")
    assert corr(mono(r["path"]), mono(folder / "gt_guitar.wav")) > 0.999


def test_gain_keeps_the_stem_quieter(songdir):
    s, folder, _ = songdir
    out = mono(practice.build(s, gains={"guitar": -12}, fmt="wav")["path"])
    g = mono(folder / "gt_guitar.wav")
    rest = sum(mono(folder / f"gt_{x}.wav") for x in ("bass", "vocals", "drums"))
    n = min(len(out), len(g))
    coef, *_ = np.linalg.lstsq(np.stack([g[:n], rest[:n]], axis=1), out[:n], rcond=None)
    assert coef[0] / coef[1] == pytest.approx(10 ** (-12 / 20), rel=0.02)


def test_speed_changes_the_length(songdir):
    s, _, _ = songdir
    r = practice.build(s, speed=0.75, fmt="wav")
    assert r["seconds"] == pytest.approx(s.data["duration"] / 0.75, abs=0.1)
    assert r["file"] == "practice/full_speed75.wav"


def test_section_loop_and_count_in(songdir):
    s, _, truth = songdir
    bar = truth["bar_seconds"]
    r = practice.build(s, start=bar, end=3 * bar, loop=3, fmt="wav")
    assert r["seconds"] == pytest.approx(6 * bar, abs=0.05)
    r = practice.build(s, start=bar, end=3 * bar, count_in=1, bpm=100, speed=0.5, fmt="wav")
    assert r["seconds"] == pytest.approx(2 * bar / 0.5 + 4 * 60 / 50, abs=0.1)
    assert "countin1" in r["file"] and "speed50" in r["file"]


@pytest.mark.parametrize("rubberband", [True, False])
def test_transpose_an_octave(tmp_path, monkeypatch, rubberband):
    if rubberband and not practice.has_rubberband():
        pytest.skip("ffmpeg without rubberband")
    monkeypatch.setenv("PRACTICE_TRACKS_OUT", str(tmp_path / "out"))
    monkeypatch.setattr(practice, "has_rubberband", lambda: rubberband)
    t = np.arange(2 * SR) / SR
    sf.write(str(tmp_path / "a440.wav"), 0.5 * np.sin(2 * np.pi * 440 * t), SR)
    r = practice.build(Song.from_audio(tmp_path / "a440.wav"), semitones=12, fmt="wav")
    x = mono(r["path"])[SR // 4: -SR // 4]
    spec = np.abs(np.fft.rfft(x * np.hanning(len(x))))
    peak = np.fft.rfftfreq(len(x), 1 / SR)[spec.argmax()]
    assert peak == pytest.approx(880, abs=5)
    assert r["seconds"] == pytest.approx(2.0, abs=0.05)


def test_mistakes_are_explained(songdir, tmp_path):
    s, _, _ = songdir
    with pytest.raises(ValueError, match="needs the tempo"):
        practice.build(s, count_in=1)
    with pytest.raises(ValueError, match="unknown stem"):
        practice.build(s, without=["piano"])
    with pytest.raises(ValueError, match="not both"):
        practice.build(s, without=["guitar"], only=["bass"])
    with pytest.raises(ValueError, match="nothing to play"):
        practice.build(s, without=list(STEMS))
    with pytest.raises(ValueError, match="outside the song"):
        practice.build(s, start="9:00")


def test_song_json_keeps_one_entry_per_file(songdir):
    s, _, _ = songdir
    practice.build(s, without=["guitar"], fmt="wav")
    practice.build(s, without=["guitar"], fmt="wav")
    files = [e["file"] for e in Song.load(s.folder).data["practice"]]
    assert files == ["practice/no-guitar.wav"]

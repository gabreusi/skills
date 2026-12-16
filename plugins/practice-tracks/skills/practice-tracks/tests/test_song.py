import json
import shutil

import pytest

from song import SONG_FILE, Song, slug


@pytest.fixture(autouse=True)
def out_root(tmp_path, monkeypatch):
    monkeypatch.setenv("PRACTICE_TRACKS_OUT", str(tmp_path / "out"))


def test_slug():
    assert slug("Let's Go Fishin'") == "let-s-go-fishin"
    assert slug("Canção Nº 1 (ao vivo)") == "cancao-no-1-ao-vivo"
    assert slug("???") == "song"


def test_from_audio_makes_the_folder(song, tmp_path):
    folder, truth = song
    s = Song.from_audio(folder / "mix.wav")
    assert (s.folder / SONG_FILE).exists() and s.audio.exists()
    assert s.folder.name == "mix"
    assert abs(s.data["duration"] - (truth["duration"] + 1.0)) < 0.01
    assert json.loads((s.folder / SONG_FILE).read_text())["sha256"] == s.data["sha256"]


def test_same_file_finds_the_same_folder(song, tmp_path):
    folder, _ = song
    copy = tmp_path / "elsewhere" / "renamed.wav"
    copy.parent.mkdir()
    shutil.copy(folder / "mix.wav", copy)
    assert Song.from_audio(folder / "mix.wav").folder == Song.from_audio(copy).folder


def test_different_file_same_name_gets_its_own_folder(song, tmp_path):
    folder, _ = song
    other = tmp_path / "b" / "mix.wav"
    other.parent.mkdir()
    shutil.copy(folder / "gt_bass.wav", other)
    a, b = Song.from_audio(folder / "mix.wav"), Song.from_audio(other)
    assert a.folder != b.folder and b.folder.name == "mix-2"


def test_resolve_accepts_folder_json_or_audio(song):
    folder, _ = song
    s = Song.from_audio(folder / "mix.wav")
    for ref in (s.folder, s.folder / SONG_FILE, folder / "mix.wav"):
        assert Song.resolve(ref).folder == s.folder
    with pytest.raises(FileNotFoundError):
        Song.resolve(folder / "nope.wav")


def test_stems_needs_a_separation(song):
    folder, _ = song
    with pytest.raises(LookupError):
        Song.from_audio(folder / "mix.wav").stems()

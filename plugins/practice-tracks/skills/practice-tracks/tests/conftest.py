import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))


@pytest.fixture(scope="session")
def song(tmp_path_factory):
    """The 8-bar synthetic song (Am F C G x2, 100 BPM) and its truth."""
    from testsong import make_song
    folder = tmp_path_factory.mktemp("song")
    return folder, make_song(folder)


@pytest.fixture(autouse=True)
def isolated_home(tmp_path, monkeypatch):
    """Tests never touch the user's data folder, unless PRACTICE_TRACKS_HOME is set on purpose."""
    if not os.environ.get("PRACTICE_TRACKS_TEST_REAL_HOME"):
        monkeypatch.setenv("PRACTICE_TRACKS_HOME", str(tmp_path / "home"))

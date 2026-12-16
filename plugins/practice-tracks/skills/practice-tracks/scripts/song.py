"""song.py: one folder per song, with a song.json that every step adds to.

    ./practice-tracks/<song-name>/
        song.json         what is known about the song and every file made from it
        source.wav        the user's file, decoded once (44.1 kHz stereo)
        stems/<preset>/   separated stems, e.g. stems/six/guitar.flac
        practice/         practice audio

Paths inside song.json are relative to the song folder, so the folder can be moved. The folder is
found again from the audio file by its SHA-256, so a song is never separated twice.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import unicodedata
from pathlib import Path

SONG_FILE = "song.json"
SR = 44100


def out_root() -> Path:
    """Where song folders go: ./practice-tracks in the folder the session started in, unless overridden."""
    return Path(os.environ.get("PRACTICE_TRACKS_OUT", "practice-tracks"))


def slug(name: str) -> str:
    s = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-").lower()
    return s[:60] or "song"


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


class Song:
    def __init__(self, folder: Path, data: dict):
        self.folder = Path(folder)
        self.data = data

    # --- finding and making -------------------------------------------------------------------
    @classmethod
    def load(cls, folder: Path) -> "Song":
        folder = Path(folder)
        return cls(folder, json.loads((folder / SONG_FILE).read_text()))

    @classmethod
    def find_by_hash(cls, digest: str) -> "Song | None":
        root = out_root()
        if not root.is_dir():
            return None
        for f in sorted(root.glob(f"*/{SONG_FILE}")):
            try:
                if json.loads(f.read_text()).get("sha256") == digest:
                    return cls.load(f.parent)
            except (OSError, json.JSONDecodeError):
                continue
        return None

    @classmethod
    def from_audio(cls, audio: Path) -> "Song":
        """The song folder for this audio file: the existing one if the same file was seen before."""
        audio = Path(audio).resolve()
        if not audio.is_file():
            raise FileNotFoundError(f"no such audio file: {audio}")
        digest = sha256(audio)
        found = cls.find_by_hash(digest)
        if found:
            return found
        base = out_root() / slug(audio.stem)
        folder, n = base, 2
        while (folder / SONG_FILE).exists():
            folder = base.with_name(f"{base.name}-{n}")
            n += 1
        folder.mkdir(parents=True, exist_ok=True)
        decode(audio, folder / "source.wav")
        song = cls(folder, {
            "version": 1,
            "title": audio.stem,
            "source": str(audio),
            "sha256": digest,
            "audio": "source.wav",
            "duration": round(duration(folder / "source.wav"), 3),
            "stems": {},
            "practice": [],
            "analysis": {},
        })
        song.save()
        return song

    @classmethod
    def resolve(cls, ref: str | Path) -> "Song":
        """A song from a song folder, its song.json, or the original audio file."""
        p = Path(ref)
        if p.is_dir() and (p / SONG_FILE).exists():
            return cls.load(p)
        if p.name == SONG_FILE and p.exists():
            return cls.load(p.parent)
        if p.is_file():
            return cls.from_audio(p)
        raise FileNotFoundError(f"not a song folder or an audio file: {ref}")

    # --- reading and writing ------------------------------------------------------------------
    def save(self) -> None:
        tmp = self.folder / (SONG_FILE + ".tmp")
        tmp.write_text(json.dumps(self.data, indent=1, ensure_ascii=False))
        tmp.replace(self.folder / SONG_FILE)

    def path(self, rel: str) -> Path:
        return self.folder / rel

    def rel(self, path: Path) -> str:
        return Path(path).resolve().relative_to(self.folder.resolve()).as_posix()

    @property
    def audio(self) -> Path:
        return self.path(self.data["audio"])

    def stems(self, preset: str | None = None) -> tuple[str, dict[str, Path]]:
        """(preset, {stem: path}) for the given preset, or the best one available (six before vocals)."""
        have = self.data.get("stems", {})
        order = [preset] if preset else ["six", "vocals", *have]
        for p in order:
            if p in have and all(self.path(f).exists() for f in have[p]["files"].values()):
                return p, {s: self.path(f) for s, f in have[p]["files"].items()}
        raise LookupError(f"no separated stems{f' for preset {preset}' if preset else ''}: run `pt.py separate` first")


def decode(src: Path, dst: Path) -> None:
    """Any format ffmpeg reads -> 44.1 kHz stereo 16-bit WAV."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", str(src), "-vn",
                        "-ac", "2", "-ar", str(SR), "-c:a", "pcm_s16le", str(dst)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f"ffmpeg could not read {src}: {r.stderr.strip()[:300]}")


def duration(path: Path) -> float:
    import soundfile as sf
    return sf.info(str(path)).duration

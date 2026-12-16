"""separate.py: split a song into stems with audio-separator, once per song and preset.

`estimate` says how long it will take before anything runs; `separate` reuses stems already made for
the same audio file (matched by SHA-256) unless `force`.
"""
from __future__ import annotations

import contextlib
import io
import logging
import os
import shutil
import time

from common import MODELS, models_dir, quiet_libraries
from song import Song

# Seconds of work per second of audio, plus a fixed start-up (model load). Timed in this project unless "guess".
STARTUP = 10
SPEED = {
    ("cpu", "six"): (0.7, "measured on 4 CPU cores: 87 s for a 133 s song"),
    ("cpu", "vocals"): (9.0, "lower bound measured on 4 CPU cores (stopped after 20 min)"),
    ("cuda", "six"): (0.1, "guess"),
    ("cuda", "vocals"): (0.3, "guess"),
    ("mps", "six"): (0.4, "guess"),
    ("mps", "vocals"): (1.5, "guess"),
}


def device() -> str:
    try:
        import torch
        if torch.cuda.is_available():
            return "cuda"
        if getattr(torch.backends, "mps", None) and torch.backends.mps.is_available():
            return "mps"
    except Exception:
        pass
    return "cpu"


def estimate(seconds: float, preset: str, dev: str | None = None) -> dict:
    dev = dev or device()
    factor, basis = SPEED[(dev, preset)]
    if dev == "cpu":
        factor *= 4 / max(1, os.cpu_count() or 1)
    download = 0 if (models_dir() / MODELS[preset]["file"]).exists() else MODELS[preset]["size_mb"]
    return {"preset": preset, "device": dev, "seconds": round(STARTUP + seconds * factor), "basis": basis,
            "download_mb": download, "practical": not (dev == "cpu" and preset == "vocals")}


def separate(song: Song, preset: str = "six", force: bool = False) -> dict:
    have = song.data.get("stems", {}).get(preset)
    if have and not force and all(song.path(f).exists() for f in have["files"].values()):
        return {"song": str(song.folder), "preset": preset, "cached": True, "files": have["files"]}

    quiet_libraries()
    from audio_separator.separator import Separator

    out = song.path(f"stems/{preset}")
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    names = {s.capitalize(): s for s in MODELS[preset]["stems"]}
    models_dir().mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    with contextlib.redirect_stdout(io.StringIO()):
        sep = Separator(model_file_dir=str(models_dir()), output_dir=str(out), output_format="FLAC",
                        log_level=logging.WARNING)
        sep.load_model(model_filename=MODELS[preset]["file"])
        written = sep.separate(str(song.audio), custom_output_names=names)
    elapsed = time.time() - t0

    files = {}
    for w in written:
        p = out / os.path.basename(w)
        stem = p.stem.lower()
        if stem in names.values():
            files[stem] = song.rel(p)
    missing = sorted(set(names.values()) - set(files))
    if missing:
        raise RuntimeError(f"separation did not write {missing}; wrote {sorted(os.path.basename(w) for w in written)}")
    song.data.setdefault("stems", {})[preset] = {"model": MODELS[preset]["file"], "files": files,
                                                  "seconds": round(elapsed, 1), "device": device()}
    song.save()
    return {"song": str(song.folder), "preset": preset, "cached": False, "seconds": round(elapsed, 1), "files": files}

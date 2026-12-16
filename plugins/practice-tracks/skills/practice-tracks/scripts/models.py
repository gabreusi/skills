"""models.py: download separation models into the data folder ahead of time.

audio-separator downloads a model the first time it is used; this lets setup do it once, with the
size shown first, so the first real request does not stall on a download.
"""
from __future__ import annotations

import contextlib
import io
import logging
import tempfile

from common import MODELS, models_dir, quiet_libraries


def status() -> list[dict]:
    return [{"preset": p, "file": m["file"], "size_mb": m["size_mb"], "present": (models_dir() / m["file"]).exists(),
             "note": m["note"]} for p, m in MODELS.items()]


def download(preset: str) -> dict:
    quiet_libraries()
    from audio_separator.separator import Separator

    m = MODELS[preset]
    models_dir().mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as out, contextlib.redirect_stdout(io.StringIO()):
        sep = Separator(model_file_dir=str(models_dir()), output_dir=out, log_level=logging.WARNING)
        sep.load_model(model_filename=m["file"])
    return {"preset": preset, "file": m["file"], "present": (models_dir() / m["file"]).exists(), "folder": str(models_dir())}

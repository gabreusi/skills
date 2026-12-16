"""Shared paths and output helpers for the practice-tracks scripts."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILL = HERE.parent

# Separation models the skill knows, by preset. Sizes are what the download weighs.
MODELS = {
    "six": {"file": "htdemucs_6s.yaml", "stems": ["vocals", "drums", "bass", "guitar", "piano", "other"],
            "size_mb": 53, "note": "Demucs v4, 6 stems; the default, about 0.7x the song's length on 4 CPU cores"},
    "vocals": {"file": "model_bs_roformer_ep_317_sdr_12.9755.ckpt", "stems": ["vocals", "instrumental"],
               "size_mb": 610, "note": "BS-RoFormer; best vocals/instrumental split, needs a GPU (CUDA or Apple MPS)"},
}


def home() -> Path:
    """Where the skill keeps its environment and models: ${CLAUDE_PLUGIN_DATA}, passed as PRACTICE_TRACKS_HOME."""
    h = os.environ.get("PRACTICE_TRACKS_HOME")
    return Path(h).expanduser() if h else Path.home() / ".practice-tracks"


def models_dir() -> Path:
    return home() / "models"


def emit(obj) -> None:
    """Print a result as JSON on stdout (the skill reads it)."""
    json.dump(obj, sys.stdout, indent=1, ensure_ascii=False, default=str)
    sys.stdout.write("\n")


def quiet_libraries() -> None:
    """Keep library warnings off stdout and stderr so the JSON stays readable."""
    import logging
    import warnings

    warnings.filterwarnings("ignore")
    os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "3")
    logging.getLogger().setLevel(logging.ERROR)
    logging.basicConfig(level=logging.ERROR)  # basic-pitch logs to the root logger on import

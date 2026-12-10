import io
import sys
from copy import deepcopy
from pathlib import Path

import numpy as np
import pytest
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from pixelart import spec as specmod  # noqa: E402

EXAMPLES = ROOT / "examples"


def png(rgba):
    buf = io.BytesIO()
    Image.fromarray(np.asarray(rgba, np.uint8), "RGBA").save(buf, format="PNG")
    return buf.getvalue()


def ids(diags, severity=None):
    return {d.id for d in diags if severity is None or d.severity == severity}


def sprite_raw(**over):
    """Minimal valid 8x8 sprite spec (dict) for tests."""
    raw = {"style": "modern", "canvas": [8, 8], "palette": "db16", "outline": "none",
           "regions": "\n".join(["........", "..AAAA..", ".AAAAAA.", ".AAAAAA.",
                                 ".AAAAAA.", ".AAAAAA.", "..AAAA..", "........"]),
           "legend": {"A": "m"}, "materials": {"m": {"ramp": [1, 4, 9, 14], "volume": "sphere"}}}
    raw.update(deepcopy(over))
    return raw


@pytest.fixture
def prepare():
    def make(**over):
        return specmod.prepare(sprite_raw(**over), EXAMPLES)
    return make

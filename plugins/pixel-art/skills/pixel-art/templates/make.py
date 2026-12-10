"""make.py: builds one piece from its layer sources. Copy to the work folder and edit.

Run:  PYTHONPATH=<skill>/scripts <python> make.py [stage]
      <python> = <skill>/.venv/bin/python if it exists, else
                 uv run --with numpy --with pillow --with pyyaml python
Every element is one function that fills one layer with the method chosen for it in
art-direction.md. Fixes go here (or in layers/*.txt, or as patches/NN-<slug>.txt made with
scripts/patch.py), never into the PNGs in out/.
"""
import sys
from pixkit import Roles, Piece
from pixkit import draw, organic, noise, shade, grid, trace, raster
from pixkit.sdf import Scene
from pixkit.mannequin import Mannequin

STAGE = sys.argv[1] if len(sys.argv) > 1 else "final"     # thumb | values | final
W, H = 64, 64

# ---- roles: values first (stage 4a), hues second (4b) ----
roles = Roles()
roles.ramp("ground", L=[0.22, 0.32, 0.42])
roles.ramp("figure", L=[0.30, 0.48, 0.66, 0.80])
roles.add("ink", L=0.12)
if STAGE != "values":
    roles.set_hue("ground", hue=140, chroma=0.05, hue_shift=-10)
    roles.set_hue("figure", hue=30, chroma=0.09, hue_shift=-12)

piece = Piece(W, H, roles, name="piece", kind="scene")


def ground():
    L = piece.layer("ground", z=0, method="index-buffer", source="make.py:ground")
    yy, xx = __import__("numpy").mgrid[0:H, 0:W]
    m = yy > 40
    L.buf[:] = draw.ramp_bands(m, -yy.astype(float), roles.ramps["ground"], seam=1.5, seed=1)


def figure():
    L = piece.layer("figure", z=10, method="hand-grid", source="layers/figure.txt", tags={"figure"})
    arr = grid.from_ascii(open("layers/figure.txt").read(), {"a": "figure.1", "b": "figure.3", "o": "ink"}, roles)
    L.paste(arr, 28, 24)


ground()
# figure()
if STAGE == "final":
    piece.apply_patches("patches")      # hand fixes (scripts/patch.py); stale ones are reported, not applied
piece.export("out" if STAGE == "final" else f"out-{STAGE}")

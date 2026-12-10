"""make.py for a piece that starts from an exemplar. Copy to the work folder as make.py.

Run:  PYTHONPATH=<skill>/scripts <python> make.py
The piece is a hand grid: layers/<name>.txt holds it as letters, and this file only loads the grid,
makes one role per colour of the exemplar and exports. Nothing here places a pixel. To change the
piece, edit the letters. Recipe: playbooks/from-an-exemplar.md.
"""
from pathlib import Path

from pixkit import Roles, Piece, grid
import exemplar

NAME = "piece"                    # the piece's name
EXEMPLAR = "name-of-the-exemplar"  # as `exemplar.py list` prints it, or the path of its folder

_, legend = exemplar.load(EXEMPLAR)
src = Path("layers") / f"{NAME}.txt"
if not src.exists():              # first run: start from the exemplar's own rows
    src.parent.mkdir(exist_ok=True)
    src.write_text(exemplar.load(EXEMPLAR)[0] + "\n")
text = "\n".join(r for r in src.read_text().splitlines() if r and not r.startswith("#"))

roles = Roles()
for ch, hx in legend.items():     # one role per colour, named by its letter: only the exemplar's colours exist
    roles.add(f"c.{ch}", 0, hex=hx)
arr = grid.from_ascii(text, {ch: f"c.{ch}" for ch in legend}, roles)
piece = Piece(arr.shape[1], arr.shape[0], roles, name=NAME, kind="sprite")
L = piece.layer(NAME, z=10, method="hand-grid", source=str(src), tags={"figure"})
L.paste(arr, 0, 0)
piece.apply_patches("patches")
piece.export("out")

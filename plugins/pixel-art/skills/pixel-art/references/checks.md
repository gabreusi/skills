# check.py detectors

`python scripts/check.py out/<name>-1x.png --manifest out/manifest.json` (any PNG works without a
manifest; add `--kind scene|sprite|tile`, `--figure mask.png`, `--ground "#hex"` as needed).
Output lines: `DETECTOR LEVEL x,y,w,h message`. Exit 1 when anything is flagged. Look at each box
zoomed (`scripts/view.py png --crop x,y,w,h --zoom 12`). Fix it in the source, or explain it in the
"Check flags explained" table of art-direction.md. Silence does not mean good.

| detector | flags | typical fix |
|---|---|---|
| repeat | 3+ near-identical silhouettes (flips too), or 3+ identical peaks along one edge (a treeline) | vary shape, size, value and layer of each copy |
| void | a region with under a quarter of the typical detail density, 6%+ of the canvas (canvases 48x48+) | lower contrast near the focus instead of emptying; or explain negative space |
| stray | a pixel whose 8 neighbours are one other colour inside a flat plane | remove, or make it a cluster with a role (a blade or strand tip is one); tag star layers `allow_isolated` |
| unlit | a bright surface far from every source (scenes; daylight scenes skipped without a manifest) | dim it into the scene key or add a visible source; tag sources `emissive` |
| pool | a light pool darker than the ground around it (layers/roles tagged `pool`, else a warm patch hugging a ground colour) | raise the pool's L above the ground |
| separation | figure mean L within 0.09 of the ring around it, or 60%+ of its edge merging | change the figure's or the ground's values; add a rim or an outline where it merges |
| jaggy | an irregular stair run on the silhouette, the `figure`, `smooth` layers or 1-px line colours | make the run lengths progress evenly (e.g. 3,3,2,2,1 not 3,1,3) |
| double | an L-corner pixel in a 1-px line that can go without breaking the line | delete it (right angles with straight arms are kept) |
| near-dup | two colours under 0.025 OKLab apart | merge them, separate them, or list the pair in `piece.near_ok` |
| pillow | value follows distance to the outline and is dark on every side | shade from one light direction (`shade.shade_mask`, `sdf`) |

## Tags that make the detectors precise
- Layer tags (`piece.layer(..., tags={...})`): `figure` (separation, jaggy, pillow), `emissive`
  (sources for unlit/pool), `allow_isolated` (stars, sparks), `smooth` (jaggy on that layer), `pool`.
- Role tags (`roles.ramp(..., tags=("emissive",))`): `emissive`, `sky`, `pool`, `allow_isolated`.
- `Piece(kind=...)`: `scene` enables unlit and pool; `tile` disables repeat.
- `piece.override` pixels are never flagged as stray (they are deliberate).

## Other checks worth running
- `python scripts/pxl.py validate --png out/<name>-1x.png --style nes --palette nes` for hardware
  limits (colours per tile or sprite, palette membership) when a hardware style is requested.
- Counting: write three lines of numpy (head height in px, colour count, figure share of frame).

"""spec -> render -> encode -> re-read -> validate -> write (only if no ERROR) -> preview."""
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import PIL
import yaml

from . import anim, preview, render, spec as specmod, validate as val, __version__
from .errors import SpecError


def environment():
    return {"python": platform.python_version(), "pillow": PIL.__version__, "numpy": np.__version__,
            "pyyaml": yaml.__version__, "pixelart": __version__}


def sha(data):
    return hashlib.sha256(data).hexdigest()


def deliverables(asset):
    """Return {filename: bytes} for the asset plus the list of images that must validate."""
    s = asset.spec
    name = s.get("name", "asset")
    mode = s["export"]["mode"]
    files, check = {}, []
    if "files" in asset.extra:  # tileset / scene builders provide their own outputs
        files.update(asset.extra["files"])
        check = asset.extra["validate"]
        return files, check
    frames = [render.encode(render.to_image(fr, asset.colors, mode)) for fr in asset.frames]
    check = frames
    if len(asset.frames) == 1:
        files[f"{name}.png"] = frames[0]
    else:
        image, meta = anim.sheet(asset, mode)
        files[f"{name}-sheet.png"] = render.encode(image)
        files[f"{name}-sheet.json"] = (json.dumps(meta, indent=1) + "\n").encode()
        files[f"{name}.apng"] = anim.apng_bytes(asset)
        gif, problem = anim.gif_bytes(asset)
        if gif:
            files[f"{name}.gif"] = gif
        if problem:
            asset.extra.setdefault("notes", []).append(problem)
        files[f"{name}-frame0.png"] = frames[0]
    return files, check


def run(path, out_dir=None, write=True):
    """Full pipeline for one spec. Returns a result dict; never raises on SpecError."""
    path = Path(path)
    result = {"spec": str(path), "environment": environment()}
    try:
        s = specmod.load(path)
        asset = render.render(s)
        files, check = deliverables(asset)
        diags = val.validate(check, s, asset)
    except SpecError as exc:
        d = exc.diagnostic
        result.update(status="rejected", diagnostics=[d.as_dict()], summary={"status": "rejected", "errors": 1,
                                                                             "warnings": 0, "unjustified": 0})
        return result
    for note in asset.extra.get("notes", []):
        message, frame = note if isinstance(note, tuple) else (note, 0)
        diags.append(val.Diagnostic("FMT-04", message, "WARN", frame=frame,
                                    justification=s["warnings"].get("FMT-04", "")))
    summary = val.summary(diags)
    result.update(name=s["name"], style=s["style"], mode=s["mode"], kind=s["kind"], canvas=s["canvas"],
                  light=s["_light"], light_file=s["_light_path"], light_hash=s["_light_hash"],
                  frames=len(asset.frames), summary=summary, status=summary["status"],
                  diagnostics=[d.as_dict() for d in diags],
                  colors_used=_used(asset), palette_size=len(asset.colors),
                  unused_justifications=sorted(set(s["warnings"]) - {d.id for d in diags if d.severity == "WARN"}))
    if write and out_dir:
        out = Path(out_dir)
        out.mkdir(parents=True, exist_ok=True)
        board = preview.build(asset)
        if summary["status"] == "rejected":
            board.save(out / f"{s['name']}-REJECTED-preview.png")
            result["files"] = {}
        else:
            hashes = {}
            for fname, data in files.items():
                (out / fname).write_bytes(data)
                hashes[fname] = sha(data)
            board.save(out / f"{s['name']}-preview.png")
            light_map = preview.light_map(asset)
            if light_map is not None:
                light_map.save(out / f"{s['name']}-light.png")
            if s["repeat"] and len(asset.frames) == 1:
                preview.scale(preview.on("checker", preview.tiled(render.to_image(asset.frames[0], asset.colors, "RGBA"))),
                              4).save(out / f"{s['name']}-tiled3x3.png")
            result["files"] = hashes
        (out / f"{s['name']}-report.json").write_text(json.dumps(result, indent=1, default=str) + "\n")
    return result


def _used(asset):
    used = set()
    for fr in asset.frames:
        used |= set(np.unique(fr.indices[fr.mask]).tolist())
    return sorted(int(u) for u in used)

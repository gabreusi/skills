#!/usr/bin/env python3
"""construction.py: construction sheets, the researched knowledge of how a subject is built.

  construction.py find "SUBJECT" [...] [--web yes|no]   the whole sheet for each subject, or what to do when there is none
  construction.py show SUBJECT [--variant a,b]          one sheet, whole, numbers filled in
  construction.py list                                  the coverage map: every subject and its state
  construction.py landmarks SUBJECT --unit-px N --origin X,Y [--variant a,b] [--set value=number,...]
                                                        the landmarks in canvas pixels; --set gives a value the piece's own number
  construction.py sketch SUBJECT|FILE --out PNG [--steps] [--variant a,b]        the guides alone, a panel per variant
        [--unit-px N --origin X,Y --canvas WxH [--over PIECE.png] [--zoom 4]]    ... or on a piece's own pixels
  construction.py proof SUBJECT --piece PNG --out PNG [--variant a,b] [--label TEXT]
                                                        sketch, piece and shape facts on one image, for the owner
  construction.py check [SUBJECT|FILE ...]              the template's checker (default: every sheet in every scope)
  construction.py add FILE [--sources FILE] [--scope user|project|plugin] [--force]
                                                        check a new sheet and store it (default scope: research.store of
                                                        the config, else user); sources go to the private index
  construction.py defect SUBJECT "FIELD: what could not be applied"              a maker's note for the next research pass

A sheet restates how artists construct a subject (format: templates/construction-sheet.yaml, made
by playbooks/research-a-construction.md). Sheets are read from the plugin (generic ones that ship),
then the user scope, then the project scope; a later scope wins for one subject. Addresses and
names of sources never enter a sheet: `add` files them under <user scope>/constructions/private/.
Exit codes of `find`: 0 every subject has a sheet, 2 one has none and research can run, 3 one has
none and research cannot run (the piece is then marked unresearched).
Why: ../../../DESIGN.md section 15.
"""
from __future__ import annotations

import argparse
import datetime
import re
import shutil
import sys
import textwrap
from pathlib import Path

import yaml

import scopes
from pixkit import sheet as sh

STOP = {"a", "an", "the", "of", "with", "and", "in", "on", "for", "to", "view", "pixel", "art", "sprite"}
PLACEHOLDERS = {"not recorded", "not stated", "unknown", "none", "anonymous", "n/a", "various"}     # an unknown author is not a name
COMMON_HOSTS = {"medium", "substack", "blogspot", "wordpress", "tumblr", "youtube", "github", "reddit", "google"}


def user_root(env=None) -> Path:
    return scopes.user_dir(env)[0] / "constructions"


def research_config(env=None) -> dict:
    cfg, _ = scopes.load_config(env)
    return dict(scopes.DEFAULTS["research"], **(cfg.get("research") or {}))


# ---------------------------------------------------------------------- lookup
def _norm(s) -> list:
    out = []
    for t in re.findall(r"[a-z0-9]+", str(s).lower()):
        if len(t) > 3 and t.endswith("s") and not t.endswith("ss"):
            t = t[:-1]
        if t not in STOP:
            out.append(t)
    return out


def _within(a, b) -> bool:
    return bool(a) and any(b[i:i + len(a)] == a for i in range(len(b) - len(a) + 1))


def match(query: str, env=None, cwd=None) -> list:
    """[(score, subject)] best first. 3: the query is a sheet's subject, title or alias; 2: one
    contains the other as whole words; 1: they share a word (a near miss, never returned as a hit)."""
    q, out = _norm(query), []
    for subject, (_, path) in sh.paths(env, cwd).items():
        try:
            raw = yaml.safe_load(path.read_text()) or {}
        except yaml.YAMLError:
            continue
        best = 0
        for key in [subject.replace("-", " "), raw.get("title", "")] + list(raw.get("aliases") or []):
            k = _norm(key)
            if not k or not q:
                continue
            best = max(best, 3 if k == q else 2 if (_within(k, q) or _within(q, k)) else 1 if set(k) & set(q) else 0)
        if best:
            out.append((best, subject))
    return sorted(out, key=lambda t: (-t[0], t[1]))


def defects_of(subject, env=None) -> list:
    p = user_root(env) / "defects" / f"{subject}.txt"
    return [x for x in p.read_text().splitlines() if x.strip()] if p.is_file() else []


def show(subject, variants=(), env=None) -> str:
    s = sh.load(subject, env)
    return sh.text(s, variants, defects_of(s.subject, env))


def find(queries, web=None, env=None, out=print) -> int:
    code = 0
    rc = research_config(env)
    for q in queries:
        hits = match(q, env)
        top = [s for sc, s in hits if sc >= 2 and sc == hits[0][0]]
        if top and len(top) <= 2:
            for s in top:
                out(show(s, env=env))
                out("")
            rest = [s for sc, s in hits if sc >= 2 and s not in top]
            if rest:
                out(f"also matching \"{q}\": {', '.join(rest)} (`construction.py show <subject>`)\n")
            continue
        if top:
            out(f"SEVERAL SHEETS match \"{q}\": {', '.join(top)}. Pick by subject and run `construction.py show <subject>` for each one the piece needs.\n")
            continue
        near = [s for _, s in hits]
        can = rc.get("allowed", True) and web != "no"
        code = max(code, 2 if can else 3)
        _note_needed(q, env)
        out(f"NO SHEET for \"{q}\"." + (f" Near, by one word: {', '.join(near)} (`construction.py show <subject>` if one of them is what you draw)." if near else "")
            + " Sheets are named by the general kind of thing: ask again for the kind (a boy is a human figure, an oak is a tree, a hoodie is a hooded top)"
              " before concluding there is none; `construction.py list` shows every subject.")
        if can:
            out(textwrap.dedent(f"""\
                RESEARCH FIRST, THEN DRAW (the session the user talks to, with web tools):
                  start the agent `pixel-art-researcher` with: "Subject: {q}. View, size and style: <from the brief>. Page budget: {rc.get('max_pages')}."
                  It follows playbooks/research-a-construction.md, stores the sheet ({rc.get('store', 'user')} scope) and returns its subject name;
                  run `construction.py find "{q}"` again and give the maker the sheet's subject name in its task."""))
        why = "research is switched off in config (research.allowed: false)" if not rc.get("allowed", True) else "no web access here, or you are a maker (makers do not research)"
        out(textwrap.dedent(f"""\
            {'IF RESEARCH CANNOT RUN' if can else 'RESEARCH CANNOT RUN'} ({why}):
              say so in your report; write the subject's shape facts from your own knowledge in art-direction.md
              (three to five facts against its look-alikes, then as coordinates), draw from them, and mark the piece:
              a line `unresearched: {q}` in state.md and in the last lines of the report.
            """))
    return code


def _note_needed(q, env=None) -> None:
    try:
        root = user_root(env)
        root.mkdir(parents=True, exist_ok=True)
        with (root / "needed.tsv").open("a") as f:
            f.write(f"{datetime.date.today().isoformat()}\t{' '.join(_norm(q)) or q}\n")
    except OSError:
        pass


def coverage(env=None) -> str:
    """The coverage map: one line per subject with its state; `values s/c/d` counts values that are
    sourced, chosen and derived, so a sheet that rests on choices alone shows as 0/n/m."""
    rows = [("subject", "area", "state", "scope", "drawn on", "values s/c/d", "variants", "open defects")]
    have = sh.paths(env)
    for subject, (scope, path) in sorted(have.items()):
        try:
            raw = yaml.safe_load(path.read_text()) or {}
        except yaml.YAMLError:
            rows.append((subject, "?", "unreadable", scope, "", "", "", "")); continue
        rows.append((subject, str(raw.get("area", "")), f"sheet + code ({raw['code']})" if raw.get("code") else "sheet", scope,
                     str(raw.get("base") or ""), "/".join(str(v) for v in sh.basis_counts(sh.Sheet(raw)).values()), ", ".join(str(v.get("name")) for v in raw.get("variants") or []),
                     str(len(defects_of(subject, env)) or "")))
    ex = scopes.user_dir(env)[0] / "exemplars"
    for d in sorted(ex.iterdir()) if ex.is_dir() else []:
        if (d / "grid.txt").exists():
            rows.append((d.name, "", "exemplar (the owner's piece: manner, not form)", "user", "", "", "", ""))
    w = [max(len(r[i]) for r in rows) for i in range(len(rows[0]))]
    lines = ["  ".join(c.ljust(w[i]) for i, c in enumerate(r)).rstrip() for r in rows]
    p = user_root(env) / "needed.tsv"
    if p.is_file():
        asked = {}
        for line in p.read_text().splitlines():
            parts = line.split("\t")
            if len(parts) == 2 and not any(sc >= 2 for sc, _ in match(parts[1], env)):
                asked[parts[1]] = asked.get(parts[1], 0) + 1
        if asked:
            lines.append("asked for, no sheet yet: " + ", ".join(f"{k} ({n}x)" for k, n in sorted(asked.items())))
    return "\n".join(lines)


# ---------------------------------------------------------------------- the private index and the checker
def private_names(env=None, extra: Path | None = None) -> list:
    """Names a sheet must not carry: sites, authors, titles and hosts from the private source files."""
    files = sorted((user_root(env) / "private").glob("*.sources.yaml")) if (user_root(env) / "private").is_dir() else []
    names = set()
    for p in files + ([extra] if extra else []):
        try:
            data = yaml.safe_load(Path(p).read_text()) or {}
        except (OSError, yaml.YAMLError):
            continue
        for src in (data.get("sources") if isinstance(data.get("sources"), dict) else data).values():
            if not isinstance(src, dict):
                continue
            for k in ("site", "author", "title"):
                if src.get(k) and (k != "title" or len(str(src[k]).split()) >= 4):    # a short title is an ordinary phrase
                    names.add(str(src[k]).strip())
            m = re.match(r"(?:https?://)?([^/\s]+)", str(src.get("url") or ""))
            if m:
                host = m[1].lower().removeprefix("www.")
                labels = host.split(".")
                names.add(host)
                if len(labels) >= 2:
                    main = labels[-3] if len(labels) >= 3 and labels[-2] in ("co", "com") else labels[-2]
                    names.add(labels[0] if main in COMMON_HOSTS else main)
    return sorted(n for n in names if len(n) >= 4 and n.lower() not in COMMON_HOSTS and n.lower() not in PLACEHOLDERS)


def check(targets, env=None, out=print, sources: Path | None = None) -> int:
    have = sh.paths(env)
    items = list(targets) or sorted(have)
    banned = private_names(env, sources)
    ne = nw = n = 0
    for t in items:
        try:
            s = sh.load(t, env)
            E, Wn = sh.check(s, banned)
        except sh.SheetError as e:
            E, Wn, s = [str(e)], [], None
        n += 1
        ne += len(E); nw += len(Wn)
        label = f"{s.subject} [{s.scope}]" if s else str(t)
        for e in E:
            out(f"ERROR {label}: {e}")
        for w_ in Wn:
            out(f"WARN  {label}: {w_}")
    credit = f"credit check against {len(banned)} private source names" if banned else "credit check skipped: no private source index on this machine"
    out(f"check: {n} sheets, {ne} errors, {nw} warnings; {credit}")
    return 1 if ne else 0


def store_scope(env=None, out=print) -> str:
    """Where a new sheet goes when `add` names no scope: `research.store` of the config. `plugin` is for
    the plugin's owner working from a checkout, so that every researched sheet ships; in an installed
    copy (replaced on every update) it falls back to the user scope."""
    want = research_config(env).get("store", "user")
    if want == "plugin" and scopes._plugin_data_from_install(sh.plugin_dir()) is not None:
        out("note: research.store is plugin, but this is an installed copy of the plugin (replaced on update): storing in the user scope")
        return "user"
    return want


def add(path: Path, sources: Path | None, scope: str | None, force: bool, env=None, out=print) -> int:
    scope = scope or store_scope(env, out)
    s = sh.load(path, env)
    E, Wn = sh.check(s, private_names(env, sources))
    for e in E:
        out(f"ERROR {e}")
    for w_ in Wn:
        out(f"WARN  {w_}")
    if E:
        out(f"not stored: {len(E)} errors. Fix the sheet and run `add` again.")
        return 1
    dirs = dict(sh.scope_dirs(env))
    if scope == "project" and "project" not in dirs:
        dirs["project"] = scopes.project_root(env) / scopes.PROJECT_FOLDER / "constructions"
    dest = dirs[scope] / f"{s.subject}.yaml"
    if dest.exists() and not force and dest.resolve() != Path(path).resolve():
        out(f"not stored: {dest} exists; --force replaces it")
        return 1
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.resolve() != Path(path).resolve():
        shutil.copy(path, dest)
    if sources:
        priv = user_root(env) / "private"
        priv.mkdir(parents=True, exist_ok=True)
        if Path(sources).resolve() != (priv / f"{s.subject}.sources.yaml").resolve():
            shutil.copy(sources, priv / f"{s.subject}.sources.yaml")
    else:
        have = (user_root(env) / "private" / f"{s.subject}.sources.yaml").is_file()
        out("note: no --sources file; " + ("the private index keeps the one already filed for this sheet" if have
                                            else "the private index has nothing for this sheet, so the credit check cannot cover it"))
    out(f"stored: {s.subject} ({scope} scope) at {dest}")
    return 0


def defect(subject, text_, env=None, out=print) -> int:
    s = sh.load(subject, env)
    d = user_root(env) / "defects"
    d.mkdir(parents=True, exist_ok=True)
    with (d / f"{s.subject}.txt").open("a") as f:
        f.write(" ".join(str(text_).split()) + "\n")
    out(f"noted for {s.subject}: the next research pass reads it (`construction.py show {s.subject}` lists open defects)")
    return 0


# ---------------------------------------------------------------------- pictures
def landmarks(subject, unit_px, origin, variants=(), env=None) -> str:
    s = sh.load(subject, env)
    px = s.place(unit_px, origin, variants)
    u = s.unit.get("name", "unit")
    L = [f"{s.subject}" + (f" [{', '.join(variants)}]" if variants else "") + f": 1 {u} = {unit_px:g} px, origin at ({origin[0]:g}, {origin[1]:g}); a pixel's centre is at +0.5",
         "landmark           x      y   what"]
    for k, (spec, owner) in s.landmark_defs().items():
        if not s.shown(spec, owner, variants):
            continue
        for key in ((k + "_l", k + "_r") if spec.get("mirror") else (k,)):
            L.append(f"{key:<16} {px[key][0]:6.1f} {px[key][1]:6.1f}  {s.fill(spec.get('is', ''), variants)}")
    L.append("values times the unit, in px (read only the ones that are lengths; shares, counts and limits are not): "
             + ", ".join(f"{k} {v * unit_px:.1f}" for k, v in s.values(variants).items()))
    return "\n".join(L)


def _wrap(d, xy, text_, width, font, fill=(30, 30, 30), step=15):
    x, y = xy
    for line in textwrap.wrap(text_, width) or [""]:
        d.text((x, y), line, fill=fill, font=font)
        y += step
    return y


def proof(subject, piece: Path, out_path: Path, variants=(), label="", env=None, place=None) -> None:
    """One labelled image for the owner: the construction sketch, the piece, the sheet's shape facts."""
    from PIL import Image, ImageDraw
    s = sh.load(subject, env)
    sk = sh.draw(s, variants, size=(400, 480))
    art = Image.open(piece).convert("RGBA")
    z = max(1, min(480 // art.height, 520 // art.width))
    big = Image.new("RGBA", (art.width * z, art.height * z), (118, 118, 126, 255))
    big.alpha_composite(art.resize(big.size, Image.NEAREST))
    panels = [("construction sketch (guides and landmarks alone)", sk), (f"the piece, {art.width}x{art.height} at {z}x", big.convert("RGB"))]
    if place:
        over = sh.draw(s, variants, unit_px=place[0], origin=place[1], over=str(piece), zoom=z)
        panels.append(("the guides over the piece", over))
    facts = [f"{i}. {s.fill(f.get('fact'), variants)}  (against: {s.fill(f.get('against'), variants)})" for i, f in enumerate(s.raw.get("shape_facts") or [], 1)]
    W = sum(p.width for _, p in panels) + 16 * (len(panels) + 1)
    font, bold = sh._font(13), sh._font(15)
    Hh = 40 + max(p.height for _, p in panels) + 30 + 16 * (sum(len(textwrap.wrap(t, W // 7)) for t in facts) + 2) + 16
    im = Image.new("RGB", (W, Hh), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.text((16, 10), f"{label + ': ' if label else ''}sheet {s.subject}" + (f" [{', '.join(variants)}]" if variants else ""), fill=(0, 0, 0), font=bold)
    x = 16
    for name, p in panels:
        d.text((x, 34), name, fill=(70, 70, 70), font=font)
        im.paste(p, (x, 54))
        x += p.width + 16
    y = 54 + max(p.height for _, p in panels) + 12
    d.text((16, y), "Shape facts of the sheet (each should show in the piece):", fill=(0, 0, 0), font=font)
    y += 18
    for t in facts:
        y = _wrap(d, (16, y), t, W // 7, font)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    im.save(out_path)


def _pair(text_, kind=float):
    a, b = re.split(r"[,x]", text_)
    return kind(a), kind(b)


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("find"); f.add_argument("subject", nargs="+"); f.add_argument("--web", choices=("yes", "no"))
    s = sub.add_parser("show"); s.add_argument("subject"); s.add_argument("--variant", default=""); s.add_argument("--set", default="")
    sub.add_parser("list")
    l_ = sub.add_parser("landmarks"); l_.add_argument("subject"); l_.add_argument("--unit-px", type=float, required=True)
    l_.add_argument("--origin", required=True); l_.add_argument("--variant", default=""); l_.add_argument("--set", default="")
    k = sub.add_parser("sketch"); k.add_argument("subject"); k.add_argument("--out", type=Path, required=True); k.add_argument("--steps", action="store_true")
    k.add_argument("--variant", default=None); k.add_argument("--set", default=""); k.add_argument("--unit-px", type=float); k.add_argument("--origin"); k.add_argument("--canvas")
    k.add_argument("--over", type=Path); k.add_argument("--zoom", type=int, default=4)
    p = sub.add_parser("proof"); p.add_argument("subject"); p.add_argument("--piece", type=Path, required=True); p.add_argument("--out", type=Path, required=True)
    p.add_argument("--variant", default=""); p.add_argument("--set", default=""); p.add_argument("--label", default=""); p.add_argument("--unit-px", type=float); p.add_argument("--origin")
    c = sub.add_parser("check"); c.add_argument("targets", nargs="*"); c.add_argument("--sources", type=Path)
    a = sub.add_parser("add"); a.add_argument("file", type=Path); a.add_argument("--sources", type=Path)
    a.add_argument("--scope", choices=("user", "project", "plugin"), default=None); a.add_argument("--force", action="store_true")
    d = sub.add_parser("defect"); d.add_argument("subject"); d.add_argument("text")
    args = ap.parse_args(argv)
    var = tuple(v for v in (getattr(args, "variant", "") or "").split(",") if v) + tuple(v for v in (getattr(args, "set", "") or "").split(",") if v)
    try:
        if args.cmd == "find":
            return find(args.subject, args.web)
        if args.cmd == "show":
            print(show(args.subject, var))
        elif args.cmd == "list":
            print(coverage())
        elif args.cmd == "landmarks":
            print(landmarks(args.subject, args.unit_px, _pair(args.origin), var))
        elif args.cmd == "sketch":
            sheet_ = sh.load(args.subject)
            if args.unit_px:
                im = sh.draw(sheet_, var, unit_px=args.unit_px, origin=_pair(args.origin or "0,0"), canvas=_pair(args.canvas, int) if args.canvas else None,
                             over=str(args.over) if args.over else None, zoom=args.zoom)
            else:
                im = sh.sketch(sheet_, None if args.variant is None and not args.set else [",".join(var)] if args.set else list(var), steps=args.steps)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            im.save(args.out)
            print(f"{args.out}: the construction of {sheet_.subject} as guides. Look at it: does it build the subject, step by step?")
        elif args.cmd == "proof":
            proof(args.subject, args.piece, args.out, var, args.label, place=(args.unit_px, _pair(args.origin or "0,0")) if args.unit_px else None)
            print(args.out)
        elif args.cmd == "check":
            return check(args.targets, sources=args.sources)
        elif args.cmd == "add":
            return add(args.file, args.sources, args.scope, args.force)
        elif args.cmd == "defect":
            return defect(args.subject, args.text)
    except sh.SheetError as e:
        print(f"construction.py: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

"""scopes.py: where the plugin's user and project data live, and the merged config.

Three scopes, read in this order (later wins for the same key or id):
  plugin   the installed skill folders; read-only at run time (replaced on every plugin update)
  user     PIXEL_ART_HOME, else CLAUDE_PLUGIN_DATA, else the plugin data folder derived from the
           install path (~/.claude/plugins/data/<plugin>-<marketplace>/), else
           ${XDG_DATA_HOME:-~/.local/share}/pixel-art/ -- except that, with XDG_DATA_HOME unset and
           no ~/.local/share/pixel-art/ yet, an existing Claude Code data folder of this plugin is
           used, so another agent on the machine (Codex, Gemini CLI, ...) shares the user's settings,
           rules and exemplars
  project  the nearest `.pixel-art/` folder from the working directory upward (PIXEL_ART_PROJECT
           names it explicitly); new ones are created at CLAUDE_PROJECT_DIR, else the git root,
           else the working directory

CLAUDE_PLUGIN_DATA is substituted in skill bodies but is not in the environment of Bash commands
(Claude Code docs, plugins reference, "Where each variable resolves"), so SKILL.md passes it as
PIXEL_ART_HOME=${CLAUDE_PLUGIN_DATA}. Any other agent leaves the text as it is and the shell expands it
to an empty value, which counts as unset. Each scope folder holds:
  config.yaml                    mode (manual unless set), PixelLab call cap, default sizes and palette,
                                 and `output`: where work folders and finished pieces go, in which formats
  library/entries/<topic>/*.md   overlay rules, ids `local/<topic>/<slug>`
  library/disabled.yaml          plugin or user ids this scope switches off, with a reason
  palettes/*.json                locked palettes of asset sets
  constructions/*.yaml           construction sheets researched in this scope (scripts/construction.py);
                                 user scope only: private/ (source addresses), defects/, needed.tsv
  cache/                         (user scope only) merged library index and other built files

Nothing here reads or stores credentials.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path

PLUGIN = "pixel-art"
PROJECT_FOLDER = ".pixel-art"
MODES = ("manual", "pixellab", "ask")
DEFAULTS = {
    "version": 1,
    "mode": "manual",
    "pixellab": {"max_calls_per_request": 20},
    "defaults": {"size": 32, "palette": None, "max_colors": None, "display_scale": 1},
    "output": {"work_dir": "pixel-art-work",     # work folders: <work_dir>/<date>-<slug>/; a path, or `user` (the user data folder)
               "export_dir": "pixel-art",        # finished pieces, flat, with clean names; None: no export (they stay in final/)
               "formats": ["png", "gif"],        # FORMATS below; gif, frames: animations only
               "scales": [1, "preview"],         # integer scales of the exported images; `preview`: the one that reaches PREVIEW_PX
               "background": "#ffffff"},         # behind transparent pixels in a format with no alpha (jpg)
    "library": {"study_scope": "user"},
    "research": {"allowed": True, "max_pages": 8, "store": "user"},   # construction research: may it run, pages read per
                                                                      # subject, and where a new sheet is stored (user |
                                                                      # project | plugin: the plugin's owner, from a checkout)
}


FORMATS = ("png", "jpg", "webp", "gif", "aseprite", "frames")
PREVIEW_PX = 512       # `preview` scale: the smallest integer scale whose long side reaches this
MAX_SCALE = 32
LIST_KEYS = ("output.formats", "output.scales")
PATH_KEYS = ("output.work_dir", "output.export_dir")

# Every key a user may set, with what it means: `mode.py keys` prints this beside the value in force,
# so the pixel-art-config and pixel-art-setup skills explain the keys from one place.
KEYS = {
    "mode": "pipeline: manual (the skill draws by hand), pixellab (PixelLab generates on every request) or ask",
    "pixellab.max_calls_per_request": "PixelLab calls one request may make before it asks; 0: never call",
    "output.work_dir": "where a piece's work folder is made (<work_dir>/<date>-<slug>/: sources, renders, rounds). "
                       "A path, or `user`: the user data folder, out of the project",
    "output.export_dir": "where the finished piece is copied, flat, under a clean name. A path (`.`: the folder "
                         "you are in), or none: no export, the piece stays in the work folder's final/",
    "output.formats": "files exported for a finished piece: " + ", ".join(FORMATS) + " (gif and frames: animations only)",
    "output.scales": "integer scales of the exported images (1: the asset itself), and `preview`: a zoomed copy "
                     f"whose long side reaches {PREVIEW_PX} px, for looking at and sharing",
    "output.background": "#rrggbb put behind transparent pixels in a format with no transparency (jpg)",
    "defaults.size": "long side of the subject in px, or WxH, when the request gives no size",
    "defaults.palette": "none, a bundled palette name (palettes/*.json) or a path to a palette file",
    "defaults.max_colors": "none (no cap), or the most colours a piece may use",
    "defaults.display_scale": "integer scale the art is shown at (an inventory at 4x: 4); the critic judges there",
    "library.study_scope": "user or project: where \"study this piece\" saves the rules you accept",
    "research.allowed": "may the skill read web pages on how a subject is drawn when it has no construction sheet",
    "research.max_pages": "pages one research run may read per subject (2-20)",
    "research.store": "user, project or plugin: where a researched construction sheet is stored",
}


def _plugin_data_from_install(here: Path) -> Path | None:
    """~/.claude/plugins/data/<id>/ when this file sits in ~/.claude/plugins/cache/<mkt>/<plugin>/<ver>/.

    <id> is `<plugin>@<marketplace>` with every character other than a letter, digit, `_` or `-`
    replaced by `-` (Claude Code docs, plugins reference, environment variables)."""
    parts = here.resolve().parts
    for i in range(len(parts) - 3):
        if parts[i] == "plugins" and parts[i + 1] == "cache" and i + 3 < len(parts):
            mkt, plugin = parts[i + 2], parts[i + 3]
            pid = re.sub(r"[^A-Za-z0-9_-]", "-", f"{plugin}@{mkt}")
            return Path(*parts[:i + 1]) / "data" / pid
    return None


def _claude_data_folder(home: Path) -> Path | None:
    """An existing ~/.claude/plugins/data/pixel-art-<marketplace>/ that holds the user's data; with
    several, the one changed last."""
    base = home / ".claude" / "plugins" / "data"
    found = [p for p in base.glob(f"{PLUGIN}-*") if p.is_dir()
             and any((p / n).exists() for n in ("config.yaml", "library", "exemplars", "constructions"))]
    return max(found, key=lambda p: p.stat().st_mtime) if found else None


def user_dir(env=None, here: Path | None = None) -> tuple[Path, str]:
    """The user-scope folder and how it was chosen."""
    env = os.environ if env is None else env
    if env.get("PIXEL_ART_HOME"):
        return Path(env["PIXEL_ART_HOME"]).expanduser(), "PIXEL_ART_HOME"
    if env.get("CLAUDE_PLUGIN_DATA"):
        return Path(env["CLAUDE_PLUGIN_DATA"]).expanduser(), "CLAUDE_PLUGIN_DATA"
    derived = _plugin_data_from_install(here or Path(__file__))
    if derived is not None:
        return derived, "plugin data folder (derived from the install path)"
    home = Path(env.get("HOME", str(Path.home()))).expanduser()
    if env.get("XDG_DATA_HOME"):
        return Path(env["XDG_DATA_HOME"]).expanduser() / PLUGIN, "XDG data folder (not run from an installed plugin)"
    xdg = home / ".local" / "share" / PLUGIN
    if not xdg.exists():
        claude = _claude_data_folder(home)
        if claude is not None:
            return claude, "Claude Code data folder of this plugin (shared with other agents)"
    return xdg, "XDG data folder (not run from an installed plugin)"


def project_dir(env=None, cwd: Path | None = None) -> Path | None:
    """The existing project-scope folder, or None."""
    env = os.environ if env is None else env
    if env.get("PIXEL_ART_PROJECT"):
        return Path(env["PIXEL_ART_PROJECT"]).expanduser()
    d = Path(cwd or os.getcwd()).resolve()
    for p in [d, *d.parents]:
        if (p / PROJECT_FOLDER).is_dir():
            return p / PROJECT_FOLDER
    return None


def project_root(env=None, cwd: Path | None = None) -> Path:
    """Where a new project-scope folder is created."""
    env = os.environ if env is None else env
    if env.get("PIXEL_ART_PROJECT"):
        return Path(env["PIXEL_ART_PROJECT"]).expanduser().parent
    if env.get("CLAUDE_PROJECT_DIR"):
        return Path(env["CLAUDE_PROJECT_DIR"])
    cwd = Path(cwd or os.getcwd())
    try:
        top = subprocess.run(["git", "-C", str(cwd), "rev-parse", "--show-toplevel"],
                             capture_output=True, text=True, timeout=5)
        if top.returncode == 0 and top.stdout.strip():
            return Path(top.stdout.strip())
    except (OSError, subprocess.SubprocessError):
        pass
    return cwd


def scope_dirs(env=None, cwd: Path | None = None) -> dict[str, Path | None]:
    return {"user": user_dir(env)[0], "project": project_dir(env, cwd)}


def cache_dir(env=None) -> Path:
    return user_dir(env)[0] / "cache"


def _merge(a: dict, b: dict) -> dict:
    out = dict(a)
    for k, v in (b or {}).items():
        out[k] = _merge(out[k], v) if isinstance(v, dict) and isinstance(out.get(k), dict) else v
    return out


def read_yaml(path: Path) -> dict:
    import yaml
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text()) or {}
    if not isinstance(data, dict):
        raise ValueError(f"{path}: not a mapping")
    return data


def load_config(env=None, cwd: Path | None = None) -> tuple[dict, list[tuple[str, Path]]]:
    """Defaults, then user config.yaml, then project config.yaml. Returns (config, files read)."""
    cfg, used = dict(DEFAULTS), []
    for scope, d in (("user", user_dir(env)[0]), ("project", project_dir(env, cwd))):
        if d is None:
            continue
        p = d / "config.yaml"
        if p.is_file():
            cfg = _merge(cfg, read_yaml(p))
            used.append((scope, p))
    return cfg, used


def get_key(data: dict, key: str, default=None):
    node = data
    for k in key.split("."):
        if not isinstance(node, dict) or k not in node:
            return default
        node = node[k]
    return node


def origin(key: str, env=None, cwd: Path | None = None) -> str:
    """Which scope the value in force of a dotted key comes from: project, user or default."""
    missing = object()
    for scope, d in (("project", project_dir(env, cwd)), ("user", user_dir(env)[0])):
        if d is not None and get_key(read_yaml(d / "config.yaml"), key, missing) is not missing:
            return scope
    return "default"


def output_dirs(env=None, cwd: Path | None = None) -> dict:
    """The work root and the export folder as absolute paths, with the scope each value came from.

    A relative path set by a project's config starts at the project root (the folder that holds
    `.pixel-art/`), so the whole team gets the same place; one from the user's config, or the default,
    starts at `cwd` (the folder the session works in). `~` is the home folder. `work_dir: user` is
    `<user data folder>/work`. `export_dir: None` is no export."""
    env = os.environ if env is None else env
    cwd = Path(cwd or os.getcwd())
    cfg, _ = load_config(env, cwd)
    home = env.get("HOME") or str(Path.home())
    out = {}
    for name, key in (("work", "output.work_dir"), ("export", "output.export_dir")):
        value, src = get_key(cfg, key), origin(key, env, cwd)
        if value is None:
            out[name] = {"path": None, "value": None, "from": src}
            continue
        value = str(value)
        if name == "work" and value == "user":
            path = user_dir(env)[0] / "work"
        else:
            path = Path(home + value[1:]) if value == "~" or value.startswith("~/") else Path(value)
            if not path.is_absolute():
                pd = project_dir(env, cwd)
                path = (pd.parent if src == "project" and pd is not None else cwd) / path
        out[name] = {"path": Path(os.path.abspath(path)), "value": value, "from": src}
    return out


def preview_scale(w: int, h: int) -> int:
    """The smallest integer scale whose long side reaches PREVIEW_PX (1 for a piece already that large)."""
    return max(1, min(MAX_SCALE, -(-PREVIEW_PX // max(int(w), int(h), 1))))


def resolve_scales(scales, w: int, h: int) -> list[int]:
    """Config scales as sorted integers for a piece of w x h (`preview` resolved, duplicates dropped)."""
    return sorted({preview_scale(w, h) if s == "preview" else int(s) for s in scales})


def validate_config(cfg: dict) -> list[str]:
    errs = []
    o = cfg.get("output") or {}
    wd = o.get("work_dir")
    if not (isinstance(wd, str) and wd.strip()):
        errs.append("output.work_dir must be a path, or `user` for the user data folder")
    ed = o.get("export_dir")
    if ed is not None and not (isinstance(ed, str) and ed.strip()):
        errs.append("output.export_dir must be a path, or none for no export")
    fm = o.get("formats")
    if not (isinstance(fm, list) and fm and all(f in FORMATS for f in fm)):
        errs.append(f"output.formats must be a list of one or more of {', '.join(FORMATS)}, not {fm!r}")
    sc = o.get("scales")
    if not (isinstance(sc, list) and sc and all(s == "preview" or (isinstance(s, int) and not isinstance(s, bool)
                                                                 and 1 <= s <= MAX_SCALE) for s in sc)):
        errs.append(f"output.scales must be a list of integers from 1 to {MAX_SCALE} and/or the word preview, not {sc!r}")
    bg = o.get("background")
    if not (isinstance(bg, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", bg)):
        errs.append("output.background must be a colour as #rrggbb")
    if cfg.get("mode") not in MODES:
        errs.append(f"mode must be one of {MODES}, not {cfg.get('mode')!r}")
    cap = (cfg.get("pixellab") or {}).get("max_calls_per_request")
    if not (isinstance(cap, int) and cap >= 0):
        errs.append("pixellab.max_calls_per_request must be an integer >= 0")
    size = (cfg.get("defaults") or {}).get("size")
    if size is not None and not (isinstance(size, int) and size > 0
                                 or isinstance(size, str) and re.fullmatch(r"\d+x\d+", size)):
        errs.append("defaults.size must be an integer or WxH")
    mc = (cfg.get("defaults") or {}).get("max_colors")
    if mc is not None and not (isinstance(mc, int) and mc > 1):
        errs.append("defaults.max_colors must be empty or an integer > 1")
    ds = (cfg.get("defaults") or {}).get("display_scale")
    if not (isinstance(ds, int) and 1 <= ds <= 16):
        errs.append("defaults.display_scale must be an integer from 1 to 16")
    ss = (cfg.get("library") or {}).get("study_scope")
    if ss not in ("user", "project"):
        errs.append("library.study_scope must be user or project")
    rs = cfg.get("research") or {}
    if not isinstance(rs.get("allowed"), bool):
        errs.append("research.allowed must be true or false")
    if not (isinstance(rs.get("max_pages"), int) and 2 <= rs["max_pages"] <= 20):
        errs.append("research.max_pages must be an integer from 2 to 20")
    if rs.get("store") not in ("user", "project", "plugin"):
        errs.append("research.store must be user, project or plugin")
    return errs

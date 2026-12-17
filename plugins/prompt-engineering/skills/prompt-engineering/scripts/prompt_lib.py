"""Shared helpers: prompt folders, redaction, and matching transcripts to saved prompts.

Imported by collect_facts.py, prompt_status.py, mine_runs.py and record_run.py. Standard library only.
Transcript lines are untrusted data: they are only compared and excerpted, never interpreted.
"""
import fcntl
import json
import os
import re
from pathlib import Path

DATED = re.compile(r"^\d{4}-\d{2}-\d{2}-.+\.md$")
PREFIX_MIN = 400      # leading characters that identify a prompt edited after its run
SHORT_MIN = 80        # shortest body that can be matched by content at all
REQUEST_MAX = 600     # longer messages are bodies or discussions, not "execute <path>"

WRAPPERS = ("<command-", "<local-command", "<system-reminder", "<bash-", "<task-notification",
            "[Request interrupted", "Caveat:")

_VERB = (r"(?:execut[ea]r?|exec|run|rode|roda|rodar|siga|seguir|follow|cumpra|cumprir|implemente|implement)")
_FILLER = (r"(?:\s+(?:o|a|the|this|that|esse|essa|este|esta|prompt|file|arquivo|plan|plano|task|tarefa|"
           r"saved|salvo|in|em|at|no|na|de|do|da|from|que|est[aá]|please|agora|now)\b|\s*[:\-–])*")
_PATH = r"[\s`\"'(\[@]*(?P<path>[^\s`\"'()\[\]]*prompts/[^\s`\"'()\[\]]+?\.md)"
REQUEST = re.compile(r"(?i)\b" + _VERB + r"\b" + _FILLER + _PATH)
BARE = re.compile(r"^\s*[`\"']?@?(?P<path>[^\s`\"']*prompts/[^\s`\"']+?\.md)[`\"']?\s*$")
NEGATION = re.compile(r"(?i)\b(?:n[aã]o|not|don'?t|do not|never|nunca|sem|without|before|antes de)\s*$")

SECRETS = [
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----.*?(?:-----END [A-Z ]*PRIVATE KEY-----|\Z)", re.S),
    re.compile(r"\b(?:sk|pk|rk)[-_](?:ant-|proj-|live_|test_)?[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\b(?:gh[pousr]_|github_pat_|glpat-|npm_|hf_)[A-Za-z0-9_\-]{8,}"),
    re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{12,}|\bAIza[A-Za-z0-9_\-]{20,}|\bxox[abprs]-[A-Za-z0-9\-]{8,}"),
    re.compile(r"\beyJ[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]{8,}\.[A-Za-z0-9_\-]+"),
    re.compile(r"(?i)\bbearer\s+[A-Za-z0-9._~+/=\-]{12,}"),
    re.compile(r"(?<=://)[^/\s:@]+:[^/\s@]+(?=@)"),
]
LABELLED = re.compile(
    r"(?i)((?:password|passwd|senha|secret|token|api[_\- ]?key|access[_\- ]?key|chave)[A-Za-z0-9_]*"
    r"[\"'`]?\s*(?:[:=]|\bis\b|\bé\b)\s*[\"'`]?)([^\s\"'`,;]{4,})")
# Long mixed strings (letters and digits, no path separators) are treated as keys.
OPAQUE = re.compile(r"(?<![A-Za-z0-9_+=])(?=[A-Za-z0-9_+=]*\d)(?=[A-Za-z0-9_+=]*[A-Za-z])[A-Za-z0-9_+=]{32,}")


def redact(text):
    for pattern in SECRETS:
        text = pattern.sub("[REDACTED]", text)
    text = LABELLED.sub(lambda m: m.group(1) + "[REDACTED]", text)
    return OPAQUE.sub("[REDACTED]", text)


def home():
    return Path.home().resolve()


def default_projects_dir():
    """Claude Code's transcripts; other agents keep none there."""
    return home() / ".claude" / "projects"


def no_transcripts_note(projects_dir):
    """A line explaining missing run evidence when the transcripts folder is absent, else None."""
    if Path(projects_dir).is_dir():
        return None
    return (f"note: no Claude Code transcripts at {projects_dir}. Run evidence comes from them and from the "
            "ledger of Claude Code's SessionEnd hook; runs in other agents are not recorded.")


def git_root(path):
    """Nearest folder at or above path holding .git, or None."""
    p = Path(path).expanduser().resolve()
    for d in (p, *p.parents):
        if (d / ".git").exists():
            return d
    return None


def prompt_root(path):
    """Root whose prompt folders serve this path: its git root, else the home folder."""
    return git_root(path) or home()


def prompt_dirs(root):
    """(new folder, legacy folder)."""
    return [Path(root) / ".prompts", Path(root) / ".claude" / "prompts"]


def profile_path(root):
    return Path(root) / ".prompts" / "profile.md"


def is_prompt_dir(folder):
    return folder.name == ".prompts" or (folder.name == "prompts" and folder.parent.name == ".claude")


def root_of_prompt(path):
    """Root owning a prompt file path (in a prompts folder or its done/), or None."""
    folder = Path(path).parent
    if folder.name == "done":
        folder = folder.parent
    if not is_prompt_dir(folder):
        return None
    return folder.parent if folder.name == ".prompts" else folder.parent.parent


def ledger_path():
    return home() / ".claude" / "prompt-runs.jsonl"


def read_ledger(path=None):
    """Runs recorded by the SessionEnd hook; malformed lines are skipped."""
    out = []
    try:
        lines = Path(path or ledger_path()).read_text(errors="replace").splitlines()
    except FileNotFoundError:
        return out
    for line in lines:
        try:
            e = json.loads(line)
        except (ValueError, RecursionError):
            continue
        if isinstance(e, dict) and all(isinstance(e.get(k), str) for k in ("path", "root", "transcript", "how", "date")):
            out.append(e)
    return out


def update_ledger(change, path=None):
    """Rewrite the ledger as change(entries), under a lock so parallel sessions lose nothing."""
    path = Path(path or ledger_path())
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(f"{path}.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        entries = change(read_ledger(path))
        tmp = Path(f"{path}.tmp")
        with os.fdopen(os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "w") as fh:
            fh.write("".join(json.dumps(e) + "\n" for e in entries))
        os.replace(tmp, path)


def add_recorded_runs(prompts, sessions, entries):
    """Add ledger runs that the transcripts no longer show (deleted, or the prompt changed since)."""
    found = {str(f): messages for f, messages in sessions}
    for p in prompts:
        if not p["managed"]:
            continue
        seen = {str(r["transcript"]) for r in p["runs"]}
        for e in entries:
            if e["path"] in p["paths"] and e["transcript"] not in seen:
                seen.add(e["transcript"])
                index = e.get("index") if isinstance(e.get("index"), int) else 0
                p["runs"].append({"transcript": e["transcript"], "how": e["how"] + " (recorded at session end)",
                                  "index": index, "date": e["date"], "messages": found.get(e["transcript"])})
        p["runs"].sort(key=lambda r: r["date"])


def squash(text):
    return " ".join(text.split())


def load_prompts(roots):
    """Every file in the prompt folders of the roots. Only dated .md files are 'managed'."""
    out, seen = [], set()
    for root in roots:
        for folder in prompt_dirs(root):
            for sub, done in ((folder, False), (folder / "done", True)):
                if not sub.is_dir():
                    continue
                for f in sorted(sub.iterdir()):
                    if not f.is_file() or f.resolve() in seen or f.resolve() == profile_path(root).resolve():
                        continue
                    seen.add(f.resolve())
                    managed = bool(DATED.match(f.name)) and not f.is_symlink()
                    body = squash(f.read_text(errors="replace")) if managed else ""
                    paths = {str(f.resolve())}
                    if done:  # a run that happened before the move names the old path
                        paths.add(str(folder.resolve() / f.name))
                    out.append({"path": f.resolve(), "root": Path(root), "done": done, "managed": managed,
                                "body": body, "paths": paths, "runs": []})
    return out


def message_text(entry):
    """Text a person or caller sent in this transcript line, or None for anything else."""
    if entry.get("type") != "user" or entry.get("isMeta") or entry.get("isSidechain") \
            or entry.get("isCompactSummary") or entry.get("isVisibleInTranscriptOnly"):
        return None
    origin = entry.get("origin")
    if isinstance(origin, dict) and origin.get("kind") != "human":
        return None
    msg = entry.get("message")
    content = msg.get("content") if isinstance(msg, dict) else None
    if isinstance(content, list):
        blocks = [b for b in content if isinstance(b, dict)]
        if any(b.get("type") == "tool_result" for b in blocks):
            return None
        content = "\n".join(str(b.get("text", "")) for b in blocks if b.get("type") == "text")
    if not isinstance(content, str):
        return None
    content = re.sub(r"<system-reminder>.*?</system-reminder>", "", content, flags=re.S)
    content = re.sub(r"</?pasted_content[^>]*>", "", content).strip()
    return content or None


def queued_entry(entry):
    """A message the owner typed while a turn was running, reshaped as a user line; else the entry."""
    att = entry.get("attachment") if entry.get("type") == "attachment" else None
    if not isinstance(att, dict) or att.get("type") != "queued_command" or att.get("commandMode") != "prompt" \
            or not isinstance(att.get("origin"), dict) or att["origin"].get("kind") != "human":
        return entry
    return {**entry, "type": "user", "origin": att["origin"], "isMeta": att.get("isMeta"),
            "message": {"content": att.get("prompt")}}


def read_session(path):
    """Messages of one transcript, in order, without command wrappers and notices."""
    out = []
    try:
        with open(path, errors="replace") as fh:
            for line in fh:
                if '"user"' not in line and "queued_command" not in line:
                    continue
                try:
                    entry = json.loads(line)
                    entry = queued_entry(entry) if isinstance(entry, dict) else {}
                    text = message_text(entry)
                except (ValueError, TypeError, AttributeError, RecursionError):
                    continue
                if not text or text.startswith(WRAPPERS):
                    continue
                origin = entry.get("origin")
                typed = (isinstance(origin, dict) and origin.get("kind") == "human") or (
                    origin is None and entry.get("promptSource") in (None, "typed", "queued"))
                out.append({"text": text, "cwd": str(entry.get("cwd") or ""),
                            "date": str(entry.get("timestamp") or "")[:10], "typed": typed})
    except OSError:
        pass
    return out


def transcripts(projects_dir):
    """Main-session transcripts only; subagent files sit one level deeper and are skipped."""
    return sorted(Path(projects_dir).glob("*/*.jsonl"))


def load_sessions(projects_dir):
    return [(f, read_session(f)) for f in transcripts(projects_dir)]


def requested_paths(message):
    """Absolute paths this message asks to execute."""
    text = message["text"]
    if len(text) > REQUEST_MAX:
        return set()
    found = []
    bare = BARE.match(text)
    if bare:
        found.append(bare.group("path"))
    for m in REQUEST.finditer(text):
        if not NEGATION.search(text[:m.start()]):
            found.append(m.group("path"))
    out = set()
    for raw in found:
        p = os.path.expanduser(raw)
        if os.path.isabs(p):
            out.add(os.path.realpath(p))
        elif message["cwd"]:
            bases = {message["cwd"], str(git_root(message["cwd"]) or message["cwd"])}
            out.update(os.path.realpath(os.path.join(b, p)) for b in bases)
    return out


def common_prefix(a, b):
    n = min(len(a), len(b))
    lo, hi = 0, n
    while lo < hi:
        mid = (lo + hi + 1) // 2
        if a[:mid] == b[:mid]:
            lo = mid
        else:
            hi = mid - 1
    return lo


def match_runs(prompts, sessions):
    """Attach to each managed prompt the sessions that ran it.

    Two signals only: the first message of a session is the file body (whole or its leading passage),
    or a message asks to execute its path. Mentions, edits and tool calls never count.
    """
    managed = [p for p in prompts if p["managed"]]
    for transcript, messages in sessions:
        if not messages:
            continue
        hit = {}
        first = squash(messages[0]["text"])
        scored = []
        for i, p in enumerate(managed):
            body = p["body"]
            if len(body) < SHORT_MIN:
                continue
            if first.startswith(body):
                scored.append((len(body) + 1, i, "body: whole file"))
            else:
                n = common_prefix(first, body)
                if n >= PREFIX_MIN:
                    scored.append((n, i, f"body: leading {n} characters, file differs after that"))
        if scored:
            best = max(s[0] for s in scored)
            for n, i, how in scored:
                if n == best:
                    hit[i] = (how, 0)
        for index, message in enumerate(messages):
            wanted = requested_paths(message)
            if wanted:
                for i, p in enumerate(managed):
                    if i not in hit and wanted & p["paths"]:
                        hit[i] = ("path: asked to execute it", index)
        for i, (how, index) in hit.items():
            managed[i]["runs"].append({"transcript": transcript, "how": how, "index": index,
                                       "date": messages[index]["date"], "messages": messages})
    for p in managed:
        p["runs"].sort(key=lambda r: r["date"])


def state(prompt):
    if not prompt["managed"]:
        return "unmanaged"
    if prompt["done"]:
        return "done"
    return "executed" if prompt["runs"] else "pending"


def discover_roots(sessions):
    """Roots holding prompt folders among the working directories seen in transcripts, plus home."""
    cwds = {m["cwd"] for _, messages in sessions for m in messages if m["cwd"]}
    roots = {home()} | {prompt_root(c) for c in cwds if os.path.isdir(c)}
    return sorted(r for r in roots if any(d.is_dir() for d in prompt_dirs(r)))

#!/usr/bin/env python3
"""Check a prompt file for the audit-checklist items a script can see, so the model audit can skip them.

Usage: lint_prompt.py FILE [--root DIR] [--kind task|brief|api|md] [--source REQUEST_FILE]
       (FILE "-" reads stdin; --root resolves relative paths, default cwd)

Checks: size and estimated tokens, emphasis count, reasoning requests, token caps in budgets,
question-style asks, backticked paths that do not exist, long material placed after the ask,
prompt language (must be English outside quoted data), tags that reproduce the request.
With --kind task|brief|api: the standard XML skeleton (required sections, canonical order,
no other top-level section tags, no # headings). With --source: share of the request's
word 6-grams copied into the prompt (same-language echo).
Prints one line per finding and exits 1 if any WARN line was printed. It is a heuristic: each WARN is a
line to look at, not a verdict. Judgement items (scope, reasons, examples, contradictions) stay with the audit.
"""
import argparse
import re
import sys
from pathlib import Path

CHARS_PER_TOKEN = 2.3  # evidence M1; re-measure with calibrate.py
EMPHASIS = re.compile(
    r"\b(MUST|NEVER|ALWAYS|CRITICAL|IMPORTANT|REQUIRED|MANDATORY|DO NOT|DON'T|"
    r"NUNCA|SEMPRE|NÃO|OBRIGATÓRIO|IMPORTANTE|CRÍTICO|JAMAIS)\b|!!+"
)
REASONING = re.compile(
    r"think (it through )?step[- ]by[- ]step|step[- ]by[- ]step reasoning|let'?s think|think (very )?(carefully|hard)|"
    r"(show|explain|write out) your (reasoning|thinking|thought process)|"
    r"pense passo a passo|raciocine passo a passo|pense com (muito )?cuidado|"
    r"(mostre|explique|escreva) (o )?seu raciocínio",
    re.I,
)
TOKEN_CAP = re.compile(
    r"(under|below|at most|no more than|max(imum)?|stay (under|within)|budget( of)?|limit( of)?|cap( of)?|"
    r"até|no máximo|menos de|abaixo de|limite de)\s+~?\d[\d.,]*\s?k?\s*tokens",
    re.I,
)
QUESTION_ASK = re.compile(r"^\s*(can|could|would) you\b|^\s*(você (pode|poderia)|poderia|pode)\s", re.I)
BACKTICK = re.compile(r"`([^`\n]+)`")
PATHLIKE = re.compile(r"^(~|\.{1,2})?/?[\w.\-]+(/[\w.\-]+)*(/[\w\-]*\.\w+(:\d+(-\d+)?)?|/)$")
MENTION = re.compile(r"\b(don'?t|do not|nothing|never|avoid|instead of|cannot|can'?t|não|nunca|evite)\b", re.I)
FENCE = re.compile(r"^(```|~~~).*?^\1\s*$", re.M | re.S)
XML_BLOCK = re.compile(r"<([A-Za-z_][\w\-]*)(\s[^>]*)?>.*?</\1>", re.S)

CANON = ["materials", "context", "objective", "requirements", "constraints", "pitfalls", "ideas",
         "verification", "budget", "output"]
REQUIRED = {"task": ["objective", "verification", "output"], "brief": ["objective", "verification", "output"],
            "api": ["objective", "output"]}
AUX_TAGS = {"example", "examples", "documents", "document", "source", "document_content", "quotes"}
OPEN_TAG = re.compile(r"^\s*<([A-Za-z_][\w\-]*)(\s[^>]*)?>")
CLOSE_TAG = re.compile(r"^\s*</([A-Za-z_][\w\-]*)>")
ECHO_TAG = re.compile(r"<((user|original)_(request|prompt|message|review)|request|pedido|prompt_original|"
                      r"revis[aã]o(_do_usuario)?|pedido_do_usuario)(\s[^>]*)?>", re.I)
PT_WORDS = set("que não para com uma os das dos é são está estão também quando pelo pela isso essa esse "
               "este esta seu sua nos nas ao à você deve fazer porque já então mesmo cada sem".split())
WORD = re.compile(r"[A-Za-zÀ-ÿ']+")


def strip_code(text):
    return BACKTICK.sub(" ", FENCE.sub(" ", text))


def pt_ratio(text):
    words = [w.lower() for w in WORD.findall(text)]
    return (sum(w in PT_WORDS for w in words) / len(words) if words else 0.0), len(words)


def prose_outside_data(text):
    """Text outside code and outside non-canonical (data) tags: what the language check should see."""
    text = strip_code(text)
    for m in reversed(list(XML_BLOCK.finditer(text))):
        if m.group(1).lower() not in CANON:
            text = text[:m.start()] + " " + text[m.end():]
    return text


def ngrams(text, n=6):
    w = [x.lower() for x in WORD.findall(text)]
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def strip_inline_code(line):
    return BACKTICK.sub("", line)


def is_mention(line, m):
    """True when the phrase is quoted or follows a negation: the prompt talks about it rather than asking for it."""
    before = line[:m.start()]
    return before.count('"') % 2 == 1 or before.count("“") > before.count("”") or bool(MENTION.search(before))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--root", default=".")
    ap.add_argument("--kind", choices=["task", "brief", "api", "md"])
    ap.add_argument("--source", help="file holding the user's request, for the echo check")
    args = ap.parse_args()
    text = sys.stdin.read() if args.file == "-" else Path(args.file).read_text(errors="replace")
    root = Path(args.root).expanduser()
    base = Path(args.file).resolve().parent if args.file != "-" else root
    lines = text.splitlines()
    warns, infos = [], []

    tokens = len(text) / CHARS_PER_TOKEN
    infos.append(f"size: {len(text)} chars, {len(lines)} lines, ~{tokens / 1000:.1f}k tokens")
    if Path(args.file).name == "SKILL.md" and len(lines) > 500:
        warns.append(f"length: SKILL.md has {len(lines)} lines; keep it under 500 and move detail to references (A4)")

    hits = [(i + 1, m.group(0)) for i, l in enumerate(lines) for m in EMPHASIS.finditer(strip_inline_code(l))]
    caps_lines = [i + 1 for i, l in enumerate(lines)
                  if len(re.findall(r"[A-ZÀ-Ý]{2,}", strip_inline_code(l))) >= 4
                  and sum(c.isupper() for c in l) > 0.6 * sum(c.isalpha() for c in l)]
    if len(hits) + len(caps_lines) > 2:
        where = ", ".join(f"{n}:{w}" for n, w in hits[:8]) + (f"; all-caps lines {caps_lines[:5]}" if caps_lines else "")
        warns.append(f"emphasis: {len(hits) + len(caps_lines)} emphasized spots ({where}); "
                     "keep it to the one or two rules observed to be skipped (A1, A2)")

    for i, l in enumerate(lines):
        n = i + 1
        if (m := REASONING.search(l)) and not is_mention(l, m):
            warns.append(f"line {n}: asks for reasoning ('{m.group(0)}'); depth comes from effort, and it can be "
                         "declined as reasoning_extraction (A6, R12). Ask for reflection only at a specific point")
        if (m := TOKEN_CAP.search(l)) and not is_mention(l, m):
            warns.append(f"line {n}: token cap ('{m.group(0)}'); a model can't see its context size and capped "
                         "briefs overshot by a median 41% (M1). Budget in tool calls, files and a checkpoint")
        if QUESTION_ASK.search(l):
            warns.append(f"line {n}: phrased as a question; a question yields suggestions, the imperative yields "
                         "the change (A1)")
        for m in BACKTICK.finditer(l):
            tok = m.group(1).strip()
            if not PATHLIKE.match(tok) or "://" in tok:
                continue
            p = re.sub(r":\d+(-\d+)?$", "", tok)
            cands = [Path(p).expanduser()] if p.startswith(("~", "/")) else [root / p, base / p]
            if not any(c.exists() for c in cands):
                warns.append(f"line {n}: path `{tok}` not found (from {root}); fine if the prompt "
                             "creates it, otherwise an invented path becomes a confident mistake")

    blocks = [m for m in FENCE.finditer(text)] + [m for m in XML_BLOCK.finditer(text)]
    long_blocks = [b for b in blocks if (b.end() - b.start()) / CHARS_PER_TOKEN >= 5000]
    if long_blocks:
        last = max(long_blocks, key=lambda b: b.end())
        before, after = text[:last.start()].strip(), text[last.end():].strip()
        if len(before) > 200 and len(after) < 200:
            warns.append(f"order: a ~{(last.end() - last.start()) / CHARS_PER_TOKEN / 1000:.0f}k-token block ends "
                         "the prompt after the instructions; put long material first and the ask last (A1, R1)")


    ratio, nwords = pt_ratio(prose_outside_data(text))
    if nwords >= 40 and ratio > 0.05:
        warns.append(f"language: ~{ratio:.0%} Portuguese function words outside code and data tags; "
                     "the prompt must be English (Standard 1). Quoted data goes in its own tag")

    for m in ECHO_TAG.finditer(strip_code(text)):
        warns.append(f"echo: tag <{m.group(1)}> looks like the user's request pasted in; rebuild it from the "
                     "intent instead (Standard 3). Only true data (email, log, exact strings) is quoted")

    if args.source:
        src = Path(args.source).expanduser().read_text(errors="replace")
        sratio, _ = pt_ratio(src)
        if (sratio > 0.05) != (ratio > 0.05):
            infos.append("echo: request and prompt are in different languages; the 6-gram check does not "
                         "apply, so do the trace step (Workflow 8) by hand")
        else:
            sg = ngrams(src)
            if sg:
                shared = len(sg & ngrams(text)) / len(sg)
                (warns if shared > 0.15 else infos).append(
                    f"echo: {shared:.0%} of the request's 6-word sequences appear in the prompt"
                    + ("; rebuild those passages from the intent (Standard 3)" if shared > 0.15 else ""))

    if args.kind in REQUIRED:
        body = FENCE.sub(lambda m: "\n" * m.group(0).count("\n"), text)
        current, order, extra = None, [], []
        for i, l in enumerate(body.splitlines()):
            if re.match(r"^#{1,6}\s", l):
                warns.append(f"line {i + 1}: Markdown heading in a {args.kind} prompt; sections are XML tags "
                             "(Standard 2)")
            if (c := CLOSE_TAG.match(l)) and c.group(1) == current:
                current = None
                continue
            if o := OPEN_TAG.match(l):
                name = o.group(1)
                if name in CANON and current is None:
                    current = name
                    order.append(name)
                    if f"</{name}>" in l:
                        current = None
                elif current is None and name.lower() not in AUX_TAGS:
                    extra.append(f"{i + 1}:<{name}>")
        for need in REQUIRED[args.kind]:
            if need not in order:
                warns.append(f"skeleton: missing <{need}> (Standard 2)")
        idx = [CANON.index(t) for t in order]
        if idx != sorted(idx) or len(set(order)) != len(order):
            warns.append(f"skeleton: sections out of the canonical order or repeated: {' > '.join(order)}; "
                         f"expected order {' > '.join(CANON)}")
        if extra:
            warns.append(f"skeleton: top-level tags outside the standard set ({', '.join(extra[:6])}); "
                         "nest data tags inside <context> or <materials>, and invent no new sections")
        if args.kind in ("task", "brief") and "ideas" in order and "Adopt an idea only if" not in text:
            warns.append("ideas: <ideas> lacks the decision rule from enrich.md")

    for s in infos:
        print("INFO", s)
    for s in warns:
        print("WARN", s)
    if not warns:
        print("OK   no mechanical issues; the judgement items of the checklist still need the audit")
    sys.exit(1 if warns else 0)


if __name__ == "__main__":
    main()

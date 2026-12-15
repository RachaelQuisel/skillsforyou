#!/usr/bin/env python3
"""List the sentences in a draft that make a claim needing a check.

Usage:
    python3 claim_check.py draft.md [more.md ...]
    pbpaste | python3 claim_check.py

Prints each flagged sentence with the rule number from SKILL.md that applies.

Exit codes:
    0  the script ran. Flags are advisory. Never loop on reaching zero flags.
    2  no input, an unreadable file, or text that is not UTF-8.

The script only finds claim words. It misses claims, and it cannot tell
whether a check was run. An empty list does not mean the draft is verified.
"""
from __future__ import annotations

import re
import sys

NUM = r"\b\d[\d,]{0,15}"  # bounded to keep the regex linear
NOUNS = r"(records?|rows?|cells?|automations?|files?|applicants?|items?|fields?|tables?|bases?|runs?|tests?|skills?)"

# (rule number, short label, pattern). Patterns are case-insensitive.
CHECKS = [
    (16, "completion claim: name the check that was run", r"\b(done|finished|complete[d]?|clean(ed)?|fixed|works|working|passed|passes|succeeded|updated|ready)\b"),
    (11, "verified: a separate read must cover every record written", r"\b(verified|read back|confirmed|matches)\b"),
    (14, "count or summary: compute it in code, give the pattern and data date", NUM + r"(\s+\S+){0,3}?\s+" + NOUNS + r"\b|\b(every|all|none|no one|nothing|always|never|most recent|latest)\b"),
    (15, "delete or clear: selection rule and count must match what was approved", r"\b(delet(e|ed|ing)|clear(ed|ing)?|remov(e|ed|ing)|wip(e|ed)|purg(e|ed))\b"),
    (8, "live system: read the latest run receipts", r"\b(running|runs every|is live|live since|is on|deployed|scheduled|healthy)\b"),
    (4, "absence claim: state the scope searched", r"\b(no copy|doesn't exist|does not exist|not found|missing|isn't there|is gone|no such|not among|not in)\b"),
    (1, "describes content: read the source first", r"\b(says|describes|contains|requires|needs|uses|reads|writes)\b"),
    (12, "ID in output: re-list the live schema this session", r"\b(tbl|fld|app|rec|wfl|viw|sel|wsp|pag|shr|usr)[A-Za-z0-9]{14}\b"),
    (0, "hedge: run the check instead of hedging", r"\b(likely|probably|should be|should work|i think|i believe|presumably|seems to)\b"),
]

COMPILED = [(n, label, re.compile(p, re.IGNORECASE)) for n, label, p in CHECKS]


def strip_code(text: str) -> str:
    text = re.sub(r"(```|~~~).*?(\1|\Z)", " ", text, flags=re.DOTALL)  # fenced blocks, closed or not
    text = re.sub(r"^(?: {4}|\t).*$", " ", text, flags=re.MULTILINE)   # indented code
    return re.sub(r"`[^`\n]*`", " ", text)                              # inline code


def sentences(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+|\n+", strip_code(text))
    return [p.strip(" -*>#\t") for p in parts if p.strip(" -*>#\t")]


def read_input(paths: list[str]) -> str:
    if not paths:
        return sys.stdin.buffer.read().decode("utf-8")
    chunks = []
    for p in paths:
        with open(p, "rb") as f:
            chunks.append(f.read().decode("utf-8"))
    return "\n".join(chunks)


def main(argv: list[str]) -> int:
    if any(a in ("-h", "--help") for a in argv):
        print(__doc__)
        return 0
    try:
        text = read_input(argv)
    except (OSError, UnicodeDecodeError) as e:
        print(f"Could not read the draft: {e}", file=sys.stderr)
        return 2
    if not text.strip():
        print("No text received. Pass a file path or pipe the draft in.", file=sys.stderr)
        return 2
    flagged = 0
    for s in sentences(text):
        hits = [(n, label) for n, label, rx in COMPILED if rx.search(s)]
        if not hits:
            continue
        flagged += 1
        rules = "; ".join(f"rule {n}: {label}" if n else label for n, label in hits)
        print(f"- {s}\n    -> {rules}")
    print(f"\n{flagged} sentence(s) flagged. Back each claim with a check or remove it.")
    print("This list misses claims. Zero flags does not mean the draft is verified.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))

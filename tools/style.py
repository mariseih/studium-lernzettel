"""Style check for lesson Markdown (rules: CLAUDE.md section 4).

Reported as errors:
- em dash or en dash
- semicolon
- full stop after a short bullet (max. 3 words), which is almost never a full sentence

Whether a longer bullet is a full sentence (full stop) or a fragment (no full stop) is decided while
writing. That cannot be checked reliably, so it is not checked here.
"""
from __future__ import annotations

import re

# German abbreviations whose trailing full stop is not a sentence end
ABBREVIATION_END = re.compile(
    r"(z\.\s?B|bzw|usw|etc|ca|vgl|Abb|Nr|S|u\.\s?a|d\.\s?h|i\.\s?d\.\s?R|o\.\s?Ä|ggf|evtl|inkl|max|min|Mio|Mrd|Jh|Chr)\.$"
)
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+\.|:)\s+")      # bullet, numbered item or definition (":")
TABLE_SEPARATOR = re.compile(r"^\s*\|[\s:|-]+\|\s*$")


def _short_with_full_stop(text: str) -> bool:
    t = re.sub(r"(\*\*|\*|_|`)+", "", text).strip()
    t = LIST_ITEM.sub("", t)
    if not t.endswith(".") or t.endswith("..") or ABBREVIATION_END.search(t):
        return False
    return len(re.findall(r"[\wÄÖÜäöüß-]+", t)) <= 3


def check(body: str, offset: int = 0) -> list[tuple[int, str]]:
    """Return [(line, message)]. offset = number of lines before body (front matter)."""
    issues: list[tuple[int, str]] = []
    lines = body.splitlines()
    in_code = False
    item_start = item_end = None

    def close_item():
        nonlocal item_start, item_end
        if item_start is not None:
            text = " ".join(lines[i].strip() for i in range(item_start, item_end + 1))
            if _short_with_full_stop(text):
                issues.append((item_end + 1 + offset, "full stop after a bullet that is not a sentence"))
        item_start = item_end = None

    for i, line in enumerate(lines):
        s = line.strip()
        if s.startswith("```"):
            in_code = not in_code
            close_item()
            continue
        if in_code:
            continue
        if s.startswith((":::", "<!--")):
            close_item()
            continue
        no = i + 1 + offset
        if "—" in line or "–" in line:
            issues.append((no, "dash (— or –)"))
        if ";" in re.sub(r"&[a-zA-Z#0-9]+;", "", line):
            issues.append((no, "semicolon"))
        if s.startswith("|") and not TABLE_SEPARATOR.match(line):
            close_item()
            if any(_short_with_full_stop(c.strip()) for c in s.strip("|").split("|")):
                issues.append((no, "full stop in a table cell that is not a sentence"))
            continue
        if LIST_ITEM.match(line):
            close_item()
            item_start = item_end = i
        elif s and item_start is not None and line[:1] in (" ", "\t"):
            item_end = i  # continuation line of the current item
        else:
            close_item()
    close_item()
    return sorted(issues)

"""Prepare the script PDF: text with page markers, page images, chapter structure, lesson skeleton."""
from __future__ import annotations

import re
import statistics
from pathlib import Path

import pymupdf

MARGIN = 45  # pt top/bottom: the script's running header and footer


def export_text(pdf: Path, pages: list[int], dest: Path) -> int:
    """Script text in reading order with a '## S. 12' marker per page. Returns the character count."""
    doc = pymupdf.open(pdf)
    parts = []
    for p in pages:
        page = doc[p - 1]
        h = page.rect.height
        blocks = [b for b in page.get_text("blocks", sort=True) if b[6] == 0 and b[1] > MARGIN and b[3] < h - MARGIN]
        parts.append(f"\n## S. {p}\n")
        for b in blocks:
            t = " ".join(b[4].replace("-\n", "").split())
            if t:
                parts.append(t + "\n")
    text = "\n".join(parts)
    dest.write_text(text, encoding="utf-8")
    return len(text)


def render_pages(pdf: Path, pages: list[int], dest: Path, dpi: int = 100) -> int:
    doc = pymupdf.open(pdf)
    dest.mkdir(parents=True, exist_ok=True)
    for p in pages:
        doc[p - 1].get_pixmap(dpi=dpi).save(dest / f"p{p:03d}.png")
    return len(pages)


def chapters(pdf: Path, pages: list[int], lesson: int) -> list[dict]:
    """Find section headings 'N.x Title' that are larger or bolder than body text."""
    doc = pymupdf.open(pdf)
    lines, sizes = [], []
    for p in pages:
        for block in doc[p - 1].get_text("dict")["blocks"]:
            for ln in block.get("lines", []):
                spans = [sp for sp in ln["spans"] if sp["text"].strip()]
                if not spans:
                    continue
                text = " ".join("".join(sp["text"] for sp in spans).split())
                size = max(sp["size"] for sp in spans)
                bold = all(sp["flags"] & 16 or "bold" in sp["font"].lower() for sp in spans)
                sizes.append(round(spans[0]["size"], 1))
                lines.append((p, ln["bbox"][1], text, size, bold))
    if not lines:
        return []
    body_size = statistics.mode(sizes)
    pattern = re.compile(rf"^({lesson}(?:\.\d+){{1,2}})\.?\s+(\S.{{1,90}})$")
    found, seen = [], set()
    for p, y, text, size, bold in lines:
        m = pattern.match(text)
        if m and (size > body_size + 0.5 or bold) and m.group(1) not in seen:
            seen.add(m.group(1))
            found.append({"no": m.group(1), "title": m.group(2).strip(), "page": p, "y": y,
                          "level": m.group(1).count(".")})
    return found


def skeleton(lesson: int, chaps: list[dict], figs: list[dict]) -> str:
    """Starting lesson file: sections as '#', each with the figures from its pages (to be placed).
    The generated text is German because it lives inside the German notes."""
    out = [
        "<!-- Gerüst von 'lz.py start'. Inhalt nach CLAUDE.md Absatz für Absatz einfügen.",
        "     Abbildungen stehen im richtigen Unterkapitel, aber noch nicht an der genauen Stelle. -->",
        "",
    ]

    def pos(x):
        return (x["page"], x["y"])

    main = [c for c in chaps if c["level"] == 1] or [{"no": f"{lesson}.1", "title": "Titel", "page": 0, "y": 0}]
    for i, c in enumerate(main):
        nxt = pos(main[i + 1]) if i + 1 < len(main) else (10**6, 0)
        start = pos(c) if i > 0 else (0, 0)  # everything before the 2nd section belongs to the 1st
        out.append(f"# {c['no']} {c['title']}\n")
        for sub in chaps:
            if sub["level"] == 2 and start <= pos(sub) < nxt:
                out.append(f"## {sub['title']}  <!-- {sub['no']} -->\n")
        for f in figs:
            if start <= pos(f) < nxt and f.get("file"):
                src = f" (Quelle: {f['source']})" if f.get("source") else " (Quelle: …)"
                out.append(f"![Abb. {f['no']}: {f['title']}{src}](figures/{f['file']})\n")
        out.append("")
    return "\n".join(out).rstrip() + "\n"

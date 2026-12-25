#!/usr/bin/env python3
"""Turn a script PDF into text and page images, or list its table of contents. Output is German."""
from __future__ import annotations

import argparse
from pathlib import Path

import pymupdf

MARGIN = 45  # pt top/bottom: the script's running header and footer
DPI = 144    # 2 px per pt, figures.py crop expects boxes in these pixels


def print_toc(doc) -> None:
    for level, title, page in doc.get_toc():
        print(f"{'  ' * (level - 1)}{title} · S. {page}")
    print(f"Seiten insgesamt: {doc.page_count}")


def export_text(doc, first: int, last: int, dest: Path) -> int:
    """Text in reading order with a '## S. 12' marker per page. Returns the character count."""
    parts = []
    for p in range(first, last + 1):
        page = doc[p - 1]
        parts.append(f"## S. {p}")
        for x0, y0, x1, y1, text, _, kind in page.get_text("blocks", sort=True):
            text = " ".join(text.replace("-\n", "").split())
            if kind == 0 and text and y1 > MARGIN and y0 < page.rect.height - MARGIN:
                parts.append(text)
    text = "\n\n".join(parts) + "\n"
    dest.write_text(text, encoding="utf-8")
    return len(text)


def main() -> None:
    ap = argparse.ArgumentParser(description="Skript-PDF lesbar machen")
    ap.add_argument("pdf", type=Path)
    ap.add_argument("--toc", action="store_true", help="nur das Inhaltsverzeichnis mit PDF-Seiten zeigen")
    ap.add_argument("--pages", type=int, nargs=2, metavar=("VON", "BIS"))
    ap.add_argument("--out", type=Path, help="Zielordner, z. B. courses/<KURS>/.work/l1")
    a = ap.parse_args()

    doc = pymupdf.open(a.pdf)
    if a.toc:
        return print_toc(doc)
    if not a.pages or not a.out:
        ap.error("--pages und --out angeben (oder --toc)")
    first, last = a.pages
    if not 1 <= first <= last <= doc.page_count:
        ap.error(f"Seitenbereich passt nicht, das PDF hat {doc.page_count} Seiten")

    images = a.out / "pages"
    images.mkdir(parents=True, exist_ok=True)
    chars = export_text(doc, first, last, a.out / "script.md")
    for p in range(first, last + 1):
        doc[p - 1].get_pixmap(dpi=DPI).save(images / f"p{p:03d}.png")
    print(f"Text: {a.out / 'script.md'} ({chars} Zeichen)")
    print(f"Seitenbilder: {images} ({last - first + 1} Seiten)")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Crop figures (raster and vector) from the script PDF, named after their figure number. Output is German."""
from __future__ import annotations

import argparse
import csv
import re
from pathlib import Path

import pymupdf

# Captions read "Abbildung 12: ..." with "Quelle: ...", translated scripts keep "Figure 12: ..." with "Source: ..."
CAPTION = re.compile(r"^\s*(Abbildung|Abb\.|Figure|Fig\.)\s*(\d+)\s*:\s*(.*)$", re.I)
SOURCE = re.compile(r"^\s*(?:Quelle|Source)\s*:\s*", re.I)
DPI = 200
PAGE_IMAGE_DPI = 144  # must match read_script.py
TURNS = {"cw": 90, "ccw": 270}


def _blocks(page):
    for b in page.get_text("blocks"):
        yield pymupdf.Rect(b[:4]), " ".join(b[4].split())


def captions(page) -> list[dict]:
    out = []
    for r, t in _blocks(page):
        m = CAPTION.match(t)
        if m:
            out.append({"no": int(m.group(2)), "title": m.group(3).strip(), "rect": r})
    return out


def _is_paragraph(page, r, t) -> bool:
    return len(t) > 90 and r.width > page.rect.width * 0.45


def _is_boundary(page, r, t) -> bool:
    return _is_paragraph(page, r, t) or bool(CAPTION.match(t)) or bool(SOURCE.match(t))


def _top_limit(page, cap) -> float:
    limit = 50.0
    for r, t in _blocks(page):
        if r.y1 <= cap.y0 - 1 and _is_boundary(page, r, t):
            limit = max(limit, r.y1)
    return limit


def _bottom_limit(page, cap) -> float:
    limit = page.rect.height - 50.0
    for r, t in _blocks(page):
        if r.y0 >= cap.y1 + 1 and _is_boundary(page, r, t):
            limit = min(limit, r.y0)
    return limit


def _collect(page, top, bottom):
    """Union of all drawings and images between top and bottom, plus labels next to them."""
    region = None
    candidates = [d["rect"] for d in page.get_drawings() if d["rect"].width > 2 or d["rect"].height > 2]
    candidates += [pymupdf.Rect(i["bbox"]) for i in page.get_image_info()]
    for r in candidates:
        if r.y0 >= top - 2 and r.y1 <= bottom + 2 and r.width < page.rect.width * 0.98:
            region = r if region is None else region | r
    if region is not None:
        for r, t in _blocks(page):
            if CAPTION.match(t) or SOURCE.match(t):
                continue
            if r.y0 >= top - 2 and r.y1 <= bottom + 2 and r.intersects(region + (-40, -10, 40, 10)):
                region |= r
    return region


def figure_region(page, cap):
    """Graphic region for a caption, searched above and below, the closer side wins."""
    above = _collect(page, _top_limit(page, cap), cap.y0)
    below = _collect(page, cap.y1, _bottom_limit(page, cap))
    if above is None or below is None:
        return above or below
    return above if (cap.y0 - above.y1) <= (below.y0 - cap.y1) else below


def source_for(page, region) -> str:
    """'Quelle: ...' line right below the graphic, if any, as 'Author, Year'."""
    if region is None:
        return ""
    best = None
    for r, t in _blocks(page):
        if SOURCE.match(t) and r.y0 >= region.y1 - 2 and r.y0 - region.y1 < 70:
            if best is None or r.y0 < best[0]:
                best = (r.y0, t)
    if not best:
        return ""
    s = SOURCE.sub("", best[1]).rstrip(". ")
    return re.sub(r"^(.*?)\s*\((\d{4}[a-z]?)\)$", r"\1, \2", s)  # "Müller (2021)" -> "Müller, 2021"


def save(page, clip, dest: Path, turn: str | None = None) -> None:
    matrix = pymupdf.Matrix(DPI / 72, DPI / 72).prerotate(TURNS.get(turn, 0))
    dest.parent.mkdir(parents=True, exist_ok=True)
    page.get_pixmap(matrix=matrix, clip=clip & page.rect).save(dest)


def extract(a) -> None:
    """Crop every captioned figure to figures/l<N>-fig-<NNN>.png and list them in .work/l<N>/figures.tsv."""
    doc = pymupdf.open(a.pdf)
    first, last = a.pages
    rows = []
    for p in range(first, last + 1):
        page = doc[p - 1]
        for c in captions(page):
            region = figure_region(page, c["rect"])
            dest = a.course / "figures" / f"l{a.lesson}-fig-{c['no']:03d}.png"
            if dest.exists() and not a.force:
                status = "vorhanden"
            elif region is not None and region.width > 20 and region.height > 20:
                save(page, region + (-4, -4, 4, 4), dest)
                status = "neu"
            else:
                status = "FEHLT"
            rows.append([c["no"], p, c["title"], source_for(page, region), dest.name, status])
    table = a.course / ".work" / f"l{a.lesson}" / "figures.tsv"
    table.parent.mkdir(parents=True, exist_ok=True)
    with open(table, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["Abb.", "PDF-Seite", "Titel", "Quelle", "Datei", "Status"])
        w.writerows(rows)
    print(f"{len(rows)} Abbildungen gefunden, Liste: {table}")
    for r in rows:
        if r[-1] == "FEHLT":
            print(f"Abb. {r[0]} (S. {r[1]}) von Hand ausschneiden")


def crop(a) -> None:
    """Crop one figure by hand. The box is given in pixels of the page image from read_script.py."""
    page = pymupdf.open(a.pdf)[a.page - 1]
    save(page, pymupdf.Rect(*a.box) * (72 / PAGE_IMAGE_DPI), a.out, a.turn)
    print(f"Gespeichert: {a.out}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Abbildungen aus dem Skript ausschneiden")
    sub = ap.add_subparsers(required=True)

    p = sub.add_parser("extract", help="alle Abbildungen einer Lektion")
    p.add_argument("pdf", type=Path)
    p.add_argument("--pages", type=int, nargs=2, metavar=("VON", "BIS"), required=True)
    p.add_argument("--lesson", type=int, required=True)
    p.add_argument("--course", type=Path, required=True, help="Kursordner")
    p.add_argument("--force", action="store_true", help="vorhandene Bilder überschreiben")
    p.set_defaults(func=extract)

    p = sub.add_parser("crop", help="eine Abbildung von Hand")
    p.add_argument("pdf", type=Path)
    p.add_argument("--page", type=int, required=True, help="PDF-Seite")
    p.add_argument("--box", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"), required=True,
                   help="Pixel im Seitenbild, von oben links")
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--turn", choices=TURNS, help="cw = im Uhrzeigersinn drehen, ccw = dagegen")
    p.set_defaults(func=crop)

    a = ap.parse_args()
    a.func(a)


if __name__ == "__main__":
    main()

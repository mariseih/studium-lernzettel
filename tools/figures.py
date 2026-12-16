"""Extract figures from the script PDF: raster images AND vector graphics, named after the script's figure number."""
from __future__ import annotations

import csv
import re
from pathlib import Path

import pymupdf

# The scripts are German: captions read "Abbildung 12: ..." and sources "Quelle: ..."
CAPTION = re.compile(r"^\s*(Abbildung|Abb\.)\s*(\d+)\s*:?\s*(.*)$", re.I)
SOURCE = re.compile(r"^\s*Quelle\s*:", re.I)
MIN_PX = 120   # ignore smaller raster images (logos, icons)
DPI = 200


def _blocks(page):
    for b in page.get_text("blocks"):
        yield pymupdf.Rect(b[:4]), " ".join(b[4].split())


def captions(page) -> list[dict]:
    out = []
    for r, t in _blocks(page):
        m = CAPTION.match(t)
        if m:
            out.append({"no": int(m.group(2)), "text": t, "title": m.group(3).strip(), "rect": r})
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
    """Region belonging to a caption. IU scripts usually put 'Abbildung N: ...' ABOVE the graphic
    and 'Quelle: ...' below it. Both sides are searched, the closer one wins."""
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
    s = re.sub(r"^\s*Quelle\s*:\s*", "", best[1]).rstrip(". ")
    return re.sub(r"^(.*?)\s*\((\d{4}[a-z]?)\)$", r"\1, \2", s)  # "Müller (2021)" -> "Müller, 2021"


def extract(pdf: Path, pages: list[int], lesson: int, dest: Path, raw: Path, overwrite=False) -> list[dict]:
    """Crop every captioned figure and save it as l<N>-fig-<NNN>.png.
    Existing files are kept (manual fixes) unless overwrite=True."""
    doc = pymupdf.open(pdf)
    dest.mkdir(parents=True, exist_ok=True)
    raw.mkdir(parents=True, exist_ok=True)
    rows = []
    for p in pages:
        page = doc[p - 1]
        infos = [i for i in page.get_image_info(xrefs=True) if i["width"] >= MIN_PX and i["height"] >= MIN_PX and i["xref"]]
        for k, info in enumerate(infos, 1):  # keep all embedded raster images as a fallback
            pix = pymupdf.Pixmap(doc, info["xref"])
            if pix.n - pix.alpha >= 4:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            pix.save(raw / f"p{p:03d}-{k}.png")
        for c in captions(page):
            region = figure_region(page, c["rect"])
            name = f"l{lesson}-fig-{c['no']:03d}.png"
            target = dest / name
            status = "missing"
            if region is not None and region.width > 20 and region.height > 20:
                if target.exists() and not overwrite:
                    status = "kept"
                else:
                    clip = (region + (-4, -4, 4, 4)) & page.rect
                    page.get_pixmap(dpi=DPI, clip=clip).save(target)
                    status = "raster" if any(pymupdf.Rect(i["bbox"]).intersects(region) for i in infos) else "vector"
            elif target.exists():
                status = "kept"
            rows.append({
                "no": c["no"], "page": p, "y": c["rect"].y0, "title": c["title"],
                "source": source_for(page, region), "file": name if status != "missing" else "", "status": status,
            })
    with open(raw.parent / "figures.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["no", "page", "title", "source", "file", "status"])
        for r in rows:
            w.writerow([r["no"], r["page"], r["title"], r["source"], r["file"], r["status"]])
    return rows


def crop(pdf: Path, page_no: int, dest: Path, box=None, index: int = 0, dpi: int = DPI) -> str:
    """Crop a single figure. box = (x0, y0, x1, y1) in pt from the top left, otherwise detected automatically."""
    page = pymupdf.open(pdf)[page_no - 1]
    if box:
        clip = pymupdf.Rect(*box)
    else:
        caps = captions(page)
        if not caps:
            raise ValueError("no caption found on this page, pass --box")
        region = figure_region(page, caps[index]["rect"])
        if region is None:
            raise ValueError("no graphic found near the caption, pass --box")
        clip = (region + (-4, -4, 4, 4)) & page.rect
    dest.parent.mkdir(parents=True, exist_ok=True)
    page.get_pixmap(dpi=dpi, clip=clip).save(dest)
    return (f"{dest.name}: page {page_no}, region {tuple(round(x) for x in clip)} pt "
            f"(page size {page.rect.width:.0f}×{page.rect.height:.0f} pt)")

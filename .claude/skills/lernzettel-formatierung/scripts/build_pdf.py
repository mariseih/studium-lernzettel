#!/usr/bin/env python3
"""Lesson Markdown -> study-sheet PDF plus preview images (WeasyPrint). Output is German."""
from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path

import markdown
import pymupdf
import yaml
from weasyprint import CSS, HTML
from weasyprint.text.fonts import FontConfiguration

ROOT = Path(__file__).resolve().parents[4]
CSS_FILE = ROOT / "template" / "lernzettel.css"
PREVIEW_DPI = 110

# Box markup stays German (it lives in German notes): ::: merke [label] ... :::, suffix "-lang" allows page breaks
BOX_LABELS = {
    "definition": "Kerndefinition",
    "merke": "Merke",
    "praxis": "Praxisbezug",
    "beispiel": "Beispiel",
    "hinweis": "Wichtige Klarstellung",
    "info": "",
}
BOX_OPEN = re.compile(r"^:::\s*([a-zA-ZäöüÄÖÜ\-]+)(?:\s+(.*?))?\s*$")
BOX_CLOSE = re.compile(r"^:::\s*$")
IMAGE_PARAGRAPH = re.compile(r"<p>\s*(<img [^>]*?/?>)\s*</p>")
TERM = re.compile(r"(?:<dt\b[^>]*>.*?</dt>\s*)+(?:<dd>.*?</dd>\s*)+", re.S)
FOOTNOTES = re.compile(r'<div class="footnote">.*?</div>', re.S)
FOOTNOTE_TEXT = re.compile(r'<li id="fn:([^"]+)">\s*<p>(.*?)</p>\s*</li>', re.S)
FOOTNOTE_REF = re.compile(r'<sup id="fnref\d*:([^"]+)">.*?</sup>', re.S)
IMAGE_MD = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")


# Metadata
def split_front_matter(text: str) -> tuple[dict, str]:
    """Split YAML front matter (--- ... ---) from the body."""
    m = re.match(r"---\n(.*?)\n---[ \t]*(?:\n|$)", text, re.S)
    return (yaml.safe_load(m.group(1)) or {}, text[m.end():]) if m else ({}, text)


def load_course(folder: Path) -> dict:
    path = folder / "course.md"
    return split_front_matter(path.read_text(encoding="utf-8"))[0] if path.exists() else {}


def lesson_number(md: Path) -> int | None:
    m = re.search(r"lesson-(\d+)", md.stem)
    return int(m.group(1)) if m else None


def metadata(md: Path, front_matter: dict) -> dict:
    """course.md supplies course data and the lesson title. The lesson's own front matter overrides."""
    c = load_course(md.parent)
    n = front_matter.get("lesson", lesson_number(md))
    meta = {k: c[k] for k in ("course_code", "course", "course_short", "practice_label") if c.get(k)}
    if n is not None:
        meta["lesson"] = n
        title = ((c.get("lessons") or {}).get(int(n)) or {}).get("title")
        if title:
            meta["title"] = title
    meta.update({k: v for k, v in front_matter.items() if v is not None})
    return meta


# Boxes
def expand_boxes(text: str, meta: dict, warnings: list) -> str:
    labels = dict(BOX_LABELS)
    if meta.get("practice_label"):
        labels["praxis"] = meta["practice_label"]
    out, open_boxes = [], 0
    for line in text.splitlines():
        m = BOX_OPEN.match(line)
        if m and not BOX_CLOSE.match(line):
            kind, extra = m.group(1).lower(), ""
            if kind.endswith("-lang"):
                kind, extra = kind[:-5], " long"
            if kind not in labels:
                warnings.append(f"unbekannter Kastentyp '{kind}' (erlaubt: {', '.join(labels)})")
                kind = "info"
            label = m.group(2) if m.group(2) is not None else labels[kind]
            out.append(f'\n<div class="box {kind}{extra}" markdown="1">\n')
            if label:
                out.append(f'<p class="label">{html.escape(label)}</p>\n')
            open_boxes += 1
        elif BOX_CLOSE.match(line) and open_boxes:
            out.append("\n</div>\n")
            open_boxes -= 1
        else:
            out.append(line)
    if open_boxes:
        warnings.append(f"{open_boxes} {'Kasten' if open_boxes == 1 else 'Kästen'} nicht mit ':::' geschlossen")
        out.extend(["\n</div>\n"] * open_boxes)
    return "\n".join(out)


# HTML
def wrap_figures(h: str) -> str:
    """Turn a paragraph holding only an image into <figure> with the alt text as caption."""
    def replace(m):
        img = m.group(1)
        alt = (re.search(r'alt="([^"]*)"', img) or [None, ""])[1]
        cls = re.search(r'class="([^"]*)"', img)
        img = re.sub(r'\sclass="[^"]*"', "", img)
        prefix = re.match(r"^(Abb\.\s*[\w.\-]+:)\s*(.*)$", alt, re.S)  # bold "Abb. 4:"
        caption = f"<b>{prefix.group(1)}</b> {prefix.group(2)}" if prefix else alt
        fig_cls = f' class="{cls.group(1)}"' if cls else ""
        return f"<figure{fig_cls}>{img}" + (f"<figcaption>{caption}</figcaption>" if alt else "") + "</figure>"
    return IMAGE_PARAGRAPH.sub(replace, h)


def place_footnotes(h: str) -> str:
    """Move footnote texts from the end of the document to their reference, the CSS puts them at the page bottom."""
    block = FOOTNOTES.search(h)
    if not block:
        return h
    texts = {key: re.sub(r'(?:&#160;|\s)*<a class="footnote-backref".*?</a>', "", text, flags=re.S)
             for key, text in FOOTNOTE_TEXT.findall(block.group(0))}
    h = h[:block.start()] + h[block.end():]
    return FOOTNOTE_REF.sub(lambda m: f'<span class="footnote">{texts[m.group(1)]}</span>', h)


def title_block(meta: dict) -> str:
    eyebrow = " · ".join(str(x) for x in [
        meta.get("course_code"),
        f"Lektion {meta['lesson']}" if meta.get("lesson") is not None else None,
        "Lernzettel",
    ] if x)
    return (f'<header class="title-block"><div class="eyebrow">{html.escape(eyebrow)}</div>'
            f'<h1 class="doc-title">{html.escape(str(meta.get("title", "Titel")))}</h1></header>')


def html_document(body: str, meta: dict, warnings: list) -> str:
    body = expand_boxes(body, meta, warnings)
    h = markdown.markdown(body, extensions=["extra", "sane_lists"], output_format="html5")
    h = wrap_figures(place_footnotes(h))
    h = re.sub(r"<dt>\s*(?:›|&rsaquo;)\s*", '<dt class="sub">', h)  # "› term" = sub-term
    h = TERM.sub(r'<div class="term">\g<0></div>', h)  # keeps term and explanation on one page
    header = " · ".join(str(x) for x in [meta.get("course_code"), meta.get("course_short") or meta.get("course")] if x)
    return (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
            f'<title>{html.escape(str(meta.get("title", "")))}</title></head><body>'
            f'<div class="course-string">{html.escape(header)}</div>{title_block(meta)}{h}</body></html>')


# Checks
def check_images(body: str, md: Path, n) -> list[str]:
    """Missing image files, and extracted figures of this lesson that are never used."""
    warnings, used = [], set()
    for src in IMAGE_MD.findall(body):
        p = (md.parent / src).resolve()
        used.add(p)
        if not p.exists():
            warnings.append(f"Bild fehlt: {src}")
    fig_dir = md.parent / "figures"
    if fig_dir.is_dir() and n is not None:
        for f in sorted(fig_dir.glob(f"l{int(n)}-fig-*.png")):
            if f.resolve() not in used:
                warnings.append(f"Bild nicht eingebunden: figures/{f.name}")
    return warnings


def output_name(meta: dict, md: Path) -> str:
    if meta.get("file"):
        name = str(meta["file"])
        return name if name.endswith(".pdf") else name + ".pdf"
    t = str(meta.get("title", md.stem))
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss")):
        t = t.replace(a, b)
    t = re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")
    n = meta.get("lesson")
    return f"Lernzettel_L{n}_{t}.pdf" if n is not None else f"Lernzettel_{t}.pdf"


# Build
def write_preview(pdf: Path, dest: Path) -> int:
    """One PNG per page for visual review. Replaces the previous preview."""
    dest.mkdir(parents=True, exist_ok=True)
    for old in dest.glob("p*.png"):
        old.unlink()
    doc = pymupdf.open(pdf)
    for i, page in enumerate(doc, 1):
        page.get_pixmap(dpi=PREVIEW_DPI).save(dest / f"p{i:02d}.png")
    return doc.page_count


def build(md: Path) -> int:
    """Build PDF and preview. Returns the number of warnings."""
    md = md.resolve()
    front_matter, body = split_front_matter(md.read_text(encoding="utf-8"))
    meta = metadata(md, front_matter)
    n = meta.get("lesson")
    warnings = check_images(body, md, n)
    doc = html_document(body, meta, warnings)
    pdf = md.parent / "out" / output_name(meta, md)
    pdf.parent.mkdir(exist_ok=True)
    fonts = FontConfiguration()  # needed for the fonts in template/fonts, otherwise only installed fonts are used
    css = CSS(filename=str(CSS_FILE), font_config=fonts)
    HTML(string=doc, base_url=str(md.parent)).write_pdf(pdf, stylesheets=[css], font_config=fonts)
    preview = md.parent / ".work" / (f"l{n}" if n is not None else md.stem) / "preview"
    pages = write_preview(pdf, preview)
    print(f"PDF: {pdf} ({pages} {'Seite' if pages == 1 else 'Seiten'})")
    print(f"Vorschau: {preview}")
    for w in warnings:
        print(f"! {w}")
    return len(warnings)


def main() -> None:
    ap = argparse.ArgumentParser(description="Lernzettel-PDF bauen")
    ap.add_argument("files", type=Path, nargs="+", metavar="lesson-NN.md")
    sys.exit(1 if sum(build(md) for md in ap.parse_args().files) else 0)


if __name__ == "__main__":
    main()

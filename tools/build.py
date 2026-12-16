"""Lesson Markdown -> study-sheet PDF (WeasyPrint). Called via lz.py."""
from __future__ import annotations

import html
import re
from pathlib import Path

import markdown

from . import course as C
from . import style

CSS_FILE = C.TEMPLATE / "lernzettel.css"

# Box markup is written inside German notes, so its keywords and default labels stay German:
#   ::: merke [custom label] ... :::      suffix "-lang" lets a long box break across pages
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
IMAGE_MD = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")


# ------------------------------------------------------------------ metadata
def metadata(md: Path, front_matter: dict) -> dict:
    """course.md supplies course data and the lesson title. The lesson's own front matter overrides."""
    c = C.load_course(md.parent)
    n = front_matter.get("lesson", C.lesson_number_from_file(md))
    meta = {k: c[k] for k in ("course_code", "course", "course_short", "practice_label") if c.get(k)}
    if n is not None:
        meta["lesson"] = n
        title = (c.get("lessons", {}).get(int(n)) or {}).get("title")
        if title:
            meta["title"] = title
    meta.update({k: v for k, v in front_matter.items() if v is not None})
    return meta


# ------------------------------------------------------------------ boxes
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
                warnings.append(f"unknown box type '{kind}' (allowed: {', '.join(labels)})")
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
        warnings.append(f"{open_boxes} box{'es' if open_boxes > 1 else ''} not closed with ':::'")
        out.extend(["\n</div>\n"] * open_boxes)
    return "\n".join(out)


# ------------------------------------------------------------------ HTML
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
    h = wrap_figures(h)
    h = re.sub(r"<dt>\s*(?:›|&rsaquo;)\s*", '<dt class="sub">', h)  # "› term" = sub-term
    header = " · ".join(str(x) for x in [meta.get("course_code"), meta.get("course_short") or meta.get("course")] if x)
    return (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
            f'<title>{html.escape(str(meta.get("title", "")))}</title></head><body>'
            f'<div class="course-string">{html.escape(header)}</div>{title_block(meta)}{h}</body></html>')


# ------------------------------------------------------------------ checks
def check_images(body: str, md: Path, n) -> list[str]:
    """Missing image files, and extracted figures of this lesson that are never used."""
    warnings, used = [], set()
    for src in IMAGE_MD.findall(body):
        p = (md.parent / src).resolve()
        used.add(p)
        if not p.exists():
            warnings.append(f"image missing: {src}")
    fig_dir = md.parent / "figures"
    if fig_dir.is_dir() and n is not None:
        for f in sorted(fig_dir.glob(f"l{int(n)}-fig-*.png")):
            if f.resolve() not in used:
                warnings.append(f"image not used: figures/{f.name}")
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


# ------------------------------------------------------------------ build
def build(md: Path, write_html: bool = False) -> tuple[Path, list[str], list[tuple[int, str]]]:
    """Build the PDF. Returns (pdf_path, warnings, style_issues)."""
    from weasyprint import CSS, HTML  # imported late so lz.py can print an install hint

    md = md.resolve()
    raw = md.read_text(encoding="utf-8")
    front_matter, body = C.split_front_matter(raw)
    meta = metadata(md, front_matter)
    warnings = check_images(body, md, meta.get("lesson"))
    style_issues = style.check(body, raw.count("\n") - body.count("\n"))
    doc = html_document(body, meta, warnings)
    out = md.parent / "out"
    out.mkdir(exist_ok=True)
    pdf = out / output_name(meta, md)
    if write_html:
        (out / (pdf.stem + ".html")).write_text(doc, encoding="utf-8")
    HTML(string=doc, base_url=str(md.parent)).write_pdf(pdf, stylesheets=[CSS(filename=str(CSS_FILE))])
    return pdf, warnings, style_issues

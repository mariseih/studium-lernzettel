"""Markdown → Lernzettel-PDF (WeasyPrint). Aufruf über lz.py."""
from __future__ import annotations

import html
import re
from pathlib import Path

import markdown

from . import kurs as K
from . import stil

CSS_DATEI = K.TEMPLATE / "lernzettel.css"

KASTEN = {
    "definition": "Kerndefinition",
    "merke": "Merke",
    "praxis": "Praxisbezug",
    "beispiel": "Beispiel",
    "hinweis": "Wichtige Klarstellung",
    "info": "",
}
KASTEN_AUF = re.compile(r"^:::\s*([a-zA-ZäöüÄÖÜ\-]+)(?:\s+(.*?))?\s*$")
KASTEN_ZU = re.compile(r"^:::\s*$")
BILD_ABSATZ = re.compile(r"<p>\s*(<img [^>]*?/?>)\s*</p>")
BILD_MD = re.compile(r"!\[[^\]]*\]\(([^)\s]+)")


# ------------------------------------------------------------------ Metadaten
def metadaten(md: Path, fm: dict) -> dict:
    """KURS.md liefert Kursdaten und Lektionstitel, Frontmatter der Lektion überschreibt."""
    kdir = md.parent
    k = K.lade_kurs(kdir)
    n = fm.get("lektion", K.lektion_nr_aus_datei(md))
    meta = {key: k.get(key) for key in ("kurscode", "kurs", "kurs_kurz", "praxis_label") if k.get(key)}
    if n is not None:
        meta["lektion"] = n
        titel = (k.get("lektionen", {}).get(int(n)) or {}).get("titel")
        if titel:
            meta["titel"] = titel
    meta.update({key: v for key, v in fm.items() if v is not None})
    return meta


# ------------------------------------------------------------------ Kästen
def kaesten(text: str, meta: dict, warn: list) -> str:
    labels = dict(KASTEN)
    if meta.get("praxis_label"):
        labels["praxis"] = meta["praxis_label"]
    out, offen = [], 0
    for z in text.splitlines():
        m = KASTEN_AUF.match(z)
        if m and not KASTEN_ZU.match(z):
            typ, extra = m.group(1).lower(), ""
            if typ.endswith("-lang"):
                typ, extra = typ[:-5], " lang"
            if typ not in labels:
                warn.append(f"Unbekannter Kastentyp '{typ}' (erlaubt: {', '.join(labels)})")
                typ = "info"
            label = m.group(2) if m.group(2) is not None else labels[typ]
            out.append(f'\n<div class="box {typ}{extra}" markdown="1">\n')
            if label:
                out.append(f'<p class="label">{html.escape(label)}</p>\n')
            offen += 1
        elif KASTEN_ZU.match(z) and offen:
            out.append("\n</div>\n")
            offen -= 1
        else:
            out.append(z)
    if offen:
        warn.append(f"{offen} {'Kasten' if offen == 1 else 'Kästen'} nicht mit ':::' geschlossen")
        out.extend(["\n</div>\n"] * offen)
    return "\n".join(out)


# ------------------------------------------------------------------ HTML
def abbildungen(h: str) -> str:
    def ersetze(m):
        img = m.group(1)
        alt = (re.search(r'alt="([^"]*)"', img) or [None, ""])[1]
        cls = re.search(r'class="([^"]*)"', img)
        img = re.sub(r'\sclass="[^"]*"', "", img)
        mm = re.match(r"^(Abb\.\s*[\w.\-]+:)\s*(.*)$", alt, re.S)
        cap = f"<b>{mm.group(1)}</b> {mm.group(2)}" if mm else alt
        fig_cls = f' class="{cls.group(1)}"' if cls else ""
        return f"<figure{fig_cls}>{img}" + (f"<figcaption>{cap}</figcaption>" if alt else "") + "</figure>"
    return BILD_ABSATZ.sub(ersetze, h)


def titelblock(meta: dict) -> str:
    eyebrow = " · ".join(str(x) for x in [
        meta.get("kurscode"),
        f"Lektion {meta['lektion']}" if meta.get("lektion") is not None else None,
        "Lernzettel",
    ] if x)
    return (f'<header class="titelblock"><div class="eyebrow">{html.escape(eyebrow)}</div>'
            f'<h1 class="doc-title">{html.escape(str(meta.get("titel", "Titel")))}</h1></header>')


def html_dokument(body: str, meta: dict, warn: list) -> str:
    body = kaesten(body, meta, warn)
    h = markdown.markdown(body, extensions=["extra", "sane_lists"], output_format="html5")
    h = abbildungen(h)
    h = re.sub(r"<dt>\s*(?:›|&rsaquo;)\s*", '<dt class="sub">', h)
    kopf = " · ".join(str(x) for x in [meta.get("kurscode"), meta.get("kurs_kurz") or meta.get("kurs")] if x)
    return (f'<!DOCTYPE html><html lang="de"><head><meta charset="utf-8">'
            f'<title>{html.escape(str(meta.get("titel", "")))}</title></head><body>'
            f'<div class="kurs-string">{html.escape(kopf)}</div>{titelblock(meta)}{h}</body></html>')


# ------------------------------------------------------------------ Prüfungen
def bilder_pruefen(body: str, md: Path, n) -> list[str]:
    warn, benutzt = [], set()
    for src in BILD_MD.findall(body):
        p = (md.parent / src).resolve()
        benutzt.add(p)
        if not p.exists():
            warn.append(f"Bild fehlt: {src}")
    bdir = md.parent / "bilder"
    if bdir.is_dir() and n is not None:
        for f in sorted(bdir.glob(f"l{int(n)}-abb-*.png")):
            if f.resolve() not in benutzt:
                warn.append(f"Bild nicht eingebunden: bilder/{f.name}")
    return warn


def dateiname(meta: dict, md: Path) -> str:
    if meta.get("datei"):
        n = str(meta["datei"])
        return n if n.endswith(".pdf") else n + ".pdf"
    t = str(meta.get("titel", md.stem))
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("ß", "ss")):
        t = t.replace(a, b)
    t = re.sub(r"[^A-Za-z0-9]+", "_", t).strip("_")
    n = meta.get("lektion")
    return f"Lernzettel_L{n}_{t}.pdf" if n is not None else f"Lernzettel_{t}.pdf"


# ------------------------------------------------------------------ Bauen
def baue(md: Path, html_ausgeben: bool = False) -> tuple[Path, list[str], list[tuple[int, str]]]:
    """Baut das PDF. Gibt (pdf, warnungen, stilfehler) zurück."""
    from weasyprint import CSS, HTML  # spät importieren: lz.py gibt bei fehlender Installation einen Hinweis

    md = md.resolve()
    roh = md.read_text(encoding="utf-8")
    fm, body = K.split_frontmatter(roh)
    meta = metadaten(md, fm)
    warn = bilder_pruefen(body, md, meta.get("lektion"))
    stilfehler = stil.pruefe(body, roh.count("\n") - body.count("\n"))
    dok = html_dokument(body, meta, warn)
    out = md.parent / "out"
    out.mkdir(exist_ok=True)
    pdf = out / dateiname(meta, md)
    if html_ausgeben:
        (out / (pdf.stem + ".html")).write_text(dok, encoding="utf-8")
    HTML(string=dok, base_url=str(md.parent)).write_pdf(pdf, stylesheets=[CSS(filename=str(CSS_DATEI))])
    return pdf, warn, stilfehler

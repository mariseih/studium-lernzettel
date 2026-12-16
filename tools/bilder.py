"""Abbildungen aus dem Skript-PDF holen: Rasterbilder UND Vektorgrafiken, benannt nach der Skript-Nummer."""
from __future__ import annotations

import csv
import re
from pathlib import Path

import pymupdf

BILDUNTERSCHRIFT = re.compile(r"^\s*(Abbildung|Abb\.)\s*(\d+)\s*:?\s*(.*)$", re.I)
QUELLE = re.compile(r"^\s*Quelle\s*:", re.I)
MIN_PX = 120   # kleinere Rasterbilder (Logos, Icons) ignorieren
DPI = 200


def _bloecke(page):
    for b in page.get_text("blocks"):
        yield pymupdf.Rect(b[:4]), " ".join(b[4].split())


def bildunterschriften(page) -> list[dict]:
    out = []
    for r, t in _bloecke(page):
        m = BILDUNTERSCHRIFT.match(t)
        if m:
            out.append({"nr": int(m.group(2)), "text": t, "titel": m.group(3).strip(), "rect": r})
    return out


def _ist_absatz(page, r, t) -> bool:
    return len(t) > 90 and r.width > page.rect.width * 0.45


def _grenze_oben(page, cap) -> float:
    g = 50.0
    for r, t in _bloecke(page):
        if r.y1 <= cap.y0 - 1 and (_ist_absatz(page, r, t) or BILDUNTERSCHRIFT.match(t) or QUELLE.match(t)):
            g = max(g, r.y1)
    return g


def _grenze_unten(page, cap) -> float:
    g = page.rect.height - 50.0
    for r, t in _bloecke(page):
        if r.y0 >= cap.y1 + 1 and (_ist_absatz(page, r, t) or BILDUNTERSCHRIFT.match(t) or QUELLE.match(t)):
            g = min(g, r.y0)
    return g


def _sammle(page, oben, unten):
    region = None
    kand = [d["rect"] for d in page.get_drawings() if d["rect"].width > 2 or d["rect"].height > 2]
    kand += [pymupdf.Rect(i["bbox"]) for i in page.get_image_info()]
    for r in kand:
        if r.y0 >= oben - 2 and r.y1 <= unten + 2 and r.width < page.rect.width * 0.98:
            region = r if region is None else region | r
    if region is not None:  # Beschriftungen in/neben der Grafik mitnehmen
        for r, t in _bloecke(page):
            if BILDUNTERSCHRIFT.match(t) or QUELLE.match(t):
                continue
            if r.y0 >= oben - 2 and r.y1 <= unten + 2 and r.intersects(region + (-40, -10, 40, 10)):
                region |= r
    return region


def grafikbereich(page, cap):
    """Bereich zur Bildunterschrift. IU-Skripte setzen 'Abbildung N: …' meist ÜBER die Grafik,
    'Quelle: …' darunter. Gesucht wird oben und unten, die nähere Seite gewinnt."""
    oben = _sammle(page, _grenze_oben(page, cap), cap.y0)
    unten = _sammle(page, cap.y1, _grenze_unten(page, cap))
    if oben is None or unten is None:
        return oben or unten
    return oben if (cap.y0 - oben.y1) <= (unten.y0 - cap.y1) else unten


def quelle_zu(page, bereich) -> str:
    """'Quelle: …'-Zeile direkt unter der Grafik (falls vorhanden)."""
    if bereich is None:
        return ""
    best = None
    for r, t in _bloecke(page):
        if QUELLE.match(t) and r.y0 >= bereich.y1 - 2 and r.y0 - bereich.y1 < 70:
            if best is None or r.y0 < best[0]:
                best = (r.y0, t)
    if not best:
        return ""
    q = re.sub(r"^\s*Quelle\s*:\s*", "", best[1]).rstrip(". ")
    return re.sub(r"^(.*?)\s*\((\d{4}[a-z]?)\)$", r"\1, \2", q)  # "Müller (2021)" → "Müller, 2021"


def extrahieren(pdf: Path, seiten: list[int], lektion: int, ziel: Path, roh: Path, ueberschreiben=False) -> list[dict]:
    """Schneidet jede Abbildung aus und speichert sie als l<N>-abb-<NNN>.png.
    Bereits vorhandene Dateien bleiben erhalten (manuelle Korrekturen), außer ueberschreiben=True."""
    doc = pymupdf.open(pdf)
    ziel.mkdir(parents=True, exist_ok=True)
    roh.mkdir(parents=True, exist_ok=True)
    zeilen = []
    for s in seiten:
        page = doc[s - 1]
        infos = [i for i in page.get_image_info(xrefs=True) if i["width"] >= MIN_PX and i["height"] >= MIN_PX and i["xref"]]
        for k, info in enumerate(infos, 1):
            pix = pymupdf.Pixmap(doc, info["xref"])
            if pix.n - pix.alpha >= 4:
                pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
            pix.save(roh / f"s{s:03d}-{k}.png")
        for c in bildunterschriften(page):
            bereich = grafikbereich(page, c["rect"])
            name = f"l{lektion}-abb-{c['nr']:03d}.png"
            ziel_datei = ziel / name
            status = "fehlt"
            if bereich is not None and bereich.width > 20 and bereich.height > 20:
                if ziel_datei.exists() and not ueberschreiben:
                    status = "vorhanden"
                else:
                    clip = (bereich + (-4, -4, 4, 4)) & page.rect
                    page.get_pixmap(dpi=DPI, clip=clip).save(ziel_datei)
                    status = "raster" if any(pymupdf.Rect(i["bbox"]).intersects(bereich) for i in infos) else "vektor"
            elif ziel_datei.exists():
                status = "vorhanden"
            zeilen.append({
                "nr": c["nr"], "seite": s, "y": c["rect"].y0, "titel": c["titel"],
                "quelle": quelle_zu(page, bereich), "datei": name if status != "fehlt" else "", "status": status,
            })
    with open(roh.parent / "abbildungen.tsv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        w.writerow(["nr", "seite", "titel", "quelle", "datei", "status"])
        for z in zeilen:
            w.writerow([z["nr"], z["seite"], z["titel"], z["quelle"], z["datei"], z["status"]])
    return zeilen


def ausschneiden(pdf: Path, seite: int, ziel: Path, box=None, index: int = 0, dpi: int = DPI) -> str:
    """Einzelne Grafik ausschneiden. box = (x0, y0, x1, y1) in pt ab oben links, sonst automatisch."""
    page = pymupdf.open(pdf)[seite - 1]
    if box:
        clip = pymupdf.Rect(*box)
    else:
        caps = bildunterschriften(page)
        if not caps:
            raise ValueError("Keine Bildunterschrift auf der Seite gefunden. Bitte --box angeben")
        bereich = grafikbereich(page, caps[index]["rect"])
        if bereich is None:
            raise ValueError("Kein Grafikbereich gefunden. Bitte --box angeben")
        clip = (bereich + (-4, -4, 4, 4)) & page.rect
    ziel.parent.mkdir(parents=True, exist_ok=True)
    page.get_pixmap(dpi=dpi, clip=clip).save(ziel)
    return f"{ziel.name}: Seite {seite}, Bereich {tuple(round(x) for x in clip)} pt (Seite {page.rect.width:.0f}×{page.rect.height:.0f} pt)"

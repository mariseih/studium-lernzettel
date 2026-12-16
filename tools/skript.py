"""Skript aufbereiten: Text mit Seitenmarken, Seitenbilder, Kapitelstruktur, Gerüst der Lektionsdatei."""
from __future__ import annotations

import re
import statistics
from pathlib import Path

import pymupdf

RAND = 45  # pt oben/unten: Kopf- und Fußzeilen des Skripts


def text_export(pdf: Path, seiten: list[int], ziel: Path) -> int:
    """Skripttext in Lesereihenfolge, je Seite mit Marke '## S. 12'. Gibt Zeichenzahl zurück."""
    doc = pymupdf.open(pdf)
    teile = []
    for s in seiten:
        page = doc[s - 1]
        h = page.rect.height
        bl = [b for b in page.get_text("blocks", sort=True) if b[6] == 0 and b[1] > RAND and b[3] < h - RAND]
        teile.append(f"\n## S. {s}\n")
        for b in bl:
            t = " ".join(b[4].replace("-\n", "").split())
            if t:
                teile.append(t + "\n")
    text = "\n".join(teile)
    ziel.write_text(text, encoding="utf-8")
    return len(text)


def seitenbilder(pdf: Path, seiten: list[int], ziel: Path, dpi: int = 100) -> int:
    doc = pymupdf.open(pdf)
    ziel.mkdir(parents=True, exist_ok=True)
    for s in seiten:
        doc[s - 1].get_pixmap(dpi=dpi).save(ziel / f"s{s:03d}.png")
    return len(seiten)


def kapitel(pdf: Path, seiten: list[int], lektion: int) -> list[dict]:
    """Findet Unterkapitel-Überschriften 'N.x Titel' (größer oder fetter als Fließtext)."""
    doc = pymupdf.open(pdf)
    zeilen, groessen = [], []
    for s in seiten:
        page = doc[s - 1]
        for b in page.get_text("dict")["blocks"]:
            for ln in b.get("lines", []):
                spans = [sp for sp in ln["spans"] if sp["text"].strip()]
                if not spans:
                    continue
                txt = " ".join("".join(sp["text"] for sp in spans).split())
                gr = max(sp["size"] for sp in spans)
                fett = all(sp["flags"] & 16 or "bold" in sp["font"].lower() for sp in spans)
                groessen.append(round(spans[0]["size"], 1))
                zeilen.append((s, ln["bbox"][1], txt, gr, fett))
    if not zeilen:
        return []
    fliess = statistics.mode(groessen)
    muster = re.compile(rf"^({lektion}(?:\.\d+){{1,2}})\.?\s+(\S.{{1,90}})$")
    gefunden, nummern = [], set()
    for s, y, txt, gr, fett in zeilen:
        m = muster.match(txt)
        if m and (gr > fliess + 0.5 or fett) and m.group(1) not in nummern:
            nummern.add(m.group(1))
            gefunden.append({"nr": m.group(1), "titel": m.group(2).strip(), "seite": s, "y": y,
                             "ebene": m.group(1).count(".")})
    return gefunden


def geruest(meta: dict, kap: list[dict], abb: list[dict]) -> str:
    """Startdatei der Lektion: Unterkapitel als #, darin die Abbildungen ihrer Seiten (zum Einsortieren)."""
    zeilen = [
        "<!-- Gerüst von 'lz.py start'. Inhalt nach CLAUDE.md Absatz für Absatz einfügen.",
        "     Abbildungen stehen im richtigen Unterkapitel, aber noch nicht an der genauen Stelle. -->",
        "",
    ]
    def pos(x):
        return (x["seite"], x["y"])
    haupt = [k for k in kap if k["ebene"] == 1] or [{"nr": f"{meta['n']}.1", "titel": "Titel", "seite": 0, "y": 0}]
    for i, k in enumerate(haupt):
        naechst = pos(haupt[i + 1]) if i + 1 < len(haupt) else (10**6, 0)
        start = pos(k) if i > 0 else (0, 0)  # alles vor dem 2. Kapitel gehört zum 1.
        zeilen.append(f"# {k['nr']} {k['titel']}\n")
        for u in kap:
            if u["ebene"] == 2 and start <= pos(u) < naechst:
                zeilen.append(f"## {u['titel']}  <!-- {u['nr']} -->\n")
        for a in abb:
            if start <= pos(a) < naechst and a.get("datei"):
                q = f" (Quelle: {a['quelle']})" if a.get("quelle") else " (Quelle: …)"
                zeilen.append(f"![Abb. {a['nr']}: {a['titel']}{q}](bilder/{a['datei']})\n")
        zeilen.append("")
    return "\n".join(zeilen).rstrip() + "\n"

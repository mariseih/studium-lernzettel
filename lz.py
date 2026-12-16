#!/usr/bin/env python3
"""
lz · ein Befehl für alle Schritte der Lernzettel-Erstellung

  python3 lz.py kurs <KURS>                     neuen Kurs anlegen (Ordner + KURS.md)
  python3 lz.py start <KURS> <N> [--neu]        Lektion vorbereiten: Skripttext, Seitenbilder,
                                                Abbildungen ausschneiden, Gerüst lektion-NN.md
  python3 lz.py bauen <KURS> [N]                PDF bauen (ohne N: alle Lektionen)
  python3 lz.py pruefen <KURS> <N>              bauen + Stil + Abdeckung + Vorschaubild
  python3 lz.py abb <KURS> <N> <ABB-NR> --seite S [--box X0 Y0 X1 Y1]
                                                eine Abbildung (neu) ausschneiden
  python3 lz.py template                        Template-PDF neu bauen

<KURS> ist der Ordnername unter kurse/ (z. B. der Kurscode).
Arbeitsdateien landen in kurse/<KURS>/.arbeit/l<N>/ (nicht im Git).
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

HIER = Path(__file__).resolve().parent
sys.path.insert(0, str(HIER))

try:
    import pymupdf
    import yaml  # noqa: F401
    import markdown  # noqa: F401
    from tools import abdeckung, bilder, build, skript
    from tools import kurs as K
except ImportError as e:  # freundlicher Hinweis statt Traceback
    sys.exit(f"Fehlendes Paket: {e.name}\nEinrichten: pip install -r requirements.txt  (macOS vorher: brew install pango)")


def ok(t):
    print(f"  ✓ {t}")


def warn(t):
    print(f"  ! {t}")


def bericht_bauen(md: Path) -> int:
    pdf, w, s = build.baue(md)
    ok(f"PDF: {pdf.relative_to(HIER)}")
    for x in w:
        warn(x)
    if s:
        warn(f"{len(s)} Stilfehler (CLAUDE.md §4):")
        for z, m in s:
            print(f"      Zeile {z}: {m}")
    return len(w) + len(s)


# ------------------------------------------------------------------ Befehle
def cmd_kurs(a):
    d = K.KURSE / a.kurs
    for u in ("quellen", "bilder"):
        (d / u).mkdir(parents=True, exist_ok=True)
    ziel = d / "KURS.md"
    if ziel.exists():
        warn(f"{ziel.relative_to(HIER)} existiert schon, nicht überschrieben")
    else:
        text = (K.TEMPLATE / "kurs-vorlage" / "KURS.md").read_text(encoding="utf-8")
        ziel.write_text(text.replace("KURSCODE01", a.kurs), encoding="utf-8")
        ok(f"{ziel.relative_to(HIER)} angelegt")
    print(f"Nächste Schritte: Skript nach kurse/{a.kurs}/quellen/ legen, KURS.md ausfüllen, dann: python3 lz.py start {a.kurs} 1")


def cmd_start(a):
    kdir = K.kurs_dir(a.kurs)
    L = K.lektion(kdir, a.n)
    doc = pymupdf.open(L["skript"])
    seiten = K.parse_seiten(L["seiten_spec"], doc.page_count)
    ar = L["arbeit"]
    print(f"Lektion {a.n}: {L['titel']} · Skript-Seiten {seiten[0]} bis {seiten[-1]} ({len(seiten)} S.)")

    n_txt = skript.text_export(L["skript"], seiten, ar / "skript.md")
    ok(f"Skripttext: {(ar / 'skript.md').relative_to(kdir)} ({n_txt // 1000} k Zeichen)")
    skript.seitenbilder(L["skript"], seiten, ar / "seiten")
    ok(f"Seitenbilder: {(ar / 'seiten').relative_to(kdir)}/ ({len(seiten)} PNG)")

    abb = bilder.extrahieren(L["skript"], seiten, a.n, L["bilder"], ar / "roh", ueberschreiben=a.neu)
    fehlt = [x for x in abb if x["status"] == "fehlt"]
    ok(f"Abbildungen: {len(abb)} gefunden, {len(abb) - len(fehlt)} als Datei in bilder/ "
       f"(Liste: {(ar / 'abbildungen.tsv').relative_to(kdir)})")
    for x in fehlt:
        warn(f"Abb. {x['nr']} (S. {x['seite']}) nicht automatisch ausschneidbar → python3 lz.py abb {a.kurs} {a.n} {x['nr']} --seite {x['seite']} --box …")

    kap = skript.kapitel(L["skript"], seiten, a.n)
    ok(f"Kapitel erkannt: {', '.join(k['nr'] for k in kap) or 'keine'}")
    md = L["md"]
    if md.exists() and not a.neu:
        warn(f"{md.name} existiert schon, Gerüst nicht geschrieben (mit --neu überschreiben)")
    else:
        md.write_text(skript.geruest({"n": a.n}, kap, abb), encoding="utf-8")
        ok(f"Gerüst: {md.name}")
    print("Jetzt: skript.md + Seitenbilder lesen, jede Abbildung in bilder/ ansehen, Lektion schreiben, dann lz.py pruefen.")


def cmd_bauen(a):
    if a.kurs.endswith(".md"):
        return bericht_bauen(Path(a.kurs))
    kdir = K.kurs_dir(a.kurs)
    dateien = [K.lektion_md(kdir, a.n)] if a.n else sorted(kdir.glob("lektion-*.md"))
    if not dateien or not dateien[0].exists():
        sys.exit("Keine Lektionsdatei gefunden")
    probleme = 0
    for md in dateien:
        print(f"→ {md.name}")
        probleme += bericht_bauen(md)
    return probleme


def vorschau(pdf: Path, ziel: Path) -> Path:
    """Alle Seiten als eine Übersichtsgrafik (4 Seiten pro Reihe) für die Sichtkontrolle."""
    from PIL import Image
    doc = pymupdf.open(pdf)
    bilder_ = []
    for p in doc:
        pix = p.get_pixmap(dpi=55)
        bilder_.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    w, h = bilder_[0].size
    spalten = min(4, len(bilder_))
    reihen = (len(bilder_) + spalten - 1) // spalten
    blatt = Image.new("RGB", (spalten * (w + 10) + 10, reihen * (h + 10) + 10), (200, 196, 190))
    for i, im in enumerate(bilder_):
        blatt.paste(im, (10 + (i % spalten) * (w + 10), 10 + (i // spalten) * (h + 10)))
    blatt.save(ziel)
    return ziel


def cmd_pruefen(a):
    kdir = K.kurs_dir(a.kurs)
    L = K.lektion(kdir, a.n)
    md = L["md"]
    print(f"→ {md.name}")
    pdf, w, s = build.baue(md)
    seiten_pdf = pymupdf.open(pdf).page_count
    ok(f"PDF: {pdf.relative_to(kdir)} ({seiten_pdf} S.)")
    for x in w:
        warn(x)
    if s:
        warn(f"{len(s)} Stilfehler (CLAUDE.md §4):")
        for z, m in s:
            print(f"      Zeile {z}: {m}")
    seiten = K.parse_seiten(L["seiten_spec"], pymupdf.open(L["skript"]).page_count)
    z = abdeckung.pruefe(L["skript"], seiten, md, L["arbeit"] / "abdeckung.md")
    print(f"  {'✓' if not (z['schwach'] or z['abb_fehlt']) else '!'} Abdeckung: {z['absaetze']} Absätze, "
          f"{z['schwach']} nachzulesen · Abbildungen {z['abb_skript'] - len(z['abb_fehlt'])}/{z['abb_skript']} · "
          f"{z['begriffe_fehlen']} Begriffe ohne Treffer → {(L['arbeit'] / 'abdeckung.md').relative_to(kdir)}")
    v = vorschau(pdf, L["arbeit"] / "vorschau.png")
    ok(f"Vorschau: {v.relative_to(kdir)}")
    offen = len(w) + len(s) + z["schwach"] + len(z["abb_fehlt"])
    print("FERTIG: keine offenen Punkte" if offen == 0 else f"OFFEN: {offen} Punkt(e)")
    return offen


def cmd_abb(a):
    kdir = K.kurs_dir(a.kurs)
    L = K.lektion(kdir, a.n)
    ziel = L["bilder"] / f"l{a.n}-abb-{a.nr:03d}.png"
    ok(bilder.ausschneiden(L["skript"], a.seite, ziel, box=a.box, index=a.index))


def cmd_template(a):
    md = K.TEMPLATE / "beispiel" / "lektion-beispiel.md"
    return bericht_bauen(md)


def main():
    ap = argparse.ArgumentParser(prog="lz.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("kurs"); p.add_argument("kurs"); p.set_defaults(f=cmd_kurs)
    p = sub.add_parser("start"); p.add_argument("kurs"); p.add_argument("n", type=int)
    p.add_argument("--neu", action="store_true", help="Gerüst und Abbildungen überschreiben"); p.set_defaults(f=cmd_start)
    p = sub.add_parser("bauen"); p.add_argument("kurs"); p.add_argument("n", type=int, nargs="?"); p.set_defaults(f=cmd_bauen)
    p = sub.add_parser("pruefen"); p.add_argument("kurs"); p.add_argument("n", type=int); p.set_defaults(f=cmd_pruefen)
    p = sub.add_parser("abb"); p.add_argument("kurs"); p.add_argument("n", type=int); p.add_argument("nr", type=int)
    p.add_argument("--seite", type=int, required=True)
    p.add_argument("--box", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    p.add_argument("--index", type=int, default=0, help="welche Bildunterschrift der Seite (0 = erste)")
    p.set_defaults(f=cmd_abb)
    p = sub.add_parser("template"); p.set_defaults(f=cmd_template)
    a = ap.parse_args()
    try:
        r = a.f(a)
    except K.Fehler as e:
        sys.exit(f"Fehler: {e}")
    sys.exit(1 if r else 0)


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""lz: one command for every step of building a study sheet. User-facing output is German."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

try:
    import markdown  # noqa: F401  (import check only)
    import pymupdf
    import yaml  # noqa: F401  (import check only)

    from tools import build, coverage, figures, script
    from tools import course as C
except ImportError as e:  # friendly hint instead of a traceback
    sys.exit(f"Paket fehlt: {e.name}\nEinrichten: pip install -r requirements.txt  (macOS vorher: brew install pango)")


def ok(msg):
    print(f"  ✓ {msg}")


def warn(msg):
    print(f"  ! {msg}")


def report_build(pdf, warnings, style_issues, base: Path) -> int:
    ok(f"PDF: {pdf.relative_to(base)}")
    for w in warnings:
        warn(w)
    if style_issues:
        warn(f"{len(style_issues)} Stilfehler (CLAUDE.md §4):")
        for line, msg in style_issues:
            print(f"      Zeile {line}: {msg}")
    return len(warnings) + len(style_issues)


# Commands
def cmd_course(a):
    d = C.COURSES / a.course
    for sub in ("sources", "figures"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    target = d / "course.md"
    if target.exists():
        warn(f"{target.relative_to(ROOT)} existiert schon, nicht überschrieben")
    else:
        text = (C.TEMPLATE / "course-template" / "course.md").read_text(encoding="utf-8")
        target.write_text(text.replace("KURSCODE01", a.course), encoding="utf-8")
        ok(f"angelegt: {target.relative_to(ROOT)}")
    print(f"Weiter: Skript nach courses/{a.course}/sources/ legen, course.md ausfüllen, "
          f"dann: python3 lz.py start {a.course} 1")


def cmd_start(a):
    cdir = C.course_dir(a.course)
    L = C.lesson(cdir, a.n)
    pages = C.parse_pages(L["pages_spec"], pymupdf.open(L["script"]).page_count)
    work = L["work"]
    print(f"Lektion {a.n}: {L['title']} · Skriptseiten {pages[0]} bis {pages[-1]} ({len(pages)} S.)")

    chars = script.export_text(L["script"], pages, work / "script.md")
    ok(f"Skripttext: {(work / 'script.md').relative_to(cdir)} ({chars // 1000}k Zeichen)")
    script.render_pages(L["script"], pages, work / "pages")
    ok(f"Seitenbilder: {(work / 'pages').relative_to(cdir)}/ ({len(pages)} PNG)")

    figs = figures.extract(L["script"], pages, a.n, L["figures"], work / "raw", overwrite=a.force)
    missing = [f for f in figs if f["status"] == "missing"]
    ok(f"Abbildungen: {len(figs)} gefunden, {len(figs) - len(missing)} in figures/ gespeichert "
       f"(Liste: {(work / 'figures.tsv').relative_to(cdir)})")
    for f in missing:
        warn(f"Abb. {f['no']} (S. {f['page']}) nicht automatisch ausschneidbar → "
             f"python3 lz.py fig {a.course} {a.n} {f['no']} --page {f['page']} --box …")

    chaps = script.chapters(L["script"], pages, a.n)
    ok(f"Kapitel erkannt: {', '.join(c['no'] for c in chaps) or 'keine'}")
    md = L["md"]
    if md.exists() and not a.force:
        warn(f"{md.name} existiert schon, Gerüst nicht geschrieben (--force überschreibt)")
    else:
        md.write_text(script.skeleton(a.n, chaps, figs), encoding="utf-8")
        ok(f"Gerüst: {md.name}")
    print("Weiter: script.md und Seitenbilder lesen, jede Abbildung ansehen, Lektion schreiben, dann lz.py check.")


def cmd_build(a):
    if a.course.endswith(".md"):
        return report_build(*build.build(Path(a.course)), ROOT)
    cdir = C.course_dir(a.course)
    files = [C.lesson_md(cdir, a.n)] if a.n else sorted(cdir.glob("lesson-*.md"))
    if not files or not files[0].exists():
        sys.exit("Keine Lektionsdatei gefunden")
    issues = 0
    for md in files:
        print(f"→ {md.name}")
        issues += report_build(*build.build(md), ROOT)
    return issues


def contact_sheet(pdf: Path, dest: Path) -> Path:
    """All pages as one overview image (4 per row) for visual review."""
    from PIL import Image
    pages = []
    for p in pymupdf.open(pdf):
        pix = p.get_pixmap(dpi=55)
        pages.append(Image.frombytes("RGB", (pix.width, pix.height), pix.samples))
    w, h = pages[0].size
    cols = min(4, len(pages))
    rows = (len(pages) + cols - 1) // cols
    sheet = Image.new("RGB", (cols * (w + 10) + 10, rows * (h + 10) + 10), (200, 196, 190))
    for i, im in enumerate(pages):
        sheet.paste(im, (10 + (i % cols) * (w + 10), 10 + (i // cols) * (h + 10)))
    sheet.save(dest)
    return dest


def cmd_check(a):
    cdir = C.course_dir(a.course)
    L = C.lesson(cdir, a.n)
    print(f"→ {L['md'].name}")
    pdf, warnings, style_issues = build.build(L["md"])
    issues = report_build(pdf, warnings, style_issues, cdir)
    n_pages = pymupdf.open(pdf).page_count
    print(f"      ({n_pages} {'Seite' if n_pages == 1 else 'Seiten'})")
    pages = C.parse_pages(L["pages_spec"], pymupdf.open(L["script"]).page_count)
    report = L["work"] / "coverage.md"
    s = coverage.check(L["script"], pages, L["md"], report)
    mark = "✓" if not (s["weak"] or s["figures_missing"]) else "!"
    print(f"  {mark} Abdeckung: {s['paragraphs']} Absätze, {s['weak']} nachzulesen · "
          f"Abbildungen {s['figures'] - len(s['figures_missing'])}/{s['figures']} · "
          f"{s['terms_missing']} Begriffe ohne Treffer → {report.relative_to(cdir)}")
    ok(f"Vorschau: {contact_sheet(pdf, L['work'] / 'preview.png').relative_to(cdir)}")
    issues += s["weak"] + len(s["figures_missing"])
    print("FERTIG: keine offenen Punkte" if issues == 0 else f"OFFEN: {issues} Punkt(e)")
    return issues


def cmd_fig(a):
    cdir = C.course_dir(a.course)
    L = C.lesson(cdir, a.n)
    dest = L["figures"] / f"l{a.n}-fig-{a.no:03d}.png"
    ok(figures.crop(L["script"], a.page, dest, box=a.box, index=a.index))


def cmd_template(a):
    return report_build(*build.build(C.TEMPLATE / "example" / "lesson-example.md"), ROOT)


def main():
    ap = argparse.ArgumentParser(prog="lz.py", description="Ein Befehl für alle Schritte der Lernzettel-Erstellung.", formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("course", help="Kursordner anlegen")
    p.add_argument("course")
    p.set_defaults(func=cmd_course)

    p = sub.add_parser("start", help="Lektion vorbereiten")
    p.add_argument("course")
    p.add_argument("n", type=int)
    p.add_argument("--force", action="store_true", help="Gerüst und ausgeschnittene Abbildungen überschreiben")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("build", help="PDF bauen")
    p.add_argument("course", help="Kursordner oder Pfad zu einer .md-Datei")
    p.add_argument("n", type=int, nargs="?")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("check", help="bauen + Stil + Abdeckung + Vorschau")
    p.add_argument("course")
    p.add_argument("n", type=int)
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("fig", help="eine Abbildung ausschneiden")
    p.add_argument("course")
    p.add_argument("n", type=int)
    p.add_argument("no", type=int, help="Abbildungsnummer im Skript")
    p.add_argument("--page", type=int, required=True)
    p.add_argument("--box", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    p.add_argument("--index", type=int, default=0, help="welche Bildunterschrift der Seite (0 = erste)")
    p.set_defaults(func=cmd_fig)

    p = sub.add_parser("template", help="Template-PDF neu bauen")
    p.set_defaults(func=cmd_template)

    a = ap.parse_args()
    try:
        result = a.func(a)
    except C.ConfigError as e:
        sys.exit(f"Fehler: {e}")
    sys.exit(1 if result else 0)


if __name__ == "__main__":
    main()

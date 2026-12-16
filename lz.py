#!/usr/bin/env python3
"""
lz: one command for every step of building a study sheet (Lernzettel)

  python3 lz.py course <COURSE>                 create a course folder with course.md
  python3 lz.py start <COURSE> <N> [--force]    prepare lesson N: script text, page images,
                                                figures, skeleton lesson-NN.md
  python3 lz.py build <COURSE> [N]              build PDF (without N: all lessons)
  python3 lz.py check <COURSE> <N>              build + style + coverage + preview image
  python3 lz.py fig <COURSE> <N> <FIG-NO> --page P [--box X0 Y0 X1 Y1]
                                                (re-)crop a single figure
  python3 lz.py template                        rebuild the template PDF

<COURSE> is the folder name under courses/ (e.g. the course code).
Working files go to courses/<COURSE>/.work/l<N>/ (never committed).
"""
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
    sys.exit(f"Missing package: {e.name}\nSetup: pip install -r requirements.txt  (macOS first: brew install pango)")


def ok(msg):
    print(f"  ✓ {msg}")


def warn(msg):
    print(f"  ! {msg}")


def report_build(pdf, warnings, style_issues, base: Path) -> int:
    ok(f"PDF: {pdf.relative_to(base)}")
    for w in warnings:
        warn(w)
    if style_issues:
        warn(f"{len(style_issues)} style issue(s) (CLAUDE.md §4):")
        for line, msg in style_issues:
            print(f"      line {line}: {msg}")
    return len(warnings) + len(style_issues)


# ------------------------------------------------------------------ commands
def cmd_course(a):
    d = C.COURSES / a.course
    for sub in ("sources", "figures"):
        (d / sub).mkdir(parents=True, exist_ok=True)
    target = d / "course.md"
    if target.exists():
        warn(f"{target.relative_to(ROOT)} already exists, left unchanged")
    else:
        text = (C.TEMPLATE / "course-template" / "course.md").read_text(encoding="utf-8")
        target.write_text(text.replace("KURSCODE01", a.course), encoding="utf-8")
        ok(f"created {target.relative_to(ROOT)}")
    print(f"Next: put the script PDF into courses/{a.course}/sources/, fill in course.md, "
          f"then run: python3 lz.py start {a.course} 1")


def cmd_start(a):
    cdir = C.course_dir(a.course)
    L = C.lesson(cdir, a.n)
    pages = C.parse_pages(L["pages_spec"], pymupdf.open(L["script"]).page_count)
    work = L["work"]
    print(f"Lesson {a.n}: {L['title']} · script pages {pages[0]} to {pages[-1]} ({len(pages)} pages)")

    chars = script.export_text(L["script"], pages, work / "script.md")
    ok(f"script text: {(work / 'script.md').relative_to(cdir)} ({chars // 1000}k characters)")
    script.render_pages(L["script"], pages, work / "pages")
    ok(f"page images: {(work / 'pages').relative_to(cdir)}/ ({len(pages)} PNG)")

    figs = figures.extract(L["script"], pages, a.n, L["figures"], work / "raw", overwrite=a.force)
    missing = [f for f in figs if f["status"] == "missing"]
    ok(f"figures: {len(figs)} found, {len(figs) - len(missing)} saved in figures/ "
       f"(list: {(work / 'figures.tsv').relative_to(cdir)})")
    for f in missing:
        warn(f"Abb. {f['no']} (p. {f['page']}) could not be cropped automatically → "
             f"python3 lz.py fig {a.course} {a.n} {f['no']} --page {f['page']} --box …")

    chaps = script.chapters(L["script"], pages, a.n)
    ok(f"sections found: {', '.join(c['no'] for c in chaps) or 'none'}")
    md = L["md"]
    if md.exists() and not a.force:
        warn(f"{md.name} already exists, skeleton not written (use --force to overwrite)")
    else:
        md.write_text(script.skeleton(a.n, chaps, figs), encoding="utf-8")
        ok(f"skeleton: {md.name}")
    print("Next: read script.md and the page images, look at every figure, write the lesson, then run lz.py check.")


def cmd_build(a):
    if a.course.endswith(".md"):
        return report_build(*build.build(Path(a.course)), ROOT)
    cdir = C.course_dir(a.course)
    files = [C.lesson_md(cdir, a.n)] if a.n else sorted(cdir.glob("lesson-*.md"))
    if not files or not files[0].exists():
        sys.exit("No lesson file found")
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
    print(f"      ({n_pages} page{'s' if n_pages != 1 else ''})")
    pages = C.parse_pages(L["pages_spec"], pymupdf.open(L["script"]).page_count)
    report = L["work"] / "coverage.md"
    s = coverage.check(L["script"], pages, L["md"], report)
    mark = "✓" if not (s["weak"] or s["figures_missing"]) else "!"
    print(f"  {mark} coverage: {s['paragraphs']} paragraphs, {s['weak']} to re-read · "
          f"figures {s['figures'] - len(s['figures_missing'])}/{s['figures']} · "
          f"{s['terms_missing']} key terms not found → {report.relative_to(cdir)}")
    ok(f"preview: {contact_sheet(pdf, L['work'] / 'preview.png').relative_to(cdir)}")
    issues += s["weak"] + len(s["figures_missing"])
    print("DONE: no open issues" if issues == 0 else f"OPEN: {issues} issue(s)")
    return issues


def cmd_fig(a):
    cdir = C.course_dir(a.course)
    L = C.lesson(cdir, a.n)
    dest = L["figures"] / f"l{a.n}-fig-{a.no:03d}.png"
    ok(figures.crop(L["script"], a.page, dest, box=a.box, index=a.index))


def cmd_template(a):
    return report_build(*build.build(C.TEMPLATE / "example" / "lesson-example.md"), ROOT)


def main():
    ap = argparse.ArgumentParser(prog="lz.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("course", help="create a course folder")
    p.add_argument("course")
    p.set_defaults(func=cmd_course)

    p = sub.add_parser("start", help="prepare a lesson")
    p.add_argument("course")
    p.add_argument("n", type=int)
    p.add_argument("--force", action="store_true", help="overwrite skeleton and extracted figures")
    p.set_defaults(func=cmd_start)

    p = sub.add_parser("build", help="build PDF(s)")
    p.add_argument("course", help="course folder or path to a .md file")
    p.add_argument("n", type=int, nargs="?")
    p.set_defaults(func=cmd_build)

    p = sub.add_parser("check", help="build + style + coverage + preview")
    p.add_argument("course")
    p.add_argument("n", type=int)
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("fig", help="crop a single figure")
    p.add_argument("course")
    p.add_argument("n", type=int)
    p.add_argument("no", type=int, help="figure number in the script")
    p.add_argument("--page", type=int, required=True)
    p.add_argument("--box", type=float, nargs=4, metavar=("X0", "Y0", "X1", "Y1"))
    p.add_argument("--index", type=int, default=0, help="which caption on the page (0 = first)")
    p.set_defaults(func=cmd_fig)

    p = sub.add_parser("template", help="rebuild the template PDF")
    p.set_defaults(func=cmd_template)

    a = ap.parse_args()
    try:
        result = a.func(a)
    except C.ConfigError as e:
        sys.exit(f"Error: {e}")
    sys.exit(1 if result else 0)


if __name__ == "__main__":
    main()

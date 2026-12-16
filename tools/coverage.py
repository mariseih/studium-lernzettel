"""Coverage check: did every script paragraph and every figure make it into the study sheet?

Heuristic: for each paragraph, measure the share of its content words (by stem) that occur in the lesson
Markdown. The script's learning objectives and summary are skipped, they do not belong in the sheet.
A paragraph above the threshold is probably covered. Below it, re-read it in the script.
"""
from __future__ import annotations

import re
from pathlib import Path

import pymupdf

# German (plus a few English) function words that carry no content
STOPWORDS = set("""
aber alle allem allen aller alles als also am an ander andere anderem anderen anderer anderes auch auf aus bei
beim bereits besonders bis bzw damit dann darauf daran darin darum das dass daher dabei dadurch dafür dagegen
dazu dem den denen denn der deren des deshalb dessen die dies diese diesem diesen dieser dieses doch dort durch
ein eine einem einen einer eines einige einigen einiger einmal er es etwa etwas euch für gegen gibt hat hatte
haben hier hin hinter ich ihm ihn ihnen ihr ihre ihrem ihren ihrer ihres im immer in indem ins ist ja jede jedem
jeden jeder jedes jedoch jene jenem jenen jener jenes kann kein keine keinem keinen keiner können könnte machen
man manche mehr mit muss müssen nach neben nicht nichts noch nun nur ob oder ohne sehr sein seine seinem seinen
seiner seines selbst sich sie sind so solche soll sollen sollte sondern sowie über um und uns unser unter viel
vom von vor war waren was weil welche welchem welchen welcher welches wenn wer werden wie wieder will wir wird
wo wurde wurden zu zum zur zwar zwischen sowohl oft häufig dabei beispielsweise etc usw also hierbei sodass
somit wobei wodurch allerdings eben gerade ebenfalls jeweils gleichzeitig
the and of to in is for on that with as by are this be or an it from at which
""".split())

MARGIN = 55  # pt top/bottom: running header and footer
# Patterns match the German script text
FIGURE_OR_TABLE = re.compile(r"^(Abbildung|Abb\.|Tabelle|Quelle)\s*\d*", re.I)
OBJECTIVES = re.compile(r"^(lernziele|wenn sie diese lektion bearbeitet haben)", re.I)
SUMMARY = re.compile(r"^zusammenfassung\b", re.I)
SECTION = re.compile(r"^(\d+(\.\d+)*\.?\s+\S|einführung\b|einleitung\b)", re.I)


def _stem(w: str) -> str:
    """Crude German stemmer: drop common endings, keep the first 7 letters."""
    w = w.lower()
    if len(w) > 6:
        w = re.sub(r"(ungen|ung|en|er|es|em|e|n|s)$", "", w)
    return w[:7]


def _words(t: str):
    return re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß0-9\-]+", t)


def _content_words(t: str):
    return [w for w in _words(t) if len(w) >= 4 and w.lower() not in STOPWORDS]


def _key_terms(t: str) -> set[str]:
    """Abbreviations, numbers with units, years and long hyphenated compounds."""
    terms = set(re.findall(r"\b[A-ZÄÖÜ][A-ZÄÖÜ0-9]{1,}[a-z]?\b", t))                       # KPI, ERP, IPv6
    terms |= set(re.findall(r"\b\d+(?:[.,]\d+)?\s?(?:%|Bit|Byte|KB|MB|GB|TB|ms|Hz|€|Euro)\b", t))
    terms |= set(re.findall(r"\b(?:19|20)\d{2}\b", t))
    terms |= {w for w in re.findall(r"\b\w+-\w+(?:-\w+)*\b", t) if len(w) > 7}
    return terms


def paragraphs(doc, pages):
    """Yield (page, text, kind) with kind = 'content' or 'skipped' (objectives, summary)."""
    mode = "content"
    for p in pages:
        page = doc[p - 1]
        h = page.rect.height
        for b in page.get_text("blocks", sort=True):
            if b[6] != 0 or b[3] < MARGIN or b[1] > h - MARGIN:
                continue
            t = " ".join(b[4].replace("-\n", "").split())
            if OBJECTIVES.match(t):
                mode = "objectives"
            elif SUMMARY.match(t):
                mode = "summary"
            elif mode == "objectives" and SECTION.match(t) and len(t) < 90:
                mode = "content"
            if len(t) < 40 or FIGURE_OR_TABLE.match(t):
                continue
            yield p, t, ("content" if mode == "content" else "skipped")


def check(pdf: Path, pages: list[int], md: Path, report: Path, threshold: float = 0.6) -> dict:
    doc = pymupdf.open(pdf)
    md_text = md.read_text(encoding="utf-8")
    md_lower = md_text.lower()
    md_stems = {_stem(w) for w in _words(md_text)}

    weak, checked, skipped, missing_terms = [], 0, 0, {}
    for p, t, kind in paragraphs(doc, pages):
        words = _content_words(t)
        if len(words) < 6:
            continue
        if kind == "skipped":
            skipped += 1
            continue
        checked += 1
        hits = [w for w in words if _stem(w) in md_stems]
        ratio = len(hits) / len(words)
        if ratio < threshold:
            missing = sorted({w for w in words if _stem(w) not in md_stems}, key=str.lower)
            weak.append((p, ratio, t, missing))
        for term in _key_terms(t):
            if term.lower() not in md_lower:
                missing_terms.setdefault(term, set()).add(p)

    figs_script = set()
    for p in pages:
        for blk in doc[p - 1].get_text("blocks"):
            m = re.match(r"^\s*Abbildung\s+(\d+)", blk[4])
            if m:
                figs_script.add(int(m.group(1)))
    figs_md = {int(n) for n in re.findall(r"Abb\.\s*(\d+)", md_text)}
    figs_missing = sorted(figs_script - figs_md)

    summary = {
        "paragraphs": checked, "weak": len(weak), "skipped": skipped,
        "figures": len(figs_script), "figures_missing": figs_missing, "terms_missing": len(missing_terms),
    }
    r = [f"# Coverage · {md.name}\n",
         f"Script: {pdf.name}, pages {pages[0]} to {pages[-1]}, threshold {threshold:.0%}\n",
         f"- Paragraphs checked: {checked}, to re-read: **{len(weak)}**",
         f"- Skipped (learning objectives, summary): {skipped}",
         f"- Figures in script: {len(figs_script)}, missing in sheet: **{len(figs_missing)}**",
         f"- Key terms, abbreviations, numbers not found: **{len(missing_terms)}**\n"]
    if figs_missing:
        r += ["## Missing figures\n", ", ".join(f"Abb. {n}" for n in figs_missing) + "\n"]
    if weak:
        r.append("## Weakly covered paragraphs\n")
        for p, q, t, missing in sorted(weak, key=lambda x: (x[0], x[1])):
            r += [f"### p. {p} · {q:.0%}", f"> {t[:600]}{'…' if len(t) > 600 else ''}\n",
                  f"Missing words: {', '.join(missing[:25])}\n"]
    if missing_terms:
        r.append("## Key terms, abbreviations, numbers not found\n")
        for term, ps in sorted(missing_terms.items(), key=lambda x: (min(x[1]), x[0].lower())):
            r.append(f"- `{term}` (p. {', '.join(map(str, sorted(ps)))})")
    report.write_text("\n".join(r) + "\n", encoding="utf-8")
    return summary

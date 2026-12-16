"""Abdeckungs-Check: Ist jeder Skript-Absatz und jede Abbildung im Lernzettel angekommen?

Heuristik: Je Absatz wird geprüft, welcher Anteil seiner inhaltstragenden Wörter (Wortstamm) im Lernzettel
vorkommt. Lernziele und Zusammenfassung des Skripts werden übersprungen (gehören nicht in den Lernzettel).
Liegt ein Absatz über der Schwelle, ist er wahrscheinlich abgedeckt. Liegt er darunter, im Skript nachlesen.
"""
from __future__ import annotations

import re
from pathlib import Path

import pymupdf

STOPP = set("""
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

RAND = 55
BILD = re.compile(r"^(Abbildung|Abb\.|Tabelle|Quelle)\s*\d*", re.I)
LERNZIELE = re.compile(r"^(lernziele|wenn sie diese lektion bearbeitet haben)", re.I)
ZUSAMMENFASSUNG = re.compile(r"^zusammenfassung\b", re.I)
KAPITEL = re.compile(r"^(\d+(\.\d+)*\.?\s+\S|einführung\b|einleitung\b)", re.I)


def _stamm(w: str) -> str:
    w = w.lower()
    if len(w) > 6:
        w = re.sub(r"(ungen|ung|en|er|es|em|e|n|s)$", "", w)
    return w[:7]


def _woerter(t: str):
    return re.findall(r"[A-Za-zÄÖÜäöüß][A-Za-zÄÖÜäöüß0-9\-]+", t)


def _wichtig(t: str):
    return [w for w in _woerter(t) if len(w) >= 4 and w.lower() not in STOPP]


def _fachbegriffe(t: str) -> set[str]:
    b = set(re.findall(r"\b[A-ZÄÖÜ][A-ZÄÖÜ0-9]{1,}[a-z]?\b", t))                     # KPI, ERP, IPv6
    b |= set(re.findall(r"\b\d+(?:[.,]\d+)?\s?(?:%|Bit|Byte|KB|MB|GB|TB|ms|Hz|€|Euro)\b", t))
    b |= set(re.findall(r"\b(?:19|20)\d{2}\b", t))                                       # Jahreszahlen
    b |= {w for w in re.findall(r"\b\w+-\w+(?:-\w+)*\b", t) if len(w) > 7}
    return b


def absaetze(doc, seiten):
    """(seite, text, art) mit art = inhalt | uebersprungen"""
    modus = "inhalt"
    for s in seiten:
        page = doc[s - 1]
        h = page.rect.height
        for b in page.get_text("blocks", sort=True):
            if b[6] != 0 or b[3] < RAND or b[1] > h - RAND:
                continue
            t = " ".join(b[4].replace("-\n", "").split())
            if LERNZIELE.match(t):
                modus = "lernziele"
            elif ZUSAMMENFASSUNG.match(t):
                modus = "zusammenfassung"
            elif modus == "lernziele" and KAPITEL.match(t) and len(t) < 90:
                modus = "inhalt"
            if len(t) < 40 or BILD.match(t):
                continue
            yield s, t, ("inhalt" if modus == "inhalt" else "uebersprungen")


def pruefe(pdf: Path, seiten: list[int], md: Path, bericht: Path, schwelle: float = 0.6) -> dict:
    doc = pymupdf.open(pdf)
    md_text = md.read_text(encoding="utf-8")
    md_klein = md_text.lower()
    md_staemme = {_stamm(w) for w in _woerter(md_text)}

    schwach, geprueft, uebersprungen, fehlende = [], 0, 0, {}
    for s, t, art in absaetze(doc, seiten):
        wichtig = _wichtig(t)
        if len(wichtig) < 6:
            continue
        if art == "uebersprungen":
            uebersprungen += 1
            continue
        geprueft += 1
        treffer = [w for w in wichtig if _stamm(w) in md_staemme]
        quote = len(treffer) / len(wichtig)
        if quote < schwelle:
            fehlt = sorted({w for w in wichtig if _stamm(w) not in md_staemme}, key=str.lower)
            schwach.append((s, quote, t, fehlt))
        for f in _fachbegriffe(t):
            if f.lower() not in md_klein:
                fehlende.setdefault(f, set()).add(s)

    abb_skript = set()
    for s in seiten:
        for blk in doc[s - 1].get_text("blocks"):
            m = re.match(r"^\s*Abbildung\s+(\d+)", blk[4])
            if m:
                abb_skript.add(int(m.group(1)))
    abb_md = {int(n) for n in re.findall(r"Abb\.\s*(\d+)", md_text)}
    abb_fehlt = sorted(abb_skript - abb_md)

    zus = {
        "absaetze": geprueft, "schwach": len(schwach), "uebersprungen": uebersprungen,
        "abb_skript": len(abb_skript), "abb_fehlt": abb_fehlt, "begriffe_fehlen": len(fehlende),
    }
    r = [f"# Abdeckung · {md.name}\n",
         f"Skript: {pdf.name}, Seiten {seiten[0]} bis {seiten[-1]}, Schwelle {schwelle:.0%}\n",
         f"- Absätze geprüft: {geprueft}, davon nachzulesen: **{len(schwach)}**",
         f"- Übersprungen (Lernziele, Zusammenfassung): {uebersprungen}",
         f"- Abbildungen im Skript: {len(abb_skript)}, fehlen im Lernzettel: **{len(abb_fehlt)}**",
         f"- Fachbegriffe, Abkürzungen, Zahlen ohne Treffer: **{len(fehlende)}**\n"]
    if abb_fehlt:
        r += ["## Fehlende Abbildungen\n", ", ".join(f"Abb. {n}" for n in abb_fehlt) + "\n"]
    if schwach:
        r.append("## Absätze mit geringer Abdeckung\n")
        for s, q, t, fehlt in sorted(schwach, key=lambda x: (x[0], x[1])):
            r += [f"### S. {s} · {q:.0%}", f"> {t[:600]}{'…' if len(t) > 600 else ''}\n",
                  f"Fehlende Wörter: {', '.join(fehlt[:25])}\n"]
    if fehlende:
        r.append("## Fachbegriffe, Abkürzungen, Zahlen ohne Treffer\n")
        for f, ss in sorted(fehlende.items(), key=lambda x: (min(x[1]), x[0].lower())):
            r.append(f"- `{f}` (S. {', '.join(map(str, sorted(ss)))})")
    bericht.write_text("\n".join(r) + "\n", encoding="utf-8")
    return zus

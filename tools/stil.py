"""Stilprüfung nach CLAUDE.md §4.

Fehler: Gedankenstriche, Semikolons, Punkt hinter einem kurzen Stichpunkt, der erkennbar kein Satz ist (max. 3 Wörter).
Ob ein längerer Stichpunkt ein ganzer Satz ist (dann mit Punkt) oder nicht (dann ohne), entscheidet der Mensch
bzw. Claude beim Schreiben. Das lässt sich nicht zuverlässig automatisch prüfen."""
from __future__ import annotations

import re

ABK_ENDE = re.compile(
    r"(z\.\s?B|bzw|usw|etc|ca|vgl|Abb|Nr|S|u\.\s?a|d\.\s?h|i\.\s?d\.\s?R|o\.\s?Ä|ggf|evtl|inkl|max|min|Mio|Mrd|Jh|Chr)\.$"
)
PUNKT = re.compile(r"^\s*(?:[-*+]|\d+\.|:)\s+")
TRENNZEILE = re.compile(r"^\s*\|[\s:|-]+\|\s*$")


def _kurz_mit_punkt(text: str) -> bool:
    """Kurzer Stichpunkt (max. 3 Wörter) mit Punkt am Ende: fast nie ein ganzer Satz."""
    t = re.sub(r"(\*\*|\*|_|`)+", "", text).strip()
    t = re.sub(r"^(?:[-*+]|\d+\.|:)\s+", "", t)
    if not t.endswith(".") or t.endswith("..") or ABK_ENDE.search(t):
        return False
    return len(re.findall(r"[\wÄÖÜäöüß-]+", t)) <= 3


def pruefe(body: str, offset: int = 0) -> list[tuple[int, str]]:
    """Gibt [(zeile, meldung)] zurück. offset = Zeilen vor body (Frontmatter)."""
    fehler: list[tuple[int, str]] = []
    zeilen = body.splitlines()
    im_code = False
    punkt_start = punkt_ende = None

    def punkt_schliessen():
        nonlocal punkt_start, punkt_ende
        if punkt_start is not None:
            text = " ".join(zeilen[i].strip() for i in range(punkt_start, punkt_ende + 1))
            if _kurz_mit_punkt(text):
                fehler.append((punkt_ende + 1 + offset, "Punkt hinter Stichpunkt, der kein Satz ist"))
        punkt_start = punkt_ende = None

    for i, z in enumerate(zeilen):
        s = z.strip()
        if s.startswith("```"):
            im_code = not im_code
            punkt_schliessen()
            continue
        if im_code:
            continue
        if s.startswith(":::") or s.startswith("<!--"):
            punkt_schliessen()
            continue
        nr = i + 1 + offset
        if "—" in z or "–" in z:
            fehler.append((nr, "Gedankenstrich (— oder –)"))
        if ";" in re.sub(r"&[a-zA-Z#0-9]+;", "", z):
            fehler.append((nr, "Semikolon"))
        if s.startswith("|") and not TRENNZEILE.match(z):
            punkt_schliessen()
            if any(_kurz_mit_punkt(c.strip()) for c in s.strip("|").split("|")):
                fehler.append((nr, "Punkt in Tabellenzelle, die kein Satz ist"))
            continue
        if PUNKT.match(z):
            punkt_schliessen()
            punkt_start = punkt_ende = i
        elif s and punkt_start is not None and z[:1] in (" ", "\t"):
            punkt_ende = i
        else:
            punkt_schliessen()
    punkt_schliessen()
    return sorted(fehler)

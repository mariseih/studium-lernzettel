# iu-lernzettel

Druckfertige Lernzettel aus IU-Skripten: Skript-PDF rein, kompakter Lernzettel im Greige-&-Sage-Layout raus.
Regeln für Inhalt, Stil, Abbildungen und Layout: **CLAUDE.md**. Alle Bausteine auf einen Blick:
**template/beispiel/out/Lernzettel_Template.pdf**.

## Einmalig einrichten (Mac)

```bash
brew install python pango
cd ~/Library/Mobile\ Documents/com~apple~CloudDocs/iu-lernzettel
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Ablauf

```bash
python3 lz.py kurs DLMXYZ01          # 1. Kurs anlegen
#   Skript nach kurse/DLMXYZ01/quellen/ legen
#   kurse/DLMXYZ01/KURS.md ausfüllen: Kursname, Skriptpfad, je Lektion Titel + PDF-Seiten
python3 lz.py start DLMXYZ01 1       # 2. Lektion vorbereiten: Text, Seitenbilder, Abbildungen, Gerüst
#   lektion-01.md schreiben (oder Claude: „Erstelle Lektion 1 von DLMXYZ01 nach CLAUDE.md“)
python3 lz.py pruefen DLMXYZ01 1     # 3. PDF bauen + Stil + Vollständigkeit + Vorschau
```

| Befehl | Zweck |
|---|---|
| `lz.py kurs <KURS>` | Kursordner mit KURS.md anlegen |
| `lz.py start <KURS> <N> [--neu]` | Skripttext, Seitenbilder, Abbildungen, Gerüst `lektion-NN.md` |
| `lz.py pruefen <KURS> <N>` | bauen, Stilfehler, Abdeckung, fehlende Abbildungen, `vorschau.png` |
| `lz.py bauen <KURS> [N]` | nur PDF bauen (ohne N: alle Lektionen) |
| `lz.py abb <KURS> <N> <NR> --seite S --box X0 Y0 X1 Y1` | eine Abbildung neu ausschneiden |
| `lz.py template` | Template-PDF neu bauen |

Ergebnis: `kurse/<KURS>/out/Lernzettel_L<N>_<Titel>.pdf`. Arbeitsdateien: `kurse/<KURS>/.arbeit/`.

## Git

Die `.gitignore` lässt aus `kurse/` nur `KURS.md` und `lektion-*.md` ins Repo. Skripte, Folien, Abbildungen,
PDFs und Arbeitsdateien werden nie hochgeladen. Im Finder ist die Datei versteckt (⌘ ⇧ . blendet sie ein).

```bash
git init && git add . && git commit -m "Setup iu-lernzettel"
gh repo create iu-lernzettel --private --source=. --push    # optional
```

iCloud synchronisiert auch den `.git`-Ordner. Nur auf einem Gerät committen, sonst kann das Repo beschädigt werden.

## Schriften

Poppins und Carlito unter `template/fonts/`, SIL Open Font License 1.1.

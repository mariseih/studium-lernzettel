# iu-lernzettel

Druckfertige Lernzettel aus IU-Skripten: Skript-PDF rein, kompakter Lernzettel im Greige-&-Sage-Layout raus.
Regeln für Inhalt, Stil, Abbildungen und Layout: **CLAUDE.md**. Alle Bausteine auf einen Blick:
**template/example/out/Lernzettel_Template.pdf**.

Der Code ist komplett englisch, Deutsch sind nur die READMEs, die CLAUDE.md und die Lernzettel selbst.

## Einmalig einrichten (Mac)

```bash
brew install python pango
cd ~/Library/Mobile\ Documents/com~apple~CloudDocs/iu-lernzettel
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Ablauf

```bash
python3 lz.py course DLMXYZ01        # 1. Kurs anlegen
#   Skript nach courses/DLMXYZ01/sources/ legen
#   courses/DLMXYZ01/course.md ausfüllen: Kursname, Skriptpfad, je Lektion Titel + PDF-Seiten
python3 lz.py start DLMXYZ01 1       # 2. Lektion vorbereiten: Text, Seitenbilder, Abbildungen, Gerüst
#   lesson-01.md schreiben (oder Claude: „Erstelle Lektion 1 von DLMXYZ01 nach CLAUDE.md“)
python3 lz.py check DLMXYZ01 1       # 3. PDF bauen + Stil + Vollständigkeit + Vorschau
```

| Befehl | Zweck |
|---|---|
| `lz.py course <KURS>` | Kursordner mit course.md anlegen |
| `lz.py start <KURS> <N> [--force]` | Skripttext, Seitenbilder, Abbildungen, Gerüst `lesson-NN.md` |
| `lz.py check <KURS> <N>` | bauen, Stilfehler, Abdeckung, fehlende Abbildungen, `preview.png` |
| `lz.py build <KURS> [N]` | nur PDF bauen (ohne N: alle Lektionen) |
| `lz.py fig <KURS> <N> <NR> --page S --box X0 Y0 X1 Y1` | eine Abbildung neu ausschneiden |
| `lz.py template` | Template-PDF neu bauen |

Ergebnis: `courses/<KURS>/out/Lernzettel_L<N>_<Titel>.pdf`. Arbeitsdateien: `courses/<KURS>/.work/`.

## Git

Die `.gitignore` lässt aus `courses/` nur `course.md` und `lesson-*.md` ins Repo. Skripte, Folien, Abbildungen,
PDFs und Arbeitsdateien werden nie hochgeladen. Im Finder ist die Datei versteckt (⌘ ⇧ . blendet sie ein).

iCloud synchronisiert auch den `.git`-Ordner. Nur auf einem Gerät committen, sonst kann das Repo beschädigt werden.

## Schriften

Poppins und Carlito unter `template/fonts/`, SIL Open Font License 1.1.

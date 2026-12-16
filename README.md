# IU-Lernzettel

Druckfertige Lernzettel aus IU-Vorlesungsskripten. Skript-PDF rein, kompakter Lernzettel im Greige-&-Sage-Layout raus.

| | |
|---|---|
| **Regeln** für Inhalt, Stil, Abbildungen und Layout | [`CLAUDE.md`](CLAUDE.md) |
| **Alle Bausteine** auf einen Blick | [`template/example/out/Lernzettel_Template.pdf`](template/example/out/Lernzettel_Template.pdf) |
| **Kurse** und ihr Aufbau | [`courses/README.md`](courses/README.md) |

Der Code ist komplett englisch. Deutsch sind nur die READMEs, die CLAUDE.md und die Lernzettel selbst.

---

## Einrichtung

Einmalig auf dem Mac:

```bash
brew install python pango
cd ~/Library/Mobile\ Documents/com~apple~CloudDocs/iu-lernzettel
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Schnellstart

```bash
python3 lz.py course DLMXYZ01        # 1. Kurs anlegen
python3 lz.py start DLMXYZ01 1       # 2. Lektion 1 vorbereiten
python3 lz.py check DLMXYZ01 1       # 3. PDF bauen und prüfen
```

Zwischen Schritt 1 und 2 das Skript nach `courses/DLMXYZ01/sources/` legen und `course.md` ausfüllen
(Kursname, Skriptpfad, je Lektion Titel und PDF-Seiten). Zwischen Schritt 2 und 3 `lesson-01.md` schreiben,
oder Claude beauftragen: *„Erstelle Lektion 1 von DLMXYZ01 nach CLAUDE.md.“*

Das fertige PDF liegt danach unter `courses/DLMXYZ01/out/`.

## Befehle

| Befehl | Was passiert |
|---|---|
| `lz.py course <KURS>` | Kursordner mit `course.md`, `sources/` und `figures/` anlegen |
| `lz.py start <KURS> <N>` | Skripttext und Seitenbilder erzeugen, Abbildungen ausschneiden, Gerüst `lesson-NN.md` anlegen |
| `lz.py check <KURS> <N>` | PDF bauen, Stil und Vollständigkeit prüfen, Vorschaubild erzeugen |
| `lz.py build <KURS> [N]` | nur PDF bauen, ohne N alle Lektionen |
| `lz.py fig <KURS> <N> <NR> --page S --box X0 Y0 X1 Y1` | eine Abbildung neu ausschneiden |
| `lz.py template` | Template-PDF neu bauen |

`start --force` überschreibt ein vorhandenes Gerüst und bereits ausgeschnittene Abbildungen.

## Aufbau

```
iu-lernzettel/
├── lz.py              ein Befehl für alles
├── tools/             Python-Module
├── template/          Layout, Schriften, Kursvorlage, Beispiel
├── courses/           ein Ordner pro Kurs
├── CLAUDE.md          Regeln für die Lernzettel
└── requirements.txt
```

## Git

Aus `courses/` kommen nur `course.md` und `lesson-*.md` ins Repo. Skripte, Folien, Abbildungen, PDFs und
Arbeitsdateien bleiben lokal. Die Regeln stehen in `.gitignore` (im Finder versteckt, ⌘ ⇧ . blendet sie ein).

> **Hinweis:** iCloud synchronisiert auch den `.git`-Ordner. Nur auf einem Gerät committen, sonst kann das Repo
> beschädigt werden.

## Schriften

Poppins und Carlito liegen unter `template/fonts/`, beide unter der SIL Open Font License 1.1.

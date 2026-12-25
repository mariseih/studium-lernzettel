# Lernzettel fürs Studium

Aus einem IU-Skript wird ein druckfertiger Lernzettel.

Du legst das Skript bereit und sagst Claude, welche Lektion du brauchst. Claude liest das Skript, schreibt den Lernzettel und vergleicht ihn Absatz für Absatz mit dem Original.

**Erfahrung mit dem Modell.** Die letzte Zusammenfassung wurde mit Claude Opus 5.0 erstellt, und das hat gut funktioniert.

## So benutzt du es

Öffne diesen Ordner in Claude Code und gib nacheinander ein

```text
/kurs-anlegen DLMXYZ01 ~/Downloads/skript.pdf
/lernzettel DLMXYZ01 1
```

Du kannst es auch einfach in eigenen Worten sagen, zum Beispiel „Erstelle Lektion 1 von DLMXYZ01“.

Danach findest du im Ordner `courses/DLMXYZ01/`

| Datei | Inhalt |
|---|---|
| `out/Lernzettel_L1_….pdf` | fertiger Lernzettel |
| `.work/l1/check.md` | Prüfprotokoll, Absatz für Absatz |

## Die Skills

Alle Regeln stehen auf Deutsch in den Skills. Du kannst sie lesen, prüfen und direkt ändern.

| Skill | Was darin steht |
|---|---|
| [kurs-anlegen](.claude/skills/kurs-anlegen/SKILL.md) | neuen Kurs einrichten |
| [lernzettel](.claude/skills/lernzettel/SKILL.md) | Ablauf und Regeln für den Inhalt |
| [lernzettel-abbildungen](.claude/skills/lernzettel-abbildungen/SKILL.md) | Abbildungen ausschneiden und einbinden |
| [lernzettel-formatierung](.claude/skills/lernzettel-formatierung/SKILL.md) | Schreibweise, Kästen, Tabellen und Layout |
| [lernzettel-pruefen](.claude/skills/lernzettel-pruefen/SKILL.md) | Vergleich mit dem Skript |

Jeder Skill lässt sich auch einzeln starten, zum Beispiel `/lernzettel-pruefen DLMXYZ01 1`. Alle Bausteine der Lernzettel zeigt das [Beispiel-PDF](template/example/out/Lernzettel_Template.pdf).

Der Ordner `.claude` ist im Finder versteckt. Mit ⌘ ⇧ . blendest du ihn ein.

## Einrichtung

Einmalig auf dem Mac, im Ordner dieses Projekts. Vorher muss [Homebrew](https://brew.sh/de/) installiert sein.

```bash
brew install python pango
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

## Gut zu wissen

**Kleine Programme.** Drei Python-Skripte lesen das PDF, schneiden Abbildungen aus und bauen den Lernzettel. Alles andere erledigt Claude durch Lesen und Ansehen.

**Lehrmaterialien.** Lehrmaterialien und daraus erstellte Lernzettel gehören nicht in ein öffentliches Repository. Git ignoriert deshalb alle Kurse unter `courses/`. Sie liegen nur auf deinem Gerät, also sichere sie selbst. Kläre auch, ob du deine Lehrmaterialien an einen KI-Dienst weitergeben darfst.

## Lizenz

[MIT](LICENSE), Copyright (c) 2026 [mariseih](https://github.com/mariseih). Du darfst den Code, die Skills und die Vorlage nutzen, ändern und weitergeben, auch kommerziell, solange der Copyright-Hinweis und der Lizenztext erhalten bleiben. Lehrmaterialien und daraus erstellte Lernzettel sind davon nicht erfasst.

**Schriftarten.** Poppins und Carlito gehören nicht zur MIT-Lizenz. Sie liegen in [template/fonts](template/fonts) und stehen unter der SIL Open Font License 1.1. Die Lizenztexte liegen daneben ([Poppins](template/fonts/OFL-Poppins.txt), [Carlito](template/fonts/OFL-Carlito.txt)).

**Bibliotheken.** WeasyPrint, Python-Markdown, PyMuPDF und PyYAML sind nicht im Repository enthalten. Sie werden bei der Einrichtung installiert und haben eigene Lizenzen. PyMuPDF steht unter der AGPL 3.0 oder einer kommerziellen Lizenz.

---

<p align="center"><em>Dieses Projekt wurde mit Hilfe von Claude (Anthropic) entworfen.</em></p>

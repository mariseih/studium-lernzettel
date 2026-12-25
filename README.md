# Lernzettel fürs Studium

Druckfertige Lernzettel zur Klausurvorbereitung, von Claude aus dem Skript erstellt.

Skript bereitlegen, Lektion nennen, fertiges PDF bekommen. Claude liest das Skript, schreibt den Lernzettel und vergleicht ihn Absatz für Absatz mit dem Original. Entstanden ist das Projekt für Skripte der IU.

Passend dazu gibt es den **[Klausurtrainer fürs Studium](https://github.com/mariseih/studium-klausurtrainer)**, eine Quiz-Webseite für eigene Fragen. Mehr dazu unter [Meine Lernmethode](#meine-lernmethode).

| Seite 1 | Seite 2 |
|---|---|
| ![Lernzettel mit Tabelle, Kästen und Diagramm](docs/lernzettel_page_1.png) | ![Lernzettel mit Abbildung, Merksatz und Begriffsliste](docs/lernzettel_page_2.png) |

*Beispiel mit Allgemeinwissen, mit KI erstellt. Es passt zu den Beispielfragen im Klausurtrainer. Hier ist es [als PDF](template/example/out/Lernzettel_Template.pdf).*

## Funktionen

- Ein PDF pro Lektion, kompakt auf A4
- Gliederung wie im Skript
- Alle Abbildungen aus dem Skript, mit Nummer und Quelle
- Kästen für Definitionen, Merksätze, Beispiele und Klarstellungen
- Prüfprotokoll, das jeden Absatz des Skripts mit dem Lernzettel vergleicht
- Alle Regeln auf Deutsch zum Nachlesen und Ändern

## Lernzettel erstellen

1. Richte das Projekt einmalig ein, wie unter [Installation](#installation) beschrieben.
2. Öffne den Ordner in Claude Code und lege deinen Kurs an.

   ```text
   /kurs-anlegen DLMXYZ01 ~/Downloads/skript.pdf
   ```

3. Erstelle eine Lektion.

   ```text
   /lernzettel DLMXYZ01 1
   ```

Du kannst es auch in eigenen Worten sagen, zum Beispiel „Erstelle Lektion 1 von DLMXYZ01“.

Danach liegt der fertige Lernzettel im Ordner `courses/DLMXYZ01/out/`. Das Prüfprotokoll findest du unter `courses/DLMXYZ01/.work/l1/check.md`.

**Erfahrung mit dem Modell.** Die letzte Zusammenfassung wurde mit Claude Opus 5.0 erstellt, und das hat gut funktioniert.

## Regeln anpassen

Alle Regeln stehen in Skills. Das sind Textdateien mit Anweisungen für Claude, die du lesen und direkt ändern kannst.

| Skill | Was darin steht |
|---|---|
| [kurs-anlegen](.claude/skills/kurs-anlegen/SKILL.md) | Neuen Kurs einrichten |
| [lernzettel](.claude/skills/lernzettel/SKILL.md) | Ablauf und Regeln für den Inhalt |
| [lernzettel-abbildungen](.claude/skills/lernzettel-abbildungen/SKILL.md) | Abbildungen ausschneiden und einbinden |
| [lernzettel-formatierung](.claude/skills/lernzettel-formatierung/SKILL.md) | Schreibweise, Kästen, Tabellen und Layout |
| [lernzettel-pruefen](.claude/skills/lernzettel-pruefen/SKILL.md) | Vergleich mit dem Skript |

Jeder Skill lässt sich auch einzeln starten, zum Beispiel `/lernzettel-pruefen DLMXYZ01 1`. Der Ordner `.claude` ist im Finder versteckt, mit ⌘ ⇧ . blendest du ihn ein.

## Meine Lernmethode

Die Lernzettel und der [Klausurtrainer](https://github.com/mariseih/studium-klausurtrainer) sind passend zueinander gebaut, auf Basis meiner eigenen Lernmethode. Mit dem Lernzettel lerne ich den Stoff, mit dem Quiz frage ich ihn ab. Beide funktionieren auch einzeln.

Jede Person lernt anders und kann ihre eigene Lernmethode haben. Nimm dir, was für dich passt, und ändere den Rest.

## Installation

Du brauchst einen Mac mit [Homebrew](https://brew.sh/de/) und Claude Code. Führe diese Befehle einmalig im Ordner des Projekts aus.

```bash
brew install python pango
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

| Datei | Zweck |
|---|---|
| [CLAUDE.md](CLAUDE.md) | Grundregeln für Claude |
| [lernzettel.css](template/lernzettel.css) | Design |
| [read_script.py](.claude/skills/lernzettel/scripts/read_script.py) | Skript in Text und Seitenbilder umwandeln |
| [figures.py](.claude/skills/lernzettel-abbildungen/scripts/figures.py) | Abbildungen ausschneiden |
| [build_pdf.py](.claude/skills/lernzettel-formatierung/scripts/build_pdf.py) | PDF bauen |
| [lesson-example.md](template/example/lesson-example.md) | Text des Beispiels |
| [courses](courses/README.md) | Deine Kurse |

## Gut zu wissen

**Datenschutz.** Claude ist ein KI-Dienst. Wenn du einen Lernzettel erstellst, werden Inhalte deines Skripts an Anthropic übertragen. Kläre vorher, ob du deine Lehrmaterialien an den KI-Dienst weitergeben darfst.

**Speicher.** Deine Kurse liegen nur auf deinem Gerät. Sichere sie selbst, denn Git ignoriert sie.

**Lehrmaterialien.** Skripte und daraus erstellte Lernzettel gehören nicht in ein öffentliches Repository. Zur Sicherheit ignoriert Git im Ordner `courses/` alles außer der README.

**Haftungsausschluss.** Dies ist ein nicht kommerzielles Hobbyprojekt und kein offizielles Angebot der IU. Es wird ohne Gewähr bereitgestellt, und du nutzt es auf eigene Verantwortung. Eine KI kann Fehler machen, prüfe die Lernzettel also, bevor du dich darauf verlässt. Soweit gesetzlich zulässig, wird keine Haftung für Schäden oder Datenverlust übernommen.

## Lizenz

[MIT](LICENSE), Copyright (c) 2026 [mariseih](https://github.com/mariseih). Du darfst den Code, die Skills und die Vorlage nutzen, ändern und weitergeben, auch kommerziell, solange der Copyright-Hinweis und der Lizenztext erhalten bleiben. Lehrmaterialien und daraus erstellte Lernzettel sind davon nicht erfasst.

**Schriftarten.** Poppins und Carlito gehören nicht zur MIT-Lizenz. Sie liegen in [template/fonts](template/fonts) und stehen unter der SIL Open Font License 1.1. Die Lizenztexte liegen daneben ([Poppins](template/fonts/OFL-Poppins.txt), [Carlito](template/fonts/OFL-Carlito.txt)).

**Frameworks und Bibliotheken.** WeasyPrint, Python-Markdown, PyMuPDF und PyYAML sind nicht im Repository enthalten. Sie werden bei der Installation geladen und haben eigene Lizenzen. PyMuPDF steht unter der AGPL 3.0 oder einer kommerziellen Lizenz.

---

<p align="center"><em>Dieses Projekt wurde mit Hilfe von Claude (Anthropic) entworfen.</em></p>

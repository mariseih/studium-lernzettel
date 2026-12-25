---
name: lernzettel-formatierung
description: Schreibweise, Bausteine und Layout der Lernzettel sowie das Bauen des PDFs. Verwenden, sobald ein Lernzettel geschrieben, umformatiert oder als PDF gebaut wird.
argument-hint: "[KURSCODE] [LEKTION]"
---

# Formatierung der Lernzettel

Eingabe: $ARGUMENTS

Alle Bausteine sind in `template/example/lesson-example.md` zu sehen, fertig gesetzt in
`template/example/out/Lernzettel_Template.pdf`.

## 1 Sprache

- Deutsch, mit den Fachbegriffen und der Genderschreibweise des Skripts, z. B. „Nutzer:innen“
- Englische Originalbegriffe in Klammern, z. B. „Lieferkette (*Supply Chain*)“
- Abkürzungen beim ersten Auftreten ausschreiben, z. B. „KPI (Key Performance Indicator)“
- Kurze Sätze ohne Füllwörter, Folgen mit „→“, Gegensätze mit „vs.“
- **Fett** für Schlüsselbegriffe und die Kernaussage, ein- bis dreimal pro Absatz, nie ganze Sätze. *Kursiv* sparsam

## 2 Satzzeichen

**Keine Gedankenstriche**, weder lang noch kurz noch als Bindestrich mit Leerzeichen. Stattdessen Komma, Klammern,
Pfeil oder zwei Sätze. Spannen ausschreiben, z. B. „1 bis 3“. Bindestriche in Wörtern wie „E-Mail“ sind erlaubt.

**Keine Semikolons.** Stattdessen Punkt, Komma oder getrennte Stichpunkte.

**Kein Doppelpunkt mitten im Satz.** Stattdessen zwei Sätze, Komma, „nämlich“, „also“, Klammern oder eine Begriffszeile.
Erlaubt ist er nur
- nach einem kurzen Label am Satzanfang mit höchstens drei Wörtern, z. B. „Beispiele: Mieten, Gehälter“
- am Zeilenende vor einer Liste oder Tabelle
- in Bildunterschriften, Überschriften, Uhrzeiten, Code und der Genderschreibweise

**Punkt nur hinter ganzen Sätzen.** Das gilt für Fließtext, Stichpunkte, Begriffserklärungen und Tabellenzellen.
Stichpunkte ohne Verb und Stichpunkte mit höchstens drei Wörtern enden ohne Punkt. Abkürzungen am Ende wie „z. B.“
behalten ihren Punkt.

```
richtig
- Eine **Stichprobe** ist eine Teilmenge der Grundgesamtheit. Sie muss **repräsentativ** sein.
- Beispiele: Mieten, Gehälter, Abschreibungen
- Der Preis steigt um **5 %**, denn die Nachfrage ist höher als das Angebot.

falsch
- Zwei Kostenarten — fix und variabel; zusammen ergeben sie die Gesamtkosten
- Beispiele: Mieten, Gehälter, Abschreibungen.
- Der Preis steigt um 5 %: Die Nachfrage ist höher als das Angebot.
```

## 3 Bausteine

| Inhalt im Skript | Schreibweise |
|---|---|
| Unterkapitel, erscheint in der Kopfzeile | `# 1.1 Titel` |
| Thema im Unterkapitel | `## Thema` |
| Gruppe innerhalb eines Themas | `### Untergruppe` |
| Begriff mit Erklärung | `Begriff`, in der nächsten Zeile `:   Erklärung` |
| Unterbegriff | `› Unterbegriff`, in der nächsten Zeile `:   Erklärung` |
| Vergleich oder Merkmale mehrerer Varianten | Markdown-Tabelle, die erste Spalte wird fett |
| gleichrangige Fakten | `- …` |
| Ablauf oder Reihenfolge | `1. …` |
| Abbildung | siehe Skill `lernzettel-abbildungen` |
| zentrale Definition | `::: definition` |
| Merksatz, Eselsbrücke | `::: merke` |
| Praxisrelevanz laut Skript | `::: praxis`, eigenes Label je Kurs über `practice_label` in `course.md` |
| Fallbeispiel aus dem Skript | `::: beispiel Fallbeispiel: Name (Quelle, Jahr)` |
| häufige Verwechslung, Klarstellung | `::: hinweis` |
| sonstiger Kasten mit eigenem Label | `::: info Label` |

- **Zusammengehörige Werte stehen untereinander.** Haben mehrere Zeilen dieselbe Form, z. B. „Feld: Wert“, „Name = Wert“
  oder „Name -> Wert“, werden sie eine Tabelle. So beginnen alle Werte auf derselben Höhe. Das gilt besonders für
  Programmausgaben, Protokolle und Dateilisten. Mehrere Datensätze mit gleichen Feldern werden Spalten nebeneinander.
- **Spalten nie mit Leerzeichen ausrichten**, auch nicht in Codeblöcken. Die Schrift hat ungleich breite Zeichen, die
  Spalten verrutschen im PDF. Codeblöcke nur für echten Code oder Befehle verwenden.
- Lange, schmale Listen in einer Tabelle mit zwei Hälften nebeneinander setzen, z. B. „Nr., Eintrag, Nr., Eintrag“.
  Gemeinsame Pfade oder Vorsätze einmal darüber nennen.
- Mehrere Paare mit „→“ stehen je auf einer eigenen Zeile, nicht hintereinander in einem Satz.
- In Tabellenzellen trennt `<br>` mehrere Werte.
- Ein Kasten endet mit einer eigenen Zeile `:::`. In Kästen ist normales Markdown erlaubt.
- Text nach dem Kastentyp ersetzt das Label, z. B. `::: merke Reihenfolge merken`.
- Kästen bleiben auf einer Seite. Über eine halbe Seite hinaus `-lang` anhängen, z. B. `::: beispiel-lang …`.
- Seitenumbruch nur bei echten Layoutproblemen mit `<div class="page-break"></div>`. Außer `<br>` in Tabellen sonst kein HTML.
- Kursdaten und Titel kommen aus `course.md`. Ein eigener Kopf in der Lektionsdatei ist nicht nötig.

## 4 Layout

- Gleiche Farben wie im Klausurtrainer, mit **Burgunder als einzigem Akzent**, Schriften Poppins und Carlito, A4, kompakt
- Schriftgröße 8,6 pt nicht verkleinern. Keine weiteren Farben, Emojis oder Icons
- `template/lernzettel.css` nur auf ausdrücklichen Wunsch ändern. Danach das Beispiel und alle Lektionen neu bauen

## 5 PDF bauen und ansehen

```bash
.venv/bin/python .claude/skills/lernzettel-formatierung/scripts/build_pdf.py courses/<KURS>/lesson-<NN>.md
```

Mehrere Dateien auf einmal sind möglich. Das PDF liegt danach in `out/`, je Seite ein Bild in `.work/l<N>/preview/`.
Zeilen mit „!“ sind Fehler, z. B. fehlende Bilder oder offene Kästen, und werden immer behoben.

Danach **jede Seite der Vorschau ansehen** und achten auf
- große leere Flächen
- abgeschnittene, quer liegende, zu kleine oder zu große Bilder
- zerrissene Tabellen und Überschriften ohne folgenden Text
- Werte, Pfeile oder Spalten, die nicht auf derselben Höhe beginnen
- sichtbare Markdown-Zeichen wie `**` oder `:::`

Fehlt ein Paket oder `.venv`, steht die Einrichtung in der `README.md`.

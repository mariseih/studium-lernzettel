# Lernzettel fürs Studium

Dieses Repo macht aus IU-Skripten **druckfertige Lernzettel (PDF)**. Die Regeln gelten für jeden Kurs.
Kursspezifisches steht nur in `courses/<KURS>/course.md`.

## Oberstes Prinzip

> **Vollständigkeit vor Kürze. Kein Absatz des Skripts geht verloren, keine Abbildung fehlt.**

- Der Lernzettel ersetzt das Skript beim Lernen. Was fehlt, wird nicht gelernt.
- Verdichten heißt umformulieren und strukturieren, **nicht weglassen**. Im Zweifel aufnehmen.
- Nichts erfinden. Bei Unklarheit gilt das Skript.
- **Gründlichkeit geht vor Tokenverbrauch.** Skriptseiten und Bilder wirklich ansehen, nicht überfliegen oder schätzen.

## Skills

Die Arbeitsanweisungen liegen in `.claude/skills/<NAME>/SKILL.md`. **Vor jedem Schritt den passenden Skill laden**, nicht
aus dem Gedächtnis arbeiten.

| Skill | Aufgabe |
|---|---|
| `kurs-anlegen` | Kursordner anlegen, `course.md` aus dem Skript ausfüllen |
| `lernzettel` | Lektion komplett erstellen, ruft die folgenden Skills auf |
| `lernzettel-abbildungen` | Abbildungen ausschneiden, kontrollieren, einbinden |
| `lernzettel-formatierung` | Schreibweise, Bausteine, Layout, PDF bauen |
| `lernzettel-pruefen` | unabhängiger Vergleich mit dem Skript |

Jede Regel steht nur an **einer** Stelle. Ist eine dauerhafte Änderung gewünscht, den passenden Skill anpassen und
die geänderte Stelle im Chat zeigen.

Programme gibt es nur für das, was Claude nicht selbst kann. Sie liegen im jeweiligen Skill unter `scripts/` und laufen
mit `.venv/bin/python` aus dem Hauptordner. Neue Programme nur anlegen, wenn Lesen und Ansehen nicht reicht.

## Struktur

```
├── .claude/skills/             Anweisungen und Programme
├── docs/                       Bilder für die README
├── template/
│   ├── lernzettel.css          Layout
│   ├── fonts/                  Poppins und Carlito
│   ├── course-template/        Vorlage für course.md
│   └── example/                Beispiel mit allen Bausteinen
└── courses/<KURS>/
    ├── course.md               Kursdaten, Seitenbereiche, Besonderheiten
    ├── lesson-01.md …          Text der Lernzettel
    ├── sources/                Skript, Folien
    ├── figures/                ausgeschnittene Abbildungen
    ├── out/                    fertige PDFs
    └── .work/l<N>/             Skripttext, Seitenbilder, Vorschau, Prüfprotokoll
```

## Sprache

- **Code ist Englisch**, also Python, CSS, Kommentare, Datei- und Ordnernamen, YAML-Schlüssel. Kommentare kurz halten.
- **Alles, was Menschen hier lesen, ist Deutsch.** Dazu gehören Skills samt Namen, READMEs, diese Datei, Ausgaben der
  Programme, Lernzettel und Antworten im Chat.
- Die Satzzeichenregeln aus `lernzettel-formatierung` gelten auch für READMEs, diese Datei und Antworten im Chat.

## Git und Urheberrecht

Dieses Repo ist **öffentlich**. IU-Skripte und daraus erstellte Unterlagen sind geschützt und dürfen nicht hinein. Die
`.gitignore` schließt deshalb alles unter `courses/` aus, außer der `README.md`. Diese Regel nicht aufweichen und nichts
mit `git add -f` erzwingen. Beispiele in Skills, Vorlage und Commits enthalten keine Kursinhalte.

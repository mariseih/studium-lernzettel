# Kurse

Ein Ordner pro Kurs, benannt nach dem Kurscode. Alle Kurse bleiben auf deinem Gerät, Git ignoriert sie. Einen neuen Kurs legst du in Claude Code an.

```text
/kurs-anlegen DLMXYZ01 ~/Downloads/skript.pdf
```

## Aufbau eines Kurses

| Datei oder Ordner | Inhalt |
|---|---|
| `course.md` | Kursdaten, Seitenbereiche, Besonderheiten |
| `lesson-01.md` … | Text der Lernzettel |
| `sources/` | Skript, Folien |
| `figures/` | Abbildungen aus dem Skript |
| `out/` | fertige PDFs |
| `.work/` | Arbeitsdateien und Prüfprotokoll |

## Einstellungen in `course.md`

| Schlüssel | Bedeutung |
|---|---|
| `course_code` | Kurscode, erscheint in Kopfzeile und Titel |
| `course` | Kursname laut Skript |
| `course_short` | Kurzname für die Kopfzeile |
| `script` | Pfad zum Skript, vom Kursordner aus |
| `practice_label` | optional, eigene Beschriftung der Praxis-Kästen |
| `lessons` | je Lektion Titel und PDF-Seiten |

Darunter stehen die **Besonderheiten**. Trage dort alles ein, was Claude für diesen Kurs wissen soll.

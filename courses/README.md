# Courses

Ein Ordner pro Kurs, benannt nach dem Kurscode.

## Neuen Kurs anlegen

```bash
python3 lz.py course DLMXYZ01
```

Danach das Skript nach `sources/` legen und `course.md` ausfüllen.

## Aufbau eines Kurses

```
courses/DLMXYZ01/
├── course.md          Kursdaten, Seitenbereiche je Lektion, Besonderheiten
├── lesson-01.md …     Lernzettel-Text
├── sources/           Skript-PDF, Folien
├── figures/           aus dem Skript ausgeschnittene Abbildungen
├── out/               fertige PDFs
└── .work/             Arbeitsdateien je Lektion
```

## Was ins Git kommt

| Datei oder Ordner | Git |
|---|---|
| `course.md`, `lesson-*.md` | ja |
| `sources/`, `figures/`, `out/`, `.work/` | nein, bleibt lokal |

Der Ablauf pro Lektion steht in der [`CLAUDE.md`](../CLAUDE.md) unter §2.

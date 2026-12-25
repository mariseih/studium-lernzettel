---
name: kurs-anlegen
description: Legt einen neuen Kurs an und füllt course.md aus dem Skript aus. Verwenden, wenn die Nutzerin einen neuen Kurs anlegen will oder für eine Lektion Kursdaten oder Seitenbereiche fehlen.
argument-hint: <KURSCODE> [Pfad zum Skript-PDF]
---

# Kurs anlegen

Eingabe: $ARGUMENTS

1. Ordner `courses/<KURS>/` mit `sources/` und `figures/` anlegen. Gibt es den Kurs schon, nichts
   überschreiben und nur fehlende Angaben ergänzen.
2. Das Skript nach `sources/script.pdf` **kopieren**, das Original bleibt liegen. Fehlt das Skript, danach fragen.
3. `template/course-template/course.md` nach `courses/<KURS>/course.md` kopieren.
4. Inhaltsverzeichnis mit PDF-Seiten auslesen.

   ```bash
   .venv/bin/python .claude/skills/lernzettel/scripts/read_script.py courses/<KURS>/sources/script.pdf --toc
   ```

5. `course.md` ausfüllen, also Kurscode, Kursname, Kurzname und je Lektion Titel und Seitenbereich.
   - Es zählen die **PDF-Seiten**, nicht die gedruckten Seitenzahlen.
   - Eine Lektion beginnt mit ihrer Titelseite und endet vor der nächsten Lektion oder dem Anhang.
   - Einleitung, Literaturlisten und Anhang sind keine Lektionen.
6. Unter „Besonderheiten“ notieren, was für diesen Kurs wichtig ist, z. B. Autor:in und Jahr des Skripts, feste
   Schreibweisen und Zahl der Abbildungen.
7. Der Nutzerin die Lektionen mit Seitenbereichen als kleine Tabelle zeigen, damit sie sie prüfen kann.

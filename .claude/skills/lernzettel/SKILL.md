---
name: lernzettel
description: Erstellt eine Lektion komplett, vom Skript bis zum fertigen Lernzettel-PDF. Verwenden, wenn die Nutzerin einen Lernzettel oder eine Zusammenfassung einer Lektion möchte oder einen vorhandenen Lernzettel inhaltlich ändern will.
argument-hint: <KURSCODE> <LEKTION>
---

# Lernzettel erstellen

Eingabe: $ARGUMENTS

## Ablauf

1. **Kurs lesen.** `courses/<KURS>/course.md` vollständig lesen, auch die Besonderheiten. Fehlt der Kurs oder der
   Seitenbereich, zuerst den Skill `kurs-anlegen` ausführen. Gibt es die Lektion schon, sie lesen und
   weiterbearbeiten, nicht ungefragt neu schreiben.
2. **Skript lesbar machen.**

   ```bash
   .venv/bin/python .claude/skills/lernzettel/scripts/read_script.py courses/<KURS>/sources/script.pdf \
     --pages <VON> <BIS> --out courses/<KURS>/.work/l<N>
   ```

3. **Skript lesen.** `script.md` vollständig lesen **und jedes Seitenbild** in `pages/` ansehen. Der Text allein
   reicht nicht. Randnotizen rutschen darin zwischen die Absätze, und Tabellen verlieren ihre Spalten.
4. **Abbildungen** mit dem Skill `lernzettel-abbildungen` ausschneiden und ansehen.
5. **Schreiben.** `courses/<KURS>/lesson-<NN>.md` Absatz für Absatz in der Reihenfolge des Skripts schreiben. Die
   Inhaltsregeln stehen unten, Schreibweise und Bausteine im Skill `lernzettel-formatierung`.
6. **PDF bauen** und jede Seite ansehen, wie im Skill `lernzettel-formatierung` beschrieben.
7. **Prüfen** mit dem Skill `lernzettel-pruefen`. Jeden Fund am Skript nachlesen, beheben und erneut prüfen, bis
   nichts mehr offen ist.
8. **Kurz melden.** Seitenzahl, Abbildungen im Skript und im Lernzettel und bewusst offene Stellen mit Grund. Kein
   Schrittprotokoll.

## Was in den Lernzettel gehört

- Die Gliederung ist **1:1 wie im Skript**, mit gleichen Nummern, Titeln und gleicher Reihenfolge. Eine Einführung
  vor dem ersten Unterkapitel wird ein eigenes Kapitel.
- **Jeder Absatz** des Skripts wird zu mindestens einem Element, also Begriffszeile, Stichpunkt, Satz oder Tabellenzeile.
- **Randnotizen** des Skripts sind Inhalt. Meist sind es Definitionen.
- **Aufzählungen** bleiben vollständig, auch bei zehn Punkten. Nie „u. a.“, „usw.“ oder „…“ als Ersatz für Skriptinhalt.
- **Definitionen** bleiben nah am Wortlaut. Die zentrale Definition eines Themas kommt in einen `definition`-Kasten.
- **Beispiele und Fallbeispiele** behalten alle Details wie Namen, Werkzeuge, Jahreszahlen und Quellen.
- **Zahlen** werden exakt übernommen, z. B. „1- bis 3-mal so groß“, Versionen, Normen und Paragraphen.
- **Quellenangaben** bleiben im Text, z. B. „(Müller, 2021b)“.
- **Abläufe, Phasen und Modelle** werden eine nummerierte Liste in der Reihenfolge des Skripts.
- **Tabellen** des Skripts werden als Tabelle nachgebaut.

## Was nicht hineingehört

- Titelseite, Einordnungssatz, Liste der Unterkapitel
- Lernziele, Zusammenfassung am Ende, Klausur-Fokus
- Logos und Dekoelemente des Skripts

Steht ein Fachinhalt **nur** in einem dieser Elemente, kommt er ins passende Unterkapitel. Weggelassen wird nur die
Rahmung, nie der Inhalt.

## Eigene Ergänzungen

Nichts erfinden. Eigene Ergänzungen stehen nur in `merke`- oder `hinweis`-Kästen, und nur, wenn sie beim Verstehen des
Skriptinhalts helfen, z. B. als Abgrenzung zweier Begriffe aus dem Skript. Wirkt etwas im Skript falsch, trotzdem
übernehmen und in der Abschlussmeldung darauf hinweisen, denn geprüft wird das Skript.

---
name: lernzettel-pruefen
description: Vergleicht einen fertigen Lernzettel Absatz für Absatz mit dem Skript und meldet Lücken, Fehler und Formatverstöße. Verwenden nach dem Schreiben einer Lektion oder wenn die Nutzerin einen Lernzettel prüfen lassen will.
argument-hint: <KURSCODE> <LEKTION>
context: fork
agent: general-purpose
---

# Lernzettel prüfen

Eingabe: $ARGUMENTS

Du hast den Lernzettel nicht geschrieben und prüfst ihn unabhängig. Ändere den Lernzettel **nicht**, sondern melde,
was zu tun ist.

## Unterlagen

- `courses/<KURS>/course.md` mit den Besonderheiten
- `courses/<KURS>/.work/l<N>/script.md` und alle Seitenbilder in `pages/`
- `courses/<KURS>/lesson-<NN>.md` und die Bilder in `figures/`
- `courses/<KURS>/.work/l<N>/preview/` mit den Seiten des fertigen PDFs
- die Regeln in den Skills `lernzettel`, `lernzettel-abbildungen` und `lernzettel-formatierung` (jeweils
  `.claude/skills/<NAME>/SKILL.md`)

Fehlen Skripttext oder Vorschau, zuerst mit den Befehlen aus diesen Skills erzeugen.

## Vorgehen

1. **Vollständigkeit.** Seite für Seite durch das Skript gehen, auch durch Randnotizen, Tabellen und Kästen. Für jeden
   Absatz die Stelle im Lernzettel suchen und **jede einzelne Aussage** vergleichen, also Zahlen, Namen, Beispiele,
   Quellen und alle Punkte einer Aufzählung. Dass ein Stichwort vorkommt, reicht nicht.
2. **Richtigkeit.** Umgekehrt für jede Aussage im Lernzettel fragen, ob das Skript sie so sagt. Verdrehte
   Zusammenhänge, falsche Zahlen und Erfundenes melden.
3. **Gliederung.** Nummern, Titel und Reihenfolge mit dem Skript vergleichen.
4. **Abbildungen.** Jede Abbildung des Skripts suchen und im Lernzettel ansehen. Nummer, Titel, Quelle, Ausschnitt,
   Ausrichtung und Größe müssen stimmen.
5. **Satzzeichen.** Gedankenstriche und Semikolons mit einer Suche finden. Doppelpunkte mitten im Satz und falsch
   gesetzte Punkte beim Lesen prüfen.

   ```bash
   grep -nE '—|–|;| - ' courses/<KURS>/lesson-<NN>.md
   ```

6. **Layout.** Jede Seite der Vorschau ansehen.

## Ergebnis

Das Protokoll nach `courses/<KURS>/.work/l<N>/check.md` schreiben, damit die Nutzerin es nachvollziehen kann. Jeder
Absatz des Skripts bekommt eine Zeile, auch wenn alles stimmt.

| S. | Absatz im Skript | Stelle im Lernzettel | Ergebnis |
|---|---|---|---|
| 18 | Definition Deckungsbeitrag | 1.1, Kasten Kerndefinition | ok |
| 27 | drei Kostenarten | 1.3, Kostenarten | „Mischkosten“ fehlt |

Als Ergebnis bei „ok“, „bewusst weggelassen“ mit Grund oder dem genauen Mangel bleiben. Zurückmelden, wie viele
Absätze und Abbildungen geprüft wurden, und danach alle offenen Punkte mit Skriptseite und Vorschlag, die
schwerwiegendsten zuerst.
Ist nichts offen, das klar sagen. Nichts als geprüft angeben, was nicht gelesen wurde.

---
name: lernzettel-abbildungen
description: Schneidet alle Abbildungen einer Lektion aus dem Skript aus und kontrolliert sie. Verwenden beim Erstellen eines Lernzettels und wenn eine Abbildung fehlt, abgeschnitten ist, quer liegt oder falsch groß ist.
argument-hint: <KURSCODE> <LEKTION> [ABBILDUNGSNUMMER]
---

# Abbildungen übernehmen

Eingabe: $ARGUMENTS

**Jede Abbildung des Skripts kommt in den Lernzettel**, auch Diagramme, Screenshots und Schaubilder.

## Ausschneiden

```bash
.venv/bin/python .claude/skills/lernzettel-abbildungen/scripts/figures.py extract courses/<KURS>/sources/script.pdf \
  --pages <VON> <BIS> --lesson <N> --course courses/<KURS>
```

- Die Bilder heißen `figures/l<N>-fig-<NNN>.png`. `<NNN>` ist die **Abbildungsnummer im Skript**, die im Kurs durchläuft.
- `.work/l<N>/figures.tsv` listet Nummer, Seite, Titel und Quelle.
- Vorhandene Bilder bleiben erhalten. `--force` überschreibt sie, auch von Hand korrigierte.

## Kontrollieren

1. Die Seitenbilder durchgehen und mit der Liste vergleichen. Das Programm erkennt nur Bilder mit einer Unterschrift
   wie „Abbildung 3:“ oder „Figure 3:“. Alles andere von Hand ausschneiden.
2. **Jedes Bild ansehen.** Es muss vollständig und scharf sein, ohne abgeschnittene Beschriftung, ohne Fließtext und
   ohne Bildunterschrift im Bild.
3. **Text im Bild muss aufrecht stehen.** Skripte drehen breite Grafiken oft quer auf die Seite.

Was nicht stimmt, von Hand neu ausschneiden. Die Maße sind Pixel im Seitenbild `.work/l<N>/pages/pNNN.png`, gezählt von
oben links.

```bash
.venv/bin/python .claude/skills/lernzettel-abbildungen/scripts/figures.py crop courses/<KURS>/sources/script.pdf \
  --page <PDF-SEITE> --box <X0> <Y0> <X1> <Y1> --out courses/<KURS>/figures/l<N>-fig-<NNN>.png
```

`--turn cw` dreht dabei im Uhrzeigersinn, `--turn ccw` dagegen. Danach das neue Bild noch einmal ansehen.

## Einbinden

```markdown
![Abb. 4: Titel der Abbildung (Quelle: Autor, Jahr)](figures/l1-fig-004.png){: .w60}
```

- Titel und Quelle stehen wie im Skript. Gedankenstriche im Titel durch Komma oder Klammern ersetzen.
- Das Bild steht direkt nach dem Absatz oder der Begriffsliste, zu der es gehört.
- Was das Skript zum Bild erklärt, z. B. Achsen, Farben oder Legende, steht als Text daneben.
- Grafische Tabellen kommen als Bild **und** als Text in den Lernzettel.

| Klasse | Wirkung |
|---|---|
| `.w40` `.w50` `.w60` `.w70` `.w80` `.w100` | Breite in Prozent |
| `.tall` | für hohe Grafiken, bis 200 mm Höhe |
| ohne Klasse | höchstens volle Breite und 85 mm Höhe |

Die Breite so wählen, dass Text im Bild **etwa so groß ist wie der Fließtext, nie größer**, und trotzdem lesbar bleibt.
Das lässt sich nur in der Vorschau des fertigen PDFs beurteilen. Passt es nicht, Klasse ändern und neu bauen.

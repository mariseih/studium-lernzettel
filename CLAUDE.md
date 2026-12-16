# CLAUDE.md · iu-lernzettel

Dieses Repo erzeugt **druckfertige Lernzettel (PDF) aus IU-Vorlesungsskripten**. Die Regeln gelten für jeden Kurs,
unabhängig vom Fach. Kursspezifisches steht nur in `courses/<KURS>/course.md`.

Alle Schritte laufen über **einen Befehl**: `python3 lz.py …` (Übersicht: `python3 lz.py -h`).

**Sprache im Repo:** Aller **Code ist Englisch** (Python, CSS, Bezeichner, Kommentare, Docstrings, Befehlsnamen,
Datei- und Ordnernamen, YAML-Schlüssel, `.gitignore`). Kommentare kurz halten, eine Zeile reicht. **Alles, was die
Nutzerin liest oder ausfüllt, ist Deutsch:** READMEs, diese CLAUDE.md, Ausgaben und Hilfe von `lz.py`, Berichte,
die Kommentare in `course.md` und der Lernzettel-Inhalt samt Kasten-Markup (`::: merke` usw.).

---

## 0 · Oberstes Prinzip

> **Vollständigkeit vor Kürze. Kein Absatz des Skripts geht verloren, keine Abbildung fehlt.**

- Der Lernzettel ersetzt das Skript beim Lernen. Was fehlt, wird nicht gelernt.
- Verdichten heißt umformulieren und strukturieren, **nicht weglassen**. Jede Aussage, Aufzählung, jedes Beispiel,
  jede Zahl, Jahreszahl und Quellenangabe des Skripts ist im Lernzettel wiederzufinden.
- Im Zweifel aufnehmen. Platz wird über das Layout gespart, nie über den Inhalt.
- Nichts erfinden. Eigene Ergänzungen nur in `merke`- oder `hinweis`-Kästen und nur, wenn sie das Verständnis des
  Skriptinhalts sichern (z. B. Abgrenzung zweier Begriffe aus dem Skript).

---

## 1 · Struktur

```
iu-lernzettel/
├── CLAUDE.md, README.md, requirements.txt, .gitignore
├── lz.py                       ← ein Befehl für alles
├── tools/                      ← Module (build, course, coverage, figures, script, style)
├── template/
│   ├── lernzettel.css          ← Layout, nur auf Wunsch ändern
│   ├── fonts/                  ← Poppins + Carlito (OFL)
│   ├── course-template/course.md
│   └── example/                ← lesson-example.md + out/Lernzettel_Template.pdf (alle Komponenten)
└── courses/<KURS>/
    ├── course.md               ← Kursdaten + Seitenbereiche je Lektion (YAML oben) + Besonderheiten
    ├── sources/                ← Skript-PDF, Folien
    ├── figures/                ← l<N>-fig-<NNN>.png (von lz.py start)
    ├── lesson-01.md …          ← Lernzettel-Quelltext
    ├── out/                    ← fertige PDFs
    └── .work/l<N>/             ← Arbeitsdateien: script.md, pages/, figures.tsv, coverage.md, preview.png
```

Neuer Kurs: `python3 lz.py course <KURS>`, Skript nach `sources/`, in `course.md` Kursdaten, Skriptpfad und je Lektion
Titel + **PDF-Seitenbereich** eintragen. Die Lektionsdateien brauchen dann kein eigenes Frontmatter.
**Vor jeder Arbeit an einem Kurs dessen `course.md` lesen**, inklusive Abschnitt „Besonderheiten“.

---

## 2 · Ablauf pro Lektion

1. **Vorbereiten**: `python3 lz.py start <KURS> <N>`
   Erzeugt in `.work/l<N>/` den Skripttext mit Seitenmarken (`script.md`) und Seitenbilder (`pages/`), schneidet alle
   Abbildungen nach `figures/` aus und legt `lesson-NN.md` als Gerüst an (Unterkapitel + Abbildungen je Kapitel).
   Vorhandene Dateien bleiben unangetastet, `--force` überschreibt.
2. **Lesen**: `script.md` vollständig lesen. Seitenbilder ansehen, wo Struktur, Tabellen, Kästen oder Randnotizen im
   Text unklar sind. **Jede Abbildung in `figures/` ansehen** (§6). Fehlerhafte neu ausschneiden:
   `python3 lz.py fig <KURS> <N> <ABB-NR> --page S --box X0 Y0 X1 Y1` (pt ab oben links).
3. **Schreiben**: Gerüst Absatz für Absatz füllen, in Skript-Reihenfolge, nach §3 bis §5. Abbildungen an die richtige
   Stelle schieben. Den Gerüst-Kommentar oben löschen.
4. **Prüfen**: `python3 lz.py check <KURS> <N>`
   Baut das PDF, meldet Stilfehler mit Zeilennummer, fehlende oder nicht eingebundene Bilder, schwach abgedeckte
   Skript-Absätze und fehlende Abbildungen (Details in `.work/l<N>/coverage.md`) und legt `preview.png` an.
   Gemeldete Absätze im Skript nachlesen und ergänzen. Wiederholen bis **„FERTIG: keine offenen Punkte“**.
   Nur reine Überleitungssätze dürfen offen bleiben (in der Abschlussmeldung nennen).
5. **Sichtkontrolle**: `preview.png` ansehen: leere Flächen, zu kleine oder abgeschnittene Bilder, zerrissene Kästen.
6. **Abschlussmeldung**, kurz: Seitenzahl, Abbildungen Skript vs. Lernzettel, Ergebnis von `check`, bewusst
   offene Stellen mit Grund. Kein Schrittprotokoll.

Lieferform: ein PDF pro Lektion.

---

## 3 · Inhalt

**Übernehmen**
- Gliederung **1:1 wie im Skript**: gleiche Nummern, Titel, Reihenfolge. Eine Einführung vor dem ersten Unterkapitel
  als eigenes `#`-Kapitel.
- Jeder Skript-Absatz wird zu mindestens einem Element (Begriffszeile, Stichpunkt, Satz, Tabellenzeile).
- **Aufzählungen vollständig**, auch bei zehn Punkten. Nie „u. a.“, „usw.“ oder „…“ als Ersatz für Skriptinhalt.
- **Definitionen** nah am Skriptwortlaut. Die zentrale Definition eines Themas als `definition`-Kasten.
- **Beispiele und Fallbeispiele** mit allen Details (Namen, Werkzeuge, Jahreszahlen, Quellen).
- **Zahlen exakt**: Größen, Jahreszahlen, Versionen, Normen, Paragraphen (z. B. „1- bis 3-mal so groß“, „§ 433 BGB“).
- **Quellenangaben** des Skripts im Text erhalten: „(Müller, 2021b)“.
- **Abläufe, Phasen, Modelle** als nummerierte Liste in Skript-Reihenfolge.
- Tabellen des Skripts als Markdown-Tabelle nachbauen.

**Nicht übernehmen**
- keine Titelseite, keinen Einordnungssatz, keine Liste der Unterkapitel
- keine Lernziele, keine Zusammenfassung am Ende, keinen Klausur-Fokus. Enthält die Skript-Zusammenfassung
  ausnahmsweise etwas Neues, gehört es ins passende Unterkapitel
- keine Logos, Dekoelemente, Seitenhintergründe des Skripts

**Sprache**
- Deutsch, Fachbegriffe wie im Skript. Englische Originalbegriffe in Klammern: „Lieferkette (*Supply Chain*)“.
- Abkürzungen beim ersten Auftreten ausschreiben: „KPI (Key Performance Indicator)“.
- Genderschreibweise wie im Skript („Nutzer:innen“).
- Verdichtet: kurze Sätze, keine Füllwörter, Folgen mit „→“, Gegensätze mit „vs.“.
- **Fett** für Schlüsselbegriffe und die Kernaussage (ca. 1 bis 3 pro Absatz, nie ganze Sätze). *Kursiv* sparsam.

---

## 4 · Stilregeln (verbindlich, `lz.py check` meldet Verstöße)

**Keine Gedankenstriche (— und –).** Stattdessen:
- Doppelpunkt, wenn eine Erklärung folgt: „Fixkosten: fallen unabhängig von der Produktionsmenge an“
- Komma oder Klammern für Einschübe: „Der KPI (Key Performance Indicator) misst die Zielerreichung“
- Pfeil für Folgen und Abläufe: „Nachfrage steigt → Preis steigt“
- „vs.“ für Gegensätze, sonst zwei Sätze oder zwei Stichpunkte
- Spannen ausschreiben: „1 bis 3“
- Bindestriche in Wörtern sind erlaubt (Make-or-Buy-Entscheidung, E-Mail)

**Keine Semikolons.** Stattdessen Punkt, Komma oder getrennte Stichpunkte.

**Punkt nur hinter ganzen Sätzen.** Ein ganzer Satz endet immer mit Punkt, egal ob Fließtext, Stichpunkt,
Begriffserklärung oder Tabellenzelle. Stichpunkte, die **kein ganzer Satz** sind (Schlagwort, Aufzählung,
Wortgruppe ohne Verb), enden **ohne** Punkt. Abkürzungen am Ende („z. B.“) behalten ihren Punkt.

```
richtig:
- Eine **Stichprobe** ist eine Teilmenge der Grundgesamtheit. Sie muss **repräsentativ** sein.
- Beispiele: Mieten, Gehälter, Abschreibungen
Deckungsbeitrag
:   Umsatz minus variable Kosten
Fixkosten
:   Fallen unabhängig von der Produktionsmenge an.

falsch:
- Zwei Kostenarten — fix und variabel; zusammen ergeben sie die Gesamtkosten
- Beispiele: Mieten, Gehälter, Abschreibungen.
```

`check` meldet Gedankenstriche, Semikolons und Punkte hinter sehr kurzen Stichpunkten (bis 3 Wörter). Ob ein
längerer Stichpunkt ein Satz ist, entscheidet man beim Schreiben. Das prüft `check` nicht.

---

## 5 · Komponenten (Markdown)

Gerendert zu sehen in `template/example/out/Lernzettel_Template.pdf`.

| Inhalt im Skript | Syntax |
|---|---|
| Unterkapitel (1.1, 1.2 …), erscheint in der Kopfzeile | `# 1.1 Titel` |
| Thema im Unterkapitel (Salbei-Quadrat) | `## Thema` |
| Gruppierung im Thema | `### Untergruppe` |
| Begriff + Erklärung (Definitionen, Arten, Merkmale) | `Begriff` ⏎ `:   Erklärung` |
| Unterbegriff (eingerückt) | `› Unterbegriff` ⏎ `:   Erklärung` |
| Vergleich, Merkmale mehrerer Varianten (1. Spalte fett) | Markdown-Tabelle |
| gleichrangige Fakten | `- …` |
| Ablauf, Reihenfolge | `1. …` |
| Abbildung | `![Abb. N: Titel (Quelle: …)](figures/lN-fig-NNN.png){: .w60}` |
| zentrale Definition | `::: definition` … `:::` |
| Merksatz, Eselsbrücke | `::: merke` |
| Praxisrelevanz laut Skript | `::: praxis` (Label je Kurs: `practice_label` in course.md) |
| Fallbeispiel aus dem Skript | `::: beispiel Fallbeispiel: Name (Quelle, Jahr)` |
| häufige Verwechslung, Klarstellung | `::: hinweis` |

- Eigenes Kastenlabel: Text nach dem Typ, z. B. `::: merke Merksätze zur Reihenfolge`.
- Kästen brechen nicht um. Lange Kästen (über ½ Seite) mit `-lang` teilbar machen: `::: beispiel-lang …`.
- In Kästen ist normales Markdown erlaubt.
- Seitenumbruch nur bei echten Layoutproblemen: `<div class="page-break"></div>`. Sonst kein HTML.
- Frontmatter in der Lektionsdatei ist optional und überschreibt course.md (z. B. `title:`, `file:`).

---

## 6 · Abbildungen: alle übernehmen

- **Jede Abbildung des Skripts kommt in den Lernzettel**, auch Diagramme, Screenshots, Schaubilder, Charts.
  `check` zählt nach: fehlende Abbildungen müssen 0 sein.
- Dateiname `figures/l<N>-fig-<NNN>.png` mit der **Abbildungsnummer des Skripts** (kursweit fortlaufend).
- Bildunterschrift: `Abb. <Nr>: <Titel laut Skript> (Quelle: <Quelle laut Skript>)`. Das Gerüst setzt beides schon ein,
  Gedankenstriche aus dem Skripttitel dabei ersetzen (§4).
- Platzierung direkt nach dem Absatz oder der Begriffsliste, auf die sich die Abbildung bezieht. Was das Skript zur
  Abbildung erklärt (Achsen, Legende, Farben), steht als Text daneben.
- **Jedes Bild ansehen**: vollständig, scharf, keine abgeschnittenen Beschriftungen, kein Fließtext, keine
  Bildunterschrift im Bild (die setzt das Template). Sonst mit `lz.py fig … --box` neu ausschneiden
  (Maße mithilfe von `.work/l<N>/pages/` abschätzen).
- Breite so wählen, dass Text im Bild etwa Fließtextgröße hat: `.w40` bis `.w100`, oft reicht `.w50` bis `.w70`.
  Hohe Grafiken: `.tall`. Ohne Klasse: volle Breite, max. 85 mm hoch.
- Grafische Tabellen (Farben, Symbole, Pfeile): als Bild **und** Inhalt als Text.

---

## 7 · Layout

- Festgelegt: „Clean Girl“ in Greige & Sage, **Salbeigrün einziger Akzent**, sans-serif (Poppins, Carlito), A4,
  **kompakt** (keine Titelseite, keine Umbrüche vor Unterkapiteln, schmale Ränder).
- Schriftgröße (8,6 pt) nicht verkleinern. Keine zusätzlichen Farben, Emojis oder Icons.
- `template/lernzettel.css` nur auf ausdrücklichen Wunsch ändern, dann für alle Lektionen und `python3 lz.py template`.

---

## 8 · Checkliste vor Abgabe

- [ ] `lz.py check` meldet „FERTIG: keine offenen Punkte“ (oder offene Überleitungssätze sind begründet)
- [ ] Gliederung identisch mit dem Skript
- [ ] Jede Abbildung angesehen, sauber beschnitten, mit Skriptnummer und Quelle
- [ ] Aufzählungen vollständig, Zahlen, Jahre und Quellen übernommen
- [ ] Punkte gesetzt nach §4: Sätze mit Punkt, Stichpunkte ohne Satz ohne Punkt
- [ ] Keine Lernziele, kein Einordnungssatz, keine Zusammenfassung, kein Klausur-Fokus
- [ ] `preview.png` geprüft
- [ ] Maßstab für Tiefe ist `check`, nicht die Seitenzahl

---

## 9 · Git und Urheberrecht

IU-Skripte und Kursunterlagen sind urheberrechtlich geschützt. Die `.gitignore` lässt aus `courses/` **nur `course.md`
und `lesson-*.md`** ins Git. Skripte, Folien, ausgeschnittene Abbildungen, PDFs und `.work/` bleiben lokal.
Zusätzlich sind PDF-, Office- und ZIP-Dateien im ganzen Repo ausgeschlossen (außer dem Template-PDF).
Diese Regeln nicht aufweichen. Repo privat halten.

Einrichtung: `pip install -r requirements.txt` (macOS vorher `brew install pango`).

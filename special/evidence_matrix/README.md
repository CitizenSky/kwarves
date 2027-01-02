# Evidenz-Matrix (experimentell)

Ziel: Der heutige Evidenzwert (60 Punkte Signal, 4 × 10 Punkte Prüfungen) soll durch einen geschätzten Modellwert
ergänzt werden. Das ist eine Planetenwahrscheinlichkeit mit Unsicherheit, dazu kommen HZ-Chance und Datenlage.
Auftrag: `Auftrag_Evidenzmatrix_v3.md` vom 2027-01-01. Dieser erste Teil umfasst nur die Schritte 0 bis 2.

**Feste Regeln**

- Nur lesen und rechnen. Keine Änderung an Datenbank, Score, Farben, Matrix, `candidates-summary.json`,
  `validation_checks.py`, `candidate_assessment.py` oder am Zustand auf `survey-state`.
- Eigener Branch `claude/evidence-matrix`. Nichts geht ohne Freigabe in die Produktion.
- Kriterien stehen hier vor jedem Lauf und werden danach nicht nachjustiert. Negative Ergebnisse werden berichtet.
- Training und Test werden immer nach Stern getrennt.
- Der Katalogstatus (NASA-Archiv, TFOPWG) fließt nie in Merkmale, Startwert oder Test ein.
- Kein Ergebnis heißt „bestätigter Planet“. Fehlen Daten oder Zugriff, wird das gemeldet und nicht simuliert.

## Grundgerüst (festgelegt mit Koni, 2027-01-01)

### Drei Hypothesen

Jeder Kandidat bekommt keine Punktzahl, sondern eine Wahrscheinlichkeit für jede von drei Hypothesen. Zusammen
ergeben sie 100 %.

| Hypothese | umfasst intern (getrennt gerechnet, für die Anzeige zusammengefasst) |
|---|---|
| **Planet** | nur ein Planet um den **Zielstern** (`P`) |
| **Doppelstern** | Doppelstern auf dem Zielstern, auch hierarchisch (`EB_Ziel`); Doppelstern auf einem Nachbarstern (`EB_Nachbar`); Planet um einen Nachbarstern (`P_Nachbar`) |
| **Rauschen/Systematik** | Rauschen, Sternaktivität, Instrument und Datenlücken (`RS`) |

**Planet um einen Nachbarstern:** Er zählt zur Hypothese **Doppelstern**, intern als eigene Klasse `P_Nachbar`. Für
den Zielstern ist er ein Fehlalarm durch fremdes Licht. Er wird mit denselben Messungen wie ein Doppelstern auf einem
Nachbarstern geprüft: Lichtschwerpunkt, Nachbarsterne aus Gaia, Verdünnung. `EB_Ziel`, `EB_Nachbar` und `P_Nachbar`
werden getrennt geschätzt und berichtet, weil verschiedene Messungen sie ausschließen. Die Einteilung entspricht den
Szenarien von TRICERATOPS (TP gegen EB/EBx2P, NTP, NEB/NEBx2P).

### Drei Methoden

1. **Bayes als Rahmen**
   - Startwert: die Häufigkeit jeder Klasse für ein Signal dieser Größe und Periode (Schritte 1 bis 3).
   - Jeder unabhängige Beleg multipliziert die Gewichte mit seinem Likelihood-Verhältnis.
   - Fehlt ein Beleg, ist sein Beitrag neutral, und der Unsicherheitsbereich bleibt breit.
   - „Nichts gefunden“ zählt nur dann, wenn das Instrument das Signal hätte sehen müssen.
2. **Regression für die Lichtkurve**
   - Eine geeichte logistische Regression mit drei Klassen (multinomial) liefert den Lichtkurven-Beleg.
   - Ihre Ausgabe wird in ein Likelihood-Verhältnis umgerechnet. Das Klassenverhältnis der Trainingsdaten wird
     dabei herausgerechnet.
   - Training und Test werden nach Stern getrennt (Schritt 4).
3. **TRICERATOPS als Gegenprobe**
   - Unabhängige Berechnung von FPP und NFPP für die Spitzengruppe (Giacalone et al. 2021).
   - Sie fließt **nicht** in die Bayes-Rechnung ein, denn sie nutzt dieselbe Lichtkurve und dieselben Nachbarsterne.
     Das wäre eine Doppelzählung.
   - Sie dient als Bedingung für die Anzeige (s. u.). Widersprüche zum eigenen Modellwert werden gemeldet.
   - Eigene Umgebung, nicht `tess`.

### Belege ohne Doppelzählung

| Beleg | Inhalt | Regel |
|---|---|---|
| **Lichtkurve** (Regression) | Transitform (`f_dur`, `t23/t14`, `k`), gerade/ungerade, Sekundäreinbruch, SAP/PDCSAP, Tiefenstabilität, Bestätigung in weiteren Sektoren; der Fit aus `special/hypothesis_vetting` höchstens als **ein** Merkmal | SPOC, TESS-SPOC und QLP sind dieselben TESS-Aufnahmen und bilden einen Beleg. **Weitere Sektoren gehören hierher** und zählen nicht einzeln. **Periode, Tiefe und Größe stecken im Startwert** und sind keine Merkmale. |
| **Lichtschwerpunkt und Nachbarsterne** | Verschiebung während der Transits, Nachweisgrenze, Gaia-Nachbarn hell genug für die Tiefe | **einzeln**, nicht in der Regression. Er trennt vor allem `EB_Nachbar` und `P_Nachbar`, und er ist nur für einen Teil der Kandidaten gemessen. |
| **Gaia** | Begleiter mit Bahnlösung, deren Periode zum Transit passt; Massenobergrenze | ein weiter Doppelstern allein ist kein Beleg gegen einen Planeten; allgemeines Zusatzrauschen trennt kaum |
| **Radialgeschwindigkeit** | Obergrenze der Masse, Bahn | nur wo nutzbare Daten vorliegen (158 aktive Kandidaten) |
| **weitere Missionen** | CHEOPS, PLATO, bodengebundene Photometrie | Platzhalter; neue Aufnahmen desselben Instruments zählen zur Lichtkurve |

**hypothesis_vetting ist kein direkter Beleg.** Im Test (2026-12-28) hat es 3 von 10 echten Planeten als Aktivität
eingestuft. Sein Urteil geht weder als eigener Faktor in die Bayes-Rechnung ein noch als Ausschlussgrund. Verwendet
wird höchstens ein Maß daraus, etwa ΔBIC zwischen Transit und bester Nicht-Transit-Erklärung, als Merkmal der
Regression. Dessen Gewicht ergibt sich aus der Eichung.

### Eigener Modellwert und angezeigte Evidenz

Es gibt zwei getrennte Felder.

- **Eigener Modellwert:** die berechnete Wahrscheinlichkeit der Hypothese Planet mit Unsicherheitsbereich
  (Bootstrap), nur aus Messdaten. Er wird nie durch Katalogwissen oder Anzeigeregeln verändert. Der Katalogstatus
  fließt nie in Merkmale, Startwert oder Test ein.
- **Angezeigte Evidenz:** ein Wert von 0 bis 100 mit Angabe der Herkunft, „Katalog“ oder „eigene Messung“.

**Katalogvorgabe** (nur für die Anzeige, nur wenn die Periode des Signals zum Katalogobjekt passt):

| Katalogstatus | angezeigte Evidenz |
|---|---|
| bestätigter Planet (NASA-Archiv, TFOPWG `CP`/`KP`) | 100 |
| offener TOI (`PC`, `APC`) | über 90 |
| als Fehlalarm beurteilter TOI (`FP`, `FA`) | kein Katalogwert, als Fehlalarm geführt |
| kein Katalogeintrag | aus dem eigenen Modellwert (s. u.) |

**Bedingung für hohe Anzeigewerte:**
- Das ist eine eigene Regel für die Anzeige. Die berechnete Wahrscheinlichkeit bleibt davon unverändert und wird
  daneben gezeigt.
- Angezeigt wird die untere Grenze des eigenen Modellwerts.
- Über **90** geht die Anzeige bei eigenen Kandidaten nur, wenn alle folgenden Prüfungen vorliegen und die beiden
  anderen Hypothesen danach **sehr unwahrscheinlich** sind. Sonst wird bei 90 gekappt, und die fehlenden Prüfungen
  werden genannt.

1. **Lichtkurve:** mindestens 3 Transits in mindestens 2 Sektoren; gerade/ungerade, Sekundäreinbruch, Transitform
   und SAP/PDCSAP gemessen und unauffällig.
2. **Lichtschwerpunkt** gemessen, ohne Verschiebung und mit einer Nachweisgrenze von höchstens einem TESS-Pixel.
3. **Nachbarsterne (Gaia):** Kein Nachbar innerhalb von 2,5 Pixeln ist hell genug, um die Tiefe zu erzeugen. Ist
   einer hell genug, muss der Lichtschwerpunkt ihn ausschließen.
4. **Gaia-Begleiter:** keine Bahnlösung mit passender Periode; RUWE und Bahnkatalog geprüft.
5. **Aktivität und Systematik:** Die Periode passt nicht zur Rotation und nicht zum TESS-Umlauf.
6. **TRICERATOPS:** FPP < 0,015 und NFPP < 0,001.

- Radialgeschwindigkeit und hochaufgelöste Bilder sind keine Pflicht, weil sie meist fehlen. Liegen sie vor, gehen
  sie als Belege ein.
- 100 bleibt Katalog-bestätigten Planeten vorbehalten. Eigene Kandidaten werden höchstens mit 99 angezeigt.
- Kein Anzeigewert heißt „bestätigter Planet“.

## Schritt 0: Bestand (geprüft am 2027-01-01, Stand `274ff712`)

| Angabe im Auftrag | geprüft | Quelle |
|---|---|---|
| TOI-Daten: AUC heute 0,73, Regression 0,91 | 0,729 / 0,915 (Boosting 0,953) | `special/ml_vetting/results/ml_2026-12-31/evaluation.json` |
| Trefferquote 1–1,5 R⊕: 3–10 d 15 %, 30–100 d 2 % | 15,3 % (18/118) bzw. 2,2 % (2/92) | `dashboard/survey-completeness.json` |
| Tabelle aus 2.243 Versuchen, Version 1.2.0 | ja; 2.524 gespeichert, 281 ohne Transit in den Daten; alle 1.2.0 | ebd., `survey/data/injection_recovery.json` |
| 10.348 aktive Kandidaten, davon etwa 3.700 ab 30 d | 10.348; 3.714 | `dashboard/candidates-summary.json` |
| TOI-Referenz: 1.420 Planeten, 1.438 Fehlalarme | ja (2.858 Signale) | `special/ml_vetting/README.md` |
| Gaia DR4: 2.041 von 10.443 mit Ergebnis | ja (8.402 ohne) | Feld `gaiaDr4` |
| Gaia-Zusatzrauschen bei etwa 6.500 auffällig | 6.458 aktive (`EXCESS_NOISE_WITHOUT_NSS_SOLUTION`) | Feld `gaiaAstrometryStatus` |
| 158 aktive Kandidaten mit nutzbaren RVs | 158 (`daceRvStatus = RV_AVAILABLE`); 166 mit Messungen ohne Bahnlösung | Felder `daceRvStatus`, `rvMeasurementStatus` |
| 32 unbenutzte Planetensterne, kein Doppelstern | 32 (31 mit SPOC/TESS-SPOC-Lichtkurve); 0 Doppelsterne | s. u. |

**Abweichungen und Ergänzungen**

- **Suchversion im Survey gemischt:** 33.849 Sterne sind mit 1.4.0 durchsucht, 70.047 noch mit 1.2.0
  (`survey-state`, Stand 2027-01-01). Die heutigen Survey-Kandidaten stammen also zum größten Teil aus 1.2.0. Die
  Fehlalarmquote aus Schritt 1 gilt für 1.4.0. Für 1.2.0-Kandidaten wird sie getrennt eingeordnet und nicht
  einfach übertragen.
- **Survey-Ergebnisse** (`survey-state`, Zustand DONE): 1.562 `CANDIDATE`, 3.312 `REVIEW`, 2.961
  `SINGLE_TRANSIT_CANDIDATE`, 95.183 `NO_SIGNAL`, 878 `NO_DATA`. Sterne mit Matrix-Kandidat (`KNOWN`, 2.386) werden
  vom Survey nicht durchsucht und sind nicht in der Stichprobe.
- **Teststerne:** gezählt aus `special/benchmark/reference_set.json` (Survey-Ziele). Nicht mehr verfügbar sind
  Pilot (40), Stichprobe (364), Bestätigungssatz (175) und die Sterne im ML-Datensatz (2.709). Unbenutzt bleiben
  32 Planeten (31 mit Lichtkurve), 1.940 aktive Sterne, 13.147 Kontrollsterne und **0 Doppelsterne**. Alle 125
  Doppelsterne aus Prša 2022 sind verbraucht.

**Plan für neue Teststerne** (vor Schritt 7 festzulegen, hier nur die Quellen)

- **Doppelsterne:** Gaia DR3 Eclipsing Binaries (Mowlavi et al. 2023, VizieR `I/358/veb`, etwa 2,2 Mio.), gegen die
  Survey-Ziele abgleichen. Zusätzlich TESS-FFI-Doppelsterne (Kostov et al. 2025) und die ExoFOP-TOIs mit
  TFOPWG-Urteil `FP` und EB-Kommentar, die nicht im ML-Datensatz sind. Vor der Nutzung zählen, wie viele davon
  Survey-Ziele mit SPOC- oder TESS-SPOC-Lichtkurve sind.
- **Planeten:** die 31 unbenutzten Planetensterne. Dazu vorausschauend alle TOIs, die nach dem 2026-12-31 ein
  TFOPWG-Urteil erhalten (Stand der ExoFOP-Liste festhalten, Stichtag vor Schritt 7).
- **Fehlalarme anderer Art:** aktive Sterne (1.940 unbenutzt) und Kontrollsterne ohne Katalogeintrag.
- Alle neuen Teststerne werden fest nach Stern aufgeteilt (`sha256("kwarves-evidence-v1:<TIC>")`) und vor jeder
  Entwicklung weggelegt.

## Schritt 1: Fehlalarmquote des Surveys (vorab festgelegt am 2027-01-01, vor dem Pilotlauf)

Skript: `false_alarm_controls.py`. Nur lesend; die Ergebnisse liegen außerhalb des Repos in
`reports/evidence_matrix/`, die Zusammenfassung kommt nach `results/`.

- **Stichprobe:** zufällig aus allen durchsuchten Survey-Sternen (Zustand DONE, jedes Ergebnis außer `NO_DATA`, also
  auch Sterne mit Signal). `random.Random(seed).sample` über die nach TIC sortierte Liste. Pilot: 200 Sterne,
  Seed **20270101**, `survey-state`-Kopie vom 2027-01-01.
- **Suche:** unveränderte Survey-Suche 1.4.0 (`survey/search.search_products`). Das Skript bricht ab, wenn die
  Version eine andere ist. Es werden dieselben Lichtkurvenprodukte geladen wie im Survey (`survey/inventory`,
  `search.load_product`), von der AWS-Kopie oder MAST.
- **Kontrollen je Stern:**
  - **gespiegelt:** PDCSAP und SAP um die normierte Grundlinie gespiegelt (f → 2 − f).
  - **verschoben:** Fluss, SAP und Lichtschwerpunkt jedes Datenabschnitts (Lücke > 2 d) zyklisch um eine zufällige
    Punktzahl verschoben. 0,25 d beiderseits der Nahtstelle werden entfernt (wie in
    `special/hz_deep_search/calibration.shifted_star`, hier je Produkt). Der Zufall ist je Stern fest
    (`[seed, TIC]`).
- **Zählung:**
  - Jedes `CANDIDATE`-Signal einer Kontrolle ist ein Fehlalarm. `REVIEW`-Signale und
    `SINGLE_TRANSIT_CANDIDATE` werden getrennt gezählt.
  - Ein Signal der verschobenen Kontrolle, dessen Periode auf 1 % zur Periode eines Signals im eigenen
    Survey-Ergebnis passt (auch das 2- oder ½-fache), zählt als „echte Periode überlebt“ und nicht als Fehlalarm.
    Diese Fälle werden gesondert berichtet.
  - Zur Diagnose, ohne Einfluss auf die Zählung: Ereigniszeiten und der Anteil der Ereignisse innerhalb von 1 d
    einer Nahtstelle.
- **Auswertung:**
  - Fehlalarme je Stern mit 95-%-Intervall (Garwood), Anteil der Sterne mit Fehlalarm (Clopper-Pearson).
  - Je Radius × Periode in denselben Feldern wie `survey-completeness.json`.
  - Nach Datenquelle (nur SPOC, SPOC/TESS-SPOC, mit QLP), nach Sektorzahl (1, 2–3, 4–9, ≥ 10) und nach Aktivität
    (Rotation in der Kontrolle entfernt oder ruhig).
  - Beide Kontrollen werden getrennt berichtet. Überlappen sich ihre 95-%-Intervalle für Fehlalarme je Stern
    nicht, wird nicht gemittelt.
  - Fehler und Sterne ohne Lichtkurve werden gezählt und nicht als „kein Fehlalarm“ gewertet.
- **Grenzen:**
  - Die Kontrollen messen nur Rauschen und Systematik, keine Doppelsterne oder Nachbarsterne.
  - Gespiegelte Flares werden zu Einbrüchen. Deshalb werden aktive Sterne getrennt ausgewiesen.
  - `load_product` entfernt vor dem Spiegeln Ausreißer nach oben ab 5 σ. Große Flares werden also nicht zu
    Einbrüchen, kleinere schon.
  - Sterne mit Matrix-Kandidat fehlen in der Stichprobe.
- **Vom Pilot zum großen Lauf:**
  - Aus dem Pilot kommen Laufzeit je Stern und die Rate r, die kleinere der beiden Kontrollen. Bei 0 Fehlalarmen
    gilt die obere 95-%-Grenze.
  - Vorgeschlagene Stichprobe: N = max(1.000, ⌈100 / r⌉), höchstens 10.000 Sterne. Damit liegen die relativen
    Fehler der Gesamtrate bei etwa ± 20 %.
  - Der große Lauf startet erst nach Freigabe, mit neuem Seed. Der Pilot zählt nicht mit.
- **Ergebnis:**
  - Fehlalarme je Stern und je Feld.
  - Die geschätzte Zahl der Rausch-Fehlalarme unter den heutigen Survey-Kandidaten: Rate mal Zahl der mit
    derselben Version durchsuchten Sterne, verglichen mit der Zahl der `CANDIDATE` dieser Version.
  - Vorbild: Kepler DR25 (Thompson et al. 2018), dort mit invertierten und verschobenen Lichtkurven.

## Schritt 2: Trefferquote mit Version 1.4.0 (Plan, Kriterien vor dem Lauf)

- `survey-injection.yml` mit Version 1.4.0. `merge` zählt schon heute nur Versuche der aktuellen Version, es wird
  also nichts gemischt.
- **Fehlende Felder auffüllen:** zusätzlich Versuche mit Perioden 100–200 d und kleinen Radien. Dafür eine zweite
  Ziehung mit festen Anteilen je Feld; die Tabelle weist sie getrennt aus.
- **Datenlücken:** Versuche ganz ohne Transit in den Daten werden schon getrennt gezählt. Neu kommen Versuche mit
  nur 1–3 Transits in den Daten als eigene Spalte hinzu, weil die Suche für periodische Kandidaten 4 Ereignisse
  verlangt.
- **Transitform:** Randverdunklung (`batman`, quadratisch, Koeffizienten für K-Zwerge nach Claret 2017) und
  streifende Transits (Stoßparameter bis 1 + k) als eigener Vergleichslauf auf denselben Sternen und Ziehungen.
  Kastenform und `batman` werden getrennt berichtet.
- Der Lauf braucht eine Änderung an `survey/injection_recovery.py` oder ein eigenes Skript hier. Das wird vor dem
  Lauf mit Freigabe festgelegt.

**Nach Schritt 2:** Bericht mit beiden Tabellen und ihrer Bedeutung für die heutige Kandidatenliste, dazu ein
Vorschlag für Schritt 3. Danach wird auf Freigabe gewartet.

## Ergebnis Pilot Schritt 1 (2027-01-02)

`results/false_alarms_pilot_2027-01-01/summary.json`. 200 Sterne gezogen, 199 auswertbar. Ein Stern scheiterte
dreimal an MAST und fehlt; er zählt nicht als „kein Fehlalarm“. Im Survey ist die Stichprobe 184 × `NO_SIGNAL`,
7 × `REVIEW`, 5 × Einzeltransit und 3 × `CANDIDATE`.

| je Stern (95 %) | gespiegelt | verschoben |
|---|---|---|
| Fehlalarme (`CANDIDATE`) | 3 → 0,015 (0,003–0,044) | 3 → 0,015 (0,003–0,044) |
| `REVIEW` | 20 → 0,10 (0,061–0,155) | 0 → 0 (0–0,019) |
| Einzeltransit-Kandidaten | 21 → 0,11 (0,065–0,161) | 10 → 0,05 (0,024–0,092) |
| echte Periode überlebt | – | 5 Signale bei 2 Sternen (nicht gezählt) |

- **Fehlalarme:** Die beiden Kontrollen stimmen überein. Die 6 Fehlalarme haben einige Gemeinsamkeiten:
  - 4 haben genau 4 Ereignisse, also die Mindestzahl von Version 1.4.0. Einer hat 7, einer 52 Ereignisse (0,57 d).
    Korrigiert am 2027-01-02; zuerst stand hier fälschlich „5“.
  - Tiefe 0,5–3 ppt, scheinbarer Radius 1,5–4,7 R⊕.
  - Bei 4 von 6 Sternen stammen die Daten ganz oder teilweise aus QLP (138 von 199 Sternen haben QLP).
  - Kein Fehlalarm liegt an einer Nahtstelle der Verschiebung.
  - Perioden von 0,57 bis 194 d.
- **`REVIEW` und Einzeltransits:** Die Kontrollen weichen stark voneinander ab, die Intervalle überlappen nicht. Nach
  der Regel werden deshalb beide Werte berichtet und nicht gemittelt. Der Überschuss in der gespiegelten Kontrolle
  passt zu gespiegelten Flares und Helligkeitsspitzen.
- **Schichtung:** Mit 3 Fehlalarmen je Kontrolle gibt es noch keine belastbaren Unterschiede nach Quelle, Sektorzahl
  oder Aktivität. Unter den 12–17 aktiven Sternen gab es keinen Fehlalarm.
- **Bedeutung für den Survey (Version 1.4.0), korrigiert am 2027-01-02:**
  - Die erste Hochrechnung (Rate mal 33.836 Sterne, etwa 510) war ungewichtet und ist überholt. Sterne mit 1.4.0 haben
    im Median 6 Sektoren, die Stichprobe stammt überwiegend aus 1.2.0-Sternen mit im Median 3.
  - Neu ist die Rechnung nachgeschichtet nach Sektorzahl × Datenquelle, gewichtet mit den 1.4.0-Sternen
    (`data/population_v1.json`), mit Bootstrap-Intervall. Verglichen wird nur mit den 803 `CANDIDATE`-Signalen aus 1.4.0.

| | gespiegelt | verschoben | `CANDIDATE` 1.4.0 |
|---|---|---|---|
| alle Perioden | 612 (95 %: 0–1.433) | 858 (0–1.662) | 803 |
| unter 10 d | 482 (0–1.247) | 0 (0–0) | 368 |
| 10–30 d | 130 (0–456) | 482 (0–1.294) | 268 |
| ab 30 d | 0 (0–0) | 376 (0–981) | 167 |

  - Der Pilot grenzt den Rauschanteil unter den 1.4.0-Kandidaten also **nicht** ein. Die Intervalle reichen von 0 bis
    weit über die Zahl der Kandidaten.
  - Mit je 3 Fehlalarmen ist die Verteilung auf Periodengruppen Zufall. Ein Intervall „0–0“ heißt nur, dass im Pilot
    kein Fehlalarm in dieser Gruppe lag; das ist kein Nachweis.
  - Für die 1.2.0-Kandidaten gilt die Rate nicht, dort galten andere Schwellen.
- **Laufzeit:**
  - Median 197 s je Stern, Mittel 292 s, längster Stern 52 min. Der Download braucht im Median nur 17 s; die Zeit
    geht in die Suche, vor allem in die Einzeltransit-Suche.
  - Insgesamt 16,2 CPU-Stunden, also 0,08 CPU-Stunden je Stern.
- **Vorschlag für den großen Lauf** nach der festgelegten Regel: r = 0,015, also N = ⌈100 / 0,015⌉ = **6.623 Sterne**,
  mit neuem Seed.
  - Das sind etwa 540 CPU-Stunden: auf dem Mac mit 4 Prozessen etwa 5,6 Tage Dauerlast, auf GitHub mit 4 Jobs × 4
    Prozessen (die Survey behält ihre 8 Jobs) etwa 35–40 h.
  - Start nur nach Freigabe.

## Großer Lauf Schritt 1 (vorab festgelegt am 2027-01-02, vor dem Start)

- **Stichprobe einmal gezogen und eingefroren:** `data/false_alarm_sample_v1.json.gz` (`build_sample.py`).
  - 6.623 Sterne, Seed **20270102**, aus denselben 102.818 durchsuchten Sternen wie der Pilot (`survey-state`-Kopie vom
    2027-01-01, Zustand DONE ohne `NO_DATA`). Die 200 Pilotsterne sind ausgeschlossen.
  - Je Stern sind eingefroren: Sternparameter, Beobachtungsliste (Sektor, Quelle, `obsid`), Survey-Ergebnis und
    Schicht.
  - Kein Job liest `survey-state`. Die Dateien werden aus den eingefrorenen `obsid`s bestimmt.
  - Suchversion 1.4.0 und SHA-256 des Suchcodes sind festgehalten (`survey/search.py`, `survey/config.py`,
    `main/photometry_v3.py`, `main/single_transit_search.py`). Weicht der Code ab, bricht jeder Job ab, es werden keine
    Versionen gemischt.
  - In der Stichprobe: 4.425 Sterne mit 1.2.0-Ergebnis, 2.198 mit 1.4.0. Die Kontrollen laufen für alle mit 1.4.0.
- **Kontrollen und Zählung:** wie im Pilot (Schritt 1 oben), unverändert.
- **Schicht** eines Sterns: Sektorzahl (1, 2–3, 4–9, ≥ 10) × Datenquelle (nur SPOC, SPOC/TESS-SPOC, mit QLP), aus der
  eingefrorenen Beobachtungsliste. Nicht aus den später geladenen Dateien, damit Stichprobe und Grundgesamtheit
  gleich eingeteilt sind.
- **Hochrechnung:**
  - Nachschichtung auf die 33.836 Sterne mit 1.4.0 (`data/population_v1.json`), getrennt je Kontrolle.
  - Eine Schicht mit weniger als 20 Stichprobensternen nimmt die Rate derselben Sektorzahl über alle Quellen. Reicht
    auch das nicht, gilt die Gesamtrate.
  - Intervall: Bootstrap über Sterne (2.000 Ziehungen, 2,5 / 97,5 %).
  - Verglichen wird nur mit `CANDIDATE`-Signalen aus 1.4.0, gesamt und je Periodengruppe.
- **Auswertung zusätzlich nach Periode:** unter 10 d, 10–30 d, ab 30 d. Dazu Fehlalarme je Stern und Hochrechnung je
  Gruppe.
- **Zwischenbericht** nach 2.000 auswertbaren Sternen. Regeln und Stichprobengröße werden danach nicht geändert, der
  Lauf wird zu Ende gerechnet.
- **Workflow** `.github/workflows/evidence-false-alarms.yml`:
  - Start nur von Hand.
  - 4 Jobs mit je 4 Prozessen (16 Teile nach TIC mod 16), gleichzeitig höchstens 4.
  - **Standard 2 gleichzeitig:** Die Survey-Suche nutzt 18 Jobs, GitHub erlaubt bei öffentlichen Repos 20 gleichzeitig.
  - Rechte nur `contents: read` und `actions: read`. Ergebnisse nur als Artefakte (30 Tage).
  - Kein Push auf `main`, `survey-state` oder `dashboard-data`, kein Deploy.
  - Fortsetzbar: `resume_from` = Lauf-ID des vorigen Laufs. Fertige Sterne werden übersprungen, Sterne mit Fehler neu
    gerechnet.
- **Aufwand:** etwa 540 CPU-Stunden. Mit 2 Jobs gleichzeitig (8 Prozesse) sind das etwa 70 Stunden in etwa 14 Läufen
  à 5 Stunden, mit 4 Jobs etwa die Hälfte.

## Schritt 2: Kriterien (vorab festgelegt am 2027-01-02, vor jedem Lauf)

Skript `injection_v14.py`. `survey/injection_recovery.py` bleibt unverändert; dessen Einsetzen (Kasten) und
Wiederfinde-Regel werden nur aufgerufen.

- **Sterne:** `data/injection_stars_v1.json.gz`.
  - 2.000 Sterne mit `NO_SIGNAL` und vollständigen Sternparametern, Seed **20270103**, aus derselben
    `survey-state`-Kopie.
  - Ohne die Sterne aus Pilot und großem Lauf.
  - Suchversion und Code-Prüfsumme wie oben.
- **Ziehungen:** je Stern 3, fest je Stern (`[Seed, TIC, k]`).
  - k = 0: breit wie in der Produktion, Radius log-gleich 0,7–4 R⊕, Periode log-gleich 0,5–200 d.
  - k = 1, 2: Auffüllung, Periode log-gleich 100–200 d.
  - Das gibt etwa 4.000 Versuche bei 100–200 d.
- **Reihenfolge:**
  - **Phase A:** Kastentransit wie in der Produktion (Stoßparameter 0–0,8), Suche 1.4.0.
  - **Phase B:** erst nach Phase A, auf denselben Sternen und Ziehungen. Transit mit quadratischer Randverdunklung
    (`batman`) und streifende Transits (Stoßparameter 0–(1 + k)).
  - Koeffizienten aus Claret 2017 (A&A 600, A30, TESS-Band, nächstes log g, linear in Teff). Die Tabelle muss vorher
    von VizieR geladen werden (derzeit nicht erreichbar). Ohne Tabelle gibt es keine Phase B und keinen Ersatz.
- **Wiedergefunden:** unveränderte Regel der Produktion (`recovered`: `CANDIDATE` oder `REVIEW` bei der Periode, ihrem
  Doppelten oder ihrer Hälfte, oder ein Einzel- oder Doppeltransit zur richtigen Zeit).
- **Tabelle** je Radius × Periode (Felder wie `survey-completeness.json`), Wilson-Intervall 95 %:
  - Spalte „≥ 4 Transits in den Daten“ (Hauptwert, weil 1.4.0 für periodische Kandidaten 4 Ereignisse verlangt)
  - Spalte „1–3 Transits“
  - beide zusammen
  - Versuche ganz ohne Transit in den Daten getrennt gezählt
  - breite und auffüllende Ziehungen zusammen; die Art der Ziehung bleibt je Versuch gespeichert
- **Vergleich A gegen B:** je Feld der Unterschied der Trefferquote (gepaart, gleiche Ziehungen), getrennt für
  Stoßparameter ≤ 0,8 und streifend.
- **Aufwand:** 3 Suchen je Stern, etwa 0,2 CPU-Stunden je Stern, also etwa 400 CPU-Stunden je Phase. Lauf nur nach
  Freigabe; ein Workflow dafür folgt dem Muster von Schritt 1.

## HZ-Chance (Plan; steht neben dem Modellwert und verändert ihn nicht)

- **Definition:** der Anteil der möglichen Umlaufzeiten und Sternparameter, bei denen der Planet in der HZ liegt.
  Angegeben wird er getrennt für die konservative HZ (Kopparapu et al. 2014: runaway bis maximum greenhouse) und für
  die optimistische (recent Venus bis early Mars).
- **Monte-Carlo je Kandidat** mit 10.000 Ziehungen:
  - **Sternparameter:** Teff, R★ und M★ normalverteilt mit den TIC-Fehlern. Fehlt ein Fehler, gelten 100 K, 7 % und
    10 %. Negative Werte werden verworfen.
  - **Umlaufzeit:**
    - Periodischer Kandidat mit mindestens 3 Transits: gemessene Periode. Mögliche Aliase (½ P, 2 P) gehen nur ein,
      wenn die Lichtkurve sie nicht ausschließt, etwa wenn ein Transit bei ½ P in eine Lücke fiele. Ihr Gewicht ist
      dann gleich.
    - Doppeltransit: die möglichen Perioden P/n aus dem Abstand, gewichtet wie in `hz_weights`
      (`main/single_transit_search.py`), also mit P^(−5/3).
    - Einzeltransit: Periodenverteilung aus der Transitdauer und der Sterndichte, mit der Nebenbedingung, dass kein
      zweiter Transit in den Daten liegt. Das Verfahren ist das von `hz_weights`.
  - **Einstrahlung:** S = (R★/R☉)² (Teff/5772 K)⁴ / a², mit a aus dem dritten Keplerschen Gesetz; Kreisbahn.
  - **HZ-Chance** = Anteil der Ziehungen mit S innerhalb der Grenzen, die selbst von Teff abhängen.
- **Regeln:**
  - Die HZ-Chance ist eine Aussage über die Lage, nicht über die Wahrscheinlichkeit eines Planeten.
  - Sie wird nie mit dem Modellwert multipliziert und verändert ihn nicht.
  - Für die Rangliste (Schritt 6) steht sie als eigene Spalte.
  - Ohne Sternparameter wird sie nicht angegeben („unbekannt“), nicht 0.

## Berechnung im Schatten: Schritte 3 bis 6 (Freigabe Koni 2027-01-02, vorab festgelegt vor jedem Lauf)

Koni hat entschieden, die Berechnung schon parallel zu den Läufen aus Schritt 1 und 2 zu bauen. Alles läuft im
Schatten: keine Änderung an Produktion, Matrix oder Dashboard. Solange Fehlalarm- und Trefferquote nicht gemessen sind,
setzen die Skripte vorläufige Werte mit Herkunft ein, und jedes Ergebnis trägt den Vermerk **vorläufig**. Ersetzt
werden sie erst durch die Messungen aus Schritt 1 und 2, ohne neue Justierung.

### Schritt 4: Lichtkurven-Regression mit drei Klassen (`lightcurve_regression.py`)

- **Daten:** TOI-Referenz (`special/ml_vetting/toi_reference.json`, Merkmale in
  `/Volumes/Astro/reports/ml_vetting/features_2026-12-31`, berechnet mit dem Produktionscode).
- **Labels aus der TFOPWG-Disposition**, nicht aus unserer Pipeline:
  - CP und KP → **Planet** (1.420)
  - FP → **Doppelstern** (1.344), also astrophysikalische Fehlalarme auf dem Zielstern oder einem Nachbarstern
  - FA → **Rauschen/Systematik** (94)
- **Merkmale:** nur Messungen der Lichtkurve, keine Punkte.
  - SNR, Anteil erkannter an abgedeckten Ereignissen, Zahl erkannter Ereignisse
  - Sekundär-SNR
  - Status von gerade/ungerade, Sekundäreinbruch, Tiefenstabilität und SAP/PDCSAP
  - Transitform: `f_dur`, `t23/t14`, Morphologie-Status
  - Aktivitätsprüfung: Status und Stärke der Rotation
  - Bestätigung in weiteren Sektoren (`val_sector`, Sektorzahl)
  - Fehlende Werte mit Fehl-Anzeiger.
- **Nicht als Merkmale:**
  - Periode, Dauer, Tiefe, `k` = √Tiefe und Radius (stecken im Startwert)
  - Tmag, Teff, R★, M★ (Abkürzung über die TOI-Tabelle, s. `ml_vetting`)
  - Lichtschwerpunkt und `val_source` (eigener Beleg)
  - alle Punktwerte (`comp_*`, `full_score`) und der Katalogstatus
- **Modell:** multinomiale logistische Regression, standardisiert, L2.
  - C wird per 5-facher Kreuzvalidierung nach Stern auf dem Entwicklungsdatensatz gewählt, Maßstab Log-Loss.
  - Das Klassenverhältnis des Trainings wird herausgerechnet: Likelihood-Verhältnis je Klasse = p(Klasse | Merkmale)
    / Anteil der Klasse im Training.
- **Bewertung einmal** auf Test + Bestätigung und auf dem K-Zwerg-Teil:
  - AUC Planet gegen Rest, im Vergleich zum heutigen Wert
  - Log-Loss gegen den Klassenanteil
  - Kalibrierungsfehler (ECE, 10 Stufen) für Planet
  - AUC Doppelstern gegen Rest
  - Diese Signale wurden am 31.12. einmal für ein anderes Modell bewertet, aber an ihnen wurde nichts eingestellt.
    Die Entscheidung über die Einführung fällt erst in Schritt 7 an neuen Teststernen.
- **Kriterium für die Nutzung als Beleg im Schatten:**
  - AUC Planet gegen Rest mindestens 0,03 über dem heutigen Wert
  - auf K-Zwergen nicht schlechter als heute
  - ECE höchstens 0,05
  - Log-Loss besser als der Klassenanteil
  - Sonst wird sie nicht verwendet, und das wird berichtet.
- **Grenze:** Die Klasse Rauschen hat nur 94 Beispiele, ihre Werte sind unsicher. Sobald Schritt 1 fertig ist, kommen
  Kontrollsignale als weitere Beispiele hinzu. Das ist ein neuer, eigens festgelegter Lauf.

### Schritt 3: Startwert (`prior.py`)

- **Felder:** Radius × Periode wie `survey-completeness.json`.
- **Erwartete Planeten je Stern und Feld:** f_occ × P_transit × Trefferquote.
  - f_occ: Planetenhäufigkeit für K-Zwerge aus der Literatur; Quelle, Wert und Unsicherheit je Feld festgehalten.
  - P_transit ≈ R★ / a.
  - Trefferquote: vorläufig die Tabelle von 1.2.0 (`survey-completeness.json`), nach Schritt 2 die von 1.4.0.
- **Erwartete Fehlalarme je Stern und Feld:**
  - Rauschen: vorläufig die Pilotrate, nach Schritt 1 der große Lauf.
  - Doppelstern auf dem Zielstern und auf Nachbarsternen: aus der Literatur (Anteil von Bedeckungsveränderlichen,
    Verdünnung), je Feld mit Unsicherheit.
- **Startwert je Klasse:** Anteil der erwarteten Zahl an der Summe aller Klassen im Feld.
- Alle Literaturwerte stehen mit Zitat in `data/prior_inputs.json`. Fehlt ein belastbarer Wert, wird das vermerkt und
  die Unsicherheit weit gesetzt. Nichts wird erfunden.

### Schritt 5: Gaia und Radialgeschwindigkeit (`context_evidence.py`)

- **Lichtschwerpunkt und Nachbarsterne** (Klassen `EB_Nachbar`, `P_Nachbar`): Likelihood-Verhältnisse aus der
  Verteilung der Messwerte bei TOI-Planeten und bei FP mit Kommentar „NEB“ oder „Versatz“. Es wird nach Stern
  getrennt wie oben.
- **Gaia-Begleiter:** Eine Bahnlösung mit passender Periode (± 5 %, auch das Doppelte) zählt für `EB_Ziel`. Geeicht
  wird an bekannten Planeten und Doppelsternen im TOI-Satz. Allgemeines Zusatzrauschen wird nicht verwendet.
- **Radialgeschwindigkeit:** nur bei Kandidaten mit nutzbaren Daten. Eine Massenobergrenze unter 13 M_Jup spricht gegen
  `EB_Ziel`, Bahnen mit Sternmasse dafür.
- Wo sich ein Beleg nicht eichen lässt, ist er neutral. Das wird vermerkt.

### Schritt 6: Rechnung und Rangliste im Schatten (`engine.py`)

- **Rechnung:** Startwert × Belege → Wahrscheinlichkeiten für Planet, Doppelstern (intern `EB_Ziel`, `EB_Nachbar`,
  `P_Nachbar`) und Rauschen.
- **Unsicherheit:** Bootstrap über Trainingsdaten und Startwert-Unsicherheit, 200 Ziehungen, Bereich 5–95 %.
- **Ausgabe je aktivem Kandidat** in `reports/evidence_matrix/shadow/` (außerhalb des Repos):
  - Modellwert mit Bereich
  - HZ-Chance
  - Datenlage: welche Belege gemessen sind
  - Vermerk „vorläufig“, solange Schritt 1 und 2 fehlen
- **Rangliste** nach der unteren Grenze.
- **Vergleich** mit der heutigen Matrix: Rangkorrelation und die größten Verschiebungen. Der Vergleich wird nur
  berichtet, nicht veröffentlicht.

### Ergebnis Schritt 4 (2027-01-02)

`results/lightcurve_regression_2027-01-02/evaluation.json`. Training auf 1.601 Signalen (Entwicklung), C = 0,03 per
Kreuzvalidierung. Bewertet einmal auf 1.125 Signalen (Test + Bestätigung), davon 113 auf K-Zwergen der Survey.

| | alle | K-Zwerge |
|---|---|---|
| AUC Planet gegen Rest | **0,867** (heute 0,729) | **0,902** (heute 0,773) |
| AUC Doppelstern gegen Rest | 0,853 | 0,918 |
| ECE Planet | 0,040 | 0,199 |
| Log-Loss (Klassenanteil) | 0,541 (0,814) | 0,464 (0,764) |

- **Alle vier Kriterien erfüllt:** Die Regression wird im Schatten als Lichtkurven-Beleg genutzt.
- **Gewichte physikalisch plausibel:**
  - Planet: flacher Boden (hohes t23/t14), SNR, bestandene Form, Bestätigung in weiteren Sektoren.
  - Doppelstern: V-Form, durchgefallene Form, Unterschied gerade/ungerade, Sekundäreinbruch.
  - Rauschen: geringer Anteil erkannter Ereignisse, keine Wiederholung in Sektoren, schwankende Tiefe.
- **Vorbehalte:**
  - Auf K-Zwergen ist die Wahrscheinlichkeit schlecht kalibriert (ECE 0,20). Dort sind 81 % Planeten, im Training 51 %.
    Genau deshalb geht die Regression nur als Likelihood-Verhältnis ein, geteilt durch den Trainingsanteil, und der
    Startwert kommt aus Schritt 3. Ob das trägt, zeigt erst Schritt 7.
  - Die Klasse Rauschen hat im Test nur 38 Beispiele.
  - SNR hängt auch von der Tiefe ab, die schon im Startwert steckt. SNR bleibt ein Merkmal, weil es das Rauschen der
    Messung beschreibt. Der Punkt wird in Schritt 7 geprüft, nicht jetzt umgestellt.

### Stand Schritt 3 (2027-01-02)

- **Planetenhäufigkeit eingetragen:** `data/prior_inputs.json`. Quelle ist Kunimoto & Matthews 2020 (AJ 159, 248,
  arXiv:2004.05296), Abbildung „K Occurrence Rates“ (K-Zwerge 3.900–5.300 K). Am 2027-01-02 aus der veröffentlichten
  Abbildung abgelesen: 90 Felder von 0,5–16 R⊕ und 0,78–400 d, davon 25 nur mit Obergrenze.
  - Beispiel: 1–1,41 R⊕ bei 6,25–12,5 d sind 4,26 ± 1,36 % Planeten je Stern.
- **Vorab festgelegte Regeln** für diese Tabelle:
  - Felder mit nur einer Obergrenze U: log-gleichverteilt zwischen U/10 und U, absichtlich weit.
  - 0,5–0,78 d: der Wert von 0,78–1,56 d, skaliert mit dem Verhältnis der log-Breiten.
  - Felder mit Wert: log-normal mit dem angegebenen Median und Fehler.
- **Offen:** Startwerte für Doppelsterne auf dem Zielstern und auf Nachbarsternen. Quellen in Arbeit: Anteil der
  Bedeckungsveränderlichen und ihre Periodenverteilung (Kepler-EB-Katalog), Mehrfachsterne (Moe & Di Stefano 2017),
  Verdünnung durch Nachbarsterne aus Gaia. Die Priors von TRICERATOPS dienen zum Vergleich.

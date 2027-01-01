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

## Grundgerüst: drei Thesen statt Punkte (festgelegt mit Koni, 2027-01-01)

Jeder Kandidat bekommt keine Punktzahl, sondern eine Wahrscheinlichkeit für jede von drei Thesen. Zusammen ergeben
sie 100 %:

- **Planet**
- **Doppelstern**: auf dem Stern selbst oder auf einem Nachbarstern im selben Pixel
- **Rauschen, Aktivität oder Systematik**

Startwert ist die Häufigkeit jeder These für ein Signal dieser Größe und Periode (Schritte 1 bis 3). Jede Messquelle
verschiebt die Gewichte mit ihrem Likelihood-Verhältnis:

- Fit der Lichtkurve: `special/hypothesis_vetting`, Planet gegen Doppelstern gegen Systematik
- Lichtschwerpunkt
- Gaia-Begleiter mit passender Periode
- Radialgeschwindigkeit
- weitere Sektoren

Fehlt eine Messung, verschiebt sie nichts; der Unsicherheitsbereich bleibt breit. Eine hohe Planeten-Wahrscheinlichkeit
(Anzeige nahe 100) setzt voraus, dass beide anderen Thesen durch Messungen widerlegt sind. Nicht geprüft reicht dafür
nicht.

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

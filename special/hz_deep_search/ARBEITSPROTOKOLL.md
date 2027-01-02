# HZ Deep Search – Arbeitsprotokoll

Fortlaufendes Protokoll aller Arbeitsschritte (neueste unten). Zu jedem Schritt stehen hier Ziel, Vorgehen, Ergebnis,
Dateien und Commit. Ausführliche Berichte liegen in den verlinkten Dateien. Die Produktion (Datenbank, Matrix,
Score, `candidates-summary.json`) bleibt in allen Schritten unverändert.

Hintergrund und frühere Schritte (Kalibrierung, Methodenvergleich, KPCD): `HZ_DEEP_SEARCH_CONCEPT.md`, Abschnitt 9.

---

## 2026-12-13 · Einzeltransit-Neubewertung nach Venner et al. 2026

- **Ziel:** Alle 471 aktiven HZ-Kandidaten mit der Methode aus Venner et al. 2026 (ApJL, arXiv:2601.19870,
  HD 137010 b) auf einzelne Transits prüfen.
- **Vorgehen:** Transitdauern aus der Sterndichte (Kepler III, b = 0–0,9), SNR mit rotem Rauschen, Schwelle je Stern
  aus 40 Kontroll-Lichtkurven, Periode als Verteilung, Nachweisgrenze je Stern.
- **Ergebnis:** 9 periodische Kandidaten über der eigenen Kontrollschwelle, 14 Einzeltransit-Kandidaten (bei ≈ 11
  erwarteten Zufallstreffern), 105 Hinweise auf lange Perioden, 73 ohne Signal, 270 mit unzureichenden Daten.
  Auf der Prüfliste standen 5 Kandidaten, die physikalisch zur HZ passen: TIC 149912916, 191402176, 20704268,
  229707225, 315809345.
- **Dateien:** `single_transit_review.py`, `SINGLE_TRANSIT_REVIEW.md`,
  `dashboard/data/hz-deep-search/single_transit_review.json`.
- **Commit:** `9966ccf`.

## 2026-12-14 · Pixel- und Schwerpunktprüfung der 5 Prüflisten-Kandidaten

- **Ziel:** Klären, ob die Einbrüche der 5 Kandidaten vom Zielstern stammen, von einem Nachbarstern oder vom
  Instrument.
- **Vorgehen:** TESS-FFI-Ausschnitte (TESScut, 17 × 17 px) und, wo vorhanden, SPOC-2-min-Lichtkurven des Sektors.
  Geprüft wurden Szenenmodell mit allen TIC-Sternen, Differenzbild, Quellentest, Schwerpunktverschiebung, Tiefe
  gegen Apertur, Systematiktests (Lücken, Momentum-Dumps, Ausrichtung, andere Sterne, Hintergrund) und
  lückengleiche Kontrollen. Die Fehler stammen aus Kontrollfenstern desselben Sektors. Untersucht wurden
  11 Ereignisse.
- **Verlauf:** Der erste Lauf lieferte widersprüchliche Werte (FFI-SNR −29). Die Ursache war ein Ereignis am
  Sektorbeginn mit Helligkeitsrampe. Daraufhin kamen Rand-, Lücken- und Ausrichtungstests, die SPOC-Gegenprobe,
  ein Zittermodell und die lückengleichen Kontrollen dazu. Das Zittermodell erwies sich an Lücken als instabil.
  Das Urteil stützt sich deshalb auf die zitterunempfindliche Großapertur (FFI r = 2,5 px, SPOC-SAP).
- **Ergebnis:** Alle 5 sind **SYSTEMATIC_SUSPECT**. Die Hauptereignisse liegen 1,8–6 h neben 4,5–7 h langen
  Datenlücken (Momentum-Dumps, Sektorbeginn), und der Schwerpunkt springt dort. Die Differenzbilder zeigen Dipole,
  die Tiefe hängt von der Apertur ab, und in der Großapertur bleibt kein Einbruch ≥ 3σ. Bei TIC 229707225 steht der
  Einbruch nur in PDCSAP, nicht in SAP. Die zwei Nebenereignisse fern von Lücken sind in den FFI nicht vorhanden.
- **Bedeutung:** Die 5 Kandidaten sind sehr wahrscheinlich Messartefakte (Ausrichtungsänderung nach
  Momentum-Dumps) und keine Planeten. Die Neubewertung hat eine Schwachstelle: Ereignisse an kurzen Datenlücken
  werden nicht aussortiert.
- **Dateien:** `pixel_centroid_review.py`, `PIXEL_CENTROID_REVIEW.md`, `SINGLE_TRANSIT_REVIEW.md` (Abschnitt 7),
  `dashboard/data/hz-deep-search/pixel_centroid_review.json`, `dashboard/data/hz-deep-search/pixel/` (11 Abbildungen),
  Tests in `main/tests/test_hz_deep_search.py`.
- **Commit:** `HZ Deep Search: pixel and centroid review of the five single-transit candidates`.

## 2026-12-14 · Lückenfilter in der Einzeltransit-Neubewertung

- **Ziel:** Ereignisse an kurzen Datenlücken künftig automatisch kennzeichnen und von der Bewertung ausschließen.
- **Befund:** Der bestehende Test `NEAR_DATA_GAP` prüft nur Segmentgrenzen. Segmente werden aber erst bei Lücken
  über 2 Tagen getrennt, daher fielen die 4–7-h-Lücken der Momentum-Dumps durch.
- **Änderung:** Neues Kennzeichen `NEAR_SHORT_GAP` in `single_transit_review.py`. Es greift bei einer Lücke ≥ 1 h
  innerhalb von Dauer/2 + 0,3 d um die Ereignismitte (Parameter `gap_min_hours`, `gap_margin_days`).
  Gekennzeichnete Ereignisse zählen nicht mehr als „sauber“. Das gilt auch in den Kontroll-Lichtkurven, die
  Schwelle je Stern bleibt also fair.
- **Exakte Neuauszählung:** Sie braucht einen neuen Lauf von `single_transit_review.py` mit der lokalen Datenbank
  und den Lichtkurven (nur auf dem Projektrechner verfügbar):
  `python3 special/hz_deep_search/single_transit_review.py --controls 40`.
- **Näherungsweise Neuauszählung (in Arbeit):** `gap_recount.py` wendet dieselbe Regel auf die gespeicherten
  Ergebnisse an. Die Lücken je Sektor stammen aus einer SPOC-2-min-Lichtkurve; sie gelten für das ganze
  Raumfahrzeug. Einschränkungen: Schwellen unverändert, nur die 5 gespeicherten Ereignisse je Stern.
  Ausgabe: `gap_recount.json`, `tess_gaps.json`.
- **Tests:** `ShortGapFilterTest` (Lücke neben Ereignis erkannt, einzelne fehlende Aufnahmen keine Lücke, Regel im
  Auszählskript identisch mit der im Review).
- **Commit:** `Single-transit review: flag events next to short data gaps (momentum dumps); approximate recount script`.
- **Ergebnis:** siehe nächster Eintrag.

## 2026-12-15 · Näherungsweise Neuauszählung mit Lückenfilter

- **Ziel:** Abschätzen, wie sich der Lückenfilter auf die Klassen der 471 HZ-Kandidaten auswirkt, ohne die lokale
  Datenbank.
- **Vorgehen:** `gap_recount.py` erstellt eine Lückentabelle aus je einer SPOC-2-min-Lichtkurve pro Sektor
  (109 Sektoren, 300 Lücken ≥ 1 h; Median 5,2 h). Die Regel ist dieselbe wie `NEAR_SHORT_GAP`; sie wird auf die
  1922 gespeicherten Ereignisse angewendet.
- **Infrastruktur:** Die MAST-Abfragen waren zu langsam (~1 min/Sektor, häufige Verbindungsabbrüche). Auf Wunsch
  wurde `archive.stsci.edu` für die Umgebung freigeschaltet (Download-Listen je Sektor). Danach dauerte der Lauf
  5 Minuten.
- **Kontrolle der Anreicherung:** Ein zufälliger Zeitpunkt in den Daten liegt zu 12 % an einer Lücke. Bei den
  Ereignissen sind es 29 % (SNR < 5), 44 % (5–7), 56 % (7–10) und 55 % (≥ 10). Je stärker das Signal, desto öfter
  liegt es an einer Lücke; die stärksten Signale sind überwiegend Lückenartefakte. Der Filter ist damit begründet.
  Er kostet aber auch etwa 12 % echter Ereignisse, die zufällig neben einer Lücke liegen.
- **Ergebnis:** 765 von 1922 Ereignissen liegen an Lücken.

  | Klasse | vorher | nachher |
  |---|---|---|
  | PERIODIC_CANDIDATE | 9 | 9 (unverändert, stammt aus der Produktion) |
  | SINGLE_TRANSIT_CANDIDATE | 14 | **5** |
  | LONG_PERIOD_HINT | 105 | **43** |
  | NO_SIGNAL | 73 | 91 |
  | INSUFFICIENT_DATA | 270 | 323 |

  Entfallen sind alle 5 pixelgeprüften Kandidaten sowie 307850255, 31137039, 58542531 und 170105959.
  Übrig bleiben 357527549, 229669447, 422210466, 369266096 und 328010476. Sie liegen alle knapp an ihrer Schwelle
  (SNR 7,0–7,7 bei Schwelle 7,0; 8,33 bei 8,32; 10,8 bei 10,1) und haben 3–5 R⊕, also Sub-Neptune bis
  Neptungröße. Ihre Nachweisgrenzen liegen bei 2,8–5,5 R⊕, und 369266096 hat weitere starke, gehäufte Einbrüche
  (unruhiger Stern). Kein einzelner Kandidat ist überzeugend.
- **Einschränkungen:** Die Schwellen je Stern sind unverändert (Kontroll-Lichtkurven nicht neu gerechnet), es
  zählen nur die 5 gespeicherten Ereignisse je Stern, und Lücken unter 1 h (einzelne Momentum-Dump-Aufnahmen) werden
  nicht erfasst. Die exakte Zahl liefert erst ein neuer lokaler Lauf von `single_transit_review.py`.
- **Dateien:** `gap_recount.py`, `dashboard/data/hz-deep-search/gap_recount.json`,
  `dashboard/data/hz-deep-search/tess_gaps.json`, `SINGLE_TRANSIT_REVIEW.md` (Abschnitt 8).
- **Nächste Schritte (offen):** exakter lokaler Lauf; Pixelprüfung der 5 verbliebenen Kandidaten.

## 2026-12-15 · Stand K-Zwerg-Survey und Lückenprüfung seiner Einzeltransit-Kandidaten

- **Stand Survey (GitHub-Workflow „K-dwarf survey“):** Am 11.12. (Lauf 00:38–04:25 UTC) vollständig
  abgeschlossen. 108 689 Ziele: 104 287 durchsucht, 2 353 ohne TESS-Daten, 2 049 übersprungen (schon in der
  Matrix). Alle Entfernungsbereiche 0–500 Lj komplett. Seitdem laufen nur noch Kontrollläufe mit leerer
  Warteschlange, alle erfolgreich.
- **Ziel der Prüfung:** Klären, ob unter den 2 996 Einzeltransit-Kandidaten des Survey ebenfalls viele
  Lückenartefakte stecken.
- **Vorgehen:** `survey_gap_check.py` wendet die Regel `NEAR_SHORT_GAP` auf das Hauptereignis jedes Kandidaten an,
  bei Duo-Transits auf beide Ereignisse. Die Lücken stammen aus `tess_gaps.json`. Die Zufallsbasis wird je
  Kandidat bestimmt (zufällige Zeitpunkte im selben Sektor, gleiche Dauer). Die Survey-Daten bleiben unverändert.
- **Ergebnis:** Es gibt **keine Häufung an Lücken.** 252 von 2 996 Kandidaten (8,4 %) liegen an einer Lücke, zufällig
  erwartet wären 319,5 (10,7 %). Es sind also signifikant *weniger* als zufällig (p ≈ 5 · 10⁻⁵). Bei starken
  Signalen ist der Mangel am deutlichsten: SNR 10–20 4,4 % statt 10,3 %, SNR ≥ 20 1,8 % statt 10,3 %.
  Einziger leichter Überschuss: konservative HZ mit 73 statt 61 erwarteten (p = 0,07, nicht signifikant).
- **Erklärung:** Die produktive Einzeltransit-Suche (`main/single_transit_search.py`, `near_gap`) kennzeichnet
  Ereignisse schon heute als `NEAR_DATA_GAP`, wenn eine Lücke > 2,4 h innerhalb von zwei Transitdauern liegt. Das
  ist strenger als unsere neue Regel. Die Lückenartefakte betrafen nur die eigene Suche der HZ-Deep-Search-Ebene
  (`single_transit_review.py`). Sie hatte die Ereignisse mit dem Box-Filter selbst gesucht und Lücken nur an
  Segmentgrenzen (> 2 d) geprüft. Passend dazu hatte die Produktion die 5 pixelgeprüften Sterne bereits als
  SYSTEMATICS_ONLY (3) bzw. NO_EVENT (2) geführt.
- **Folgerung:** Für den Survey ist kein Lückenfilter nötig. Er würde nur ~8 % der Kandidaten zufällig entfernen.
  600 Kandidaten in HZ-Klassen liegen nicht an Lücken (Liste `hzRemaining` in der JSON-Datei).
  Offener Vorschlag: `single_transit_review.py` sollte die produktive `near_gap`-Prüfung direkt übernehmen,
  statt eine eigene zu pflegen.
- **Dateien:** `survey_gap_check.py`, `dashboard/data/hz-deep-search/survey_gap_check.json`.

## 2026-12-15 · Produktive Lückenprüfung übernommen

- **Ziel:** Eine einzige Lückenregel für Produktion und HZ Deep Search, statt einer eigenen Regel.
- **Änderung:** `single_transit_review.py` importiert jetzt `near_gap` aus `main/single_transit_search.py`.
  Die Regel: eine Lücke > 0,1 d innerhalb von 2 × Dauer + 0,1 d um die Ereignismitte, oder Daten, die in diesem
  Fenster beginnen bzw. enden. Das Kennzeichen heißt wie in der Produktion `NEAR_DATA_GAP` und umfasst weiterhin
  die Segmentgrenzen. Die eigene Regel `NEAR_SHORT_GAP` und ihre Parameter (`gap_min_hours`, `gap_margin_days`)
  sind entfernt. `gap_recount.py` und `survey_gap_check.py` werten dieselbe Regel auf der Lückentabelle aus.
- **Tests:** `ProductionGapRuleTest`. Das Review nutzt nachweislich die produktive Funktion, und die Tabellenregel
  stimmt an 200 simulierten Lichtkurven mit der produktiven Funktion überein (Abweichung höchstens innerhalb einer
  Aufnahme an der 0,1-d-Grenze).
- **Neu gerechnet, HZ-Review (näherungsweise):** 813 von 1 922 Ereignissen liegen an Lücken. Zufällig wären es
  13 %; bei den Ereignissen sind es 29 % (SNR < 5), 50 % (5–7), 61 % (7–10) und 59 % (≥ 10).

  | Klasse | vorher | eigene Regel | produktive Regel |
  |---|---|---|---|
  | SINGLE_TRANSIT_CANDIDATE | 14 | 5 | **4** |
  | LONG_PERIOD_HINT | 105 | 43 | **41** |
  | NO_SIGNAL | 73 | 91 | 91 |
  | INSUFFICIENT_DATA | 270 | 323 | 326 |
  | PERIODIC_CANDIDATE | 9 | 9 | 9 |

  Verbleibend: 357527549, 229669447, 369266096 und 328010476. TIC 422210466 entfällt mit der breiteren
  produktiven Regel.
- **Neu gerechnet, Survey:** 195 von 2 996 Kandidaten (6,5 %) liegen an Lücken, zufällig erwartet wären 286,6
  (9,6 %). Bei starken Signalen sind es deutlich weniger (SNR ≥ 10: 2–3 % statt 9–10 %). In der konservativen HZ
  stehen 56 Kandidaten an Lücken bei 55 erwarteten; der frühere leichte Überschuss ist verschwunden. Der
  Restanteil an Lücken entsteht, weil die Tabelle aus 2-min-Daten stammt und die Suche mit den eigenen
  Lichtkurven jedes Sterns läuft.
- **Folgerung:** Produktion und HZ Deep Search prüfen Lücken jetzt gleich. Die exakten Zahlen des HZ-Review liefert
  ein lokaler Lauf: `python3 special/hz_deep_search/single_transit_review.py --controls 40`.

## 2026-12-15 · Exakter lokaler Lauf der Einzeltransit-Neubewertung (produktive Lückenregel)

- **Ziel:** Die Näherung aus `gap_recount.py` durch einen vollständigen Lauf mit Datenbank und Lichtkurven ersetzen.
- **Vorgehen:** Auf dem Mac, Branch `hz-review-rerun` (Stand `main` = `a76efd4`):
  `/Users/koni/miniforge3/envs/tess/bin/python special/hz_deep_search/single_transit_review.py --controls 40`
  (6 Worker, etwa 10 min). Die Lückenprüfung nutzt `single_transit_search.near_gap` (Kennzeichen `NEAR_DATA_GAP`),
  auch in den Kontroll-Lichtkurven. Die Schwellen je Stern sind also neu gerechnet, und die Ereignissuche lief
  komplett neu.
- **Reproduzierbarkeit:** Ein früherer lokaler Lauf mit demselben Code (15.12., 00:26 UTC, nicht committet) ergab
  für alle 471 Sterne exakt dieselben Ergebnisse.
- **Ergebnis:**

  | Klasse | vorher (13.12.) | Näherung, produktive Regel | **exakter Lauf** |
  |---|---|---|---|
  | SINGLE_TRANSIT_CANDIDATE | 14 | 4 | **13** |
  | LONG_PERIOD_HINT | 105 | 41 | **43** |
  | NO_SIGNAL | 73 | 91 | **87** |
  | INSUFFICIENT_DATA | 270 | 326 | **319** |
  | PERIODIC_CANDIDATE | 9 | 9 | **9** |

  842 Ereignisse tragen `NEAR_DATA_GAP`. Die Näherung trifft Hinweise, NO_SIGNAL und INSUFFICIENT_DATA gut,
  unterschätzt aber die Einzeltransit-Kandidaten deutlich (4 statt 13).
- **Warum mehr Einzeltransit-Kandidaten als genähert:** Die Kontroll-Lichtkurven enthielten bisher selbst
  Lückenartefakte. Ohne sie sinkt die Schwelle bei 117 Sternen, um bis zu 16 SNR-Einheiten (z. B. TIC 320525700:
  28,9 → 12,7). Dadurch steigen 8 frühere Hinweise auf lange Perioden zu Kandidaten auf: 326210387, 320525700,
  255745149, 353807040, 160160793, 370039529, 312986327 und 237914943. Die Näherung hielt die Schwellen fest und
  konnte diesen Effekt nicht abbilden.
- **Übergänge gegenüber 13.12.:** Von den 14 alten Kandidaten bleiben 5 (357527549, 369266096, 328010476, 31137039,
  170105959). 6 fallen auf INSUFFICIENT_DATA, 2 auf NO_SIGNAL und 1 auf LONG_PERIOD_HINT; darunter sind alle
  5 pixelgeprüften. TIC 229669447 aus der Näherung ist im exakten Lauf kein Kandidat. Dafür bleiben 31137039 und
  170105959, die die Näherung (2-min-Lückentabelle statt eigener Lichtkurve) aussortiert hatte.
- **Auffälligkeit, gemeinsame Zeitpunkte:** 4 der 13 Kandidaten haben ihr entscheidendes Ereignis zu nur zwei
  Zeitpunkten:
  - BTJD ≈ 2955,5 (Sektor 60): 353807040 und 326210387, dazu 3 weitere Sterne mit gekennzeichneten Ereignissen.
    Das liegt 0,4–0,6 d nach dem Ende der 121-h-Lücke in der Sektormitte.
  - BTJD ≈ 2581,2 (Sektor 47): 160160793 und 312986327. Das liegt 1,4 d nach einer 24-h-Lücke.

  Gleichzeitige Einbrüche bei verschiedenen Sternen sprechen für eine Systematik des Raumfahrzeugs (Rampe nach
  dem Wiedereinsetzen der Daten) und gegen Planeten. `near_gap` erfasst sie nicht, weil ihr Fenster nur
  2 × Dauer + 0,1 d umfasst.
- **Einschätzung:** Die 13 Kandidaten liegen überwiegend knapp über ihrer Schwelle (7 mit Schwelle 7,0 und SNR
  7,0–9,8). Sie haben 2,6–5,2 R⊕ und Nachweisgrenzen von 2,0–3,9 R⊕. Ausnahme ist TIC 320525700 mit SNR 25,6 bei
  Schwelle 12,7 und 4,9 R⊕. Kein Kandidat ist bestätigt.
- **Dateien:** `dashboard/data/hz-deep-search/single_transit_review.json` (neu erzeugt).
- **Commit:** `HZ review: exact local rerun with production gap rule (13 single-transit candidates)`.
- **Nächste Schritte (offen):** Prüfung auf gleichzeitige Einbrüche bei mehreren Sternen (Ereigniszeiten über alle
  Sterne eines Sektors); Pixelprüfung der verbleibenden Kandidaten, zuerst TIC 320525700.

## 2026-12-15 · Projekt-Workflow als Whiteboard und Bestandsstatistik

- **Ziel:** Das gesamte Projekt als Workflow-Diagramm darstellen; Statistik, was das Dashboard zeigt.
- **Ergebnis Diagramm:** Whiteboard „Kwarves – Projekt-Workflow“ (claude.ai-Artefakt, privat): Datenquellen →
  K-Zwerg-Survey (GitHub Actions) → lokale Pipeline (Mac) → Prüfung & Veröffentlichung; darunter die HZ Deep Search
  mit den exakten Zahlen des lokalen Laufs (13 Einzeltransits, 43 Hinweise, 842 Ereignisse an Lücken).
- **Ergebnis Statistik (Stand `main`, `candidates-summary.json` vom 11.12., `survey-detections.json` vom 14.12.):**
  - Survey: 108.689 K-Zwerge; 104.287 durchsucht, 2.353 ohne Daten, 2.049 bereits bekannt übersprungen.
    4.594 Detektionen (2.996 Einzeltransit-Kandidaten, 1.020 Review, 578 Kandidaten), rund 99.700 durchsuchte
    Sterne ohne Detektion. **Korrektur:** `survey-detections.json` wird veröffentlicht, aber von keiner
    Dashboard-Seite gelesen; Survey-Funde erscheinen erst nach `main/import_survey_candidates.py --apply` (Mac)
    in der Kandidatenmatrix.
  - Kandidatenmatrix: 5.626 Sterne (3.198 NEEDS_MORE_DATA, 2.373 SPC_ART, 47 FP, 8 bestätigt), 0 grün;
    483 in einer HZ (292 konservativ, 179 optimistisch innen, 12 außen).
- **Dateien:** nur dieses Protokoll. **Commit:** `Work log: workflow whiteboard and dashboard statistics`.

## 2026-12-15 · Workflow-Whiteboard: alle Skripte, Datenbanken und Dashboard-Anzeige

- **Ziel:** Gesamtüberblick über das Projekt: jedes Python-Skript mit Aufgabe und Grund, alle Datenspeicher und
  was das Dashboard zeigt.
- **Vorgehen:** Alle 107 Python-Skripte im Repo (ohne Tests) mit ihren Docstrings erfasst und 9 Arbeitsbereichen
  zugeordnet: Datenquellen und TESS-Beobachtung (8), K-Zwerg-Survey (12), frühere Suche und Level-System (19),
  Neubewertung und Entscheidung (17), Physik und Sternparameter (10), Archiv-Zusatzprüfungen (12),
  HZ-Follow-up und HZ Deep Search (14), Dashboard-Bau (7), Ordner und Plots (8). Dazu Tabellen für
  Datenbanken und Speicher (`planet_hunter.db` mit Tabellen, `survey.db`, Branches, JSON-Dateien), GitHub-Actions-
  Workflows und die Bereiche der Dashboard-Seite mit ihren Quellen.
- **Ergebnis:** Whiteboard „Kwarves – Projekt-Workflow“ neu aufgebaut (12 Bereiche mit Pfeilen für den Datenfluss).
- **Auffälligkeiten:** `build_dashboard_data.py` in der Repo-Wurzel ist vermutlich eine veraltete Kopie von
  `dashboard/build_dashboard_data.py` (nicht geprüft). `survey-detections.json` hat keine Dashboard-Seite.
- **Dateien:** nur dieses Protokoll.

## 2026-12-15 · Survey-Einzeltransits laufen über dieselbe Matrix wie alle Kandidaten

- **Ziel (Vorgabe Koni):** Alle 4.594 Survey-Funde sollen wie jeder andere Stern durch Neubewertung, Matrix,
  Evidenzpunkte und Freigabeprüfung laufen und dann im Dashboard stehen. Keine Ausnahmen, keine Sonderklasse.
- **Befund:** `main/import_survey_candidates.py` übernahm nur periodische Signale (1.348). Einzel-, Duo- und
  Multi-Transits (2.966) blieben draußen, weil die Neubewertung (`reassess_v3` → `photometry_v3.assess`) eine
  Periode als Hypothese braucht.
- **Änderung (nur im Import, Bewertung unverändert):** Einzeltransits bekommen die Periode, die die
  Einzeltransit-Analyse des Survey als mit den Daten verträglich ausweist (`single_transit_period`):
  - Einzeltransit: die erlaubte Periode, die der Erwartung aus der Transitdauer am nächsten liegt,
  - Duo/Multi: der Alias, der dieser Erwartung am nächsten liegt,
  - Ereignisse ohne gemeinsame Periode (232): die Periode aus der Transitdauer.
  Danach läuft alles unverändert: gleiche Messung, gleiche Punkte, gleiche Matrixregeln, gleiche QC. Notizen
  `SURVEY_SINGLE_TRANSIT` / `SURVEY_FLAG_PERIOD_HYPOTHESIS` halten fest, dass die Periode eine Hypothese ist.
  Test mit synthetischer Lichtkurve: ein Einzelereignis ergibt mit der gemeinsamen Bewertung
  `SIGNAL_NOT_ESTABLISHED`, also nach der gemeinsamen Matrixregel NEEDS_MORE_DATA (violett).
- **Auswahl auf den echten Survey-Daten:** 4.305 Funde werden übernommen (331 Kandidaten, 1.017 Review,
  2.647 Einzel-, 177 Duo-, 133 Multi-Transits). 289 bleiben nach derselben Regel wie bisher draußen, weil sie
  schon in Katalogen stehen (136 Planeten, 115 TOIs, 38 bekannte Fehlalarme).
- **Grenze:** Nur 2.885 der 4.305 haben SPOC- oder TESS-SPOC-Lichtkurven. Die Neubewertung liest nur diese;
  1.420 Sterne (nur QLP) überspringt der Import nach der bestehenden Regel (`NO_SPOC_KNOWN`, Neuprüfung nach
  30 Tagen). Das betrifft periodische Funde genauso (nur 312 der 1.348 haben SPOC/TESS-SPOC).
- **Tests:** `main/tests/test_import_survey_candidates.py` um 3 Tests erweitert (Periodenhypothese Einzel/Duo,
  Auswahl und Datenbankzeile wie bei periodischen Signalen); 124 Survey-/Kandidatentests bestehen.
- **Ausführen (Mac):** Import, dann `main/run_project_reassessment.py`, dann `dashboard/auto_update_and_publish.py`.
- **Dateien:** `main/import_survey_candidates.py`, `main/tests/test_import_survey_candidates.py`.

## 2026-12-15 · QLP-Lichtkurven in der Neubewertung

- **Ziel (Vorgabe Koni):** Auch die Survey-Funde, die nur QLP-Lichtkurven haben (1.420 von 4.305), laufen durch
  die Matrix. Fallen sie wegen anderer Kriterien heraus, ist das in Ordnung.
- **Änderung:** Die Lesefunktionen der Neubewertung (`main/reassess_v3.load_product`) und der
  Einzeltransit-Suche (`main/single_transit_search.load_product`) akzeptieren QLP: dessen systematikbereinigter
  Fluss `SYS_RM_FLUX` nimmt den Platz von PDCSAP ein (wie im Survey), `SAP_FLUX` bleibt der Vergleich. Je Sektor
  haben SPOC und TESS-SPOC Vorrang vor QLP (`product_rank`). `run_project_reassessment.product_tic` erkennt
  QLP-Dateinamen; der Import lädt QLP mit (`PROVIDERS`); die Liste der Sterne ohne Lichtkurven heißt jetzt
  `main/data/survey_import_no_lightcurves.json`, damit die alte Liste QLP-Sterne nicht weiter sperrt.
- **Gleiche Bewertung:** `photometry_v3.py` (Messung, Punkte) ist unverändert, ebenso Matrix und QC. Für alle
  bisherigen Kandidaten ändert sich nichts (SPOC bleibt je Sektor die erste Wahl), eine komplette Neubewertung
  ist nicht nötig. QLP-Fluss ist nicht um Nachbarsternlicht korrigiert; solche Sterne tragen den Hinweis
  `QLP_FLUX_NOT_DILUTION_CORRECTED` (Tiefen können zu flach sein).
- **Tests:** 2 neue Tests (QLP lesen, SPOC-Vorrang je Sektor, QLP-Stern mit der gemeinsamen Bewertung gemessen);
  der Importtest schreibt nicht mehr in die Repo-Datei. Alle Tests in `main/tests`: 217 bestanden, dieselben
  12 Fehlschläge wie vorher (brauchen lokale Datenbank bzw. `dashboard/candidate-details`).
- **Dateien:** `main/reassess_v3.py`, `main/single_transit_search.py`, `main/run_project_reassessment.py`,
  `main/import_survey_candidates.py`, `main/publish_photometry_noise.py`, `main/tests/test_import_survey_candidates.py`.

## 2026-12-15 · Prüfung auf gleichzeitige Einbrüche bei mehreren Sternen

- **Ziel:** Klären, ob die Einbrüche der 13 Einzeltransit-Kandidaten auch bei anderen Sternen zur selben Zeit
  auftreten. Ein echter Transit gehört zu genau einem Stern. Ein gleichzeitiger Einbruch bei mehreren, weit
  auseinanderliegenden Sternen kommt vom Raumfahrzeug.
- **Vorgehen:** `coincidence_check.py` (lokal, mit Datenbank und Lichtkurven, etwa 35 s):
  1. Ereigniskatalog: alle gespeicherten Ereignisse der 471 Sterne, nach Zeit gruppiert (±0,3 d).
  2. Lichtkurven: Für jedes saubere Ereignis (keine Kennzeichen, SNR ≥ 5) der Einzeltransit-Kandidaten und
     Hinweise (99 Zeitpunkte) werden alle anderen 470 Sterne mit Daten zu diesem Zeitpunkt gemessen, mit derselben
     Fenstermessung (`kpcd.LightCurve.measure`) und derselben Dauer. Zum Vergleich dienen je 60
     Kontrollzeitpunkte, um 1–12 d verschoben, im selben Sektor und für alle Sterne gleich.
  3. Urteil nach der Zahl anderer Sterne mit einem starken Einbruch (SNR ≥ 5):
     - **COMMON_MODE:** ≥ 2 Sterne, und das ist seltener als an den Kontrollzeitpunkten (p < 0,05).
     - **SHARED_SEVERAL:** ≥ 2 Sterne, aber an Kontrollzeitpunkten desselben Sektors kommt das ähnlich oft vor.
     - **SHARED_ONE:** genau 1 Stern.
     - **STAR_ONLY:** kein anderer Stern.

     Bei mitbetroffenen Sternen wird der Himmelsabstand aus dem öffentlichen TIC (MAST) berechnet. Liegt er unter
     120″, kommt dieselbe Quelle in Frage (SHARED_NEIGHBOUR).
- **Ereigniskatalog:** Es gibt 332 Gruppen mit ≥ 2 Sternen. Die größten umfassen 31, 30 und 22 Sterne (BTJD 2867,2,
  1791,4 und 3292,2). Ihre Ereignisse tragen fast alle schon `NEAR_DATA_GAP`; der Lückenfilter fängt diese
  Systematiken also bereits ab.
- **Ergebnis für die 13 Kandidaten (entscheidendes Ereignis):**

  | TIC | Urteil | Sektor | Lage | andere Sterne mit SNR ≥ 5 |
  |---|---|---|---|---|
  | 160160793 | COMMON_MODE | 47 | 1,35 d nach 24-h-Lücke | 7 von 96 (bis 13,6σ), p = 0,019 |
  | 312986327 | COMMON_MODE | 47 | 1,47 d nach 24-h-Lücke | 9 von 102 (bis 10,8σ), p = 0,017 |
  | 369266096 | COMMON_MODE | 27 | 5,6 d nach 25-h-Lücke | 5 von 48 (bis 8,5σ), p = 0,018 |
  | 353807040 | SHARED_SEVERAL | 60 | 0,47 d nach 121-h-Lücke | 3 von 118, darunter 312986327 (12,7σ), 326210387 |
  | 326210387 | SHARED_SEVERAL | 60 | 0,58 d nach 121-h-Lücke | 3 von 118, darunter 353807040 (11,8σ), 312986327 |
  | 320525700 | SHARED_SEVERAL | 74 | 0,66 d nach 5,2-h-Lücke | 2 von 123: 356976911 (13,1σ), 160395623 (6,8σ) |
  | 170105959 | SHARED_ONE | 6 | 0,82 d nach 24-h-Lücke | 176870369 (10,4σ); an Kontrollzeitpunkten nie |
  | 328010476 | SHARED_ONE | 70 | 1,1 d nach 5,2-h-Lücke | 56626987 (6,0σ), nur 12 Sterne mit Daten |
  | 357527549 | SHARED_ONE | 80 | 2,3 d nach 5,2-h-Lücke | 68340481 (5,4σ); an 29 % der Kontrollzeitpunkte ähnlich |
  | 255745149 | STAR_ONLY | 2 | 10,4 d nach Lücke | keiner (41 Sterne mit Daten) |
  | 370039529 | STAR_ONLY | 68 | 2,8 d nach Lücke | keiner (30) |
  | 31137039 | STAR_ONLY | 63 | 7,2 d nach Lücke | keiner (35) |
  | 237914943 | STAR_ONLY | 2 | 12,0 d nach Lücke | keiner (35) |

  Alle mitbetroffenen Sterne liegen 5,6° bis 82° entfernt. Ein Nachbarstern als gemeinsame Quelle scheidet damit aus.
- **Hinweise auf lange Perioden (76 Zeitpunkte):** 15 COMMON_MODE, 7 SHARED_SEVERAL, 13 SHARED_ONE, 40 STAR_ONLY,
  1 nicht prüfbar.
- **Bedeutung:**
  - **Systematiken:** Die 6 Kandidaten mit COMMON_MODE bzw. SHARED_SEVERAL (160160793, 312986327, 369266096,
    353807040, 326210387, 320525700) sind sehr wahrscheinlich Systematiken. Bis auf 369266096 liegen sie
    0,5–1,5 d nach dem Wiedereinsetzen der Daten, also außerhalb des Fensters von `near_gap`. Das gilt auch für den
    stärksten Kandidaten TIC 320525700.
  - **Unklar:** Die 3 Fälle mit SHARED_ONE. Am deutlichsten ist 170105959 mit einem 10σ-Einbruch eines weit
    entfernten Sterns zur selben Zeit, an den Kontrollzeitpunkten kam so etwas nie vor.
  - **Nicht widerlegt:** Bei 4 Kandidaten bricht kein anderer Stern ein: 255745149, 370039529, 31137039 und
    237914943. Diese 4 liegen auch weit von Lücken entfernt; außer 255745149 (13,1 bei Schwelle 12,3) liegen sie
    aber nur knapp über der Schwelle 7,0. Bestätigt ist keiner.
- **Einschränkung:** Gemessen werden nur die 471 HZ-Sterne der eigenen Liste, nicht alle Sterne im Feld. Je Sektor
  haben nur 12–123 davon Daten zu einem Zeitpunkt. STAR_ONLY heißt deshalb nur, dass unter diesen Sternen kein
  gleichzeitiger Einbruch zu sehen ist.
- **Folgerung für die Methode:** Rampen nach dem Wiedereinsetzen der Daten (bis etwa 1,5 d) sind eine zweite
  Fehlerquelle neben den Lücken selbst. Ein Gleichzeitigkeitstest über viele Sterne wäre als fester Bestandteil des
  Reviews sinnvoll.
- **Dateien:** `coincidence_check.py`, `dashboard/data/hz-deep-search/coincidence_check.json`, Tests
  `CoincidenceCheckTest` in `main/tests/test_hz_deep_search.py` (alle 23 Tests bestanden).
- **Commit:** `HZ review: coincidence check of single-transit events across stars`.
- **Nächste Schritte (offen):** Pixelprüfung der 4 Kandidaten ohne gleichzeitigen Einbruch (zuerst 255745149) und
  von 170105959; prüfen, ob die Rampen-Ereignisse mit einem Abstandskriterium zum Datenbeginn (z. B. 1,5 d)
  systematisch erfasst werden können.

## 2026-12-15 · Dashboard: Tier-Liste statt Kacheln, Projekteinleitung

- **Ziel (Vorgabe Koni):** Die Kacheln werden komplett neu als Tier-Liste gebaut (Reihen S–D wie bei TierMaker).
  Jede Kachel bekommt eine eigene Top 20, gerankt nur innerhalb der Kachel. Dazu kommt oben im Dashboard eine
  kurze Einleitung: worum es geht, wie es funktioniert, was das Ziel ist.
- **Vorgehen:** Die fünf Kennzahl-Kacheln (Kandidaten, SPC, Recheck, SPC-Vorbereitung, HZ) und die vier eigenen
  Kacheln (Favorit, Beobachten, Eigene Prüfung, Eigene Zweifel) sind jetzt Reiter über einer Tier-Liste
  (`dashboard/src/components/tierList.js`). Jeder Reiter zeigt seine Anzahl, rankt nur seine eigenen Kandidaten
  (`tileTopCandidates` in `logic/candidateScoring.js`: Follow-up-Stärke, Evidenz, HZ, Status, Distanz) und
  verteilt die Top 20 auf feste Stufen: S = starke Nachbeobachtung, SPC/grün oder Evidenz ≥ 70; A = 60–69;
  B = 50–59; C = 40–49; D unter 40. Die Stufen bedeuten in jedem Reiter dasselbe. Ein Klick auf einen Kandidaten
  wählt ihn aus. Die Archivkacheln (bestätigt, Fehlalarm) bleiben unverändert. Die Einleitung steht über dem
  2×2-Raster, in Deutsch, Englisch und Französisch (`staticText.js`, Schlüssel `intro_*`).
- **Ergebnis:** Im Browser geprüft (Build mit Vorschau): Reiterwechsel, Auswahl per Klick und Sprachwechsel der
  Einleitung funktionieren, es gibt keine JS-Fehler. Im Reiter „Kandidaten“ liegen alle 20 in S, weil die besten
  Kandidaten insgesamt Evidenz ≥ 70 haben. Im HZ-Reiter verteilen sie sich auf S, A und B. Die Rangfolge hilft nur
  bei der Reihenfolge der Prüfung und ist kein Beleg. Evidenz, Score, Matrix und Datenbank bleiben unverändert.
- **Dateien:** `dashboard/src/components/tierList.js` (neu), `dashboard/src/components/manualTilesView.js`,
  `dashboard/src/logic/candidateScoring.js`, `dashboard/src/main.js`, `dashboard/src/staticText.js`,
  `dashboard/index.src.html`, `dashboard/src/styles/main.css`, Test `tileTopCandidates` in
  `dashboard/tests/candidateScoring.test.js`. Vitest: 234 bestanden, 3 fehlgeschlagen. Diese 3
  (`pipelineConsistency`, `habitableZone`, hängen an den Daten) schlagen auch ohne die Änderung fehl.
- **Commit:** noch offen.

## 2026-12-15 · Dashboard: kürzere Einleitung, Reiter klarer benannt

- **Ziel (Vorgabe Koni):** Die Einleitung wird kürzer und nennt alle Methoden, nicht nur Transits. Die Reiter oben
  bekommen logischere Namen; „HZ“ bleibt.
- **Vorgehen:** Die Einleitung hat drei kurze Spalten: Projekt, Methoden, Ziel. Methoden: Transits in
  TESS-Lichtkurven (auch Einzeltransits), Sternwackeln aus Gaia- und Hipparcos-Astrometrie, Radialgeschwindigkeiten
  aus öffentlichen Archiven (HARPS, ESPRESSO). Die Reiter stehen jetzt in zwei Gruppen:
  - **„Prüfstand (Pipeline)“**, in der Reihenfolge des Ablaufs: Alle Kandidaten → Nachprüfung nötig → Vor
    Nachbeobachtung → Alle Prüfungen bestanden → in der HZ.
  - **„Eigene Markierung“:** Favoriten, Warten auf neue Daten, In eigener Prüfung, Eher kein Planet.

  Die interne Zuordnung der eigenen Kacheln (IDs in `manual-tiles.json`) bleibt gleich. Übersetzungen gibt es in
  DE, EN und FR.
- **Ergebnis:** Im Browser geprüft, keine JS-Fehler. Vitest wie zuvor: 234 bestanden, 3 fehlgeschlagen, alle drei
  datenabhängig.
- **Dateien:** `dashboard/index.src.html`, `dashboard/src/staticText.js`, `dashboard/src/i18n.js`,
  `dashboard/src/logic/manualTiles.js`, `dashboard/src/styles/main.css`.
- **Commit:** `Dashboard: shorter introduction with all methods, clearer tab names`.

## 2026-12-15 · Dashboard: Tier-Liste kompakter

- **Ziel (Vorgabe Koni):** Die Tier-Liste soll kleiner werden.
- **Vorgehen:** Nur CSS geändert: Reiter, Stufen-Reihen, Stufenbuchstaben und Kandidaten-Karten sind kleiner, mit
  weniger Innenabstand. Inhalt und Logik bleiben gleich.
- **Ergebnis:** Im Browser geprüft: Der HZ-Reiter braucht etwa 470 statt 780 Pixel Höhe, es gibt keine JS-Fehler.
- **Dateien:** `dashboard/src/styles/main.css`.
- **Commit:** `Dashboard: compact tier list`. Nachtrag: In der Einleitung steht jetzt „Unabhängiges Privatprojekt“ (EN „Independent private project“, FR „Projet privé indépendant“), Commit `Dashboard: introduction calls Kwarves an independent private project`.

## 2026-12-15 · Dashboard: Tier-Liste schmaler, nur Top 5

- **Ziel (Vorgabe Koni):** Die Tier-Liste soll schmaler sein und je Reiter nur die Top 5 zeigen.
- **Vorgehen:** `TOP_LIMIT` in `dashboard/src/components/tierList.js` von 20 auf 5 gesetzt. Die Tier-Liste ist
  höchstens 440 px breit (`dashboard/src/styles/main.css`). Die Rangfolge innerhalb der Reiter bleibt gleich.
- **Ergebnis:** Im Browser geprüft: „Top 5 von N“, die Auswahl per Klick funktioniert, keine JS-Fehler.
- **Commit:** `Dashboard: narrower tier list with Top 5 per tab`.

## 2026-12-15 · Dashboard: Hinweis „im Aufbau“

- **Ziel (Vorgabe Koni):** In der Einleitung soll stehen, dass die Seite im Aufbau ist und mit Änderungen zu
  rechnen ist.
- **Vorgehen:** Hinweis unter „Worum es geht“ (`intro_wip` in `dashboard/src/staticText.js`, DE/EN/FR), mit einem
  dezenten orangen Rahmen (`dashboard/src/styles/main.css`).
- **Ergebnis:** Im Browser geprüft, keine JS-Fehler.
- **Commit:** `Dashboard: under-construction notice in the introduction`.

## 2026-12-15 · Drei HZ-Kandidaten der Stufe S als Fehlalarm archiviert

- **Ziel (Vorgabe Koni):** Die drei S-Kandidaten im HZ-Reiter der Tier-Liste sind Fehlalarme und werden
  aussortiert.
- **Vorgehen:** Drei Einträge in `main/data/manual_verdicts.json` (`decidedBy` „Projektprüfung“, 15.12.2026). Die
  Begründungen stammen aus der Lichtkurven-Prüfung vom 10.12. (`dashboard/data/hz-lightcurve-review-2026-12-10.md`):

  | TIC | Periode | Ursache | Befund |
  |---|---|---|---|
  | 229788204 | 93,83 d | ECLIPSING_BINARY_LIKELY | V-förmig, rund 51 ppt tief, gerade/ungerade 4,2σ, Zentroid- oder Hintergrundbefunde |
  | 305466446 | 128,70 d | ECLIPSING_BINARY_LIKELY | Ereignistiefen 31/45/40/7 ppt, gerade/ungerade 61,5σ, weitere tiefe Einbrüche (Periodenalias) |
  | 42096782 | 102,86 d | SIGNAL_NOT_ESTABLISHED | nur ein Ereignis (Sektor 40), wenige Messpunkte, Form nicht aufgelöst, Zentroid- oder Hintergrundbefund |

  Angewandt mit `main/manual_verdicts.py` auf `dashboard/candidates-summary.json`. Die Texte stehen in DE, EN
  und FR in `dashboard/src/logic/pipelineText.js`; „bzw.“ ist vermieden, weil die Übersetzung die Texte an Punkten
  in Sätze trennt.

  Auf dem Daten-Branch `dashboard-data` sind nur die drei Detaildateien veröffentlicht (Commit `2273128434e9`, auf
  dem damaligen Stand des Branchs). Der lokale Ordner `dashboard/candidate-details` weicht in 6.463 Dateien vom
  Stand des letzten `pull` ab. Deshalb wurde `data_branch.py push` nicht verwendet, damit diese Änderungen nicht
  ungeprüft mitgehen.
- **Ergebnis:** Die drei sind COMPLETED_FALSE_POSITIVE mit Evidenz 0 und stehen im Fehlalarm-Archiv (jetzt 50).
  Der HZ-Reiter zählt 468 statt 471; S ist dort leer, A enthält TIC 229608594. Die Messwerte bleiben erhalten.
  Vitest: 234 bestanden, die 3 bekannten datenabhängigen Fehler. Beim Matrixlauf auf dem Mac wendet
  `merge_candidate_analyses` die Entscheidungen auch auf die Datenbank an.
- **Commit:** `Manual verdicts: three HZ S-tier candidates archived as false positives`.

## 2026-12-15 · Fehler beim Veröffentlichen der Fehlalarme behoben

- **Befund:** Nach dem Merge von #59 und #58 schlug die Veröffentlichung fehl. Der Test `pipelineConsistency`
  bemängelte, dass in der Übersicht der drei neuen Fehlalarme `analysisReviewRequired` noch `true` stand, in den
  Detaildateien `false`. Ursache: `main/manual_verdicts.py` setzt das Feld in der Detaildatei, übernahm es aber
  nicht in die Übersicht (`SUMMARY_FIELDS`). Bei den 45 älteren Einträgen fiel das nicht auf, weil der Matrixlauf
  dort schon `false` gesetzt hatte. Lokal war der Test nicht aussagekräftig: Er schlug schon vorher fehl, weil der
  lokale Ordner `dashboard/candidate-details` noch den nie veröffentlichten Lauf vom 11.12. enthielt.
- **Änderung:** `analysisReviewRequired` in `SUMMARY_FIELDS` aufgenommen, Entscheidungen neu angewandt.
- **Ergebnis:** Mit dem veröffentlichten Datenstand (`main` und `dashboard-data`) bestehen alle Dashboard-Tests:
  236 bestanden, keiner fehlgeschlagen. Die bisher „bekannten“ 3 Fehler kamen nur vom alten lokalen Datenstand.
- **Lokaler Datenstand:** Die lokalen Ordner `dashboard/candidate-details` und `dashboard/lightcurves` (Lauf vom
  11.12., nie veröffentlicht) sind nach `/Volumes/Astro/backups/dashboard-data-local-20261211run` gesichert und
  per `data_branch.py pull` auf den veröffentlichten Stand gebracht. Danach wurde die Neubewertung mit den
  Survey-Sternen neu gestartet (`reports/reassessment_v3/20261215_125143`). Der erste Startversuch war an der
  Qualitätsprüfung vor Beginn gescheitert (371 Abweichungen zwischen Übersicht und Detaildateien).
- **Commit:** `Manual verdicts: carry analysisReviewRequired into the summary`.

## 2026-12-16 · Platte voll, `reports` auf „Astro“, Ziel „voll automatisiert“, TIC 42096782

- **Interne Platte voll:** Die neu gestartete Neubewertung (`20261215_125143`) brach ab, als die interne Platte
  voll lief (442 MB frei). Das Projekt belegte dort rund 130 GB: `reports` 52 GB (Laufordner der Neubewertung je
  3–10 GB), `tess_fits` 43 GB, `lightcurves` 14 GB, `database` 10 GB.
- **Änderung:** `reports` nach `/Volumes/Astro/reports` verschoben, am alten Ort ein Symlink. Die interne Platte hat
  wieder 53 GB frei. Danach wurde die Neubewertung neu gestartet (`reports/reassessment_v3/20261216_003227`), jetzt
  mit allen Ausgaben auf „Astro“.
- **Einleitung:** Das Ziel heißt jetzt „… voll automatisiert von neuen Daten bis zur Bewertung“ (DE/EN/FR).
- **Eigene Kacheln:** TIC 42096782 steht jetzt unter „Eher kein Planet“ (`EIGENE_ZWEIFEL`), wie TIC 229788204 und
  305466446. Alle drei bleiben im Fehlalarm-Archiv.
- **Live geprüft:** Der Hinweis „im Aufbau“ ist online, die Fehlalarm-Kachel zählt 50, die drei sind archiviert.
- **Commit:** `Dashboard: goal says fully automated; TIC 42096782 to own doubts`.

## 2026-12-16 · Tier-Liste: nach Evidenz, je Stufe die besten 5

- **Ziel (Vorgabe Koni):** Die Kandidaten werden nur nach Evidenz in die Tier-Liste einsortiert. Alle Kandidaten
  anzuzeigen wäre zu viel; gezeigt werden je Stufe die besten 5.
- **Änderung (`dashboard/src/components/tierList.js`):** Die Stufe ergibt sich nur aus der Evidenz (S ≥ 70, A 60–69,
  B 50–59, C 40–49, D < 40). Die Abkürzung über „starke Nachbeobachtung“, SPC oder grün nach S entfällt. Pro Stufe
  erscheinen die 5 Kandidaten mit der höchsten Evidenz (bei Gleichstand der nähere Stern zuerst). Unter dem
  Buchstaben steht die Anzahl aller Kandidaten der Stufe. Die Evidenz wird mit einer Nachkommastelle gezeigt, damit
  z. B. 49,8 nicht als „50“ in Stufe C erscheint.
- **Ergebnis:** Im Browser geprüft: Reiter „Alle Kandidaten“ S 25, A 675, B 1.292, C 927, D 2.649; HZ-Reiter S 0,
  A 1, B 43, C 89, D 335. Keine JS-Fehler. Build und alle 236 Dashboard-Tests bestehen (mit `main` und
  `dashboard-data`).
- **Commit:** `Dashboard: tier list by evidence only, best 5 per tier`.

## 2026-12-16 · Automatik der Pipeline repariert: Platzhalter, doppelte Survey-Einträge

- **Ausgangslage:** Die Mac-Pipeline (`bin/kwarves_pipeline.sh`, launchd stündlich) übernimmt neue Survey-Funde,
  bewertet neu und veröffentlicht. Seit dem 14.12. war jede Etappe gescheitert: „Astro“ fehlte, die Inventur hing,
  die Platte war voll, `git pull` scheiterte. Survey-Sterne kamen deshalb nie ins Dashboard. Mein manueller
  Neubewertungslauf in der Nacht überschnitt sich mit einer Etappe; deren Aufräumschritt löschte ihn.
- **Fehler 1, Zeitwache:** Seit `reports` auf „Astro“ liegt, findet das von launchd gestartete zsh dort per
  Platzhalter (`reassessment_v3/*/`) nichts, vermutlich wegen der macOS-Freigabe für externe Volumes. Die
  15-Minuten-Wache hielt die Inventur für hängend und beendete einen gesunden Lauf. **Fix** in
  `bin/kwarves_pipeline.sh` (Sicherung `.bak-2026-12-16`): Der Laufordner wird vorher festgelegt und mit
  `--run-dir` übergeben; im Modus „fortsetzen“ sucht Python den neuesten Lauf. Die Etappe um 05:28 lief damit
  durch die Wache.
- **Fehler 2, doppelte Einträge:** Dieselbe Etappe scheiterte in `reassess_v3`: 13 Ziele mit
  `reassessment.json.tmp` fehlt. Ursache: 1.076 Survey-Sterne standen zweimal mit identischer Periode in
  `candidates_v2` (Einträge vom 15.12., 02:36 und später 02:47/04:59/06:19/08:12). Beide Kopien schrieben
  gleichzeitig in denselben Ordner `TIC_<tic>`. Der Import prüfte vorhandene Sterne nur vor den Downloads (bis zu
  einer Stunde), sodass ein zweiter Import (vermutlich parallel von Hand) dieselben Sterne eintragen konnte.
  - **Datenbank bereinigt** (Freigabe Koni): je Stern den ältesten Eintrag behalten, 1.076 Kopien gelöscht. Jetzt
    9.330 Einträge für 9.330 Sterne, `integrity_check` ok. Sicherung vorher:
    `/Volumes/Astro/backups/db/planet_hunter_2026-12-16_vor_duplikat_bereinigung.db`. Manifest und Gaia-Cache
    hatten keine Duplikate. Die Pipeline-Sperre war währenddessen gesetzt.
  - **Import abgesichert:** `import_survey_candidates.py` prüft direkt vor dem Eintragen, in einer gesperrten
    Schreibtransaktion, noch einmal, ob der Stern schon drin ist (`not_yet_present`), und trägt jeden Stern nur
    einmal ein. Test `NoDuplicateRows`; alle 10 Import-Tests bestehen.
- **Merke:** Keine Neubewertung von Hand starten, solange die Automatik läuft; Änderungen am Code nur in separaten
  Arbeitskopien, weil die Pipeline im Repo-Ordner arbeitet.
- **Commit:** `Survey import: re-check present stars inside the write transaction`.

## 2026-12-16 · Einzeltransit-Suche: leere Lichtkurven überspringen

- **Befund:** Die Etappe von 09:20 hing bis etwa 19:20 im Aufräumschritt, weil „Astro“ nicht antwortete; danach lief
  sie weiter. Neubewertung, Matrix und Dashboard-Daten bestanden. Sie brach aber in Stufe 12
  (`single_transit_search.py`) bei Stern 2.392 von 9.512 ab: `IndexError` in `_data_span`, weil eine Lichtkurve
  keine gültigen Messpunkte hatte (vermutlich ein abgebrochener Download).
- **Parallele Import-Schleife:** Eine zweite Claude-Sitzung (`09fbc510…`) ließ seit etwa 19:20 eine Schleife aus
  `import_survey_candidates.py --apply --max 500` laufen, gleichzeitig mit der Etappe. Mit Freigabe von Koni
  beendet. Danach 9.931 Einträge für 9.931 Sterne, `quick_check` ok.
- **Änderung:** `load_products` behandelt eine Lichtkurve ohne Messpunkte wie eine unlesbare: als Fehler vermerkt,
  nicht verwendet. Für alle anderen Sterne ändert sich nichts. Test
  `main/tests/test_single_transit_empty_products.py`.
- **Commit:** `Single-transit search: skip light curves without valid data points`.

## 2026-12-16 bis 18 · Automatik: Datenstand nach Abbrüchen, Zugriff auf „Astro“, Sektorlisten

- **Fehler 3, gemischter Datenstand (16.12., Etappe 23:15):** Die vorige Etappe war erst in Stufe 12 gescheitert und
  hatte `dashboard/candidate-details` und `dashboard/lightcurves` schon neu geschrieben. Beim nächsten Start setzt
  die Pipeline die Übersicht per `git stash` zurück, diese beiden Ordner aber nicht (sie liegen auf dem Daten-Branch,
  nicht in `main`). Die Vorprüfung der Neubewertung fand deshalb 516 Abweichungen und lehnte ab. **Fix** in
  `bin/kwarves_pipeline.sh` (Sicherung `.bak-2026-12-16b`): neuer Schritt „Dashboard-Daten auf veröffentlichten
  Stand“ direkt nach „Code aktualisieren“ (`data_branch.py pull`), nicht im Modus „fortsetzen“. Die Etappe vom
  17.12., 00:36 bestand damit die Vorprüfung.
- **17.12., Etappe 00:36:** Die Neubewertung mit allen Survey-Sternen lief zum ersten Mal komplett durch (alle 19
  Stufen inklusive Qualitätskontrolle; die Einzeltransit-Suche ohne Absturz, Fix aus #64), danach die
  Zusatzanalysen. Die Dashboard-Tests hingen aber 2 h 20 min am Test `persists real Level-5 single-transit data …`,
  der `reports/reassessment_v3/20261130_native/TIC_75878355/events.csv` liest, und meldeten dann „Datei nicht
  gefunden“. Die Datei existiert. Nichts veröffentlicht.
- **Fehler 4, Zugriff auf „Astro“ gesperrt (17.12., 11:12 bis 18.12., 13:50):** Jede stündliche Etappe brach sofort
  mit „Externe Platte Astro nicht angeschlossen“ ab, obwohl „Astro“ eingehängt und aus einer interaktiven Sitzung
  lesbar war. Ursache vermutlich die macOS-Datenschutzfreigabe für externe Volumes: Ein von launchd gestartetes
  Programm braucht sie. Ausgelöst wurde das durch das Verschieben von `reports` nach „Astro“ (16.12.); vorher las die
  Automatik dort nur den Lichtkurven-Speicher. **Fix durch Koni:** Festplattenvollzugriff für `/bin/zsh`
  (Systemeinstellungen → Datenschutz & Sicherheit). Die Etappe vom 18.12., 13:50 kam danach an der Plattenprüfung
  vorbei und arbeitet auf „Astro“ (Ergebnis siehe unten bzw. nächster Eintrag).
- **„Astro“ hing (16.12., 09:20 bis etwa 19:20):** Das Aufräumen eines 16-GB-Laufordners blieb rund 10 h in einem
  nicht unterbrechbaren Zustand hängen (`U`), die Platte antwortete nicht. Danach lief die Etappe von selbst weiter.
  Empfehlung an Koni: Ruhezustand für Festplatten ausschalten, „Astro“ direkt am Mac anschließen.
- **Sektorlisten:** „fehlgeschlagen: 3.172“ beim Nachtragen der TESS-Sektorlisten ist kein Fehler. Das Skript arbeitet
  höchstens 20 min je Etappe (etwa 300 Sterne bei MAST), der Rest folgt in späteren Etappen. Bis dahin zeigen diese
  Survey-Sterne „keine TESS-Sektoren“. Bei diesem Tempo braucht es gut zehn Etappen; offen ist, ob das Zeitlimit
  angehoben oder ein eigener nächtlicher Nachtrag eingerichtet wird.
- **Lehren aus meinen Fehlern:**
  - Keine Neubewertung von Hand starten, ohne zu prüfen, ob die Automatik läuft. Mein manueller Lauf am 16.12.
    wurde von deren Aufräumschritt gelöscht.
  - Vor dem Verschieben von Projektordnern auf „Astro“ prüfen, ob die Automatik dort Zugriff hat.
  - Eine parallele Import-Schleife einer anderen Sitzung (18.12., Freigabe Koni) beendet; Importe übernimmt nur die
    Automatik.
- **Stand Datenbank:** 9.931 Sterne in `candidates_v2`, jeder genau einmal; davon gut 4.300 Survey-Sterne, die mit
  der ersten erfolgreichen Etappe ins Dashboard kommen.

## 2026-12-18 · Admin-Test „Lang & klein“ nach Venner et al. (2026)

- **Ziel (Vorgabe Koni):** Kandidaten mit langer Periode und kleinem Radius nach dem Papier von Venner et al.
  (2026, ApJL 997, L38; HD 137010 b, ein Einzeltransit eines erdgroßen Kandidaten um einen K-Zwerg) bewerten. Die
  Lichtkurve zählt dabei weniger als andere Methoden. Zuerst als Kopie im Admin-Bereich, dann schrittweise prüfen.
- **Ansatz des Papiers:** Ein Einzeltransit lässt sich statistisch nicht validieren. Stattdessen wird jedes
  klassische Fehlalarm-Szenario mit der Methode ausgeschlossen, die das kann: Doppelstern auf dem Stern
  (Radialgeschwindigkeit stabil auf m/s, keine Hipparcos-Gaia-Beschleunigung), Doppelstern im Hintergrund
  (Lichtschwerpunkt, Aufnahmen, U- statt V-Form), Dreifachsystem (Form plus Begleitergrenzen), Systematik.
- **Umsetzung (nur Admin, öffentliche Tier-Liste unverändert):** `dashboard/src/logic/longSmallVetting.js` und
  `dashboard/src/components/adminLongSmall.js`.
  - **Auswahl:** Periode ≥ 50 d oder Einzel-/Doppeltransit, Radius ≤ 2 R⊕ (386 aktive Kandidaten).
  - **Prüfungen mit Gewicht** (✓ ausgeschlossen, ✗ spricht dagegen, ! Zweifel, ? nicht gemessen):
    - Gewicht 3: Radialgeschwindigkeit (DACE-Streuung < 100 m/s ✓, > 1 km/s ✗), Gaia ohne Begleiter,
      Lichtschwerpunkt.
    - Gewicht 2: kein Sekundäreinbruch, gerade/ungerade gleich, U-Form, keine Lücke/Systematik, kein bekannter
      Doppelstern.
    - Gewicht 1: Tiefe konsistent, hell genug für Nachbeobachtung, Lichtkurve stützt das Signal.
  - **Stufen:** Ein ✗ in einer harten Prüfung → D. Sonst nach Punkten: S ≥ 11, A ≥ 9, B ≥ 7, C ≥ 5.
  - **Fehlende Daten** sind „offen“ und kein Minuspunkt.
  - Die Detaildateien werden erst auf Knopfdruck geladen.
- **Befund:** Bei allen 386 sind gerade/ungerade („zu wenig Abdeckung“), Transitform („unklar“) und Lichtschwerpunkt
  („nicht neu berechnet“) nicht bestimmt. Gerade diese drei Prüfungen sind im Papier entscheidend. Radialgeschwindigkeits-Archivdaten gibt
  es nur für 19. Die Rangfolge stützt sich deshalb vor allem auf Gaia, Sekundäreinbruch, Tiefe, Datenlücken und
  Helligkeit. Hart ausgeschlossen werden 150: 124 wegen Systematik/Lücke (davon 7 zusätzlich Gaia-Begleiter), 26 nur
  wegen Gaia-Begleiter (davon einer zusätzlich mit auffälliger RV-Streuung). In S landen 11 Kandidaten (11–12 von 22 Punkten), allerdings fast nur über die weichen Prüfungen (Gaia, kein Sekundäreinbruch, Lücken, bekannte Objekte, Tiefe, Helligkeit); die drei entscheidenden Prüfungen sind auch bei ihnen offen. (Korrigiert am 18.12.: zuerst stand hier fälschlich „kein Kandidat erreicht S“.)
- **Nächste Schritte:** Lichtschwerpunkt (Zentroid) und Form für diese 386 tatsächlich berechnen; Vergleich mit der
  öffentlichen Tier-Liste.
- **Tests:** `dashboard/tests/longSmallVetting.test.js` (5 Tests); alle 241 Dashboard-Tests bestehen.
- **Commit:** `Admin: long & small test view after Venner et al. 2026`.

## 2026-12-18 · Admin-Test „Lang & klein“: Darstellung auf dem iPhone, Korrektur

- **Befund (Screenshot Koni):** Auf dem iPhone lief der Kasten rechts über den Rand (Einleitung, Zeile „In D wegen ✗“).
  Außerdem zeigt die Ansicht 11 Kandidaten in S; im Eintrag oben stand fälschlich, keiner erreiche S (Verteilung des
  Prototyps falsch gelesen). Korrigiert.
- **Änderung:** CSS des Kastens: volle Breite mit `box-sizing`, `min-width: 0` und Umbruch langer Wörter. Die
  Prüfliste ist jetzt eine Liste statt einer Tabelle (Prüfung, Gewicht, darunter das ausgeschlossene Szenario). Auf
  iPhone-Breite (390 px) geprüft: nichts läuft mehr über den Rand.
- **Commit:** `Admin long & small: fit on phones; correct work log`.

## 2026-12-18 · Admin-Test „Lang & klein“: Bewertung nach dem Papier (Szenarien statt Punkte)

- **Ziel (Vorgabe Koni):** Die Bewertung eng nach Venner et al. (2026) umbauen. Vorher wurden Punkte über einzelne
  Prüfungen summiert, und S war erreichbar, obwohl die entscheidenden Prüfungen offen waren. Das Papier vergibt keine
  Punkte: Ein Einzeltransit ist erst ein Planetenkandidat, wenn **alle** klassischen Fehlalarm-Szenarien
  ausgeschlossen sind (Abschnitt 3.3).
- **Neue Logik** (`dashboard/src/logic/longSmallVetting.js`): Pro Szenario gibt es „ausgeschlossen“, „teilweise
  belegt“, „offen“ (nicht gemessen, kein Minuspunkt) oder „widerlegt“.

  | Szenario | ausgeschlossen, wenn (wie im Papier) | teilweise | widerlegt |
  |---|---|---|---|
  | Doppelstern auf dem Stern | RV stabil (≥ 5 Messungen, Streuung < 100 m/s) | Gaia ohne Bahnlösung (RUWE < 1,4), kein Sekundäreinbruch, gerade/ungerade gleich | RV > 1 km/s, Gaia-Bahnlösung oder Doppelstern, Sekundäreinbruch, gerade/ungerade verschieden, bekannter Doppelstern |
  | Doppelstern im Hintergrund | Lichtschwerpunkt bleibt, U-Form **und** Bildgebung/Nachbarhelligkeit (Gl. 3); Letztere fehlt in unseren Daten | Lichtschwerpunkt oder U-Form | Zentroid-Versatz, V-Form |
  | Dreifachsystem | Transitform (Gl. 4), Astrometrie ohne Begleiter und RV | Astrometrie oder RV | V-Form, Gaia-Bahnlösung |
  | Systematik | keine Datenlücke und Periode ≠ Rotation/TESS-Umlauf | eines davon | Einzeltransit nur Systematik bzw. an Lücke, Periode passt zu Rotation/Umlauf |

  Ein erhöhter RUWE ohne Bahnlösung gilt nur als Zweifel, nicht als Widerlegung. Unter „fehlt“ stehen nur die
  Messungen, die tatsächlich fehlen.
- **Stufen:** S nur, wenn alle vier Szenarien ausgeschlossen sind (Planetenkandidat im Sinne des Papiers). Sonst
  A ≥ 3, B ≥ 2, C ≥ 1 ausgeschlossene Szenarien, wobei „teilweise“ halb zählt. Ein widerlegtes Szenario ergibt D.
  Tiefe, Helligkeit und Lichtkurvensignal fließen nicht mehr ein.
- **Ergebnis (386 Kandidaten):** S 0, A 0, B 2, C 223, D 161. Pro Szenario:
  - Doppelstern auf dem Stern: 15 ausgeschlossen, 329 teilweise, 41 widerlegt.
  - Hintergrund: 383 offen. Bildgebung und Form fehlen, damit ist S derzeit für niemanden erreichbar.
  - Dreifachsystem: 311 teilweise, 41 widerlegt.
  - Systematik: 121 teilweise, 124 widerlegt.

  Das ist die ehrliche Aussage im Sinne des Papiers: Für Planetenkandidaten fehlen vor allem Bildgebung bzw.
  Nachbarhelligkeiten, die Transitform und RV-Daten.
- **Nächste Schritte:** Gleichung 3 aus Gaia-Nachbarn berechnen, Transitform (tF/tT) und Zentroid aus den
  Originaldaten auf dem Mac, HGCA-Beschleunigung aus dem Brandt-Katalog.
- **Tests:** `dashboard/tests/longSmallVetting.test.js` (6 Tests), alle 242 Dashboard-Tests bestehen; Darstellung
  auf iPhone-Breite geprüft.
- **Commit:** `Admin long & small: judge per false-positive scenario as in Venner et al. 2026`.

## 2026-12-18 · Vertiefte Validierung TIC 407544108 → LIKELY FALSE POSITIVE

- **Ziel (Vorgabe Koni):** Den S-Kandidaten der Admin-Ansicht „Lang & klein“ (P = 175,83 d, 1,21 R⊕, 3 Ereignisse in
  S57/S77/S83) unabhängig aus der Original-TESS-Photometrie prüfen. Keine ExoFOP-Freigabe, keine Änderung der
  öffentlichen Tier-Liste, keine Bestätigung aus lokaler Evidenz; fehlende Daten sind kein Gegenargument.
- **Vorgehen:** Eigenes Skript `special/deep_validation/deep_validate.py` (11 TESS-SPOC-Lichtkurven). Geprüft wurden
  Einzelereignisse, SAP/PDCSAP, Qualitätsflags und Lücken, Lichtschwerpunkt und Hintergrund, Faltung und Trapez,
  gerade/ungerade, Phase 0,5, Rotation und ein Zufallstest der Phase. Dazu kamen die produktive Prüfung `near_gap`,
  ein Vergleich mit anderen Sternen desselben CCD (`common_mode.py`) und Gaia-DR3-Nachbarn bis 120″ (Gl. 3 von
  Venner et al.).
- **Ergebnis: LIKELY FALSE POSITIVE (Systematik an Datenlücken).**
  - Alle drei Einbrüche liegen unmittelbar vor einer Datenlücke; `near_gap` schlägt bei allen an (Basisrate 23 %,
    alle drei zufällig ≈ 1,3 %).
  - Die Dauer t14 = 23,5 h ist für einen Planeten unphysikalisch (maximal ≈ 9,4 h).
  - In S77 widersprechen sich SAP und PDCSAP (178 gegen 418 ppm), und der Hintergrund steigt im Transitfenster um
    35σ.
  - Andere Sterne desselben CCD zeigen zur selben Zeit Einbrüche (bis 47 %).
  - Ausgeschlossen ist dagegen ein Blend durch aufgelöste Gaia-Nachbarn (alle ≥ 11 mag schwächer). Gaia zeigt keinen
    Begleiter (RUWE 0,84). Offen bleiben RV, Sekundäreinbruch (keine Daten bei Phase 0,5) und gerade/ungerade (2,6σ,
    nur ein ungerades Ereignis).
- **Lücke im Verfahren:** Die Einzelereignisse periodischer Kandidaten werden bisher nicht mit `near_gap` geprüft. Die
  Pipeline führte `dataGapRisk = LOW`, und die Admin-Ansicht stufte „Systematik“ deshalb als teilweise belegt ein.
  Vorschlag: `near_gap` auf die Ereignisse periodischer Kandidaten anwenden.
- **Nicht geändert:** Datenbank, Matrix, Evidenz, öffentliche Tier-Liste, eigene Kacheln. Ob der Kandidat nach „Eher
  kein Planet“ oder ins Fehlalarm-Archiv kommt, entscheidet Koni.
- **Dateien:** `special/deep_validation/` (Skripte), `special/deep_validation/TIC_407544108/` (Bericht `BERICHT.md`,
  `report.json`, `common_mode.json`, Abbildungen).
- **Commit:** `Deep validation of TIC 407544108: likely false positive (systematics at data gaps)`.

## 2026-12-18 · Dashboard: Such-Knopf im Menü, Analyse-Knopf repariert

- **Befund (Koni: „bei mir geht kein Suchfenster auf“):** Das Lupen-Symbol im Menü gehörte zum Knopf „Analyse“, der
  zum Analyse-Baum springt. Dieser Bereich ist standardmäßig versteckt (`compact-hidden`), und `scrollToPanel` öffnete
  nur zugeklappte (`is-collapsed`), nicht versteckte Bereiche. Der Knopf tat deshalb auf keinem Gerät etwas. Das
  eigentliche Suchfeld liegt oben in der Kandidatenliste, auf dem iPhone erst nach rund 1.700 px.
- **Änderung:** Neuer Menüknopf „Suche“ (Lupe, DE/EN/FR): Er springt zum Suchfeld und setzt den Cursor hinein.
  „Analyse“ hat jetzt ein eigenes Symbol, und `scrollToPanel` öffnet auch versteckte Bereiche.
- **Geprüft:** iPhone-13-Emulation und Desktop. Der Such-Knopf fokussiert das Feld, die Suche nach einer TIC findet
  den Kandidaten, und „Analyse“ öffnet den Analyse-Baum. Keine JS-Fehler; alle 242 Dashboard-Tests bestehen.
- **Offen:** Die Suche findet nur aktive Kandidaten, nicht die archivierten Fehlalarme und bestätigten Planeten.
- **Commit:** `Dashboard: search button in the nav; analysis button opens its panel`.

## 2026-12-18 · „Eher kein Planet“ und Fehlalarm-Archiv zusammengelegt

- **Ziel (Vorgabe Koni):** Nur noch eine rote Kategorie. Die eigene Kachel „Eher kein Planet“ (`EIGENE_ZWEIFEL`) und
  das Fehlalarm-Archiv werden zusammengelegt; der Grund steht jeweils am Kandidaten.
- **Änderung:**
  - 18 neue Einträge in `main/data/manual_verdicts.json` (`decidedBy` „Projektprüfung“, 18.12.2026):
    - 17 bisherige „Eher kein Planet“-Kandidaten mit der Begründung aus der Lichtkurven-Prüfung vom 10.12.
      („Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP
      stützen einen instrumentellen oder fremden Ursprung.“): TIC 138008469, 149912916, 166012365, 224309126,
      233604931, 279216761, 288162518, 312986327, 320502459, 338433089, 340461602, 366592696, 367820832, 376591561,
      398305344, 441732126, 453514780.
    - TIC 407544108 mit dem Befund der vertieften Validierung (Systematik an Datenlücken).
    - Die übrigen 3 der Kachel (229788204, 305466446, 42096782) waren schon archiviert.
  - Die eigene Kachel `EIGENE_ZWEIFEL` entfällt (`dashboard/src/logic/manualTiles.js`); die 20 Zuordnungen sind aus
    `dashboard/data/manual-tiles.json` entfernt. Es bleiben drei eigene Kacheln: Favoriten, Warten auf neue Daten, In
    eigener Prüfung.
  - Übersetzungen der Begründungen in DE/EN/FR (`dashboard/src/logic/pipelineText.js`).
  - `main/manual_verdicts.py`: Bei der Sofortanwendung fallen archivierte Fehlalarme jetzt auch aus der
    Gaia-Begleiterprüfung (`gaia-companion-run.json` und CSV), die Summen werden neu gezählt. Sonst schlug der
    Konsistenztest an (2 der neuen haben eine Gaia-Bahnlösung). Test `CompanionReviewAfterArchiving`.
- **Geprüft:** Testweise angewandt: 68 Fehlalarme im Archiv, alle 242 Dashboard-Tests und die Python-Tests bestehen.
- **Veröffentlichung:** Die Datenänderungen (Übersicht, Detaildateien, Begleiter-Liste) wende ich erst an, wenn die
  laufende Pipeline-Etappe veröffentlicht hat, damit sie nicht kollidieren. Beim nächsten Matrixlauf übernimmt
  `merge_candidate_analyses` die Einträge ohnehin in die Datenbank.
- **Commit:** `Merge own doubts into the false-positive archive (18 verdicts with reasons)`.

## 2026-12-18 · Pipeline: Ereignisse periodischer Signale auf Datenlücken prüfen

- **Ziel (Vorgabe Koni):** Lücke im Verfahren schließen, die TIC 407544108 sichtbar gemacht hat. Die Einzelereignisse
  periodischer Kandidaten wurden nie mit `near_gap` geprüft (`dataGapRisk` bewertet nur die Faltung).
- **Änderung:**
  - `main/single_transit_search.py`: neue Funktion `periodic_event_gaps`. Für jede Epoche des periodischen Signals mit
    Daten im Transitfenster (≥ 5 Punkte) prüft sie mit der produktiven `near_gap`, ob das Ereignis an einer Lücke
    liegt. Ergebnis `periodicEventGaps` (`coveredEvents`, `nearGapEvents`, Ereignisliste) im Datensatz der
    Einzeltransit-Suche.
  - Unveränderte Sterne werden nicht neu durchsucht; das Ergebnis wird für sie einmal pro Signal nachgerechnet (nur
    Lichtkurven laden). Die nächste Etappe dauert in Stufe 12 deshalb einmalig länger.
  - `main/publish_single_transits.py`: `periodicEventGaps` (Anzahl abgedeckt/an Lücke) in Übersicht und Detail.
  - Admin-Ansicht „Lang & klein“: Liegen alle Ereignisse an Lücken, ist das Szenario Systematik widerlegt; bei
    mindestens der Hälfte gilt es als Zweifel, sonst als bestanden.
  - Keine Evidenzpunkte, keine Änderung der Matrix.
- **Geprüft an echten Daten:**

  | TIC | Ereignisse an einer Lücke |
  |---|---|
  | 407544108 | 3 von 3 |
  | 460172517 (P = 1,3 d) | 3 von 67 |
  | 229608594 (HZ, Stufe A) | 2 von 4 |

  Tests: `main/tests/test_periodic_event_gaps.py` (3) und 2 neue Fälle in
  `dashboard/tests/longSmallVetting.test.js`; alle 244 Dashboard-Tests bestehen.
- **Commit:** `Single-transit search: check events of the periodic signal for data gaps`.

## 2026-12-18 · Dashboard: Tier-Reiter filtern die Kandidatenliste mit

- **Befund (Koni: „TIC 460172517, ZU_HEISS, P 1,26 d – warum in der HZ gelistet?“):** Der Stern ist laut Daten nicht in
  der HZ (`hz` ZU_HEISS, 317 S⊕, ≈ 1.075 K) und stand auch nicht in der HZ-Tier-Liste. Der Reiter „in der HZ“ filterte
  aber nur die Tier-Liste. Die Kandidatenliste darunter zeigte weiter alle, mit TIC 460172517 (E 84) ganz oben.
- **Änderung (`dashboard/src/main.js`):** Ein Kennzahl-Reiter setzt den passenden Listenfilter (Alle → alle, Alle
  Prüfungen bestanden → grün, Nachprüfung nötig → Recheck, Vor Nachbeobachtung → SPC-Vorbereitung, in der HZ → HZ).
  Umgekehrt wählt ein Listenfilter den passenden Reiter. Eigene Reiter setzen die Liste auf „alle“ und bleiben aktiv.
- **Geprüft:** iPhone-Emulation; mit HZ-Reiter oder HZ-Filter ist TIC 460172517 nicht mehr in der Liste. Keine
  JS-Fehler, alle 244 Dashboard-Tests bestehen.
- **Commit:** `Dashboard: tier tabs filter the candidate list and vice versa`.

## 2026-12-18 · Pipeline-Tests: „Timeout calling onTaskUpdate“ behoben

- **Befund:** Die Etappe vom 18.12., 13:50 lief erstmals mit allen Survey-Sternen (9.931) bis zu den Dashboard-Tests
  durch. Alle 237 Tests bestanden, der Lauf endete trotzdem mit Fehler: `Error: [vitest-worker]: Timeout calling
  "onTaskUpdate"`. Nichts wurde veröffentlicht.
- **Ursache:** Die Konsistenztests lesen alle Detaildateien synchron. Zwischen den Tests einer Datei gibt Vitest nur
  Mikrotasks frei, sodass der Worker seine eigenen RPC-Antworten für die ganze Datei nicht verarbeiten kann. Dauert
  das länger als 60 s (birpc-Standard, nicht einstellbar), schlägt der Timer an. Mit knapp 10.000 Sternen und Last auf
  dem Mac brauchte `pipelineConsistency.test.js` in der Pipeline etwa 100 s.
- **Nachweis:** Ein Probetest mit 3 × 25 s synchroner Rechenzeit erzeugt ohne Fix genau diesen Fehler (3 Tests
  bestanden, 1 Error) und läuft mit Fix sauber. Mit den lokalen Pipeline-Daten trat der Fehler auf diesem Rechner
  ohne Last nicht auf (74 s).
- **Änderung:** `dashboard/tests/setup.js` gibt nach jedem Test eine Makrotask-Runde frei
  (`afterEach(() => new Promise((r) => setImmediate(r)))`). Alle 244 Tests bestehen, auch mit den 9.931 Sternen.
- **Commit:** `Tests: yield to the event loop after each test (vitest RPC timeout)`.

## 2026-12-18 · Dashboard: Darstellung auf großen Monitoren

- **Befund (Koni, Foto vom Ultrawide-Monitor):** Die Tier-Liste war auf 440 px begrenzt und ließ in der breiten Spalte
  viel Leerraum; die Reiter brachen in drei Zeilen um; die Einleitung lief über die ganze Breite (2.300 px).
- **Änderung (`dashboard/src/styles/main.css`, nur ab 1.200 px Breite):** Die Tier-Liste füllt ihre Spalte, die Reiter
  stehen je Gruppe in einer Zeile, jede Stufe zeigt ihre 5 Kandidaten in einer Zeile. Die Einleitung ist auf eine
  lesbare Zeilenlänge begrenzt. Handy und kleinere Fenster unverändert (iPhone-Breite geprüft, kein Überlauf).
- **Commit:** `Dashboard: tier list and intro on large screens`.

## 2026-12-18/19 · Erste Veröffentlichung mit allen Survey-Sternen

- **Fortsetzung repariert:** Eine Fortsetzung (`kwarves_pipeline.sh fortsetzen`, gestartet 21:01 von außerhalb dieser
  Sitzung) brach ab mit „refusing to publish with 4629 failed TICs“. Ursache: Der Schritt „Code aktualisieren“ legt
  per `git stash` die Reste des letzten Laufs beiseite – im Modus „fortsetzen“ sind das aber genau die Ergebnisse, mit
  denen weitergearbeitet wird (Übersicht und Lichtkurvenliste fielen auf 5.626 Sterne zurück). **Fix** in
  `bin/kwarves_pipeline.sh` (Sicherung `.bak-2026-12-18`): Im Modus „fortsetzen“ werden die beiseitegelegten Dateien
  nach dem `git pull` wiederhergestellt (`git stash pop`). Die Ergebnisse des Laufs von 13:50 aus dem Stash
  zurückgeholt (Konflikt in `survey-detections.json`: neuere Version von `main` genommen), Sperre bis zum Neustart
  gehalten, Fortsetzung um 22:42 neu gestartet.
- **Ergebnis der Fortsetzung:** Zusatzanalysen fertig 23:35, alle Dashboard-Tests bestanden (105 s, ohne den
  Timeout aus #73), Daten-Branch veröffentlicht (19.313 Dateien). Der Push nach `main` scheiterte an einem Konflikt
  in `dashboard/survey-detections.json`: Der Survey-Workflow hatte zwischendurch einen neueren Stand nach `main`
  geschrieben.
- **Von Hand abgeschlossen (Sperre gesetzt):** Commit auf `origin/main` umgesetzt, bei `survey-detections.json` die
  Version der Pipeline behalten (gehört zu den 9.931 Datensätzen); alle 245 Dashboard-Tests mit diesem Stand
  bestanden (`npm test`; `npx vitest run` allein reicht bei 9.931 Sternen wegen 4 GB Node-Speicher nicht); nach
  `main` gepusht, `logs/survey_etappe_stand.txt` auf den verarbeiteten Survey-Stand `9a62f9a7` gesetzt, Sperre frei.
- **Live (19.12., 00:00):** 9.931 Sterne (vorher 5.626), 9.855 aktive Kandidaten, 1.036 in der HZ (vorher 468),
  34 mit Evidenz ≥ 70 (vorher 25), 68 Fehlalarme (vorher 50, darunter TIC 407544108), 8 bestätigte Planeten.
- **Offen:**
  - `dashboard/candidates-summary.json` ist 67,6 MB groß; GitHub warnt ab 50 MB und lehnt ab 100 MB ab. Bei
    weiterem Wachstum aufteilen oder auf den Daten-Branch verlegen.
  - Konflikte an `survey-detections.json` können wieder auftreten, wenn der Survey-Workflow während einer Etappe
    veröffentlicht; die Pipeline könnte diese Datei beim Rebase automatisch in ihrer eigenen Version behalten.
  - Die nächste Etappe verarbeitet den neueren Survey-Stand von `main`.

## 2026-12-19 · TIC 276915851: exzentrischer Bedeckungsdoppelstern, archiviert

- **Ziel (Vorgabe Koni):** Prüfen, ob „Signal in Prüfung“ für TIC 276915851 (P = 91,09 d, OPT_HZ_INNEN, 401,84 ly)
  gerechtfertigt ist oder ob ein Artefakt bzw. Alias vorliegt. Nur lesen und rechnen.
- **Vorgehen:** `special/deep_validation/validate_276915851.py` auf allen 12 lokalen QLP-Sektoren: Tiefe aus der
  Faltung und je Transit mit χ², Rp, Sternradius aus TIC und Gaia DR3 (FLAME, GSP-Phot, Stefan-Boltzmann), O−C,
  Form und Jackknife, Lücken/Rand/Flags, Aliasse P/3–3P, TESS-Artefakt, gerade/ungerade, Phase 0,5, Rotation,
  Centroid (SAP_X/Y). Zusätzlich die Ereignisse der Einzeltransit-Suche nachgerechnet.
- **Ergebnis: LIKELY FALSE POSITIVE, exzentrischer Bedeckungsdoppelstern.**
  - Hauptbedeckung 18,0 %, Rp ≈ 2,8–3,0 R_J.
  - Sekundäreinbruch bei Phase 0,798 in allen vier Epochen (3,6–3,8 %, 27–46σ).
  - Gaia DR3: Zweikörper-Bahnlösung (NSS), RUWE 2,85.
  - Ephemeride stabil (O−C ≤ 1,4 min), kein Alias bei P/2 oder P/3, kein TESS-Artefakt.
  - P und 2P sind nicht unterscheidbar (nur gerade Epochen beobachtet).
- **Archiviert:** Eintrag in `main/data/manual_verdicts.json` (Ursache `ECCENTRIC_ECLIPSING_BINARY`), Begründung
  DE/EN/FR in `dashboard/src/logic/pipelineText.js`. Testweise angewandt: alle 245 Dashboard-Tests bestehen.
  Veröffentlicht wird nach der laufenden Etappe (seit 19.12., 22:42), deren Neubewertung den Eintrag noch nicht
  kennt.
- **Hinweis für die Pipeline:** Für diesen Stern las sie nur 8 der 12 lokal vorhandenen QLP-Sektoren; der Transit in
  S16 fehlte ihr.
- **Dateien:** `special/deep_validation/validate_276915851.py`, `special/deep_validation/TIC_276915851/`
  (`BERICHT.md`, `report.json`, `events.png`).
- **Commit:** `TIC 276915851: eccentric eclipsing binary, archived as false positive`.

## 2026-12-19 · Ältere QLP-Sektoren werden nicht mehr verworfen

- **Befund (Prüfung TIC 276915851):** Die Neubewertung las nur 8 der 12 lokal vorhandenen QLP-Sektoren. Das Inventar
  enthielt alle 12; verworfen wurden S15, S16, S41 und S55 mit „Native SPOC columns unavailable“.
  `reassess_v3.native_flux_column` akzeptiert nur `PDCSAP_FLUX` (SPOC/TESS-SPOC) oder `SYS_RM_FLUX` (neueres
  QLP-Format). Ältere QLP-Dateien enthalten nur `SAP_FLUX` und das spline-geglättete `KSPSAP_FLUX`. MAST bietet für
  diese Sektoren keine neueren Versionen an.
- **Ausmaß** (aktuelle Detaildateien): 2.200 Sterne verloren Sektoren, insgesamt 6.363; davon 6.301 aus altem QLP,
  224 Sterne in der HZ. Daneben 62 TARS-Dateien (gleiches Spaltenproblem, bleibt verworfen), 49 eleanor-lite-Dateien
  eines anderen Sterns (zu Recht verworfen), 7 TESS-SPOC-Lesefehler.
- **Änderung (Vorgabe Koni, Option 1):**
  - `main/reassess_v3.py` und `main/single_transit_search.py` lesen ältere QLP-Produkte mit `SAP_FLUX`
    (`is_legacy_qlp`). `KSPSAP_FLUX` bleibt ungenutzt, weil der Spline lange oder tiefe Transits teilweise
    entfernt.
  - Für diese Sektoren gibt es keinen SAP/PDCSAP-Vergleich (kein `sap`-Wert), also keine Punkte, die sich selbst
    bestätigen.
  - Neuer Hinweis `QLP_LEGACY_SAP_ONLY`; die Fehlermeldung ist jetzt klar formuliert.
  - Die Bewertungsregeln (`photometry_v3`) sind unverändert.
- **Geprüft:** Bei TIC 276915851 liest die Neubewertung jetzt alle 12 Sektoren und misst 4 Transits (S16 mit 14 %,
  SNR 26). Der SAP-Vergleich läuft nur für S56/S77/S83. Neue Tests `main/tests/test_qlp_legacy.py` (3); bestehende
  Tests zu Photometrie, Neubewertung, Survey und Einzeltransit-Suche bestehen.
- **Wirksam:** mit der nächsten Neubewertung (jede Etappe bewertet alles neu). Die laufende Etappe vom 19.12., 22:42
  arbeitet noch mit dem alten Stand.
- **Commit:** `Reassessment: read legacy QLP sectors with SAP_FLUX instead of dropping them`.

## 2026-12-19 · TIC 229608594 = TOI-2298.01: geprüft, als Referenz-Kandidat geführt

- **Prüfung (Vorgabe Koni):** Vertiefte Prüfung mit dem neuen allgemeinen Skript `special/deep_validation/deep_check.py`
  (40 SPOC-Sektoren). Ergebnis **SIGNAL PLAUSIBLE**:
  - In allen 4 Epochen mit Daten gibt es einen Transit (S24, S51, S56, S83).
  - P = 146,5778 ± 0,0006 d, Aliasse P/2, P/3 und 2P ausgeschlossen.
  - Dauer passt zu einem fast zentralen Transit um diesen Stern; kein Sekundäreinbruch, kein Unterschied
    gerade/ungerade, kein Gaia-Begleiter.
  - Offen: ein Blend durch Nachbarsterne innerhalb von 1–3 Pixeln (Gleichung 3 schließt sie nicht aus; Centroid
    uneinheitlich).
  - Bericht: `special/deep_validation/TIC_229608594/`.
- **Katalog:** Der Stern ist TOI-2298.01 (PC, seit 2020, Planet Hunters TESS, Einzeltransit). Der NASA-Katalog nennt
  keine Periode, deshalb stand im Dashboard „Bekanntes System; lokales Signal nicht zugeordnet“. Auf ExoFOP steht eine
  Nutzerperiode von 146,5821 ± 0,0013 d (2022-11-18). Unsere Periode ist also eine unabhängige Bestätigung, kein
  eigener Fund. Notiz des TESS-Teams (2026-11-02): „background contamination in s24“. Laut Websuche nennt
  arXiv:2611.03019 ebenfalls 146,578 d (nicht selbst gelesen).
- **Dashboard (Vorgabe Koni):** Koni wollte ihn als Referenz in die Kachel „Bestätigt“ verschieben. Als bestätigten
  Planeten habe ich ihn dort nicht eingetragen (Projektregel: Kandidaten sind keine Bestätigungen). Umgesetzt ist
  stattdessen eine Unterkategorie in derselben Kachel: „Referenz – bekannte Kandidaten, nicht bestätigt“.
  - Daten: `dashboard/data/reference-candidates.json` (Name, Status, Begründung DE/EN/FR, ExoFOP-Link, Bericht).
  - Anzeige: blaue gestrichelte Marke „TOI-Kandidat, nicht bestätigt · E“, Begründung, Klick wählt den Kandidaten aus.
  - Der Kandidat bleibt aktiv mit seiner echten Evidenz (61); Matrix und Datenbank sind unverändert.
- **Geprüft:** alle 244 Dashboard-Tests; Browser: Zählung 1, Auswahl per Klick, keine JS-Fehler.
- **Commit:** `Dashboard: reference sub-category for known candidates; TOI-2298.01 deep check`.

## 2026-12-20 · TOI-2298.01: Pixel- und PRF-Prüfung

- **Ziel (Vorgabe Koni):** Klären, ob der Transit von TIC 229608594 wirklich vom Zielstern kommt oder von einem
  Nachbarstern (Blend), vor allem vom Stern bei 19,6″ (ΔRP 4,79).
- **Vorgehen:**
  - Differenzbilder aus den SPOC-Target-Pixel-Files (`special/deep_validation/pixel_check.py`).
  - PRF-Szenenfit mit den offiziellen TESS-PRF-Modellen von MAST (`special/deep_validation/prf_fit.py`): Grundlage
    sind 107 Gaia-Quellen mit Eigenbewegung; Bildbewegung als eigene Terme.
  - Fehler aus Schein-Epochen ohne Transit.
  - Nur gelesen und gerechnet.
- **Ergebnis:** **offen, eher Zielstern.**
  - Gewichtete Tiefe am Zielstern 1.578 ± 431 ppm (3,7σ), passend zur Lichtkurve (1.975 ± 94 ppm). Anteil des
    Nachbarn 337 ± 374 ppm statt der für einen Blend nötigen ~1.975 ppm.
  - S24 spricht klar für den Zielstern (Δχ² −28,8 bei einer Streuung von 4,2 in den Schein-Epochen).
  - S56 und S83 (beide Kamera 4, CCD 2) neigen leicht zum Nachbarn, aber nur innerhalb des Rauschens der
    Schein-Epochen; S51 ist unentschieden.
  - Der Blend-Verdacht aus dem einfachen Differenzbild ist damit nicht bestätigt, aber auch nicht ausgeschlossen.
  - Entscheiden kann eine bodengebundene Transitbeobachtung, die 19,6″ trennt.
- **Dashboard:** nichts geändert; TOI-2298.01 bleibt Referenz-Kandidat (nicht bestätigt).
- **Dateien:**
  - `special/deep_validation/TIC_229608594/BERICHT.md` (neuer Abschnitt).
  - `pixel_check.*`, `prf_fit.*`, `gaia_pm.csv`, `neighbours.json`.
- **Commit:** `TOI-2298.01: pixel and PRF scene fit`.

## 2026-12-20 · TIC 459928783: PDC-Artefakt, wahrscheinlich falsch positiv

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz. TIC 276915851 ist bereits geprüft und wartet
  auf die Veröffentlichung; TOI-2298.01 wird übersprungen.
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 11 Sektoren.
  - SAP und PDCSAP direkt verglichen (±2 d um jedes Ereignis, quadratische Basislinie).
  - CROWDSAP und FLFRCSAP aus den Lichtkurvenköpfen gelesen.
- **Ergebnis:** **WAHRSCHEINLICH FALSCH POSITIV.**
  - Die drei Einbrüche (≈ 2.200 ppm) gibt es nur im PDCSAP-Fluss; der SAP-Fluss ist flach (5 ± 100, −524 ± 188,
    129 ± 104 ppm), obwohl die Verdünnung vernachlässigbar ist (CROWDSAP ≥ 0,985).
  - Die Dauer ist zu lang und uneinheitlich (9,7–23 h gegen maximal 10,3 h).
  - Alle drei Ereignisse liegen an Lücken bzw. Momentum-Dumps.
  - P/3 passt genauso gut.
- **Dashboard (Freigabe Koni, 20.12.2026):** als falsch positiv archiviert. Eintrag in `main/data/manual_verdicts.json`
  mit der Ursache `PDC_ARTEFACT` und Begründung DE/EN/FR; die Übersetzungen stehen in `dashboard/src/logic/pipelineText.js`.
  Sichtbar wird es mit dem nächsten Matrixlauf der Pipeline.
- **Geprüft:**
  - `main/tests/test_manual_verdicts.py`: 4 bestanden.
  - Dashboard: 243 von 244 Tests bestanden. Der eine Fehler (`keeps dashboard light curves matched`) tritt auch
    ohne diese Änderung auf; er kommt von abweichenden lokalen Lichtkurvendateien.
- **Dateien:** `special/deep_validation/TIC_459928783/` (`BERICHT.md`, `report.json`, `events.png`, `sap_vs_pdc.png`).
- **Commit:** `TIC 459928783: deep check, PDC artefact`.

## 2026-12-20 · TIC 123664207 = TOI-2493.01: Signal plausibel

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz (E 58,6, P = 79,03 d).
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 7 Sektoren.
  - ExoFOP gelesen.
  - Gaia-DR3-Nachbarn mit Gleichung 3 (nötige Bedeckungstiefe) ausgewertet.
  - Websuche nach einer Periode.
- **Ergebnis:** **SIGNAL PLAUSIBEL**, nicht bestätigt.
  - Der Stern ist TOI-2493.01. ExoFOP führt nur einen Einzeltransit aus S33 ohne Periode; das ist unsere Epoche 9.
  - Drei Transits (S33, S98, S107) legen P = 79,0301 ± 0,0004 d fest.
  - Die Tiefe ist konsistent und stimmt in SAP und PDCSAP überein; keine Lücken, kein auffälliger Centroid, P/2
    und P/3 ausgeschlossen, kein Sekundäreinbruch, RUWE 1,18.
  - Offen: Die Dauer liegt ≈ 2,4σ über dem Maximum für einen zentralen Transit, und Nachbarn in 3–5 Pixeln Abstand
    sind nicht ausgeschlossen.
- **Dashboard:** nichts geändert.
- **Dateien:** `special/deep_validation/TIC_123664207/` (`BERICHT.md`, `report.json`, `events.png`, `gaia.csv`).
- **Commit:** `TIC 123664207 (TOI-2493.01): deep check, signal plausible`.

## 2026-12-20 · TOI-2493.01: Pixel- und PRF-Prüfung, Transit am Zielstern

- **Ziel (Vorgabe Koni):** den Nachbarstern-Fall für TIC 123664207 klären.
- **Vorgehen:**
  - `special/deep_validation/prf_fit.py` auf die SPOC-TPFs von S33, S98 und S107 (drei verschiedene
    Kamera/CCD-Kombinationen), mit 151 Gaia-Quellen und Fehlern aus Schein-Epochen.
  - Speckle- und AO-Einträge auf ExoFOP gelesen.
  - Korrektur in `prf_fit.py`: Es wählt jetzt die vier PRF-Gitterpunkte rund um die Sternposition, auch wenn im
    Ordner mehr Gitterdateien liegen; fehlen Gitterpunkte, bricht es mit einer klaren Meldung ab.
- **Ergebnis:** **Transit am Zielstern.**
  - In allen drei Sektoren erklärt der Zielstern das Differenzbild am besten (Δχ² −49 / −40 / −35, bei einer
    Streuung von 2–9 in den Schein-Epochen).
  - Gewichtete Tiefe 1.593 ± 223 ppm (7,1σ).
  - Der Nachbar bei 106″ zeigt −370 ± 550 ppm statt der nötigen ~7.000 ppm.
  - Speckle (Gemini/Zorro) schließt Begleiter bis Δ 6,9 mag bei 0,5″ aus.
  - Offen bleiben die leicht zu lange Dauer und die Masse (RV).
- **Dashboard:** nichts geändert; der Kandidat bleibt aktiv.
- **Dateien:** `special/deep_validation/TIC_123664207/` (`BERICHT.md`, `prf_fit.*`, `gaia_pm.csv`),
  `special/deep_validation/prf_fit.py`.
- **Commit:** `TOI-2493.01: PRF scene fit, transit on target`.

## 2026-12-20 · TIC 1271145834: falsch positiv (keine Periodizität, Systematik oder Fremdquelle)

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz (E 58,0, P = 129,55 d, Tiefe ≈ 3 %).
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 42 QLP-Sektoren.
  - ExoFOP gelesen: kein TOI, kein CTOI, TIC-Kontamination 4,2.
- **Ergebnis:** **FALSCH POSITIV.**
  - Drei Epochen mit Daten (S14, S23, S52) zeigen keinen Einbruch statt ≈ 30.000 ppm; damit ist die Periode
    widerlegt, und eine andere Periode ist nicht möglich.
  - Tiefe und Dauer sind uneinheitlich.
  - Alle Ereignisse liegen an Lücken oder Momentum-Dumps, der Centroid ist um 21–44σ verschoben.
  - In S56 zeigen 40 % der Sterne auf demselben CCD einen Einbruch, und das Messfeld ist von Nachbarlicht dominiert.
- **Dashboard (nach Freigabe):** Eintrag in `main/data/manual_verdicts.json` (Ursache
  `SYSTEMATICS_OR_FOREIGN_SOURCE_LIKELY`, Begründung DE/EN/FR); die Übersetzungen stehen in `pipelineText.js`.
- **Dateien:** `special/deep_validation/TIC_1271145834/` (`BERICHT.md`, `report.json`, `events.png`).
- **Commit:** `TIC 1271145834: deep check, false positive`.

## 2026-12-20 · TIC 188835467: falsch positiv (Helligkeitsschwankung statt Transit)

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz (E 57,4, P = 306,3 d).
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 18 TESS-SPOC-Sektoren.
  - PDCSAP und SAP direkt an allen erwarteten Haupt- und Sekundärzeiten angesehen.
  - Gaia DR3 und ExoFOP gelesen: kein TOI, RUWE 1,14, CROWDSAP 0,51.
- **Ergebnis:** **FALSCH POSITIV.**
  - Die Lichtkurve schwankt in allen Sektoren um ±10–20 ppt mit etwa 2,3 d Periode (Rotationssuche 2,345 d).
  - Die drei „Transits“ sind Tiefpunkte dieser Schwankung, in SAP und PDCSAP gleich.
  - Die Dauer ist mit ≈ 22 h zu lang (maximal 12 h), gerade/ungerade unterscheidet sich um 3,6σ, und an den
    Sekundärzeiten gibt es keinen Einbruch.
- **Dashboard (nach Freigabe):** Eintrag in `main/data/manual_verdicts.json` (neue Ursache
  `STELLAR_OR_NEIGHBOUR_VARIABILITY`, Begründung DE/EN/FR); die Übersetzungen stehen in `pipelineText.js`.
- **Dateien:** `special/deep_validation/TIC_188835467/` (`BERICHT.md`, `report.json`, `events.png`, `prim_sek.png`).
- **Commit:** `TIC 188835467: deep check, false positive (variability)`.

## 2026-12-20 · TIC 288509404: Signal nicht belegt

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz (E 57,4, P = 305,4 d, Rp ≈ 1,8 R⊕).
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 26 Sektoren.
  - SAP und PDCSAP an allen fünf Epochen direkt angesehen.
  - ExoFOP gelesen: kein TOI, Fremdlicht 0,2 %.
- **Ergebnis:** **SIGNAL NICHT BELEGT** (eher kein Planet).
  - Die Zeitpunkte weichen um +64 / −86 / +182 / +119 min von einer festen Periode ab (bis 7,6σ); Tiefe (χ² 69
    bei 4 Freiheitsgraden) und Dauer (3,5–14 h) sind uneinheitlich.
  - E0 und E5 liegen an Lücken und fehlen im SAP-Fluss.
  - Zur Epoche E6 gibt es keine Daten; das zählt nicht als Gegenbeleg.
  - Ein kleiner Planet ist nicht ausgeschlossen, aber nicht belegt.
- **Dashboard (nach Freigabe):** Eintrag in `main/data/manual_verdicts.json` (Ursache `SIGNAL_NOT_ESTABLISHED`,
  wie bei TIC 42096782), Begründung DE/EN/FR; die Übersetzungen stehen in `pipelineText.js`.
- **Dateien:** `special/deep_validation/TIC_288509404/` (`BERICHT.md`, `report.json`, `events.png`, `sap_vs_pdc.png`).
- **Commit:** `TIC 288509404: deep check, signal not established`.

## 2026-12-20 · TIC 157136277: falsch positiv (Sternrotation und Datenlücken)

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz (E 57,4, P = 163,5 d, Rp ≈ 4,1 R⊕).
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 5 Sektoren.
  - SAP und PDCSAP direkt verglichen.
  - ExoFOP gelesen: kein TOI, Fremdlicht 0,4 %.
- **Ergebnis:** **FALSCH POSITIV.**
  - Im SAP-Fluss gibt es an keinem der drei Ereignisse einen Einbruch (12 ± 89, −114 ± 86, 126 ± 83 ppm statt
    1.200–3.600 ppm).
  - Die Lichtkurve wird von der Sternrotation (9,27 d) bestimmt.
  - Alle drei Ereignisse liegen an Lücken oder Momentum-Dumps; der Centroid ist um bis zu 51σ verschoben,
    gerade/ungerade um 4σ, die Tiefe ist uneinheitlich (χ² 505).
- **Dashboard (nach Freigabe):** Eintrag in `main/data/manual_verdicts.json` (Ursache
  `STELLAR_OR_NEIGHBOUR_VARIABILITY`), Begründung DE/EN/FR; die Übersetzungen stehen in `pipelineText.js`.
- **Dateien:** `special/deep_validation/TIC_157136277/` (`BERICHT.md`, `report.json`, `events.png`, `sap_vs_pdc.png`).
- **Commit:** `TIC 157136277: deep check, false positive (rotation and gaps)`.

## 2026-12-20 · TIC 325421515: Signal nicht belegt

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz (E 56,8, P = 60,9 d, Rp ≈ 4,2 R⊕).
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 7 QLP-Sektoren.
  - Rohflüsse an allen vier Epochen direkt angesehen.
  - ExoFOP gelesen: kein TOI, TIC-Kontamination 1,43.
- **Ergebnis:** **SIGNAL NICHT BELEGT** (eher kein Planet).
  - In S38 gibt es Daten, aber keinen Einbruch (−145 ± 762 ppm statt ≈ 4.000 ppm).
  - S99 und S101 liegen an Sektorrand oder Lücke; 60 % bzw. 41 % der Sterne auf demselben CCD zeigen gleichzeitig
    einen Einbruch.
  - O−C +165 min (4,7σ), gerade/ungerade 4,2σ, Tiefen uneinheitlich (χ² 47 bei 3 Freiheitsgraden).
- **Dashboard (nach Freigabe):** Eintrag in `main/data/manual_verdicts.json` (Ursache `SIGNAL_NOT_ESTABLISHED`),
  Begründung DE/EN/FR; die Übersetzungen stehen in `pipelineText.js`.
- **Dateien:** `special/deep_validation/TIC_325421515/` (`BERICHT.md`, `report.json`, `events.png`, `events_raw.png`).
- **Commit:** `TIC 325421515: deep check, signal not established`.

## 2026-12-20 · TIC 47006970: falsch positiv (heller Nachbar in 7,8″)

- **Ziel (Vorgabe Koni):** nächster aktiver HZ-Kandidat nach Evidenz (E 56,8, P = 106,3 d).
- **Vorgehen:**
  - `special/deep_validation/deep_check.py` mit 5 QLP-Sektoren.
  - Gaia-DR3-Nachbarn gelesen.
  - ExoFOP gelesen: kein TOI, TIC-Kontamination 17,6.
- **Ergebnis:** **FALSCH POSITIV.**
  - Ein rund 20-mal hellerer Stern (RP 8,65) steht 7,8″ entfernt, also im selben TESS-Pixel; der Einbruch wäre am
    Zielstern ≈ 11 % tief (≈ 20 R⊕).
  - Der SAP-Fluss widerspricht sich (7.675 / −2.986 / 30.976 ppm), der Centroid ist um bis zu 39σ verschoben, und
    zwei Ereignisse liegen an Lücken.
  - Ein mögliches Signal des Nachbarn wurde nicht geprüft.
- **Dashboard (nach Freigabe):** Eintrag in `main/data/manual_verdicts.json` (Ursache
  `SYSTEMATICS_OR_FOREIGN_SOURCE_LIKELY`), Begründung DE/EN/FR; die Übersetzungen stehen in `pipelineText.js`.
- **Dateien:** `special/deep_validation/TIC_47006970/` (`BERICHT.md`, `report.json`, `events.png`).
- **Commit:** `TIC 47006970: deep check, false positive (bright neighbour)`.

## 2026-12-20 · Automatische Vorprüfung aller HZ-Kandidaten und HZ-Stufe nach unabhängigen Methoden

- **Ziel (Vorgabe Koni):**
  - Nicht mehr jeden HZ-Kandidaten von Hand prüfen; von zehn Handprüfungen hielten acht nicht.
  - Danach die Tier-Liste neu einordnen.
  - Vorgabe dazu: HZ-Kandidaten stärker mit anderen Methoden als der Lichtkurve bewerten, weil die Lichtkurve bei
    kleinen Planeten in der HZ wenig aussagt.
- **Vorgehen:**
  - **Vorprüfung:** `special/deep_validation/batch_vet.py` lässt `deep_check.py` für alle 996 aktiven HZ-Kandidaten
    laufen (parallel, wieder aufsetzbar, nur lesend). Die Ergebnisse liegen unter
    `/Volumes/Astro/reports/hz_batch_vet/2026-12-20/`, das Fremdlicht stammt aus dem TIC bei MAST.
  - **Harte Warnzeichen:** SAP-Defizit, Fremdlicht, fehlender Einbruch, Zeitversatz, CCD-Systematik, Centroid.
  - **Weiche Warnzeichen:** Lücken, Dauer, Tiefe, gerade/ungerade, Rotation, weniger als zwei Ereignisse.
  - **Herkunft der Regeln:** die Handprüfungen vom 18.–20.12. Fehlende Daten erzeugen kein Warnzeichen.
  - **Kontrolle:** Alle 9 bekannten Falsch-Positive sind „auffällig“, TOI-2493.01 ist „sauber“, TOI-2298.01 „prüfen“.
  - **Datenquellen:** `deep_check.py` liest jetzt auch den Lightkurve-Cache auf „Astro“ (nur `_lc`/`_llc`). Damit
    sind 68 der zunächst 70 Kandidaten ohne lokale Lichtkurven prüfbar.
  - **HZ-Stufe:** `dashboard/src/logic/hzMethodTier.js`, nach Venner et al. 2026, je Fehlalarm-Szenario die passende
    Methode:
    - Doppelstern auf dem Stern: Radialgeschwindigkeit; Astrometrie zählt halb.
    - Hintergrund: PRF und Aufnahmen; Lichtschwerpunkt zählt halb.
    - Dreifachsystem: Astrometrie, Radialgeschwindigkeit, Aufnahmen.
    - Systematik: Lichtkurven-Vorprüfung.
  - **Einstufung:** S nur, wenn alle vier Szenarien ausgeschlossen sind; teilweise zählt halb. Ein widerlegtes
    Szenario oder eine auffällige Vorprüfung führt zu D, ein weiches Warnzeichen zu einer Stufe tiefer. Eine saubere
    Lichtkurve allein reicht höchstens für B.
  - **Handprüfungen** stehen in `dashboard/data/hz-deep-search/method-checks.json` (TOI-2493.01: PRF und Speckle ok).
  - **Tier-Liste:** übernimmt die HZ-Stufe; die Evidenz ordnet nur innerhalb der Stufe. Evidenz, Farbe, Score,
    Datenbank und `candidates-summary.json` sind unverändert.
- **Ergebnis:**
  - Vorprüfung: 8 sauber, 221 prüfen, 765 auffällig, 2 nicht prüfbar (Fit-Startwert außerhalb der Grenzen).
  - HZ-Stufen: S 0, A 1 (TOI-2493.01), B 6, C 189, D 800.
  - B: TIC 272747439, 201493744, 370716860, 233509325, 233055406, 610481.
  - Unabhängige Methoden: Radialgeschwindigkeiten gibt es nur für 11 HZ-Kandidaten, Aufnahmen und PRF bisher nur aus
    der Handprüfung. Deshalb ist S leer.
  - TIC 244178536 (Frage Koni, „war der nicht FP?“): nicht archiviert, Kachel „Eigene Prüfung“; Vorprüfung
    auffällig (SAP-Defizit 4,3σ, Zeitversatz 4,7σ, alle Ereignisse an Momentum-Dumps, Dauer 14,8 h gegen 9,5 h),
    deshalb jetzt D.
- **Dateien:**
  - `special/deep_validation/batch_vet.py`, `special/deep_validation/deep_check.py` (Cache).
  - `dashboard/src/logic/hzMethodTier.js`, `dashboard/src/logic/tierPlacement.js`, `dashboard/scripts/hz-method-tiers.mjs`.
  - `dashboard/src/components/adminBatchVet.js`, `dashboard/src/components/tierList.js`.
  - `dashboard/data/hz-deep-search/batch-vetting.json`, `method-checks.json`.
  - Tests `adminBatchVet`, `tierPrevetting`, `hzMethodTier`.
- **Neu berechnen:**

  ```
  python special/deep_validation/batch_vet.py /Volumes/Astro/reports/hz_batch_vet/<datum> --publish
  cd dashboard && node scripts/hz-method-tiers.mjs
  ```

- **Freigabe:** Koni hat Merge ohne Rückfrage freigegeben.

## 2026-12-20 · B-Stufe der HZ-Einordnung: Sichtung und PRF-Prüfung

- **Ziel (Vorgabe Koni):** die sechs B-Kandidaten der neuen HZ-Einordnung prüfen (TIC 272747439, 201493744, 370716860,
  233509325, 233055406, 610481).
- **Vorgehen:**
  - ExoFOP gelesen: keiner ist ein TOI; es gibt weder Aufnahmen noch Spektren.
  - SAP und PDCSAP an allen Ereignissen angesehen (`special/deep_validation/b_tier_events_2026-12-20.png`).
  - PRF-Szenenfit für die zwei Kandidaten mit echt aussehenden Einbrüchen: TESS-SPOC-TPFs, für S98 von 201493744
    ein TESScut-Ausschnitt.
  - Gaia-Parallaxen der Verdachtssterne.
- **Ergebnis:**
  - **TIC 370716860:** **wahrscheinlich falsch positiv.** In S56 und S76 (verschiedene Kameras) erklärt der
    Hintergrundstern Gaia DR3 1981041574965788800 (42,3″, ΔRP 6,09, ≈ 4 kpc) den Einbruch; Δχ² +166 / +151 bei einer
    Streuung von 25 / 39 in den Schein-Epochen. Gemeinsam gefittet ist der Zielstern mit null verträglich.
  - **TIC 201493744:** **nicht entschieden, wahrscheinlich vom gebundenen M-Zwerg.** Weiter entfernte Nachbarn sind
    ausgeschlossen (S33: Δχ² −127). Gaia DR3 2886304029632639616 in 3,7″ hat dieselbe Parallaxe und Eigenbewegung,
    ist also ein gebundener M-Zwerg (≈ 0,17 M☉); die Dauer von 2,1 h passt zu ihm (maximal 2,9 h), am K-Zwerg nur
    streifend. TESS kann ihn nicht trennen.
  - **Die übrigen vier,** nach Sichtung schwach oder an Artefakten:
    - 272747439: S83 im SAP eine Beule statt eines Einbruchs.
    - 233509325: Formen uneinheitlich (S41 schmal, S78 breite Mulde).
    - 233055406: S78 am Rand eines Datenblocks.
    - 610481: S32 am Datenende.
    - Sie bleiben vorerst B; eine Handprüfung fehlt noch.
- **Einordnung:**
  - In `dashboard/data/hz-deep-search/method-checks.json` stehen nun: 370716860 mit PRF-Befund `fail`, 201493744 mit
    Begleiter-Befund `fail`.
  - `hzMethodTier.js` kennt dafür neu den Befund „companion“: ein aufgelöster gebundener Begleiter im selben Pixel
    widerlegt das Szenario „Dreifachsystem“.
  - Beide stehen jetzt auf D. HZ-Stufen: S 0, A 1, B 4, C 189, D 802.
- **Dashboard:** kein FP-Urteil in `manual_verdicts.json`; Evidenz und Farbe unverändert.
- **Dateien:**
  - `special/deep_validation/TIC_370716860/`, `special/deep_validation/TIC_201493744/`.
  - `dashboard/data/hz-deep-search/method-checks.json`, `batch-vetting.json`.
  - `dashboard/src/logic/hzMethodTier.js`, `dashboard/tests/hzMethodTier.test.js`.

## 2026-12-20 · TIC 370716860 als falsch positiv archiviert

- **Freigabe Koni** nach der PRF-Prüfung (`special/deep_validation/TIC_370716860/BERICHT.md`).
- **Eintrag:** `main/data/manual_verdicts.json`, Ursache `BACKGROUND_ECLIPSING_BINARY` (neu), Begründung DE/EN/FR;
  die Übersetzungen stehen in `pipelineText.js`.
- **Begründung:** Der Einbruch liegt in S56 und S76 am Hintergrundstern 42,3″ (ΔRP 6,09, ≈ 4 kpc); gemeinsam
  gefittet zeigt der Zielstern keinen Einbruch.
- **Wirkung:** sichtbar mit dem nächsten Matrixlauf der Pipeline.
- **Commit:** `TIC 370716860: archive as false positive (background eclipsing binary)`.

## 2026-12-20 · B-Stufe: drei schwache Kandidaten archiviert

- **Freigabe Koni:** die übrigen B-Kandidaten prüfen und bei Bedarf archivieren.
- **Ergebnis:** jeweils **SIGNAL NICHT BELEGT** (Ursache `SIGNAL_NOT_ESTABLISHED`, Begründung DE/EN/FR):
  - **TIC 233055406:** S78 am Sektorrand mit Centroid 17σ; in S85 kein Einbruch im SAP; zwei weitere Epochen ohne
    Einbruch.
  - **TIC 610481:** S32 ist ein Randeffekt am Sektorende; übrig bleibt ein einzelnes schwaches Ereignis (S98,
    SNR 3,9, Centroid 20σ); keine Periode bestimmbar.
  - **TIC 233509325:** zwei schwache Ereignisse mit unterschiedlicher Form (5,8 gegen 12 h); in S74 fehlt der
    Einbruch.
- **TIC 272747439:** bleibt aktiv. S83 ist ein Artefakt, S16 und S77 sehen ordentlich aus; die PRF-Prüfung folgt.
- **Dateien:** `special/deep_validation/TIC_233055406/`, `TIC_610481/`, `TIC_233509325/`, `main/data/manual_verdicts.json`,
  `dashboard/src/logic/pipelineText.js`.
- **Commit:** `HZ B tier: archive three weak candidates`.

## 2026-12-20 · TIC 272747439: PRF-Prüfung, offen

- **Vorgehen:** PRF-Szenenfit für S16 (SPOC-TPF, direkt über den Dateinamen geladen, weil die MAST-Suche abbrach)
  und S77 (TESS-SPOC-TPF).
- **Ergebnis:** **offen, schwach.**
  - S83 ist ein Artefakt (Lücke, Momentum-Dumps, SAP −830 ppm).
  - S16 zeigt im Differenzbild am Zielstern keinen Einbruch (−52 ± 681 ppm gegen 1.209 ppm in der Lichtkurve).
  - S77 ist zu verrauscht; in S40 fehlt der Einbruch.
- **Einordnung:** Der Kandidat bleibt aktiv (B); die PRF-Prüfung steht als `open` in `method-checks.json`. Kein Urteil.
- **Dateien:** `special/deep_validation/TIC_272747439/`.

## 2026-12-20 · Öffentliche Radialgeschwindigkeiten für die HZ-Suche

- **Ziel (Vorgabe Koni):** Die TESS-Lichtkurve trägt bei kleinen HZ-Planeten kaum (15 von 16 Handprüfungen
  hielten nicht); die HZ-Suche soll auf andere Methoden umgestellt werden. Erster Schritt: öffentliche
  Radialgeschwindigkeiten.
- **Vorgehen:**
  - `special/rv_archive/rv_archive_search.py` (Beschreibung in `special/rv_archive/README.md`) wertet DACE für alle
    1.538 Survey-Sterne mit Tmag < 10 aus.
  - Rohdaten und Cache liegen unter `/Volumes/Astro/reports/rv_archive/2026-12-20/`.
  - `dace-query` ist nicht in der `tess`-Umgebung installiert, sondern in einem eigenen Ordner (`pip --target`).
- **Zwei Datenfehler gefunden und behoben:** Beide hätten falsche HZ-Signale erzeugt.
  - CORAVEL-Messungen in km/s erhielten nach der Umrechnung viel zu kleine Fehler.
  - Keck/HIRES ist in DACE doppelt veröffentlicht (Butler 2017 und Rosenthal 2021); jede Epoche zählt jetzt einmal.
  - Am Beispiel: HD 23356 zeigte zuerst ein „HZ-Signal“ bei 403 d; bereinigt ist der Stern ruhig.
- **Ergebnis:**
  - 203 Sterne mit öffentlichen RVs; 109 auswertbar (mindestens 10 Präzisionsmessungen), 94 mit zu wenigen,
    1.333 ohne.
  - Von den auswertbaren: 61 ruhig, 21 Signal außerhalb der HZ (Rotation, Aktivität, Aliasse oder bekannte
    Systeme), 9 bekannte Planetensysteme (z. B. HD 40307, HD 3167, GJ 9827), 16 Begleiter (km/s), 2 Trends.
  - **Kein Signal in der HZ.**
  - Nachweisgrenzen in der HZ für 84 Sterne; die schärfsten: HD 144628 ≈ 4 M⊕, HD 40307 ≈ 5 M⊕, GJ 9827 und
    HD 3167 ≈ 8 M⊕, HD 23356 ≈ 17 M⊕.
- **Folgerung:** Die Archive decken nur gut 10 % der hellen Sterne ab und reichen bei den meisten nicht für
  erdgroße HZ-Planeten. Sie liefern aber Ausschlüsse und eine Rangliste für gezielte Nachbeobachtung.
- **Admin-Ansicht:** „Radialgeschwindigkeiten aus öffentlichen Archiven“ (`dashboard/src/components/adminRvArchive.js`).
- **Dateien:**
  - `special/rv_archive/`.
  - `dashboard/data/hz-deep-search/rv-archive.json`.
  - `dashboard/src/components/adminRvArchive.js`, Test `adminRvArchive.test.js`.

## 2026-12-20 · PLATO-Zielliste für kleine HZ-Planeten

- **Ziel (Vorgabe Koni):** eine PLATO-Zielliste. Welche unserer K-Zwerge liegen im ersten Langzeitfeld LOPS2 und
  eignen sich wegen Helligkeit, Ruhe und fehlendem Begleiter am besten für erdgroße HZ-Planeten?
- **Vorgehen:**
  - `special/plato/plato_hz_targets.py` (Beschreibung in `special/plato/README.md`) auf Grundlage des
    PIC-Abgleichs, der Gaia-Daten und der Archiv-RVs.
  - Admin-Ansicht „PLATO-Zielliste“ (`dashboard/src/components/adminPlatoTargets.js`).
- **Datenlage:**
  - Der PAX-Dienst der ESA war am 20.12. nicht erreichbar (Verbindung ohne Antwort, sechs Versuche).
  - Die Liste beruht deshalb auf dem PIC-Abgleich der 2.049 Kandidaten von Anfang Dezember. Die 7.882 später
    aufgenommenen Survey-Sterne werden nachgeholt.
- **Ergebnis:**
  - 101 Sterne im Feld: 47 sauber, 43 mit Hinweisen, 11 mit Begleiter.
  - Bei 42 der sauberen Sterne wäre eine Erde in der konservativen HZ nachweisbar (mindestens 2 Transits, SNR 7,1;
    Katalogprognose ohne Granulation und Aktivität).
  - Spitze: TIC 144516963, 354518617, 156918868, 60552999, 301083272 (Tmag 7,7–8,8, 12–24 Kameras, kleinster
    Radius ≈ 0,4 R⊕).
- **Dateien:**
  - `special/plato/plato_hz_targets.py`, `plato_hz_targets.json`, `special/plato/README.md`.
  - `dashboard/data/hz-deep-search/plato-targets.json`.
  - `dashboard/src/components/adminPlatoTargets.js`, Test `adminPlatoTargets.test.js`.

## 2026-12-20 · Pipeline: Etappe 12:26 nachveröffentlicht, Konfliktregel für survey-detections.json

- **Ausgangslage:**
  - Die Etappe von 12:26 hat um 19:26 `dashboard-data` veröffentlicht. Der Push auf `main` scheiterte an einem
    Konflikt in `dashboard/survey-detections.json`: Der Survey-Workflow auf GitHub hatte die Datei gleichzeitig neu
    veröffentlicht.
  - Das Skript ließ den Arbeitsordner mitten im Rebase stehen; die Etappen um 21:32 und 22:35 scheiterten deshalb
    beim `git pull`.
  - Am Morgen war dasselbe mit der Etappe vom 19.12., 22:42 passiert (dort zusätzlich durch eine liegengebliebene
    Datei von mir).
- **Reparatur (Freigabe Koni):**
  - Unter der Pipeline-Sperre die neuere Survey-Fassung (12:33 statt 05:16, Zahlen gleich) übernommen und den Rebase
    abgeschlossen; 263 Dashboard-Tests bestanden; gepusht.
  - Damit sind alle zwölf heute archivierten Kandidaten im Dashboard als Fehlalarm geführt, auch TIC 276915851.
- **Konfliktregel in `/Users/koni/astro_projects/bin/kwarves_pipeline.sh`** (Sicherung `.bak-2026-12-20`):
  - Die Funktion `survey_konflikt_loesen` (um 22:39 schon eingebaut, vermutlich von einer anderen Sitzung) übernimmt
    bei einem Konflikt **nur** in `survey-detections.json` die Fassung von `origin/main`; bei jedem anderen Konflikt
    bricht sie ab.
  - Ergänzt: ausdrückliches `return 0` am Ende der Funktion.
  - Ergänzt: Dieselbe Regel gilt beim `git pull` am Start der Etappe.
  - Ergänzt: Ein halber Rebase aus einem früheren Lauf wird am Start abgebrochen und gemeldet; der noch nicht
    gepushte Commit bleibt erhalten.
  - Geprüft mit `bash -n` und in einem Wegwerf-Repository: nur `survey-detections.json` im Konflikt → gelöst;
    zusätzlich eine andere Datei → sauberer Abbruch ohne halben Rebase.

## 2026-12-20 · TOI-2083 und TOI-4503 archiviert, Referenz-Kandidaten aus der Tier-Liste

- **Freigabe Koni:** beide als Trainingsdaten mitnehmen und wie vorgeschlagen archivieren; TOI-2493.01 in die
  Unterkategorie unter „Bestätigt“ verschieben; „wir konzentrieren uns nur auf die neuen“; Abzeichen „1T/2T“
  ausschreiben.
- **TIC 233633993 (TOI-2083):**
  - Das einzige Ereignis unseres 282,1-d-Signals ist ein Transit von TOI-2083.01 (17,97 d; Abstand 0,4 h).
  - Archiviert mit der Ursache `KNOWN_TOI_TRANSIT` (neu).
- **TIC 167719618 (TOI-4503):**
  - Das einzige Ereignis ist der erste Transit von TOI-4503.01 (Abstand 0,1 h).
  - Unsere Daten schließen alle Teilungen 710,7 d / n für n = 2 bis 16 aus; P = 710,7 d liegt außerhalb der HZ.
  - Unser 229,56-d-Signal ist archiviert (`KNOWN_TOI_TRANSIT`); TOI-4503.01 ist Referenz-Kandidat mit
    `periodDays` 710,698.
- **Referenz-Kandidaten:**
  - TOI-2493.01 (TIC 123664207) neu in `dashboard/data/reference-candidates.json`, mit P = 79,0301 d; nicht
    bestätigt.
  - Die Referenzliste zeigt jetzt die eigene Periode des Eintrags (`periodDays`) und keine Evidenz, wenn unser Signal
    archiviert ist.
  - Referenz-Kandidaten erscheinen nicht mehr in den KPI-Reitern der Tier-Liste (`isReferenceCandidate` in
    `logic/tierPlacement.js`); die manuellen Reiter bleiben unverändert.
- **Kandidatenliste:** Das Abzeichen heißt „1 Transit“ / „2 Transits“ statt „1T“ / „2T“.
- **Folgt in einem eigenen PR:** das Warnzeichen `TOI_TRANSIT` in `batch_vet.py` und die Validierungsliste
  `special/deep_validation/validation_cases.json` (Trainingsdaten), sobald der Neulauf der Vorprüfung fertig ist.
- **Dateien:**
  - `special/deep_validation/TIC_233633993/`, `TIC_167719618/` (mit `aliases/`).
  - `main/data/manual_verdicts.json`, `dashboard/src/logic/pipelineText.js`, `dashboard/data/reference-candidates.json`.
  - `dashboard/src/components/{completedPlanets,tierList,candidateList}.js`, `dashboard/src/logic/tierPlacement.js`,
    `dashboard/src/main.js`.

## 2026-12-20 · Vorprüfung: Warnzeichen TOI_TRANSIT und Validierungsliste (Trainingsdaten)

- **Ziel (Vorgabe Koni):** TOI-2083 und TOI-4503 als Trainingsdaten mitnehmen.
- **Neue Regel** in `special/deep_validation/batch_vet.py`, hartes Warnzeichen `TOI_TRANSIT`:
  - Ein Ereignis mit Einbruch fällt auf einen Transit eines bekannten TOI desselben Sterns, dessen Periode kein
    einfaches Vielfaches oder kein einfacher Bruchteil unserer Periode ist (2 %, k = 1–5).
  - Toleranz: 1,5 h oder die halbe TOI-Dauer.
  - Die TOI-Liste kommt von ExoFOP und liegt im Cache.
- **Validierungsliste** `special/deep_validation/validation_cases.json`:
  - 20 von Hand geprüfte HZ-Fälle mit erwartetem Ergebnis der Vorprüfung und der HZ-Stufe.
  - Drei Fälle haben die Lichtkurven-Regeln bisher nicht erkannt (233055406, 610481, 233509325); sie sind als
    `openForRules` für eine bessere Regel vermerkt.
  - `batch_vet.py` bewertet diese Fälle immer mit, auch wenn sie archiviert sind.
  - `main/tests/test_validation_cases.py` prüft die veröffentlichten Ergebnisse dagegen.
- **Neulauf:**
  - Vorprüfung: 8 sauber, 219 prüfen, 768 auffällig, 2 nicht prüfbar.
  - HZ-Stufen: A 1, B 1, C 187, D 808.
  - `TOI_TRANSIT` trifft genau TOI-2083 und TOI-4503; alle 20 Prüffälle werden korrekt wiedergegeben.
- **Dateien:**
  - `special/deep_validation/batch_vet.py`, `validation_cases.json`.
  - `main/tests/test_validation_cases.py`.
  - `dashboard/data/hz-deep-search/batch-vetting.json`.

## 2026-12-21 · Vorprüfung: Regeln für Einzelereignisse (Rand, SAP, Dauer)

- **Ziel:** Die drei Fälle der Validierungsliste, die die Regeln bisher übersehen haben (233055406, 610481,
  233509325), sollen erkannt werden, ohne echte Signale zu bestrafen.
- **Neue weiche Warnzeichen** in `special/deep_validation/batch_vet.py`:
  - `FEW_RELIABLE`: weniger als zwei zuverlässige Ereignisse. Unzuverlässig ist ein Ereignis näher als 1 d am
    Sektorrand, an einer Lücke oder an einem Momentum-Dump. Jedes Ereignis zählt dabei nur einmal, deshalb bleibt
    TOI-2298.01 mit einem Rand-Ereignis bei „prüfen“.
  - `SAP_EVENT`: ein einzelnes Ereignis ist im SAP ≥ 3σ und unter der Hälfte der erwarteten Tiefe; bisher prüfte
    die Regel nur den Mittelwert.
  - `DURATION_SPREAD`: Die Dauern der zuverlässigen Ereignisse unterscheiden sich um mehr als den Faktor 1,8.
- **Fremdlicht-Cache:** `crowdsap.json` im Ergebnisordner; spätere Neuläufe lesen nicht mehr tausende Dateiköpfe.
- **Validierungsliste:**
  - 610481 erwartet „auffällig“; 233055406 und 233509325 „nicht sauber“ (neuer Erwartungswert `NICHT_SAUBER`).
  - Alle 20 Fälle stimmen.
- **Ergebnis des Neulaufs:**
  - Vorprüfung: 2 sauber, 206 prüfen, 787 auffällig, 2 nicht prüfbar.
  - HZ-Stufen: A 1 (TOI-2493.01, Referenz), C 178, D 818; B ist leer, weil TIC 272747439 wegen seines
    S83-Artefakts (`SAP_EVENT`) auf C rutscht.
  - Neue Signale (ohne Referenz-TOIs): C 178, D 803.
  - Fast alle C-Kandidaten (174) tragen nur `FEW_EVENTS`: Es sind Einzelereignisse aus der Survey-Suche mit
    angenommener Periode, oft groß (7–21 R⊕).
  - Unter den neuen Signalen gibt es damit **keinen HZ-Kandidaten mit mindestens zwei sauberen, zusammenpassenden
    Transits**.
- **Tmag:** Kurz erwogen als Sortierhilfe für die Bestätigbarkeit; auf Wunsch von Koni vorerst nicht verwendet.

## 2026-12-21 · Pipeline: Konfliktregel für die Übersicht; TOI-Sterne markiert und einsortiert

### Pipeline

- **Was passiert ist:** Die Etappe von 23:37 scheiterte um 05:50 beim Veröffentlichen, die Etappe von 07:56 beim
  `git pull`. Grund: Der Workflow „Refresh public TESS and Gaia archive metadata“ (`update_archive_data.py`) hatte
  um 02:15 UTC `candidates-summary.json` geändert.
- **Reparatur (Freigabe Koni):** Unter der Sperre die Übersicht der Etappe und die neuere Survey-Fassung übernommen;
  264 Tests bestanden; gepusht.
- **Regel erweitert** in `/Users/koni/astro_projects/bin/kwarves_pipeline.sh` (Sicherung `.bak-2026-12-21`):
  - Bei einem Konflikt in `candidates-summary.json` oder `dashboard-notifications.js` gilt die frisch berechnete
    Fassung der Etappe; die Metadaten ergänzt der Workflow bei seinem nächsten Lauf.
  - `survey-detections.json` wie bisher von `origin/main`.
  - Jede andere Datei führt zum Abbruch.
- **Wichtig:** Das Skript läuft unter zsh. Die Dateiliste wird deshalb mit `${(f)offen}` zeilenweise geteilt; ein
  Test mit bash hätte das übersehen.
- **Geprüft:** mit `zsh -n` und in Wegwerf-Repositories:
  - Survey und Übersicht im Konflikt → gelöst.
  - Übersicht und fremde Datei → sauberer Abbruch ohne halben Rebase.
  - Nur Survey → gelöst.

### TOI-Sterne

- **Befund:** Nur 11 der 102 TOI-Sterne unseres Surveys trugen eine TOI-Nummer; der Katalogabgleich nennt den TOI nur,
  wenn unsere Periode passt.
- **Neues Skript** `special/catalogue/toi_crossmatch.py`: ordnet unser Signal jedem TOI nach Periode und Transitzeit
  zu.
  - `SAME`: gleiche Periode, Vielfaches oder Bruchteil (k = 1–5), Transitzeit ≤ 6 h.
  - `SAME_SINGLE`: Einzeltransit des TOI auf unserer Ephemeride.
  - `ANCHORED`: unser Referenztransit liegt ≤ 3 h auf einem TOI-Transit, unsere Periode stimmt also nicht.
  - `OTHER`: ein anderes Signal.
- **Ergebnis:**
  - 12 Referenz „bekannter Planet“ (CP/KP) und 36 Referenz „TOI-Kandidat“ (davon 3 schon von Hand eingetragen).
  - 5 FP-Archiv (TOI vom TESS-Team als FP/FA eingestuft; Ursache `TOI_FALSE_POSITIVE`).
  - 38 bleiben neue Signale mit TOI-Hinweis.
  - 8 standen schon unter „Bestätigt“, 3 schon im FP-Archiv.
- **Dashboard:**
  - Alle TOI-Sterne tragen in der Kandidatenliste ein Abzeichen „TOI-Nummer · Einstufung“; der Tooltip zeigt die
    Beziehung zu unserem Signal. Daten: `dashboard/data/toi-crossmatch.json`.
  - Referenz-Kandidaten fallen aus den KPI-Reitern der Tier-Liste.
- **Übersetzung:** Vorlage für die TOI-FP-Begründung in `pipelineText.js`.
- **Dateien:**
  - `special/catalogue/toi_crossmatch.py`, `toi_crossmatch.json`.
  - `dashboard/data/toi-crossmatch.json`, `dashboard/data/reference-candidates.json`, `main/data/manual_verdicts.json`.
  - `dashboard/src/logic/toiCrossmatch.js`, `dashboard/src/components/candidateList.js`, `dashboard/src/main.js`.
  - Test `toiCrossmatch.test.js`.

## 2026-12-21 · Referenzliste einklappbar

- **Freigabe Koni:** PR #103 gemergt; die Referenzliste (jetzt 48 bekannte TOIs) einklappbar machen.
- **Umsetzung:** In `dashboard/index.src.html` steckt die Unterkategorie in einem `<details>`-Element, zu Beginn
  eingeklappt.
- **Texte (DE/EN/FR, `staticText.js`):**
  - Überschrift neu: „Referenz – bekannte TOIs (Planeten und Kandidaten)“.
  - Der Hinweistext nennt bestätigte Planeten und Kandidaten und dass sie nicht in der Tier-Liste stehen.
- **Geprüft:** 265 Dashboard-Tests bestanden.

## 2026-12-21 · Herkunft der Referenz-Perioden und TOI-Fehlalarme kenntlich gemacht

- **Anlass:** Frage von Koni, ob wir TOIs von ExoFOP übernommen haben. Antwort: Kein TOI wurde als Kandidat
  hochgeladen; alle 102 TOI-Sterne hatten schon ein Signal aus unserer blinden Suche. Von ExoFOP stammen aber
  TOI-Nummer, Einstufung und bei 31 Referenzen die gezeigte Periode (Beziehung ANCHORED: wir fanden nur ein Ereignis,
  unsere Periode war falsch). 5 Sterne liegen im FP-Archiv nur wegen der Einstufung durch das TESS-Team.
- **Freigabe Koni:** „ja“ zur Kennzeichnung.
- **Umsetzung:**
  - Referenzliste: unter jeder Periode eine Zeile zur Herkunft (`provenanceOf` in `toiCrossmatch.js`):
    „Periode: eigene …“ (SAME mit gleicher Periode, SAME_SINGLE) oder „… Periode von ExoFOP …“ (SAME mit Faktor,
    ANCHORED).
  - Hinweistext der Referenzliste (DE/EN/FR): nicht mehr „unabhängig wiedergefunden“, sondern was unsere Suche
    jeweils gefunden hat; Einstufung vom TESS-Team.
  - FP-Archiv: Grund `TOI_FALSE_POSITIVE` lautet „Fehlalarm laut TESS-Team, nicht selbst geprüft“,
    `KNOWN_TOI_TRANSIT` „Eigene Prüfung: Transit eines bekannten TOI“.
  - Die 5 TOI-FP-Urteile in `main/data/manual_verdicts.json` beginnen jetzt mit „Einstufung übernommen, nicht selbst
    geprüft: kein Planet.“ statt „Eigene Prüfung des Projektinhabers“; `decidedBy` = „TESS-Team (TOI-Einstufung)“.
    Status bleibt Fehlalarm. Gleiche Vorlage in `toi_crossmatch.py`, Übersetzung in `pipelineText.js`.
- **Geprüft:** neuer Test in `toiCrossmatch.test.js`; `test_manual_verdicts`, `test_validation_cases` bestanden.
  Die Dashboard-Tests, die die veröffentlichten Daten brauchen, laufen in der nächsten Etappe.

## 2026-12-21 · Eigene und fremde Ergebnisse überall getrennt (Teil 2)

- **Auftrag Koni:** „es muss alles sauber getrennt werden“.
- **Referenzkarten:** Unsere Evidenz gehört zu unserer eigenen Periode. Wo die Karte eine ExoFOP-Periode zeigt (unsere
  Periode falsch oder ein Vielfaches), steht jetzt „E –“ (`referenceEvidence` in `toiCrossmatch.js`).
- **Bestätigte Planeten:** Die Bestätigung stammt aus dem NASA-Exoplanetenarchiv, nicht aus unserer Evidenz.
  - Archivtabelle: „bestätigt laut NASA-Exoplanetenarchiv“ statt „100 · abgeschlossen“.
  - Kandidatenkarte: „Bestätigung aus dem Katalog, nicht durch unser Projekt“.
  - Farblegende: „Dunkelgrün · bestätigt laut Katalog / abgeschlossen“.
  - Hinweistext der Liste (DE/EN/FR) erklärt die Herkunft.
  - Der Evidenzwert 100 in den Daten bleibt unverändert (Produktion); nur die Anzeige trennt.
- **Geprüft, schon getrennt:** Katalogfeld der Kandidatenkarte („Kein neuer Bestätigungsnachweis“), Katalog-FP
  („Im Katalog als Fehlalarm geführt“), TOI-Abzeichen, Aufnahmen in der HZ-Methodenstufe (Notiz nennt ExoFOP).
- **Tests:** neuer Test für `referenceEvidence`.

## 2026-12-21 · Konzept „Das Juwel im Datenmüll“ im Admin-Bereich

- **Auftrag Koni:** Konzept festhalten, sichtbar nur auf der Admin-Seite (Inhalt darf öffentlich sein).
- **Inhalt:** Wunschfilter → Müllfilter → Evidenz aus mehreren Missionen → Juwel, dazu fünf Spielregeln und drei
  offene Fragen (Missions-Landkarte, Fehlalarmrate der Suche, Schwelle für ein Juwel).
- **Umsetzung:** neue Ansicht `dashboard/src/components/adminConcept.js` (DE/EN/FR), oben im Admin-Bereich. Nur Text,
  kein Einfluss auf Datenbank, Matrix oder Evidenz.
- **Tests:** `dashboard/tests/adminConcept.test.js`.

## 2026-12-23 · Werkzeug: Strukturscan für nicht öffentliche Daten

- **Ziel (Vorgabe Koni):** Den Aufbau nicht öffentlicher Dateien beschreiben, ohne dass Messwerte den Mac verlassen.
- **Umsetzung:** `werkzeuge/strukturscan.py`, eigenständig, nur lesend, von Hand gestartet.
  - Der Bericht nennt Format, Größe, Zeilenzahl, Spaltennamen, Datentypen, Einheiten und den Anteil fehlender Werte.
  - Er nennt keine Messwerte, Zellinhalte, FITS-Headerwerte, Pfade oder Dateinamen. `--namen-verbergen` ersetzt auch
    Spalten-, Tabellen- und Einheitennamen durch Nummern.
  - Das Script verschickt nichts. Der Bericht wird vor dem Weitergeben von Hand durchgelesen.
- **Geprüft:** 20 erfundene Dateien mit versteckten Markern; keiner stand im Bericht, die Dateien blieben unverändert.
- **Schutz:** `strukturbericht_*.txt` steht in `.gitignore`, damit kein Bericht ins öffentliche Repo gelangt.
- **Aufruf:** `/Users/koni/miniforge3/envs/tess/bin/python werkzeuge/strukturscan.py /Pfad/zum/Ordner`
- **Commit:** `Add strukturscan: describe data files without revealing values`.

## 2026-12-23 · Strukturscan: Modus `--pseudo`

- **Ziel (Vorgabe Koni):** Statt des echten Aufbaus nur eine ans Original angelehnte Pseudostruktur weitergeben.
- **Umsetzung:** `werkzeuge/strukturscan.py --pseudo` schreibt zwei Dateien:
  - `pseudostruktur_*.txt` zum Weitergeben: Namen ersetzt, Zahlen auf eine Ziffer gerundet, Typen grob, Einheiten nur
    als Art (z. B. Energie), keine Header-Schlüssel.
  - `zuordnung_VERTRAULICH_*.json` mit den echten Namen und Einheiten; bleibt auf dem Mac.
  - Neu in beiden Modi: ob eine Zahlenspalte aufsteigend sortiert ist, gleichmäßige Abstände oder Lücken hat.
- **Geprüft:** dieselben 20 erfundenen Dateien; weder Marker noch echte Namen standen in der Pseudostruktur.
- **Schutz:** Beide Dateien stehen in `.gitignore`.
- **Commit:** `strukturscan: add pseudo structure mode`.

## 2026-12-25 · Einzeltransit-TOIs mit unserer Periode geprüft

- **Auftrag Koni:** die Einzeltransit-TOIs prüfen, bei denen ExoFOP keine Periode hat und unsere Periode passt
  (Beziehung SAME_SINGLE).
- **Fälle:** 10 Sterne. TOI-1567.01 war schon im FP-Archiv, TOI-2493.01 und TOI-2298.01 waren schon von Hand geprüft.
  Die übrigen 7 (alle zu heiß für die HZ): TOI-6698.01, 5745.01, 7176.01, 225.01, 6671.01, 2085.01, 6653.01.
- **Vorgehen:** `batch_vet.py --tics …` (deep_check.py, nur lesen), Berichte in `special/deep_validation/TIC_*`,
  Übersicht `single_transit_tois_2026-12-25.json`.
- **Ergebnis:** Bei allen 7 misst die Tiefenprüfung nur **einen** Transit. Bei 4 (TOI-6698, 7176, 6671, 6653) gibt es
  Termine mit Daten, an denen nach unserer Periode ein Transit fehlt (zweimal ≥ 5σ: MISSING_DIP). Unsere Perioden sind
  dort nicht belegt; keiner der 7 ist ein Fall wie TOI-2493.01. Das Pipeline-Feld `transits` zählt erwartete
  Transitzeiten mit Daten (z. B. 3 bei TOI-6698), nicht gemessene Einbrüche.
- **Korrektur der Kennzeichnung:** „Periode: eigene“ gilt bei SAME_SINGLE nur noch, wenn die Tiefenprüfung mindestens
  zwei Transits misst und keiner fehlt (TOI-2493.01: 3 von 3, TOI-2298.01: 4 von 4). Sonst „Einzeltransit selbst
  gefunden; unsere Periode ist nicht belegt …“ und kein Evidenzwert.
  - `toi_crossmatch.py`: Felder `ownDips` / `epochsWithoutDip` aus den Berichten; `--refresh-own-transits` füllt
    sie ohne neue ExoFOP-Liste.
  - `toiCrossmatch.js` (`provenanceOf`), Tests `toiCrossmatch.test.js`, `main/tests/test_toi_crossmatch.py`.
## 2026-12-25 · Übersichtsdatei verschlankt, Sektorlisten-Meldung, PLATO

- **candidates-summary.json:** 71,1 MB (GitHub warnt ab 50 MB, Grenze 100 MB). Drei Felder stehen bei allen 9.931
  Kandidaten mit gleichem Text oder werden nur in der Kandidatenkarte gezeigt, die vorher die Detaildatei lädt:
  `earthSimilarity.method`, `rvFeasibility.method` und `.instruments`, `rvMeasurement.rule`. Sie stehen jetzt nur
  noch in `candidate-details/` (`summary_view` in `main/rv_feasibility.py`, genutzt von `publish_rv_feasibility.py`,
  `publish_dace_rv.py`, `publish_earth_similarity.py`). Einsparung etwa 6,2 MB; kein Leser im Dashboard oder in
  Python braucht die Felder aus der Übersicht. Tests in `test_candidate_rv_feasibility.py`.
- **Sektorlisten:** Die chronischen „fehlgeschlagen“-Zahlen waren das Zeitbudget (20 min je Etappe), keine Fehler;
  der Rückstand sinkt (20.12.: 1.883 offen, 25.12.: 1.047). `bin/sektorliste_nachtragen.py` (außerhalb des Repos,
  Sicherung `.bak-2026-12-25`) meldet jetzt „verschoben (Zeitbudget)“ und echte Fehler getrennt. Parameter unverändert.
- **zusatzanalysen.sh:** „character not in range“ kommt von zsh-`echo`, das `\u…` in der JSON-Ausgabe als Escape
  liest; nur die Log-Ausgabe wird abgeschnitten. Behebung (`print -r --`) erst, wenn keine Etappe läuft.
- **PLATO:** PAX (`pax.esac.esa.int/tap`) antwortet weiterhin nicht; Nachtrag der Survey-Sterne bleibt offen.

## 2026-12-25 · Größenwächter für GitHub (Schritt A)

- **Anlass:** `candidates-summary.json` 71 MB, `special/single_transits/single_transit_results.json` 65 MB,
  `survey/data/detections.json` 50 MB; GitHub lehnt Dateien über 100 MB ab.
- **Umsetzung:** Test `dashboard/tests/fileSizeGuard.test.js` prüft alle Dateien im Repo-Ordner (ohne `.git`,
  `node_modules`, `dist`): Warnung ab 85 MB im Testlog, Fehlschlag ab 95 MB. Die Dashboard-Tests laufen vor jeder
  Veröffentlichung der Etappe und im Pages-Deploy; eine zu große Datei stoppt damit die Veröffentlichung, bevor
  GitHub den Push ablehnt.
- **Nächster Schritt (B, mit Koni abgestimmt):** Teile von `candidateAssessment` nur noch in die Detaildateien,
  dafür `quality_control.py` und `candidate_lifecycle.py` auf die Detaildateien umstellen; Probelauf auf einer
  Datenkopie, bevor es live geht.
## 2026-12-25 · candidateAssessment in der Übersicht gekürzt (Schritt B)

- **Freigabe Koni:** „ok“ zu A (Größenwächter, PR #113) und B.
- **Umsetzung:** `main/summary_fields.py` legt fest, welche Teile von `candidateAssessment` nur in der Detaildatei
  stehen: `validations`, `interpretation`, `screenedComponents`, `reviewFlags`, `policySha256`, `externalChecks`.
  Score, Status, Basis, Version, Punktsummen und die archivierte lokale Messung bleiben in der Übersicht.
  - Schreiber: `dashboard/build_dashboard_data.py` (`candidate_summary_record`), `main/validation_checks.py`,
    `main/manual_verdicts.py` schreiben die gekürzte Fassung in die Übersicht, die volle in die Detaildatei.
  - Archiv-Gedächtnis: `candidate_lifecycle.archived_signals()` nimmt die volle Bewertung archivierter Signale aus der
    Detaildatei (gleiche Basis), sonst gingen ihre langen Teile verloren.
  - Qualitätskontrolle (`quality_control.py`) und `pipelineConsistency.test.js`: Detaildatei = volle Bewertung,
    Übersicht = gekürzte; bis die nächste Etappe neu schreibt, wird auch die volle Fassung in der Übersicht akzeptiert.
  - Dashboard: die gekürzten Teile liest nur die Kandidatenkarte, die vorher die Detaildatei lädt.
- **Probelauf** auf dem veröffentlichten Datenstand (`data_branch.py pull` im Arbeitsordner, nicht in der Pipeline):
  0 Verstöße gegen die QC-Bedingung, alle 95 archivierten Signale behalten die volle Bewertung, Größe
  71,2 → 61,3 MB, zusammen mit #112 → 55,0 MB.
- **Tests:** neu `test_summary_fields.py`, erweitert `test_candidate_lifecycle.py`, `test_validation_checks.py`;
  45 Python-Tests grün; Dashboard 269/270 grün, der eine Fehlschlag (Matrix gegen veröffentlichte Daten) tritt
  wegen der laufenden Etappe auch ohne die Änderung auf.

## 2026-12-25 · Übersicht der Filter- und Ranking-Methoden, Plan erweiterte Validierung

- **Auftrag Koni:** erweiterte wissenschaftliche Kandidatenvalidierung (Hypothesenvergleich H1–H4, weitere Methoden,
  Testkandidat TIC 181058659, P = 53,658862 d) – zuerst Bestandsaufnahme und Plan; dazu eine Übersicht aller
  Methoden, mit denen wir filtern und ranken.
- **Dateien:** `main/docs/FILTER_UND_RANKING.md` (35 Methoden nach Rolle Filter / Score / Rang / Info),
  `special/hypothesis_vetting/PLAN.md` (Bestandsaufnahme, Lücken, Plan in 9 Schritten).
- **Befund Testkandidat:** nur QLP-Daten (8 Sektoren); vorhandene Tiefenprüfung bereits AUFFAELLIG (Centroid 20σ,
  T14 21,8 h gegen höchstens 4,9 h, Tiefen uneinheitlich, SAP-Tiefe doppelt so groß wie erwartet, alle Ereignisse an
  Lücken), HZ-Stufe D.
- **Umgebung:** eigene conda-Umgebung `vetting` für TLS, batman, celerite2, PyWavelets, emcee, dynesty (Freigabe
  Koni); die Pipeline-Umgebung `tess` bleibt unverändert.

## 2026-12-25 · Sternkarten: Sterne im laufenden TESS-Sektor markiert

- **Wunsch Koni:** Sterne in den Sternkarten vorübergehend markieren, solange TESS sie im laufenden Sektor beobachtet.
- **Umsetzung:** `dashboard/src/logic/liveSector.js` bestimmt den laufenden Sektor aus der Missionstabelle
  (`state.js`, tess-point, bis S121) nach dem Datum des Betrachters und markiert Sterne, deren tess-point-Footprint
  (`plannedSectors` / `currentSector` aus `main/publish_tess_recheck.py`) ihn enthält. 2D-Karte: gestrichelter
  hellblauer Ring; 3D-Karte: hellblauer Ring; Legende mit Sektor, Ende und Anzahl (`liveSectorLegend.js`). Nach dem
  Sektorende verschwindet die Markierung ohne neuen Datenstand. Nur Anzeige, keine Evidenz.
- **Stand 25.12.2026:** Sektor 112 (22.12.2026–17.01.2027).
- **Befund nebenbei:** `summary.tess` aus `build_dashboard_data.py` (fest eingetragene Tabelle) endet bei S107 und
  kennt keinen laufenden Sektor; das Dashboard nutzt dafür die Tabelle in `state.js`, die Kandidatenfelder kommen
  aus tess-point. Die alte Tabelle ist damit überholt, aber noch nicht entfernt.
- **Tests:** `dashboard/tests/liveSector.test.js`.

## 2026-12-25 · Deploy blockiert durch Prüfsumme in validation_checks.py – behoben

- **Befund:** Der Pages-Deploy nach #116 scheiterte in der wissenschaftlichen Qualitätskontrolle mit 847 Fehlern
  (`data_TIC_*`), genau den Kandidaten mit Validierungsprüfungen. Ursache: `validation_checks.py` stempelt jedes
  Ergebnis mit der SHA-256 der eigenen Datei (`externalChecks.policySha256`); #114 hatte zwei Zeilen darin geändert.
  Die veröffentlichten Daten (Etappe mit altem Code) trugen die alte Prüfsumme, die Qualitätskontrolle rechnete mit
  der neuen. Live blieb der Stand von #113.
- **Behebung:** `main/validation_checks.py` byte-genau auf den Stand vor #114 zurückgesetzt (Prüfsumme wieder
  `9d287f32…`). Die Kürzung von `candidateAssessment` machen weiter `build_dashboard_data.py` und
  `manual_verdicts.py`; die 847 Zeilen aus `validation_checks.py` behalten die volle Fassung in der Übersicht, was die
  Qualitätskontrolle akzeptiert (etwa 1 MB).
- **Geprüft:** `quality_control.data_checks()` lokal auf dem veröffentlichten Datenstand (`dashboard-data` 0ecc1fc):
  9.931 Prüfungen, 0 fehlgeschlagen; Python-Tests grün.
- **Lehre:** `validation_checks.py` und `candidate_assessment.py` nicht nebenbei ändern – jede Änderung der Datei
  ändert die Prüfsumme aller Ergebnisse und blockiert Deploys bis zur nächsten Etappe.

## 2026-12-25/26 · Benchmark-Framework, Pilotlauf mit 40 Sternen

- **Auftrag Koni:** wissenschaftliches Benchmark- und Validierungsframework (Referenzdatensatz, Injektionen,
  Entwicklung/Test je Stern, Precision/Recall/F1/Falschalarmrate, Ablation, Schwellen nur auf Entwicklung),
  Pilot mit 40 Sternen vor der Skalierung.
- **Vorhanden war:** Survey-Injektion (Vollständigkeit, 2.524 Versuche), Audit der 7 Kontrollplaneten (kein
  Blindtest), 20 Handprüfungsfälle, Regressionskontrollen der Qualitätskontrolle. Neu: `special/benchmark/`
  (siehe README dort).
- **Pilot-Ergebnis:** SDE-Schwelle verwirft echte Planeten (4/10 an der richtigen Periode, SNR bis 218, SDE 2,5–6,6);
  Sekundäreinbruch-Veto wirksamste Prüfung; Schwellenoptimierung überangepasst (Entwicklung P 1,0/R 0,4, Test
  P 0,25/R 0,2) – keine Änderung an der Produktion.
- **Ergebnisse:** `special/benchmark/results/pilot_2026-12-25_standard`, `…_relaxed_sde`.

## 2026-12-26 · Laufender TESS-Sektor: silbergrau in den Karten, grüner Punkt an den Kandidaten

- **Wunsch Koni:** Sterne im laufenden Sektor silbergrau; an den Kandidaten im Dashboard ein kleines grünes Licht,
  bis TESS den Sektor abgeschlossen hat.
- **Umsetzung:** Ring in 2D- und 3D-Karte silbergrau (`#c0c6cc`); grüner, leicht pulsierender Punkt
  (`liveSectorDot` in `logic/liveSector.js`) in der Kandidatenliste, der Tier-Liste und im Titel der Kandidatenkarte,
  Tooltip mit Sektor und Ende; ohne Animation bei „Bewegung reduzieren“. Beides verschwindet mit dem Sektorende.
- **Tests:** `dashboard/tests/liveSector.test.js` erweitert.

## 2026-12-26 · Filter „TESS beobachtet gerade“ für Karte und Liste

- **Hinweis Koni:** Die Sterne im laufenden Sektor ließen sich auf der Karte nicht gezielt auswählen.
- **Umsetzung:** Farbfilter `live-sector` (`candidateMatchesColorFilter`, `logic/candidateFilters.js`); der
  Legendeneintrag der Sternkarte ist jetzt ein Filterknopf wie die übrigen, dazu ein Eintrag im Menü „Weitere
  Filter“ der Kandidatenliste (DE/EN/FR). Karte und Liste zeigen dann nur diese Sterne.
- **Wöchentliche Sektorprüfung (Pipeline, außerhalb des Repos):** `bin/kwarves_pipeline.sh` holt neue TESS-Sektoren
  jetzt in jeder Etappe, wenn die letzte erfolgreiche Prüfung (`logs/sektoren_zuletzt.txt`) älter als 7 Tage ist; ein
  fehlgeschlagener Download bricht die Etappe nicht ab. Grund: Der Monatslauf (3. um 02:41) gab bei laufender
  Etappe auf und lief nie (launchd runs = 0). Sicherung `bin/kwarves_pipeline.sh.bak-2026-12-26`; Logik in 6 Fällen
  getestet, Austausch per Umbenennen.
- **Tests:** `liveSector.test.js`, `candidateFilters.test.js` (Liste der Filterknöpfe).

## 2026-12-26 · Deploy von #121 gescheitert – gebaute Seite und Legendentest nachgezogen

- **Befund:** Der Build-Schritt des Deploys scheiterte an zwei Dashboard-Tests: `pipelineConsistency` verlangt in der
  eingecheckten gebauten Seite `dashboard/index.html` dieselbe Zahl Filterknöpfe wie in `index.src.html` (14 statt
  15), `colorFilterControls` eine feste Liste der Legendenfilter. Live blieb der Stand von #120.
- **Behebung:** `dashboard/index.html` und Bundle aus `dist/` übernommen (wie zuletzt am 09.12.), Legendenliste um
  `live-sector` ergänzt.
- **Geprüft:** komplette Testsuite mit veröffentlichten Daten: 275/276 grün; der eine Fehlschlag vergleicht die lokale
  Matrix mit den veröffentlichten Daten, läuft nur auf dem Mac und scheitert, solange eine Etappe die Matrix neu schreibt.
- **Lehre:** vor einem PR mit Änderungen an `index.src.html` immer die komplette Testsuite laufen lassen und
  `dashboard/index.html` samt Bundle neu bauen.

## 2026-12-26 · Filterknopf „TESS beobachtet gerade“ auf dem iPhone

- **Befund Koni:** Auf dem iPhone reagierte nur dieser Legendenknopf nicht; „Rot = FP/Rejected“ funktionierte, die
  neue Fassung war geladen. In Chrome, WebKit (Playwright 1.49.1) und der iPhone-Nachbildung funktionierte er.
- **Vermutete Ursache:** Der lange Text enthielt Zahlen und ein Datum („Sektor 112, bis 17.01.2027: 729 Sterne“);
  Safari auf iOS macht solche Stellen zu antippbaren Verweisen, die den Tipp abfangen (in keiner Testumgebung
  nachstellbar).
- **Behebung:** `<meta name="format-detection" content="telephone=no, date=no, address=no, email=no">`; kurzer Text
  „TESS beobachtet gerade (729)“, Sektor und Ende im Tooltip; innere Teile des Knopfs ohne eigene Tipps
  (`pointer-events: none`); Punkt davor deutlich sichtbar. Gebaute Seite neu übernommen.
- **Geprüft:** komplette Testsuite mit aktuellem Datenstand 276/276; WebKit-iPhone-Tipp: 9.924 → 729 Punkte, Knopf aktiv.
  Bestätigung auf dem echten iPhone steht aus.

## 2026-12-26 · Legende: „Weißer Ring“ ist jetzt der Filter für den laufenden TESS-Sektor

- **Hinweis Koni:** Auf dem iPhone wirken die Sektorringe weiß; in der Legende stand „Weisser Ring = ausgewählt“ als
  reiner Text ohne Funktion, der eigentliche Filterknopf hieß anders und wurde nicht als derselbe erkannt.
- **Umsetzung:** Der Filterknopf steht an der Stelle des alten Textfelds und heißt „Weißer Ring = TESS beobachtet
  gerade (729)“; die Ringe in 2D- und 3D-Karte sind weiß (`#f1f5f9`); der ausgewählte Stern heißt in Legende und
  Seitenleiste „Leuchtender Punkt = ausgewählt“ (DE/EN/FR). Gebaute Seite neu.
- **Geprüft:** Testsuite 276/276; WebKit-iPhone: Antippen 9.924 → 729 Punkte, Knopf aktiv.

## 2026-12-26 · Benchmark-Lauf mit 364 Sternen und 200 Injektionen

- **Auftrag Koni:** großer Lauf mit den 64 vorhandenen Planetensternen (36 weitere scheiterten am MAST-Download).
- **Erweiterungen:** `download_lightcurves.py` (fehlende Lichtkurven in den lightkurve-Cache auf „Astro“),
  Referenzdatensatz Version 2 (liest auch den Cache, Pilot eingefroren), `run_benchmark.py` liest den Cache.
- **Ergebnis:** siehe `special/benchmark/README.md` – heutiges Verfahren Test P 0,38/R 0,45; SDE-Schwelle 7 verwirft
  Planeten ohne Fehlalarme zu verhindern; ≥ 4 Transits senkt Fehlalarme stark; optimierte Regel Test P 0,61/R 0,38;
  Injektionen: erdgroße Planeten mit P ≥ 10 d werden nicht gefunden. Keine Änderung an der Produktion.

## 2026-12-26 · Prüfbaum zeigt alle Methoden

- **Auftrag Koni:** Prüfbaum umbauen (vorher nur 12 Lichtkurvenprüfungen; Validierungen, Katalog, Gaia, HZ-Prüfkette
  fehlten).
- **Umsetzung:** `dashboard/src/logic/fullCheckTree.js` stellt die Methoden aus `main/docs/FILTER_UND_RANKING.md` in
  sechs Gruppen zusammen (Lichtkurve, Validierungen 4 × 10 Punkte, Katalog und Urteile, Gaia, HZ-Prüfkette,
  weitere Angaben ohne Punkte), je mit Status (bestanden / Warnung / nicht bestanden / nicht geprüft / nicht
  anwendbar / Angabe), Messwert und Quelle. Nur Anzeige: Entscheidung und Evidenz-Heatmap unverändert. „Nicht
  geprüft“ erscheint nie als bestanden; Morphologie ist als Lücke ohne Werkzeug gekennzeichnet.
- **Beispiel TIC 181058659:** Lichtkurve überwiegend ✓, aber HZ-Vorprüfung ✗ (CENTROID, GAPS, DURATION, DEPTH,
  ODD_EVEN), HZ-Stufe D, Lichtschwerpunkt/Aktivität/Morphologie nicht geprüft – vorher nicht sichtbar.
- **Tests:** `dashboard/tests/fullCheckTree.test.js`; komplette Suite 280/280.

## 2026-12-26 · Hypothesenvergleich H0–H4 mit Validierung an bekannten Fällen

- **Auftrag Koni:** Hypothesenvergleich starten (Transit, Doppelstern, Aktivität, Instrument), Test an TIC 181058659.
- **Umsetzung:** `special/hypothesis_vetting/` mit `data.py` (alle lokalen Sektoren, Lückenprüfung mit `near_gap`),
  `compare.py` (sechs Modelle, BIC/AICc, Vorbehalte) und `validate.py` (Benchmark-Entwicklungssterne). Nur lesen und
  rechnen, eigene Umgebung `vetting`.
- **Ergebnis TIC 181058659:** unentschieden. Ein Fenster (S99) trägt 57 % der Verbesserung. Der Transit-Fit ist nicht
  planetenkonform (Dichte 0,001-fach, 35 h).
- **Validierung (20 Entwicklungssterne):** Version 1 hatte 3 falsche Transit-Urteile. Danach Physik-Vorbehalte
  (Dichte, 22 R⊕) und eine relative Ereignisregel. Endstand: kein falsches Planet-Urteil, 2 / 5 Planeten und
  1 / 5 Doppelsterne richtig, Rest unentschieden. Details und offene Punkte in `special/hypothesis_vetting/README.md`.
  Testdatensatz unberührt. Keine Änderung an Bewertung oder Produktion.

## 2026-12-27 · Sternkarte: weißer Punkt statt weißem Ring für den laufenden TESS-Sektor

- **Hinweis Koni:** Die weißen Ringe wirken übertrieben.
- **Umsetzung:** In der 2D-Karte steht jetzt ein kleiner weißer Punkt (Radius 1,5 px) oben rechts am Stern. In der
  3D-Karte ist es ein Punkt am Rand des Sprites, damit der Stern sichtbar bleibt. Legende und Hilfetext heißen jetzt
  „Weißer Punkt = TESS beobachtet gerade“ (DE/EN/FR). Die Filterfunktion ist unverändert. Gebaute Seite neu.
- **Geprüft:** Testsuite 280/280; WebKit-iPhone-Bildschirmfoto: Punkte sichtbar, Legende „(729)“.

## 2026-12-27 · Sektor-Punkte kleiner

- **Hinweis Koni:** Die Punkte sollen noch kleiner sein.
- **Umsetzung:** 2D-Punkt hat jetzt Radius 1,0 px statt 1,5 px, der 3D-Punkt im Sprite 5 statt 8 (von 64). Gebaute Seite neu.
- **Geprüft:** Testsuite 280/280; WebKit-iPhone-Bildschirmfoto: Punkte kleiner, weiterhin erkennbar.

## 2026-12-27 · Sektor-Punkte auf 0,5 px

- **Hinweis Koni:** Die Punkte sollen noch kleiner sein (gewünscht 0,1 px; nach Rückfrage 0,5 px, weil 0,1 px unsichtbar wäre).
- **Umsetzung:** 2D-Punkt mit Radius 0,5 px statt 1,0 px, 3D-Punkt im Sprite 3 statt 5 (von 64). Gebaute Seite neu.
- **Geprüft:** Testsuite 280/280; WebKit-iPhone-Bildschirmfoto: feine Punkte, noch sichtbar.

## 2026-12-27 · Pipeline: Zeitgrenze für Sektorprüfung und Lichtkurven-Download

- **Befund:** Die Etappe vom 26.12. 12:20 hing 21,5 h in der wöchentlichen Sektorprüfung (`check_new_tess_sectors.py`).
  Die MAST-Katalogabfrage antwortete nicht (389 Zeitüberschreitungen, 652 von 9.836 Sternen). Matrix und Evidenz
  wurden seit der Etappe vom 26.12. 00:23 nicht neu berechnet.
- **Umsetzung (außerhalb des Repos):** In `bin/kwarves_pipeline.sh` (Backup `.bak-2026-12-27`) neue Funktion
  `mit_zeitgrenze`: Sektorprüfung höchstens 45 min, Lichtkurven-Download höchstens 60 min. Danach geht die Etappe mit
  dem bekannten Stand weiter, und die nächste Woche versucht es erneut. Hängende Etappe mit Freigabe von Koni beendet,
  verwaiste Sperre `logs/pipeline.lock` entfernt.
- **Offen:** Nach einem Abbruch beginnt die Sektorprüfung wieder von vorn. Solange MAST langsam ist, schafft sie je
  Woche nur einen Teil der Sterne.

## 2026-12-27 · Kandidatenkarte: Bewertung mit Matrix und Prüfbaum standardmäßig offen

- **Hinweis Koni:** Baumstruktur und Matrix sind an den einzelnen Kandidaten nicht mehr zu sehen.
- **Befund:** Die Inhalte waren vorhanden, aber doppelt zugeklappt: Der Abschnitt „Bewertung und Begründung“ war
  standardmäßig geschlossen (seit #16), und darin war „Lokale Gesamtbewertung“ ebenfalls geschlossen.
- **Umsetzung:** Beides ist jetzt standardmäßig offen. Zugeklappt bleibt es nur, wenn man es selbst schließt.
  Gebaute Seite neu.
- **Geprüft:** Testsuite 280/280; WebKit-iPhone: beim Öffnen eines Kandidaten sind Matrix, Prüfbaum und
  Evidenz-Heatmap sichtbar.

## 2026-12-27 · Archiv-Check: Ausfall von MAST und Gaia ohne Fehlermail

- **Hinweis Koni:** Mail „Astro Dashboard: Some jobs were not successful“ (Job `watch`).
- **Befund:** Der geplante Archiv-Check scheiterte am 27.12. dreimal (09:52, 14:42, 17:14), weil MAST („read operation
  timed out“) und das Gaia-Archiv nicht erreichbar waren. `update_archive_data.py` beendete sich dann mit Code 1, der
  Bau wurde übersprungen, und GitHub schickte eine Fehlermail. Die Webseite war nicht betroffen.
- **Umsetzung:** Sind beide Archive nicht erreichbar, schreibt das Skript eine Warnung, lässt die Archivangaben
  unverändert und endet mit Code 0. Fehlende Antworten werden nicht als Ergebnis gewertet; der nächste geplante Lauf
  versucht es erneut.
- **Geprüft:** Simulierter Ausfall beider Archive: Rückgabe 0, `candidates-summary.json` unverändert.

## 2026-12-27 · Erste Etappe mit Zeitgrenze (27.12. 10:59–21:14)

- **Sektorprüfung:** nach 45 min abgebrochen (Zeitgrenze), weiter mit dem bekannten Stand.
- **Lichtkurven-Download:** nach 60 min abgebrochen. Offen sind 23.293 Sektoren bei 5.413 Kandidaten. Die nächste
  Woche versucht es erneut.
- **Survey-Import:** 0 neu (7.878 schon in der Matrix, 136 bekannte Planeten, 112 TOIs, 41 bekannte Fehlalarme).
- **Sektorliste:** 38 nachgetragen, 975 verschoben (Zeitbudget), 0 fehlgeschlagen.
- **Neubewertung:** 157 min. Wissenschaftliche Qualitätskontrolle bestanden. Matrix mit 9.931 Kandidaten.
- **Dashboard-Tests:** 280/280. Veröffentlicht als `2b3cb4d639`, Deploy erfolgreich.
- **Hinweis:** `dashboard/candidates-summary.json` 52,5 MB und `special/single_transits/single_transit_results.json`
  62,3 MB liegen über der GitHub-Empfehlung von 50 MB. Die eigene Größenwache warnt erst ab 85 MB.
## 2026-12-28 · Sektorlisten statt Einzelabfrage je Stern (`main/tess_sector_lists.py`)

- **Auftrag Koni:** Neue TESS-Sektoren trotz langsamem MAST verarbeiten („ja bau das so“).
- **Befund:** `check_new_tess_sectors.py` fragt jeden der 9.836 Sterne einzeln ab (Blöcke zu 20, 15 s Pause). Mit der
  Zeitgrenze von 45 min schafft es etwa 80 Sterne und beginnt nach jedem Abbruch wieder von vorn.
- **Umsetzung:** Neues Skript lädt die Sammel-Downloadlisten von MAST, eine pro Sektor (SPOC 2-min S1–109, TESS-SPOC
  S1–86). Fertige Listen bleiben im Zwischenspeicher `/Volumes/Astro/tess_sector_lists`; neu geholt werden nur
  fehlende Listen und die beiden neuesten Sektoren. Danach trägt es die Sektoren in `tess_sector_inventory` ein (gleiche
  Regeln wie `save_inventory`: nur hinzufügen, neue Sektoren → `RECHECK_NEW_SECTOR`). Fehlende Lichtkurven lädt es
  direkt in die lightkurve-Ablage, HZ-Kandidaten zuerst, dann nach Evidenz. Bei Zeitgrenze hört es sauber auf; vorhandene
  Dateien werden übersprungen, also kein Neubeginn. Die Einzelabfrage bleibt als Rückfallweg erhalten.
- **Probeläufe (ohne Schreiben):** In 60 min 81 von 109 SPOC- und 25 von 86 TESS-SPOC-Listen (MAST zeitweise 503).
  Ergebnis: 146 Sterne mit Sektoren, die im Inventar fehlen; nur 72 Lichtkurven-Sektoren bei 25 Sternen fehlen lokal.
  Die bisherige Zahl von 23.293 fehlenden Sektoren zählte auch QLP und andere Produkte mit, die der Download gar
  nicht lädt.
- **Tests:** `main/tests/test_tess_sector_lists.py` (6, ohne Netzwerk).
- **Offen:** Umstellung der Etappe in `bin/kwarves_pipeline.sh` erst nach Freigabe.

## 2026-12-28 · Etappe auf Sektorlisten umgestellt, AWS-Kopie als Ausweichquelle

- **Auftrag Koni:** #134 und die Umstellung der Etappe zusammen („zusammen“), dann Alternativen zu MAST einbauen
  („ja“) und dokumentieren.
- **Etappe:** In `bin/kwarves_pipeline.sh` (außerhalb des Repos, Backup `.bak-2026-12-28`) ersetzt der Schritt
  „TESS-Sektorlisten: neue Sektoren und fehlende Lichtkurven“ (`main/tess_sector_lists.py`, 30 min Budget, 40 min
  harte Grenze, Bericht `logs/sektorlisten_<STAMP>.json`) die wöchentliche Einzelabfrage und den alten Download. Er
  läuft in jeder Etappe.
- **AWS-Kopie:** Das MAST-Archiv liegt auch auf AWS Open Data (Bucket `stpubdata`, ohne Anmeldung, eigene Server).
  Lichtkurven kommen jetzt zuerst von dort, nur fehlende von MAST. Sind MAST-Verzeichnis oder -Liste nicht
  erreichbar, liest das Skript die Dateiliste des Sektors bei AWS.
- **Live-Test:** Download SPOC und TESS-SPOC je ~1 s; AWS kennt SPOC S1–110 (MAST-Listen bis 109) und TESS-SPOC
  S1–81 (MAST bis 86). Dateiliste S96 bei AWS = MAST-Liste (12.994 Lichtkurven, gleiche Sterne).
- **Doku:** `main/docs/tess_sector_lists.md` (Quellen, Reihenfolge, Ablauf), `main/docs/README_MAIN_SCRIPTS.md`.
- **Tests:** `main/tests/test_tess_sector_lists.py` 9/9 (neu: AWS-Pfade, AWS vor MAST, Listen-Ausweichweg).
- **Weitere Alternativen (nicht umgesetzt):** Gaia über VizieR (CDS/Harvard) oder die AWS-Kopie als Ausweichquelle
  für den Archiv-Check auf GitHub. Für TESS-Lichtkurven gibt es außer MAST und der AWS-Kopie keine vollständige Quelle.
## 2026-12-28 · Matrix und Prüfbaum: zugeklappter Zustand wird nicht mehr gespeichert

- **Hinweis Koni:** Matrix und Prüfbaum sind wieder bei allen Kandidaten unsichtbar.
- **Befund:** In einem frischen Browser waren sie sichtbar (4 Kandidaten geprüft). „Lokale Gesamtbewertung“ hat sich
  aber das Zuklappen dauerhaft gemerkt (`localStorage` `kwarves_fd_collapsed`). Vor #131 war sie standardmäßig zu und
  musste angetippt werden; seit #131 ist sie offen, und dasselbe Antippen schloss sie für alle Kandidaten.
  Nachgestellt: Mit gespeichertem „1“ fehlen Matrix und Prüfbaum auf der Live-Seite.
- **Umsetzung:** Der Zustand wird nicht mehr gespeichert und ein alter Wert gelöscht. Die Gesamtbewertung ist bei jedem
  Kandidaten offen; Zuklappen gilt nur für den gerade gezeigten.
- **Geprüft:** Testsuite 280/280 (mit aktuellem Datenstand); WebKit-iPhone mit gespeichertem „zugeklappt“: Matrix und
  Prüfbaum sichtbar.

## 2026-12-28 · Hypothesenvergleich am Testdatensatz

- **Auftrag Koni:** offene Punkte abarbeiten.
- **Lauf:** `validate.py --split test` (neue Option), je Klasse 10 Sterne, Verfahren unverändert seit der Entwicklung.
- **Ergebnis:** Kein falsches Planet-Urteil (0 von 30 Nicht-Planeten). Planeten 4 / 10 richtig, Doppelsterne 7 / 10,
  Aktivität 1 / 10, Kontrollsterne 10 / 10 unentschieden. Bei 3 echten Planeten gewinnt aber H3 (Aktivität):
  ein H3-Urteil ist kein Beleg gegen einen Planeten. Details in `special/hypothesis_vetting/README.md`.
- **Folgerung:** nur als Zusatzhinweis nutzbar, keine Punkte, kein Ausschluss. Der Testdatensatz ist verbraucht.
## 2026-12-28 · Bestätigte Planeten grau; alte TESS-Sektortabelle entfernt

- **Entscheidung Koni:** bestätigte Planeten grau statt hellgrün; alte Tabelle `TESS_SECTOR_SCHEDULE` entfernen.
- **Farbe:** Karte grau mit Ring (`#94a3b8`), Plaketten und Archivkarte `#64748b`, Legende „Grau mit Ring = bestätigter
  Planet (Katalog)“ (vorher fälschlich „(TOI)“), Texte DE/EN/FR. So verwechselt man sie nicht mehr mit unseren grünen
  Kandidaten; die Bestätigung stammt aus dem Katalog, nicht aus unserer Evidenz.
- **Sektortabelle:** `dashboard/build_dashboard_data.py` nimmt die Sektordaten jetzt aus tess-point
  (`main/tess_schedule.build_schedule`, S97–S134), wie Sternkarte und `publish_tess_recheck.py`. Die von Hand gepflegte
  Tabelle endete bei S107 mit abweichenden Daten. Ohne tess-point werden keine Sektoren geraten.
- **Tests:** `main/tests/test_build_tess_state.py` (3); Dashboard 279/280. Der eine Fehler
  (`pipelineConsistency`, Matrix gegen veröffentlichte Daten) tritt auch ohne diese Änderung auf, weil die laufende
  Etappe die lokale Matrix gerade neu schreibt.
## 2026-12-28 · Archiv-Check: Gaia über VizieR und AWS, TESS über AWS

- **Auftrag Koni:** „ja gaia auch einbauen“ (Ausweichquellen wie bei TESS).
- **Gaia:** `main/watch_astro_data.fetch_gaia_release` fragt nach ESA-TAP, AIP-TAP und der ESA-Downloadablage
  zusätzlich den VizieR-Spiegel in Harvard (Katalogsuche `*gaiadr*`, findet `I/355/gaiadr3` und später `gaiadr4`) und
  die AWS-Kopie (`gaia/gaia_drN`). Der CDS-Spiegel Straßburg antwortete nicht und ist deshalb nicht eingetragen.
- **TESS:** Antwortet die MAST-API nicht, liest der Check die neuesten 3 SPOC-Sektoren aus der AWS-Kopie. Neue Sektoren
  kommen am Ende hinzu, daher reicht das für die Frage „gibt es Neues?“.
- **Geprüft live:** ESA, AIP und Ablage simuliert aus → VizieR antwortet (DR3); zusätzlich VizieR aus → AWS antwortet;
  MAST simuliert aus → AWS findet S109/S110 in 77 s. Tests `main/tests/test_watch_fallbacks.py` (6, ohne Netzwerk).
- **Doku:** `main/docs/tess_sector_lists.md`, Abschnitt Archiv-Check.

## 2026-12-28 · Survey-Suche liest das alte QLP-Format (Version 1.3.0)

- **Befund (QLP-Benchmark):** 1.559 von 2.498 QLP-Lichtkurven der Benchmark-Sterne (62 %) lehnte die Survey-Suche als
  „unknown light-curve format“ ab: ältere QLP-Sektoren (bis etwa S55) haben nur `SAP_FLUX` und `KSPSAP_FLUX`, kein
  `SYS_RM_FLUX`. Die Produktion (`main/reassess_v3.py`) liest sie seit 2026-12-19 mit `SAP_FLUX`.
- **Auftrag Koni:** „ja qlp format einbauen“; Version erhöhen, damit alle Sterne neu durchsucht werden.
- **Umsetzung:** `survey/search.load_product` nimmt bei alten QLP-Sektoren `SAP_FLUX` (nicht das Spline-geglättete
  `KSPSAP_FLUX`, das lange oder tiefe Transits abschwächt). Ohne zweiten Fluss gibt es für diesen Sektor keinen
  SAP/PDCSAP-Vergleich (`sap` fehlt, `legacySapOnly`); `flatten` und die Injektionen kommen damit zurecht,
  `photometry_v3` überspringt solche Sektoren beim Vergleich. `survey/config.VERSION` 1.2.0 → 1.3.0: Der Survey auf
  GitHub durchsucht damit alle Sterne ein zweites Mal (`--redo`).
- **Geprüft:** `main/tests/test_qlp_legacy.py` (3 neue Survey-Tests) und `test_candidate_survey.py`: 34/34. Echte
  Dateien: 22 Planetensterne hatten ≥ 3 abgelehnte alte Sektoren; bei drei davon werden jetzt 4–5 statt 1–2 Sektoren
  gelesen (0 unlesbar), der Planet wird bei diesen dreien aber weiterhin nicht gefunden.
- **Offen:** QLP-Benchmark mit Version 1.3.0 wiederholen, dann Entscheidung über die 1.078 Kandidaten ohne SPOC-Daten.
## 2026-12-28 · Bestätigte Planeten wieder grün, ein einziges Grün

- **Hinweis Koni:** „mach alle bestätigen grün nicht 2 farbversion“.
- **Umsetzung:** Bestätigte Planeten (Katalog) haben überall dasselbe Grün `#4ade80`: Karte mit Ring, Legende, Plaketten
  (dunkle Schrift), Archivkarte und Kennzahl. Vorher gab es Hellgrün auf der Karte und Dunkelgrün `#08713f` in Liste und
  Plaketten, nach #138 kurzzeitig Grau. Texte „Grün mit Ring = bestätigter Planet (Katalog)“, „Grün · bestätigt laut
  Katalog“ (DE/EN/FR).
- **Geprüft:** Dashboard 279/280 (der eine Fehler `pipelineConsistency` kommt von der laufenden Etappe, siehe oben);
  Bildschirmfoto: acht grüne Punkte mit Ring um die Sonne.

## 2026-12-28 · Benchmark: Bestätigungslauf der Schwellen und QLP-Lauf

- **Auftrag Koni:** Bestätigungslauf starten, QLP erst prüfen.
- **Bestätigungslauf:** Regeln und Kriterium vorab festgelegt (Commit `f718760a`). 175 Sterne aus keinem früheren Lauf
  (`build_confirmation.py`, Lichtkurven von AWS). Regel C (SDE ≥ 5 und ≥ 4 Transits): 37 statt 33 von 49 Planeten,
  8 statt 10 Fehlalarme – bestätigt. SDE ≥ 5 allein: +5 Planeten, aber +1 Fehlalarm – nicht bestätigt. Ausnahme für
  lange Perioden: kein Gewinn. Details `special/benchmark/README.md`.
- **QLP-Lauf:** nur QLP-Daten, 364 Sterne: 14 statt 23 von 53 Planeten bei etwas weniger Fehlalarmen; 62 % der QLP-Dateien
  waren in Survey 1.2.0 unlesbar (behoben in #140). Wiederholung mit 1.3.0 offen.
- **Neue Werkzeuge:** `build_confirmation.py`, `confirm.py`, `qlp_download.py`, `run_benchmark.py --set confirm`,
  `--provider`.
- **Produktion unverändert.** Die Umstellung auf Regel C braucht eine Freigabe.

## 2026-12-28 · Survey-Suche auf Regel C umgestellt (Version 1.4.0)

- **Freigabe Koni:** „regel c übernehmen“ nach dem Bestätigungslauf (#142).
- **Umsetzung:** `survey/config.py`: `DETECTION_SDE` 7 → 5, `MIN_PERIODIC_EVENTS` 3 → 4, `VERSION` 1.3.0 → 1.4.0. Der
  Survey durchsucht damit alle Sterne neu (zusammen mit dem QLP-Format aus 1.3.0). Doku: `survey/README.md`,
  `main/docs/FILTER_UND_RANKING.md`.
- **Erwartung laut Bestätigungslauf:** mehr gefundene Planeten (37 statt 33 von 49), weniger Fehlalarme (8 statt 10).
- **Folge:** Signale mit genau 3 Transits gelten nicht mehr als periodische Kandidaten. Die Duo-Transit-Suche deckt nur
  2 Transits ab; 3-Transit-Signale bleiben als schwache Signale im Survey-Ergebnis sichtbar, werden aber nicht mehr
  in die Matrix übernommen.
- **Unverändert:** Bewertung und Score der Matrix, Tier-Liste, bereits übernommene Kandidaten.
- **Geprüft:** Survey-Tests 59/59.

## 2026-12-28 · Liste der neu bewerteten Kandidaten je Etappe

- **Auftrag Koni:** Wenn ein Kandidat neu gerankt wird, soll es eine Update-Liste geben: TIC, alter Evidenzwert, neuer
  Evidenzwert.
- **Befund:** Die Glocke zeigte nur Meldungen des Archiv-Checks auf GitHub (neue Sektoren, alter = neuer Wert); die
  Etappe schrieb keine Änderungsliste.
- **Umsetzung:** `main/evidence_changes.py` vergleicht die veröffentlichte Übersicht vor der Etappe mit der neuen:
  Evidenz-Änderung ≥ 0,1 oder geänderte Farbe/Status, dazu neue und entfernte Kandidaten; Rang vorher/nachher. Ergebnis
  in `dashboard/evidence-changes.js` (letzte 20 Etappen), oben in der Glocke angezeigt, Klick öffnet den Kandidaten.
  In `bin/kwarves_pipeline.sh` (außerhalb des Repos, Backup `.bak-2026-12-28b`): Sicherung der Übersicht nach dem
  Laden der Daten (`logs/summary_vor_etappe.json`), neuer Schritt „Evidenz-Änderungen“ vor den Dashboard-Tests.
- **Erster Eintrag:** Etappe 27.12. 22:32 gegenüber 27.12. 10:59: 10 geändert (je ±3,0 Punkte), 0 neu.
- **Tests:** `main/tests/test_evidence_changes.py` (2), `dashboard/tests/evidenceChanges.test.js` (3); Dashboard 282/283
  (der eine Fehler kommt von der laufenden Etappe); WebKit-iPhone: Liste in der Glocke sichtbar.

## 2026-12-28 · Evidenzwert am Benchmark validiert

- **Auftrag Koni:** Evidenzkonzept in den Fokus; Schritt 1 (Evidenzwert validieren) und 2 (Kalibrierung anzeigen).
- **Vorab festgelegt** (Commit `3b50e18a`): vollständiger Wert mit dem Matrix-Code für das stärkste Regel-C-Signal je
  Benchmark-Stern; Kriterium AUC voll > AUC Signal auf Test + Bestätigung.
- **Ergebnis:** 89 Signale; AUC voll 0,84 gegenüber Signal allein 0,88 – **Kriterium nicht erfüllt**. Sektorwiederholung
  bestehen alle, Lichtschwerpunkt fehlt bei 43 % der Planeten, Aktivität bestehen auch Doppelsterne, Morphologie hat
  kein Werkzeug. Kalibrierung brauchbar: Wert 80–100 → 33 von 36 echte Planeten (92 %, 78–97 %), 70–80 → 73 %,
  60–70 → 33 %. Details `special/benchmark/README.md`.
- **Werkzeug:** `special/benchmark/evidence_benchmark.py` (Matrix-Code, Archivsperre nur im Benchmark aufgehoben).
- **Produktion unverändert.**

## 2026-12-28 · Kandidatenkarte zeigt, was der Evidenzwert im Benchmark bedeutet

- **Auftrag Koni:** Schritt 2 des Evidenzkonzepts (Kalibrierung sichtbar machen).
- **Umsetzung:** `dashboard/src/logic/evidenceCalibration.js` mit der Kalibrierungstabelle aus der Validierung
  (Test + Bestätigung); im Abschnitt „Bewertung und Begründung“ steht oben „Was bedeutet der Wert?“: Anteil echter
  Planeten in der Wertstufe mit 95-%-Intervall und dem Hinweis, dass das keine Planetenwahrscheinlichkeit ist (DE/EN/FR).
  Ohne Wert erscheint nichts (ein fehlender Wert wird nicht als 0 gelesen).
- **Geprüft:** `dashboard/tests/evidenceCalibration.test.js` (3); Dashboard 285/286 (der eine Fehler kommt von der
  laufenden Etappe); WebKit-iPhone: Text sichtbar.

## 2026-12-29 · Delta-Etappe: nur Geändertes wird neu berechnet

- **Auftrag Koni:** „es soll nur das delta neu berechnet werden und integriert“.
- **Befund (Etappe 28.12./29.12.):** Jede Etappe rechnete alles neu, gut 10 h. Gaia-Astrometrie ≈ 4 h (alle ≈ 9.900 Sterne
  erneut beim Gaia-Archiv, obwohl DR3 unverändert ist), Matrix 3 × ≈ 1 h, Dashboard ≈ 1 h, Neubewertung 40 min,
  Lichtkurvenbilder 23 min. Neue Laufordner verhinderten, dass der vorhandene Fingerabdruck je Kandidat greift.
- **Umsetzung:**
  - `main/reassess_v3.py --reuse-from`: übernimmt die Ergebnisse des letzten erfolgreichen Laufs (`reassessment.json`,
    `events.csv` kopiert, `lightcurve.csv` als Hardlink, vor jedem Neuschreiben getrennt). Der Fingerabdruck
    (Kandidat inkl. Lichtkurven-Dateien, Version, Einstellungen, Photometrie-Code) entscheidet, was neu gerechnet wird.
    `run_project_reassessment.py` reicht die Option durch.
  - `special/run_all_gaia_astrometry.py --reuse-from`: übernimmt Sterne mit gleicher TIC und Gaia-ID, deren frühere
    Abfragen alle erfolgreich waren; nur der Rest wird abgefragt.
  - `main/export_native_lightcurves.py`: zeichnet ein Bild nur neu, wenn sich Lichtkurve oder Ephemeride geändert hat.
  - Pipeline (außerhalb des Repos, nach dem Merge): Delta in jeder Etappe, vollständig einmal pro Woche
    (`logs/neubewertung_voll_zuletzt.txt`) und im Monatslauf.
- **Nachweis:** `main/verify_delta.py` rechnet eine Zufallsstichprobe frisch neu: 60 von 60 identisch (Fingerabdruck,
  Evidenzwert, Ereignisse, Flags, Lichtkurve). Übernahme-Test auf echten Daten: 11 übernommen, 1 geänderter Kandidat
  neu gerechnet, alter Lauf bitgenau unverändert. Gaia: 39 übernommen, geänderte Gaia-ID neu abgefragt.
  Tests `main/tests/test_delta_reuse.py` (3); verwandte Suiten 20/20.
- **Noch nicht im Delta:** Matrix- und Dashboard-Aufbau (3 × ≈ 1 h); zweiter Schritt nach Messung der ersten Delta-Etappe.

## 2026-12-29 · Änderungsliste zeigt Kategoriewechsel

- **Hinweis Koni:** Bei geänderter Evidenz parallel prüfen, ob sich auch die Kategorie ändert (z. B. Orange → Gelb).
- **Grundsatz für das Delta:** Übernommen werden nur teure Messungen (Lichtkurven-Auswertung, Gaia-Abfragen).
  Evidenzwert, Kategorie (Farbe), Stufe und Rang werden in jeder Etappe für alle Kandidaten neu abgeleitet; so bleibt
  keine veraltete Kategorie stehen, auch bei geänderten Schwellen oder Regeln.
- **Umsetzung:** `main/evidence_changes.py` zählt Kategoriewechsel (`categoryChanged`, `categoryTransitions` wie
  `YELLOW->PURPLE`) und stellt sie in der Liste nach vorn. Die Glocke zeigt „Kategorie Orange → Violett“ mit farbigem
  Rand und die Zahl der Kategoriewechsel in der Überschrift (DE/EN/FR; YELLOW heißt im Dashboard Orange).
- **Tests:** `main/tests/test_evidence_changes.py` 3/3, `dashboard/tests/evidenceChanges.test.js` 4/4; Dashboard 287/287.

## 2026-12-29 · Morphologie-Prüfung gegen Doppelsterne (Benchmark)

- **Auftrag Koni:** zuerst Prüfungen gegen Doppelsterne, dann eine Stufe „SPC-Kandidat zur manuellen Prüfung“.
- **Vorab festgelegt** (Commit `7c24d297`): Dauerverhältnis zur maximalen Planetendauer, Form (t23/t14), Radiusverhältnis,
  Sekundäreinbruch; feste physikalische Schwellen; Kriterium AUC höher, ≤ 1 Planet ausgeschlossen, ≥ 3 Doppelsterne erkannt.
- **Ergebnis: bestätigt.** AUC 0,84 → 0,90 (Test + Bestätigung); ausgeschlossen 1 Planet, 7/14 Doppelsterne, 5/5 aktive;
  Wert 90–100 mit Morphologie: 29 von 30 echte Planeten. Details `special/benchmark/README.md`.
- **Werkzeuge:** `special/benchmark/morphology.py`, `morphology_benchmark.py`. Produktion unverändert.
- **Nächste Schritte (mit Freigabe):** Prüfung in die Produktion (`validation_checks`, Morphologie-Slot), Stufe
  „SPC-Kandidat zur manuellen Prüfung“, danach gewichtete Neuberechnung der Evidenzpunkte.

## 2026-12-29 · Doppelstern-Prüfung in die Produktion (Morphologie-Slot)

- **Freigabe Koni:** nach #148 (Benchmark bestätigt) Schritt 1: Prüfung in die Produktion.
- **Umsetzung:** `main/morphology_check.py` (derselbe Code wie im Benchmark; `special/benchmark/morphology.py` nutzt ihn).
  `validation_checks.measure` misst zusätzlich die Transitform (Trapezfit auf den nativen Lichtkurven, eine je Sektor)
  und speichert sie mit `MORPHOLOGY_VERSION` 1 sowie Sternradius und -masse aus der Survey-Zielliste. Beim Aufbau der
  Bewertung füllt `morphology_validation` den Slot: bestanden 10 Punkte, nicht bestanden 0 und `MORPHOLOGY_EB_LIKE`.
- **Keine Lücke:** Die Messversion für Lichtschwerpunkt und Aktivität bleibt 2. Ohne Formmessung bleibt der Slot wie
  bisher „nicht geprüft“; niemand verliert Punkte. Fehlende Formmessungen ergänzt der nächste Messlauf (`reusable`
  verlangt sie).
- **Geprüft:** Produktionsweg gegen Benchmark: 20 von 20 Signalen gleich eingestuft. Tests
  `main/tests/test_morphology_check.py` (4); Validierung/Bewertung 22/22; Dashboard 287/287.
- **Einführung:** `validation_checks.py` schreibt seinen Hash in die Daten. Nach dem Merge blockiert die Qualitätskontrolle
  Veröffentlichungen, bis die Daten neu erzeugt sind. Deshalb direkt danach den Workflow „Candidate validation checks“
  starten (misst alle Kandidaten neu, ergänzt die Form und veröffentlicht).
## 2026-12-29 · Etappe 04:59–16:39: erste Etappe nach Survey 1.4.0 und mit Änderungsliste

- **Survey (GitHub):** seit dem Lauf 28.12. 23:36 mit Version 1.4.0 (Regel C, QLP-Altformat); zweiter Durchgang begonnen,
  1.465 von ≈ 103.800 Sternen (51 CANDIDATE, 51 REVIEW, 53 Einzeltransite); bei ≈ 1.500 Sternen je Lauf und 4 Läufen am
  Tag dauert der Durchgang etwa zwei bis drei Wochen.
- **Sektorlisten:** 109 SPOC, 83 TESS-SPOC; 985 Sterne mit neuen Sektoren; 761 von 773 Lichtkurven geladen (707 MB,
  0 Fehler, Zeitbudget 30 min ausgeschöpft).
- **Survey-Import:** 18 von 23 Signalen übernommen; 5 scheiterten an MAST (TIC 260351540, 441736057, 230066201, 149625254,
  167755378) und kommen in der nächsten Etappe erneut. `import_survey_candidates.py` fragt noch direkt MAST ab.
- **Neubewertung** 212 min, Gaia-Astrometrie ≈ 4 h, Matrix/Dashboard erneut ≈ 1 h 15 min; QK, Tests, Veröffentlichung
  16:39 (Deploy erfolgreich).
- **Erste automatische Änderungsliste:** 310 Kandidaten mit geänderter Evidenz (154 höher, 156 niedriger), 25
  Kategoriewechsel (13 Violett → Orange, 12 Orange → Violett), 18 neu, 0 entfernt. Größte Änderung TIC 460172517:
  84,0 → 59,8.
- **Neue Kandidaten:** 10 Orange (Evidenz 43,8–62,8), 8 Violett (28,8–42,0); keiner in der Spitzengruppe.
- **Befund zum Rang:** Der Rang im Dashboard ist eine Arbeitsreihenfolge (`candidate_rank_key`: Fehlalarm, Nachbeobachtung,
  VVT, bereit, HZ/violett, Farbe, dann Evidenz), kein reiner Evidenz-Rang. Deshalb kann ein Kandidat mit höherer Evidenz
  im Rang fallen (z. B. Violett → Orange).

## 2026-12-29 · Messlauf der Validierungen: Zeitbudget je Stern

- **Befund:** Der Messlauf nach #149 (alle Kandidaten brauchen die neue Formmessung) überschritt in den ersten zwei von
  zwölf Jobs die Job-Grenze von 130 min und wurde abgebrochen, ohne Ergebnis zu schreiben. Ursache: `validation_checks run`
  prüfte das Zeitbudget nur alle 150 Sterne (ein MAST-Inventarblock); ein voller Block mit Downloads dauert länger als
  der verbleibende Puffer.
- **Umsetzung:** Budget nach jedem Stern prüfen; ein Job hört rechtzeitig auf, schreibt seine Teilergebnisse, der Rest
  folgt im nächsten Lauf. Standard im Workflow 100 → 85 min.
- **Tests:** `main/tests/test_validation_budget.py` (Abbruch mitten im Block, Teilergebnisse geschrieben);
  Validierung/Morphologie 16/16.
## 2026-12-29 · Matrix-Aufbau: Index für abgeschlossene Analyse-Läufe

- **Auftrag Koni:** Schritt 2 des Delta-Verfahrens (Matrix- und Dashboard-Aufbau).
- **Befund (Messung, nur lesend):** `merge_candidate_analyses.load_sources` las bei jedem Aufbau 350.244 JSON-Dateien von der
  externen Platte (29 min, davon 19 min Lesen und 8 min Verzeichnissuche). Sie wird pro Etappe sechsmal aufgerufen
  (Matrix und Dashboard je dreimal). Die Dateien stammen vor allem aus 38 Gaia-Astrometrie-Läufen (267.050), 11
  Neubewertungen (68.272) und 43 Gaia-Begleiter-Läufen (23.001); pro Stern zählt nur das neueste Ergebnis.
- **Umsetzung:** Für jeden abgeschlossenen Lauf (`complete.json` bzw. `published.json`) ein Index mit Datei, Stern und
  Zeitstempel (`~/astro_projects/cache/matrix_sources`, gültig solange Abschlussdatei und Zahl der Sternordner gleich
  sind). Die Auswahl „neuestes gewinnt“ läuft in derselben Reihenfolge über den Index; gelesen werden nur die Gewinner.
  `KWARVES_SOURCE_CACHE_OFF=1` schaltet auf den alten Weg.
- **Nachweis:** Echte Daten, alter Weg gegen Index: 9.957 Sterne, **0 Abweichungen**. Dauer bei parallel laufender
  Etappe 75 min gegen 13 min. Tests `main/tests/test_source_cache.py` (3, inkl. gleicher Zeitstempel und geänderter
  Läufe); `test_analysis_integration` 22/22.
- **Weiter möglich:** alte Gaia-Läufe aufräumen (wachsen um ≈ 10.000 Dateien je Etappe), restliche 13 min genauer messen.

## 2026-12-30 · Hash-Blockade nach #149 und ihre Lösung

- **Befund:** #149 änderte `validation_checks.py` und damit den Regel-Hash in `externalChecks.policySha256`. Der Messlauf,
  der die Bewertungen neu veröffentlichen sollte, scheiterte (11 von 12 Jobs am Job-Limit, Budget nur alle 150 Sterne
  geprüft). Folge: jeder Deploy ab 29.12. 18:52 abgelehnt; die Mac-Etappen 30.12. 08:45 und 10:17 brachen in der
  Vorab-Qualitätskontrolle ab (742 Kandidaten mit altem Hash).
- **Lösung (Freigabe Koni, „Beides“):** auf dem Mac unter Pipeline-Sperre `validation_checks.py publish` mit den
  vorhandenen Messungen, Qualitätskontrolle 9.994/0, Daten-Branch und Übersicht veröffentlicht (`c878b4d6`); nach dem Merge
  von #152 dasselbe noch einmal (`93136c18`). Beide Male kein Evidenzwert und keine Farbe geändert. Deploys danach
  erfolgreich.
- **Messlauf mit #152:** 10 von 12 Jobs fertig, 2 nach 130 min abgebrochen (ein Prozess hing, vermutlich MAST ohne
  Zeitgrenze); Veröffentlichung dadurch übersprungen. Die zehn Teile wurden am 31.12. mit „nur veröffentlichen“
  (`measurements_run`) veröffentlicht. Neu: harte Grenze 105 min je Messprozess im Workflow, ohne Änderung an
  `validation_checks.py` (kein neuer Hash).
- **Lehre:** Jede Änderung an `validation_checks.py` braucht einen sofortigen Neuaufbau der veröffentlichten Bewertungen.
  Offen: den Regel-Hash auf die Bewertungsregeln beschränken statt auf die ganze Datei.

## 2026-12-31 · Erste Delta-Etappen gemessen

- **Ablauf:** 30.12. 11:19–22:40 vollständige Etappe (setzt den Wochenstempel); danach drei Delta-Etappen.

  | Etappe | Dauer | Neubewertung | Gaia-Astrometrie | Matrix/Dashboard nach Gaia | Begleiter | Änderungsliste |
  |---|---|---|---|---|---|---|
  | 31.12. 00:01 | 2 h 46 min | 68 min | 9 min (10.001 übernommen, 55 abgefragt) | 16 min | 34 min | 31 geändert, 3 Kategoriewechsel (Violett → Orange), 55 neu |
  | 31.12. 04:09 | 2 h 16 min | 62 min | 10 min (10.056 / 38) | 15 min | 13 min | 17 geändert, 38 neu |
  | 31.12. 07:48 | 2 h 32 min | 54 min | 6 min (10.094 / 46) | 11 min | 45 min | 13 geändert, 46 neu |

- **Ergebnis:** gut 2–3 h statt 10–11 h. In der Etappe 07:48 wurden 188 von 10.140 Kandidaten neu gerechnet, 9.952
  übernommen; 142 Lichtkurvenbilder neu gezeichnet. QK, Tests und Veröffentlichung jeweils erfolgreich.
- **Neue Survey-Kandidaten:** 55 + 38 + 46 in drei Etappen (zweiter Survey-Durchgang mit Regel C).
- **Größte verbleibende Posten:** Neubewertungsstufen (54–68 min, darin Matrix- und Dashboard-Aufbau sowie
  Einzeltransit-Suche) und die Gaia-Begleiterprüfung (13–45 min).
- **Nachtrag 31.12.:** Die Veröffentlichung der zehn Messteile enthielt keine Formmessung: `validation_checks.star_parameters`
  liest die Survey-Zielliste mit `pandas`, das in der GitHub-Umgebung (`requirements-quality.txt`) fehlte; jede
  Formmessung brach mit „No module named 'pandas'“ ab, die alten Messungen blieben stehen (keine Bewertung geändert).
  Korrektur: `pandas==3.0.1` in `requirements-quality.txt` (keine Änderung an `validation_checks.py`, kein neuer Hash);
  danach den Messlauf neu starten.

## 2026-12-31 · Gaia-Abgleich der Sternparameter (Benchmark)

- **Auftrag Koni:** „ja mit Gaia-Abgleich anfangen“.
- **Vorab festgelegt** (Commit `0372d9d5`): Gaia-DR3-Radius (FLAME, sonst GSP-Phot) und FLAME-Masse statt TIC in der
  Morphologie-Prüfung; Kriterium nicht schlechter bei Planeten, Doppelsternen und AUC.
- **Werkzeuge:** `main/gaia_stellar.py` (Abfrage `gaiadr3.astrophysical_parameters`, ESA, Ausweichquelle AIP, lokaler
  Zwischenspeicher), `special/benchmark/gaia_stellar_benchmark.py`.
- **Ergebnis:** keine Einstufung geändert, AUC 0,898 unverändert; TIC- und Gaia-Radius weichen nur bei 95 von 7.506
  Kandidaten (1,3 %) um mehr als 20 % ab. Der fälschlich ausgeschlossene Planet K2-174 b liegt nicht am Radius.
  **Keine Umstellung der Produktion.** Nächster Ansatz: Unsicherheit des Trapezfits beim Dauermerkmal.

## 2026-12-31 · ML-Vetting: TOI-Referenzdatensatz und Vorab-Festlegung

- **Auftrag Koni:** maschinelles Lernen einsetzen; mit dem Referenzdatensatz aus den TOIs beginnen.
- **Daten:** ExoFOP-TOI-Liste (Stand 2026-12-31) mit TFOPWG-Urteilen: 2.858 gelabelte Signale (1.420 Planeten,
  1.438 Fehlalarme), fest nach Stern in Entwicklung / Test / Bestätigung (60 / 20 / 20). 19.767 Lichtkurven von AWS,
  0 Fehler. Merkmale mit dem Produktionscode (`special/ml_vetting/extract_features.py`).
- **Vorab festgelegt** (`special/ml_vetting/README.md`): logistische Regression und Gradient Boosting, nur auf
  Entwicklungsdaten trainiert und kalibriert; Einführung nur bei AUC ≥ heutiger Wert + 0,03 auf Test + Bestätigung,
  K-Zwerg-Teil nicht schlechter, Kalibrierungsfehler ≤ 0,05.
- **Beobachtung:** Morphologie-Prüfung schließt heiße Jupiter mit sehr starkem Signal wegen fester Sekundär-SNR-Schwelle
  aus; Tiefenverhältnis wäre besser (vorgemerkt).
- **Ergebnis 31.12.:** Gradient Boosting AUC 0,953 gegenüber heutigem Evidenzwert 0,729 (Test + Bestätigung; K-Zwerge
  0,973 gegenüber 0,773), Kalibrierungsfehler 0,019. Kontrolle: fehlende Sternparameter in der TOI-Tabelle hängen am
  Urteil (Radius fehlt bei 109 Fehlalarmen, 9 Planeten); ohne Sternparameter weiter AUC 0,941. Unabhängige Prüfung am
  eigenen Benchmark vorab festgelegt (`special/ml_vetting/README.md`). Produktion unverändert.
- **Unabhängige Prüfung 31.12. (eigener Benchmark, 56 Signale): nicht bestätigt.** AUC Modell 0,902 gegenüber heute
  0,840, aber 2 echte Planeten deutlich zu niedrig (heute 1). Keine Einführung; nächster Schritt: breitere
  Trainingsdaten, Kombination beider Verfahren, vorausschauende Prüfung an neu beurteilten TOIs.

## 2026-12-31 – Dashboard-Tests nach Wiederherstellung der Morphologie-Bewertungen

- **Ziel:** Deploy 53018536249 war am Build-Job gescheitert, nachdem die Bewertungen mit Morphologie wiederhergestellt
  wurden (Commit `98920eb7`). Die Daten waren korrekt; zwei Dashboard-Tests passten nicht dazu.
- **Ursache:** (1) Der neue Fehlertext der Doppelstern-Prüfung („Transitform spricht für einen Doppelstern …“) hatte
  keine englische und französische Übersetzung. (2) `pipelineConsistency.test.js` erwartete Evidenzwerte ≤ 90; mit
  bestandenen Validierungen sind seit der Evidenzpolitik (60 Signal + 4 × 10 Validierung) bis zu 100 Punkte möglich.
- **Änderung:** Übersetzung in `dashboard/src/logic/pipelineText.js`; Testgrenze auf 100; Seite neu gebaut.
  Keine Änderung an Daten, Score, Farben oder Tier-Liste.
- **Ergebnis:** Dashboard-Tests 286 bestanden. Ein Test schlägt nur lokal fehl: Er vergleicht die lokale Matrix-CSV
  mit der veröffentlichten Übersicht (`decision_reason`). Die lokale Matrix stammt noch aus der Etappe vor dem
  Neuaufbau; die nächste Etappe gleicht sie an. In GitHub Actions gibt es die lokale Matrix nicht, dort wird der
  Vergleich übersprungen.

## 2027-01-01 – Messlauf und Etappe überschreiben sich nicht mehr; Prüfwert nur über die Regeln

- **Ziel:** Zwei Ursachen der Blockaden vom 25.12., 30.12. und 31.12. beheben (Freigabe des Nutzers).
  (1) Der Messlauf auf GitHub veröffentlichte die Bewertungen selbst. Eine Etappe, die vorher gestartet war,
  überschrieb sie danach mit alten Messungen, und die nächste Etappe scheiterte in der Vorprüfung, weil
  `validation_checks.json` und die veröffentlichten Bewertungen nicht mehr zusammenpassten.
  (2) `validation_checks.py` stempelte die SHA-256 der ganzen Datei in jede Bewertung. Jede Änderung an Mess- oder
  Veröffentlichungscode machte alle Bewertungen ungültig und blockierte die Deploys bis zu einem Neuaufbau.
- **Vorgehen:**
  - Der Messlauf (`.github/workflows/validation-checks.yml`) schreibt nur noch `main/data/validation_checks_incoming.json`
    und committet diese Datei. Er baut keine Bewertungen mehr, pusht nicht auf den Daten-Branch und stößt keinen Deploy an.
  - Neuer Befehl `validation_checks.py adopt`: übernimmt neuere Einträge aus der Eingangsdatei nach
    `validation_checks.json`. Er läuft als Schritt 2 in `run_project_reassessment.py`, nach der Vorprüfung des
    veröffentlichten Stands und vor dem Matrixlauf. Bewertungen und Messungen kommen so immer aus derselben Etappe.
    Die Eingangsdatei bleibt liegen; eine zweite Übernahme ändert nichts.
  - `run` verwendet Einträge aus beiden Dateien wieder (nichts wird doppelt gemessen).
  - `policy_hash()` umfasst nur noch die Regeln: die Regelkonstanten, die Funktionen, die aus einer Messung Punkte und
    Warnungen machen, und die Morphologie-Klassifikation (`morphology_check.classify`, `t14_max_central`,
    `MORPHOLOGY_VERSION`). Die Klassifikation war bisher gar nicht erfasst.
- **Tests:** neue Tests für die Übernahme und den Prüfwert; `main/tests` 313 bestanden, 2 übersprungen.
- **Offen:** Die neue Prüfwert-Definition ändert den Wert einmalig. Nach dem Merge deshalb einmal den Neuaufbau unter
  der Pipeline-Sperre ausführen (wie am 30.12.); danach lösen Änderungen außerhalb der Regeln keine Blockade mehr aus.

## 2027-01-01 – Neuaufbau mit dem neuen Prüfwert (nach #157)

- **Vorgehen:** Nach dem Ende der Etappe 2027-01-01_0851 (noch mit altem Code gestartet) um 12:27 die
  Pipeline-Sperre genommen; Daten-Branch geladen, `validation_checks.py publish`, Qualitätskontrolle, Daten-Branch
  `a2f0b0ab` veröffentlicht, Commit `daeba667`, Sperre freigegeben.
- **Ergebnis:** 3.894 Kandidaten neu gestempelt; Qualitätskontrolle PASS 10.480 / 0. Keine Änderung an Score, Farbe
  oder Matrix-Status (Vergleich aller 10.443 Kandidaten). Deploy erfolgreich.
- **Hinweis:** Der monatliche Qualitätsbericht (geplant 11:30 UTC) lief noch auf dem Stand der Etappe mit dem alten
  Prüfwert und scheiterte deshalb; auf dem neuen Stand neu angestoßen (Lauf 53133853371).

## 2027-01-01 – Evidenz-Matrix, Schritt 0: Bestand geprüft, Kriterien für die Fehlalarmquote festgelegt

- **Ziel:** Auftrag „Neue Evidenz-Matrix“ (Schritte 0 bis 2). Eigener Branch `claude/evidence-matrix`, Ordner
  `special/evidence_matrix/`; keine Änderung an der Produktion.
- **Ergebnis Schritt 0:** Alle Zahlen des Auftrags stimmen mit dem Stand `274ff712` überein (Tabelle in
  `special/evidence_matrix/README.md`). Neu gemeldet: Im Survey sind erst 33.849 Sterne mit Suche 1.4.0
  durchsucht, 70.047 noch mit 1.2.0. Unbenutzte Teststerne: 32 Planeten (31 mit Lichtkurve), 0 Doppelsterne.
- **Vorab festgelegt:** Stichprobe, Kontrollen (gespiegelt, verschoben), Zählregeln, Intervalle, Schichtung und
  die Regel für die Größe des großen Laufs (README, Schritt 1). Skript `false_alarm_controls.py`, an 3 Sternen
  getestet (ein Fehlalarm in der verschobenen Kontrolle, QLP).
- **Nächster Schritt:** Pilotlauf mit 200 Sternen (Seed 20270101) auf dem Mac.

## 2027-01-02 – Evidenz-Matrix, Schritt 1: Pilot der Fehlalarmquote (200 Sterne)

- **Vorgehen:** `special/evidence_matrix/false_alarm_controls.py`, Seed 20270101, 4 Prozesse auf dem Mac, in drei
  Stücken wegen der 2-h-Grenze der Hintergrundaufgaben. Sterne mit MAST-Abbruch wurden beim Neustart erneut
  gerechnet (Codeänderung ohne Einfluss auf die Regeln).
- **Ergebnis:** 199 Sterne; je 3 Fehlalarme in beiden Kontrollen (0,015 je Stern, 95 %: 0,003–0,044). Auf die mit
  1.4.0 durchsuchten Sterne hochgerechnet sind das etwa 510 (105–1.490) Rausch-Fehlalarme gegenüber 803
  `CANDIDATE`-Signalen. `REVIEW` und Einzeltransits weichen zwischen den Kontrollen stark ab und werden getrennt
  berichtet. Laufzeit 0,08 CPU-h je Stern.
- **Vorschlag:** großer Lauf mit 6.623 Sternen (Regel aus der README), etwa 540 CPU-h; wartet auf Freigabe.

## 2027-01-02 – Evidenz-Matrix: großer Lauf vorbereitet, Schritt 2 geplant, HZ-Chance festgelegt

- **Ziel:** Entscheidung von Koni umsetzen: großer Lauf als PR, Schritt 2 parallel planen; nichts starten oder mergen.
- **Großer Lauf:** Stichprobe eingefroren (6.623 Sterne, Seed 20270102, ohne Pilotsterne, mit Suchversion und
  Code-Prüfsumme). Hochrechnung nachgeschichtet nach Sektorzahl × Quelle auf die 1.4.0-Sterne, nur gegen
  1.4.0-`CANDIDATE`. Auswertung zusätzlich nach Periode; Zwischenbericht nach 2.000 Sternen. Workflow
  `evidence-false-alarms.yml` mit Leserechten, nur Artefakte, fortsetzbar. Standard 2 Jobs gleichzeitig, weil die
  Survey 18 der 20 möglichen Jobs belegt.
- **Pilot korrigiert:**
  - Die Zählung der Ereignisse war falsch: 4 Fehlalarme mit 4 Ereignissen, nicht 5.
  - Die gewichtete Hochrechnung ergibt 612 (0–1.433) bzw. 858 (0–1.662) gegenüber 803 Kandidaten. Der Pilot grenzt
    den Rauschanteil nicht ein.
- **Schritt 2:**
  - `injection_v14.py` und 2.000 eingefrorene Sterne (Seed 20270103).
  - Phase A mit Kastentransit und Auffüllung 100–200 d, Phase B mit `batman` und streifenden Transits.
  - Kriterien in der README. Phase B braucht die Claret-Tabelle von VizieR, das derzeit nicht erreichbar ist.
- **HZ-Chance:** Monte-Carlo über Sternparameter und mögliche Umlaufzeiten, konservativ und optimistisch. Sie steht
  neben dem Modellwert und verändert ihn nicht.

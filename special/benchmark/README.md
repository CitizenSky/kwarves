# Benchmark- und Validierungsframework (experimentell)

Misst, wie gut die unveränderte Survey-Suche (`survey/search.py`, Version 1.2.0) Planeten von Doppelsternen,
aktiven Sternen und Kontrollsternen trennt. Ändert keine Kandidatenbewertung; Schwellen werden erst nach
erfolgreicher Validierung und mit Freigabe geändert.

## Bausteine

| Datei | Zweck |
|---|---|
| `catalogs/` | externe Katalogauszüge mit Quelle und Abfragedatum (`SOURCES.md`) |
| `build_reference.py` | Referenzdatensatz `reference_set.json`: Klassen PLANET (NASA ps), EB (Prša 2022), ACTIVE (Fetherolf 2023, Amp ≥ 1 ppt, 0,5–30 d), CONTROL (in keinem Katalog, keine TOI); uneindeutige Sterne ausgeschlossen; Entwicklung/Test fest je Stern (SHA-256) |
| `run_benchmark.py` | Survey-Suche je Stern auf den lokalen Lichtkurven; `--relaxed` speichert auch Signale unter der SDE-Schwelle; `--inject N` synthetische Transits in Kontrollsterne (Funktionen aus `survey/injection_recovery.py`) |
| `metrics.py` | Precision, Recall, F1, Falschalarmrate je Klasse, Einzeltransit-Rate, Ablation, Schwellenoptimierung nur auf dem Entwicklungsdatensatz, Injektions-Vollständigkeit |
| `peak_check.py` | stärkste BLS-Spitze je Stern (Periode, SNR, SDE) |
| `results/` | Läufe mit allen Rohergebnissen je Stern, `run.json` (Version, Commit) und `metrics.json` |

Positiv heißt: periodischer CANDIDATE (wie der Import der Pipeline). Ein Planet zählt als gefunden, wenn eine
CANDIDATE-Periode innerhalb von 1 % passt. Einzeltransit-Meldungen werden getrennt gezählt, weil die Pipeline sie
nicht als Kandidaten übernimmt.

## Pilot 2026-12-25 (40 Sterne, je Klasse 5 Entwicklung + 5 Test)

- **SDE-Schwelle:** Bei 4 von 10 Planeten liegt die stärkste BLS-Spitze genau bei der bekannten Periode
  (WASP-107 b SNR 218, TOI-5789 c, TOI-260 b, K2-3 b), wird aber wegen robuster SDE < 7 (2,5–6,6) verworfen. Ursache:
  wenige, Jahre auseinanderliegende Sektoren füllen das Periodogramm mit Aliasen. Doppelsterne erreichen SDE 10–78.
  Entwicklung: SDE ≥ 7 → 0/5 Planeten, 4 Fehlalarme; SDE ≥ 3 → 2/5 Planeten, weiterhin 4 Fehlalarme.
- **Ablation (Entwicklung):** Sekundäreinbruch-Veto ist die wirksamste Prüfung (ohne sie EB-Falschalarmrate
  0,2 → 0,6); Lichtschwerpunkt verhindert einen Fehlalarm; gerade/ungerade, Radiusgrenze 22 R⊕, Sättigung ohne
  Wirkung im Pilot. Einzeltransits als Kandidaten zu werten hieße 60 % Falschalarme.
- **Schwellenoptimierung:** beste Regel auf Entwicklung (SNR ≥ 8, SDE ≥ 4, Radius ≤ 10 R⊕: P 1,0, R 0,4) fällt
  auf Test ab (P 0,25, R 0,2; heute P 0, R 0) – Überanpassung bei 5 Planeten je Satz. **Keine Änderung.**
- **Weitere Befunde:** 3 von 8 QLP-Sektoren von TIC 181058659 im alten Format werden von der Suche nicht gelesen;
  die Suche stuft TIC 181058659 als CANDIDATE ein, obwohl die HZ-Vorprüfung Lichtschwerpunkt (20σ), Dauer und
  Lücken beanstandet.
- **Laufzeit:** Standard median 26 s, Diagnosemodus median 101 s (max. 12 min) je Stern, 0,3 GB je Prozess.

## Lauf 2026-12-26 (364 Sterne + 200 Injektionen)

Referenzdatensatz Version 2 (Pilot eingefroren und enthalten); 64 Planetensterne mit lokalen Daten (für 100 fehlen 36,
MAST-Download scheiterte), je 100 EB, ACTIVE, CONTROL; Diagnosemodus (SDE gespeichert). Ergebnisse:
`results/sample_2026-12-26/` (`metrics.json`, `standard_inject/injections.json`).

| Survey 1.2.0 | Planeten | Recall | Precision | Falschalarmrate EB / ACTIVE / CONTROL |
|---|---|---|---|---|
| Entwicklung | 11 / 32 | 0,34 | 0,50 | 0,06 / 0,10 / 0,06 |
| Test | 13 / 29 | 0,45 | 0,38 | 0,14 / 0,20 / 0,08 |

- **Ablation (Entwicklung):** Sekundäreinbruch-Veto am wirksamsten (ohne: 11 → 32 Fehlalarme), Lichtschwerpunkt
  +7, Radiusgrenze +3, gerade/ungerade +2, Sättigung 0. **SDE ≥ 5 statt 7: 18 statt 11 Planeten bei gleich vielen
  Fehlalarmen.** Mindestens 4 statt 3 Transits: 11 → 2 Fehlalarme ohne Planetenverlust.
- **Optimierte Regel (nur Entwicklung):** SDE ≥ 4, ≥ 4 Transits, Tiefenschwankung als Veto – Entwicklung P 0,95/R 0,56,
  **Test P 0,61/R 0,38** (heute P 0,38/R 0,45; Fehlalarme 21 → 7). Teilweise überangepasst; Einzeländerungen sind am
  Test noch unbestätigt (die Testmenge wurde nur für diese eine Regel angesehen).
- **Injektionen (Kasten-Transit, Kontrollsterne, normaler Modus):** gefunden 20 %, als Kandidat an der Periode 15 %
  (Entwicklung 19 %, Test 11 %). Erdgroß (0,7–1,5 R⊕): 9 % bei P < 10 d, **0 % bei P ≥ 10 d** (32 Versuche);
  2,5–4 R⊕: 58 % / 31 % / 11 % für P < 10 / 10–50 / 50–200 d.
- **Laufzeit:** Sterne median 65 s (max. 18,5 min, zusammen 11,3 CPU-h), Injektionen median 26 s (3,7 CPU-h); 3 Prozesse
  neben laufender Etappe, 16 GB RAM ausreichend.

## Bestätigungslauf (vorab festgelegt am 2026-12-28, vor dem Lauf)

Zweck: Die am Entwicklungsdatensatz gefundenen Schwellenänderungen an Sternen prüfen, die in keinem früheren Lauf
vorkamen. Erst danach und nur mit Freigabe ändert sich die Produktion.

- **Datensatz:** `build_confirmation.py` nimmt Survey-Ziele mit Benchmark-Klasse, die weder im Pilot noch in der
  364-Sterne-Stichprobe waren, je Klasse bis 50 in Hash-Reihenfolge. Doppelsterne gibt es nur 25. Lichtkurven
  (SPOC, TESS-SPOC) kommen aus der AWS-Kopie von MAST; Sterne ohne Lichtkurve bleiben draußen.
- **Lauf:** `run_benchmark.py RUN --set confirm --relaxed`, unveränderte Survey-Suche 1.2.0.
- **Regeln** (`confirm.py`), sonst alles wie heute:

  | Regel | Änderung |
  |---|---|
  | BASE | heute: SNR ≥ 7, SDE ≥ 7, ≥ 3 Transits |
  | A | SDE ≥ 5 |
  | B | ≥ 4 Transits |
  | C | SDE ≥ 5 und ≥ 4 Transits |
  | D | wie C, aber ab 25 d Periode reichen 3 Transits (höchstens ein Transit pro Sektor) |

- **Erfolgskriterium:** Eine Regel gilt als bestätigt, wenn sie gegenüber BASE mindestens so viele bekannte Planeten
  an ihrer Periode findet, nicht mehr Fehlalarme (EB, ACTIVE, CONTROL) erzeugt und bei einem der beiden besser ist.
- **Keine Nachjustierung:** Regeln, Schwelle 25 d und Kriterium werden nach dem Lauf nicht geändert. Das Ergebnis wird
  so berichtet, wie es ausfällt.

### Ergebnis Bestätigungslauf (2026-12-28, 175 Sterne)

50 Planetensterne (49 mit Daten), 25 Doppelsterne, 50 aktive Sterne, 50 Kontrollsterne; Survey 1.2.0, Diagnosemodus.
Ergebnis: `results/confirm_2026-12-28/confirmation.json`.

| Regel | Planeten gefunden | Fehlalarme | Precision | Falschalarmrate EB / ACTIVE / CONTROL | Urteil |
|---|---|---|---|---|---|
| BASE (heute) | 33 / 49 | 10 | 0,77 | 0,32 / 0,02 / 0,02 | – |
| A: SDE ≥ 5 | 38 | 11 | 0,78 | 0,32 / 0,04 / 0,02 | nicht bestätigt (+1 Fehlalarm) |
| B: ≥ 4 Transits | 33 | 8 | 0,81 | 0,24 / 0,02 / 0,02 | bestätigt |
| **C: SDE ≥ 5 und ≥ 4 Transits** | **37** | **8** | **0,82** | 0,24 / 0,02 / 0,02 | **bestätigt, beste Regel** |
| D: wie C, ab 25 d 3 Transits | 37 | 10 | 0,79 | 0,28 / 0,04 / 0,02 | bestätigt (nur gleich viele Fehlalarme) |

- **Regel C** findet 4 Planeten mehr und erzeugt 2 Fehlalarme weniger als heute. Das stimmt mit der Entwicklung
  überein (SDE ≥ 5: mehr Planeten; ≥ 4 Transits: weniger Fehlalarme).
- **Ausnahme für lange Perioden (D)** bringt hier keinen zusätzlichen Planeten, aber 2 Fehlalarme. Nicht empfohlen.
- **Doppelsterne** bleiben die Hauptquelle von Fehlalarmen (heute 8 von 25). Regel C senkt das auf 6.
- **Code-Korrektur nach dem Lauf:** `confirm.py` rief die eigene Prüffunktion rekursiv auf (Programmfehler, kein
  Regelwechsel); behoben, Regeln und Kriterium unverändert.
- **Grenzen:** 49 Planeten, 25 Doppelsterne; Unsicherheit noch groß (±1–2 Sterne ändern einzelne Urteile). Die
  Produktion ändert sich erst mit Freigabe.

## QLP-Lauf (2026-12-28, 364 Sterne, nur QLP-Daten)

`run_benchmark.py --provider QLP`, QLP-Lichtkurven von der AWS-Kopie (`qlp_download.py`, 2.498 Dateien).
Ergebnis: `results/qlp_2026-12-28/metrics.json`. Vergleich mit SPOC auf den 309 Sternen mit Daten in beiden Läufen:

| Daten | Planeten | Precision | Falschalarmrate EB / ACTIVE / CONTROL |
|---|---|---|---|
| SPOC/TESS-SPOC | 23 / 53 | 0,49 | 0,085 / 0,12 / 0,076 |
| nur QLP | 14 / 53 | 0,58 | 0,049 / 0,024 / 0,043 |

1.559 der 2.498 QLP-Dateien (62 %, alte Sektoren bis etwa S55) wurden von Survey 1.2.0 nicht gelesen. Seit Version
1.3.0 (#140) liest die Suche sie. Der QLP-Lauf ist mit 1.3.0 zu wiederholen, bevor über die Kandidaten ohne
SPOC-Daten entschieden wird.

## Validierung des Evidenzwerts (vorab festgelegt am 2026-12-28, vor dem Lauf)

Zweck: Bisher wurde gemessen, wie gut die Suche Planeten findet, nicht, wie gut der **Evidenzwert** echte Planeten von
Fehlalarmen trennt. Die erste Auswertung des lokalen Signalwerts (Survey-Ergebnisse, Regel C, 82 Planeten / 34
Fehlalarme) ergab AUC 0,76; Doppelsterne erreichen dieselben Werte wie Planeten.

- **Signale:** Je Benchmark-Stern das stärkste Signal, das mit Regel C ein periodischer Kandidat ist (Stichprobe
  2026-12-26 und Bestätigungsdatensatz). Echt = Planetenstern und Periode passt auf 1 %; Fehlalarm = Kandidat bei einem
  EB-, ACTIVE- oder CONTROL-Stern. Kandidaten bei Planetensternen mit anderer Periode zählen nicht.
- **Rechnung** (`evidence_benchmark.py`): derselbe Code wie die Matrix. `reassess_v3.load_product` und
  `photometry_v3.assess` auf den lokalen SPOC/TESS-SPOC-Lichtkurven mit Periode, Epoche und Dauer des Signals; Lichtschwerpunkt
  und Aktivität mit `survey/search`; `validation_checks.assess_with_checks` für den vollständigen Wert. Nur im Benchmark
  entfällt die Archivsperre für bekannte Planeten. Datenbank und Produktion bleiben unverändert.
- **Auswertung:** Entwicklung (dev) zum Ansehen, Bewertung auf Test + Bestätigungsdatensatz zusammen:
  1. AUC des vollständigen Werts gegenüber dem Signalanteil allein,
  2. Anteil echter Planeten je Wertstufe (unter 50, 50–60, 60–70, 70–80, ab 80) mit 95-%-Intervall (Wilson),
  3. Fehlalarme je Klasse oberhalb jeder Stufe,
  4. Beitrag jeder Validierung (bestanden / nicht bestanden / nicht geprüft je Klasse).
- **Kriterium:** Der vollständige Wert gilt als **besser begründet**, wenn seine AUC auf Test + Bestätigung höher ist
  als die des Signalanteils allein. Die Kalibrierungstabelle wird so berichtet, wie sie ausfällt. Keine Nachjustierung
  der Bewertungsregel an diesen Daten.
- **Grenze:** Gleich viele Planeten- wie Fehlalarm-Sterne; die Anteile je Stufe gelten für diese Mischung und sind keine
  Planetenwahrscheinlichkeit am Himmel.

### Ergebnis Validierung des Evidenzwerts (2026-12-28)

90 Signale (Regel C), 89 bewertet (1 ohne SPOC/TESS-SPOC-Lichtkurve). Ergebnis:
`results/evidence_2026-12-28/evaluation.json`.

| Test + Bestätigung (49 Planeten, 20 Fehlalarme) | AUC |
|---|---|
| Signalpunkte allein (60) | 0,88 |
| vollständiger Wert (60 + 40) | 0,84 |

**Kriterium nicht erfüllt:** Die 40 Validierungspunkte verbessern die Trennung nicht. Sektorwiederholung bestehen alle
(49/49 Planeten, 14/14 Doppelsterne). Der Lichtschwerpunkt ist bei 21 von 49 Planeten nicht prüfbar und senkt deren Wert;
Doppelsterne bestehen ihn in 5 von 14 Fällen. Aktivität bestehen Planeten (41) wie Doppelsterne (8). Morphologie hat kein
Werkzeug. Die Validierungen messen heute vor allem Datenverfügbarkeit, keine planetentypischen Eigenschaften.

Kalibrierung des vollständigen Werts (Anteil echter Planeten, 95-%-Intervall nach Wilson):

| Wert | echt | Anteil | Intervall | Fehlalarme |
|---|---|---|---|---|
| unter 50 | 0 / 2 | – | 0–66 % | 2 ACTIVE |
| 50–60 | 1 / 4 | 25 % | 5–70 % | 2 EB, 1 CONTROL |
| 60–70 | 4 / 12 | 33 % | 14–61 % | 5 EB, 3 ACTIVE |
| 70–80 | 11 / 15 | 73 % | 48–89 % | 4 EB |
| 80–100 | 33 / 36 | 92 % | 78–97 % | 3 EB |

Der Wert ordnet verlässlich (höher = häufiger echt). Die Anteile gelten für die Benchmark-Mischung (gleich viele Planeten-
wie Fehlalarm-Sterne), nicht für den Himmel. Folgerung: Validierungen gezielt gegen Doppelsterne entwickeln (Morphologie,
Sekundäreinbruch, Dichte) und erst danach am Benchmark erneut prüfen. Keine Änderung der Bewertungsregel ohne Freigabe.

## Morphologie-Prüfung gegen Doppelsterne (vorab festgelegt am 2026-12-29, vor dem Lauf)

Zweck: Die Validierung des Evidenzwerts zeigte, dass keine Validierung Doppelsterne trennt und Morphologie kein
Werkzeug hat. Diese Prüfung soll den Morphologie-Slot (10 Punkte) mit physikalischen Doppelstern-Merkmalen füllen.

- **Merkmale** (`morphology.py`, je Signal auf denselben SPOC/TESS-SPOC-Lichtkurven wie die Bewertung):
  1. **Dauerverhältnis** `f_dur` = gemessene Transitdauer (Trapezfit) / maximale zentrale Dauer eines Planeten um
     diesen Stern (aus Periode, Sternradius, Sternmasse; Bahnneigung 90°).
  2. **Form** `t23/t14` = Dauer des flachen Bodens / Gesamtdauer (Trapezfit); nahe 0 = V-förmig (streifende Bedeckung).
  3. **Größe** `k` = √Tiefe ≈ Radiusverhältnis.
  4. **Sekundäreinbruch** = größte Diagnose-SNR der Sekundärsuche von `photometry_v3`.
- **Regel** (feste physikalische Schwellen, nicht an Benchmark-Daten eingestellt):
  - **FAILED** (doppelsternartig), wenn eine gilt: `f_dur` > 1,5; `k` > 0,3; Sekundär-SNR ≥ 7; oder V-Form
    (`t23/t14` < 0,2) bei `k` > 0,1 und Signal-SNR ≥ 10.
  - **PASS**, wenn alle gelten: `f_dur` ≤ 1,2; `k` ≤ 0,2; Sekundär-SNR < 3; und bei Signal-SNR ≥ 10 zusätzlich
    `t23/t14` ≥ 0,3.
  - sonst **NOT_VALIDATED** (keine Punkte, kein Gegenbeleg).
- **Bewertung:** PASS gibt die 10 Morphologie-Punkte des vollständigen Werts; FAILED gibt 0 und einen Prüfhinweis.
- **Kriterium** (Test + Bestätigung, dieselben 69 Signale wie die Evidenzwert-Validierung):
  1. AUC des vollständigen Werts mit Morphologie höher als ohne (0,84), und
  2. höchstens 1 echter Planet mit FAILED, und
  3. mindestens 3 der 14 Doppelsterne mit FAILED.
  Wird ein Teil verfehlt, gilt die Prüfung als nicht bestätigt; sie kommt dann nicht in die Produktion.
- **Grenze:** Ein Doppelstern auf einem Nachbarstern (Blend) mit planetenähnlicher Form bleibt unerkannt; dafür ist der
  Lichtschwerpunkt zuständig.

### Ergebnis Morphologie-Prüfung (2026-12-29): bestätigt

Dieselben Signale wie die Evidenzwert-Validierung. Ergebnis: `results/morphology_2026-12-29/evaluation.json`.

| Test + Bestätigung (49 Planeten, 20 Fehlalarme) | AUC |
|---|---|
| vollständiger Wert ohne Morphologie | 0,84 |
| **mit Morphologie (PASS = +10)** | **0,90** |

- FAILED: 1 Planet, 7 von 14 Doppelsternen, 5 von 5 aktiven Sternen, 1 Kontrollstern. PASS: 37 Planeten, 2 Doppelsterne.
- Gründe: Dauer zu lang für den Stern (10), V-Form (4), Sekundäreinbruch (3), zu tief (1).
- Alle drei Kriterien erfüllt (AUC höher, ≤ 1 Planet FAILED, ≥ 3 Doppelsterne FAILED).
- Der ausgeschlossene Planet (TIC 243014114, P = 19,56 d) hat die 1,9-fache Maximaldauer: vermutlich exzentrische Bahn
  oder ungenauer TIC-Sternradius. Das Dauermerkmal hängt an guten Sternparametern.
- Kalibrierung mit Morphologie: unter 70 → 1 von 14 echt; 70–80 → 9 von 12; 80–90 → 10 von 13; **90–100 → 29 von 30**.
- Hinweis: FAILED gibt heute wie NOT_VALIDATED 0 Punkte; der Gewinn kommt allein aus PASS. Ein Abzug für FAILED würde
  stärker trennen, ist aber eine Regeländerung (gewichtete Neuberechnung, eigener vorab festgelegter Lauf).

## Sternparameter aus Gaia DR3 für die Morphologie-Prüfung (vorab festgelegt am 2026-12-31, vor dem Lauf)

Zweck: Das Dauermerkmal der Morphologie-Prüfung hängt am Sternradius. Ein echter Planet (TIC 243014114) fiel durch,
vermutlich wegen eines ungenauen TIC-Radius. Prüfung, ob Gaia-DR3-Parameter die Prüfung verbessern.

- **Quelle:** `gaiadr3.astrophysical_parameters` über die Gaia-DR3-ID der Survey-Zielliste: `radius_flame`, sonst
  `radius_gspphot`; `mass_flame`, wenn vorhanden, sonst die TIC-Masse.
- **Rechnung:** Die gespeicherten Formmessungen der Morphologie-Prüfung (`results/morphology_2026-12-29`) werden mit den
  Gaia-Parametern neu eingestuft (dieselben Regeln, nur andere Sternparameter). Fehlt ein Gaia-Radius, gilt der TIC-Wert.
- **Kriterium** (Test + Bestätigung): mit Gaia-Parametern (1) höchstens so viele Planeten FAILED wie mit TIC (1),
  (2) mindestens so viele Doppelsterne FAILED wie mit TIC (7) und (3) AUC des vollständigen Werts mindestens 0,898.
  Alle drei erfüllt → Gaia-Radius ersetzt den TIC-Radius in der Produktion (mit Freigabe).
- **Zusätzlich berichtet:** Anteil der Kandidaten, deren TIC-Radius um mehr als 20 % vom Gaia-Radius abweicht.

### Ergebnis Gaia-Sternparameter (2026-12-31): kein Gewinn

`results/gaia_stellar_2026-12-31/evaluation.json`. Mit TIC-Werten werden alle 89 gespeicherten Einstufungen exakt
reproduziert. Gaia-Radius für 71 von 89 Signalen (46 auch mit FLAME-Masse).

- **Keine Einstufung ändert sich;** AUC bleibt 0,898. Die Kriterien sind formal erfüllt (nicht schlechter), es gibt aber
  keinen Gewinn.
- **TIC und Gaia stimmen fast immer überein:** Von 7.506 Kandidaten mit Gaia-Radius weichen 95 (1,3 %) um mehr als 20 % ab.
- **Der ausgeschlossene Planet** (K2-174 b, TIC 243014114) liegt nicht am Sternradius: Gaia 0,69 R☉ statt TIC 0,76 R☉
  verschärft das Dauerverhältnis sogar. Wahrscheinlicher ist eine überschätzte Dauer im Trapezfit bei schwachem Signal
  (SNR 14,6; gemessen 8,3 h, höchstens 4,4 h).
- **Folgerung:** Keine Umstellung der Produktion (vermeidet auch eine Änderung an `validation_checks.py` und damit den
  Regel-Hash). Hinweis für die 95 abweichenden Kandidaten möglich; nächster Ansatz für das Dauermerkmal: Unsicherheit des
  Trapezfits berücksichtigen (bei schwachem Signal kein FAILED aus der Dauer allein).
- Fehler beim ersten Versuch: 19-stellige Gaia-IDs wurden mit pandas als Gleitkommazahl gelesen und gerundet (Spalte mit
  Lücken); jetzt als Text gelesen.

## Grenzen

Kleine Stichprobe; Klassenmischung gleich groß, daher hängt die Precision von der Mischung ab (Falschalarmrate je
Klasse ist die robustere Größe); nur Sterne mit lokalen Lichtkurven (21 Planetensterne); Planetenperioden aus dem
Archiv ohne Epoche; Injektionen als Kasten-Transit wie in `survey/injection_recovery.py`.

## Nächste Schritte

Lichtkurven der übrigen Planetensterne laden, Lauf mit 400 Sternen und 200 Injektionen, Benchmark-Übersicht im
Dashboard, erst danach (mit Freigabe) Schwellen der Produktion anpassen.

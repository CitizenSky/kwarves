# Filter, Bewertung und Ranking – Übersicht aller Methoden

Stand 2026-12-25. Rolle: **Filter** (nimmt heraus oder sperrt), **Score** (vergibt Punkte), **Rang** (ordnet),
**Info** (nur Anzeige, keine Punkte). Kandidaten sind keine Bestätigungen; fehlende Daten geben keine Punkte,
sind aber kein Beleg gegen einen Planeten.

## 1. Suche und Aufnahme

| # | Methode | Wo | Rolle | Regel |
|---|---|---|---|---|
| 1 | BLS-Periodensuche | `survey/search.py` | Filter | 0,5–400 d, mindestens zwei Transits in den Daten, Dauer 1–11 h, bis zu drei Signale je Stern (nach jedem Fund maskiert) |
| 2 | Nachweisschwelle | `survey/search.py` | Filter | Tiefen-SNR ≥ 7, robuste SDE ≥ 5, ≥ 4 erkannte Transits, Leave-one-out-SNR ≥ 3,5 (seit Survey 1.4.0, Benchmark-Regel C; vorher SDE ≥ 7, ≥ 3 Transits) |
| 3 | Einzel-/Doppeltransit-Suche | `main/single_transit_search.py` | Filter | eigene Suche bei maskierten periodischen Signalen; Lückenregel `near_gap` |
| 4 | Katalogabgleich beim Import | `main/import_survey_candidates.py` | Filter | bekannte Planeten, TOIs und Fehlalarme werden nicht als neue Signale übernommen |
| 5 | Importlimit | `bin/kwarves_pipeline.sh` | Rang | höchstens 300 Signale je Etappe, die stärksten zuerst |

## 2. Neubewertung der Lichtkurve (Signalpunkte, max. 100)

`main/photometry_v3.py`, auf den Original-Lichtkurven (SPOC, TESS-SPOC, QLP).

| # | Prüfung | Punkte |
|---|---|---|
| 6 | Signalstärke (SNR) | bis 30 (SNR 15 = voll) |
| 7 | Wiederholte Ereignisse | 15 ab drei, 10 bei zwei, 3 bei einem |
| 8 | Originaldaten vorhanden | 10 |
| 9 | SAP/PDCSAP-Vergleich möglich | 10 |
| 10 | Gerade/ungerade | 15 gleich, 0 verschieden, 7 unklar |
| 11 | Sekundäreinbruch | 10 keiner, 0 deutlich, 5 unklar; ab Sekundär-SNR 7 gekappt auf 0 (`candidate_assessment.py`) |
| 12 | Tiefenkonstanz (χ²-Test) | 10 konstant, 3 schwankend, 5 unklar |

Warnzeichen: SNR < 7 oder weniger als zwei Ereignisse → `SIGNAL_NOT_ESTABLISHED`; dazu Sekundär-, Gerade/ungerade-,
Tiefen- und SAP/PDCSAP-Hinweise.

## 3. Validierungen (4 × 10 = 40 Punkte)

`main/candidate_assessment.py`, `main/validation_checks.py`.

| # | Validierung | Bestanden wenn |
|---|---|---|
| 13 | Sektor-Wiederholbarkeit | zwei Ereignisse in je ≥ 2 Sektoren; bei P > 12 d ≥ 3 Ereignisse über ≥ 2 Sektoren |
| 14 | Quellenlokalisierung | keine Verschiebung des Lichtschwerpunkts (Permutationstest; Hinweis p < 0,05 gibt keine Punkte) |
| 15 | Aktivität/Systematik | Lomb-Scargle: Rotation unabhängig von der Periode oder keine klare Modulation; braucht ≥ 3 Ereignisse |
| 16 | Morphologie | Doppelstern-Prüfung (`main/morphology_check.py`, seit 2026-12-29): Dauer zur Sterngröße, V-Form, Tiefe, Sekundäreinbruch; bestanden 10, sonst 0; nicht bestanden setzt `MORPHOLOGY_EB_LIKE` |

**Evidenz = 0,6 × Signalpunkte + Validierungspunkte**, praktisch höchstens etwa 90. Kein Katalogbonus.

## 4. Einordnung und Sperren

| # | Methode | Wo | Rolle | Regel |
|---|---|---|---|---|
| 17 | Matrix-Status und Farbe | `main/build_candidate_matrix.py` | Filter | grün, gelb (SPC_ART), violett (Daten fehlen), rot (Fehlalarm), dunkelgrün (bestätigt) |
| 18 | Manuelle Urteile | `main/data/manual_verdicts.json` | Filter | Fehlalarm → Evidenz 0, rot, FP-Archiv |
| 19 | Katalogstatus | `main/catalogue_identity.py` | Filter | bestätigter Planet (NASA-Exoplanetenarchiv) → dunkelgrün, archiviert; Katalog-Fehlalarm → archiviert |
| 20 | TOI-Abgleich | `special/catalogue/toi_crossmatch.py` | Filter | bekannte TOIs → Referenzliste; vom TESS-Team verworfen → FP-Archiv |
| 21 | VVT-Status | Matrix/Dashboard | Sperre | BLOCKED, NEEDS_REVIEW, EXOFOP_READY; EXOFOP_READY nur ohne offene Befunde |

## 5. Zusatzprüfungen

| # | Methode | Rolle | Regel |
|---|---|---|---|
| 22 | Gaia-DR3-Astrometrie (RUWE, Zusatzrauschen, Bahnlösungen) | Info, Sperre | Hinweis auf Begleiter → Prüfbefund |
| 23 | Gaia-Begleiterprüfung | Info | Doppelstern-Hinweise |
| 24 | HZ-Klasse (Kopparapu 2014) | Rang | konservative / optimistische HZ, zu heiß, zu kalt |
| 25 | Erdähnlichkeit | Info | keine Punkte |
| 26 | RV-Machbarkeit, DACE-Archiv | Info | keine Punkte |
| 27 | Rauschen (Tmag, CDPP, erwartetes SNR) | Info | – |

## 6. HZ-Prüfkette

| # | Methode | Rolle | Regel |
|---|---|---|---|
| 28 | Automatische Vorprüfung (`special/deep_validation/batch_vet.py`, `deep_check.py`) | Filter, Rang | 7 harte, 9 weiche Warnzeichen → SAUBER / PRUEFEN / AUFFAELLIG; an 20 Handprüfungen validiert |
| 29 | HZ-Stufe nach Methoden (`dashboard/src/logic/hzMethodTier.js`) | Rang | 4 Fehlalarm-Szenarien (Venner et al. 2026); S nur, wenn alle mit unabhängigen Methoden ausgeschlossen; saubere Lichtkurve allein höchstens B |
| 30 | Handprüfung (Pixel, PRF, Gaia, Aliasse, ExoFOP) | Filter | Ergebnis als manuelles Urteil oder Referenz |
| 31 | Archiv-RV mit Nachweisgrenzen (`special/rv_archive/`) | Info | – |
| 32 | PLATO-Zielliste (`special/plato/`) | Info | – |

## 7. Ranking im Dashboard

| # | Methode | Regel |
|---|---|---|
| 33 | Rangliste (`rank`, `dashboard/build_dashboard_data.py`) | Fehlalarm zuletzt → Nachbeobachtungsstärke → VVT (EXOFOP_READY zuerst) → bereit → violett → Farbe → Evidenz → SNR → Entfernung |
| 34 | Tier-Liste (`dashboard/src/logic/tierPlacement.js`) | S ≥ 70, A 60–69, B 50–59, C 40–49, D darunter; Vorprüfung PRUEFEN eine Stufe tiefer, AUFFAELLIG → D; HZ-Kandidaten nach Nr. 29 |
| 35 | Referenzen | bekannte TOIs fallen aus der Tier-Liste |

## Lücken

Morphologie (Nr. 16) ist seit 2026-12-29 eine physikalische Doppelstern-Prüfung, am Benchmark bestätigt (AUC des
vollständigen Werts 0,84 → 0,90; `special/benchmark/README.md`). Ein vollständiger Modellvergleich Planet / Doppelstern /
Aktivität / Artefakt (BIC, AICc) fehlt weiterhin. Plan: `special/hypothesis_vetting/PLAN.md` – der Vergleich soll die vorhandenen Validierungsplätze füllen,
nicht zusätzliche Punkte vergeben, damit korrelierte Methoden nicht doppelt zählen.

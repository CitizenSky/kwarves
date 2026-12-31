# Maschinell gelerntes Vetting (experimentell)

Ziel: Die pauschalen Evidenzpunkte (60 Signal + 4 × 10 Validierung) durch ein am Benchmark gelerntes, kalibriertes und
nachvollziehbares Modell ergänzen oder ersetzen. Nur lesen und rechnen; keine Änderung an Datenbank, Score, Tier-Liste
oder Bewertung. Kein Modell bestätigt einen Planeten; eine Modellausgabe ist Evidenz, keine Bestätigung.

## Daten

- `catalogs/exofop_toi_2026-12-31.csv`: TOI-Liste von ExoFOP (öffentlich, abgefragt 2026-12-31).
- `build_toi_reference.py` → `toi_reference.json`: Labels aus der **TFOPWG-Disposition** (Fachgruppe des TESS
  Follow-up Observing Program), nicht aus unserer Pipeline: CP, KP → PLANET; FP, FA → FALSE_ALARM; PC, APC bleiben
  draußen. Ephemeride aus der TOI-Liste, Sternradius und -masse aus der TOI-Tabelle. Aufteilung fest je Stern
  (`sha256("kwarves-ml-v1:<TIC>")`): 60 % Entwicklung, 20 % Test, 20 % Bestätigung. 2.858 Signale
  (Entwicklung 823 / 855, Test 278 / 297, Bestätigung 319 / 286 Planeten / Fehlalarme); 19.767 Lichtkurven von der
  AWS-Kopie, 0 Fehler.
- `extract_features.py`: Merkmale je Signal mit dem Produktionscode (`photometry_v3.assess`, Lichtschwerpunkt und
  Aktivität aus `survey/search`, `validation_checks.assess_with_checks`, `morphology_check`). Nichts aus der
  Disposition fließt in die Merkmale.

## Vorab festgelegt (2026-12-31, vor jedem Training)

- **Vergleichsbasis:** heutiger vollständiger Evidenzwert (`full_score`).
- **Modelle:** (1) logistische Regression (standardisiert, L2, Klassengewichte ausgeglichen); (2) Gradient Boosting
  (`HistGradientBoostingClassifier`). Hyperparameter nur per 5-facher Kreuzvalidierung auf dem Entwicklungsdatensatz
  (gruppiert nach Stern); Kalibrierung isotonisch, ebenfalls nur auf Entwicklungsdaten.
- **Merkmale:** Signalkomponenten, Signal-SNR, erkannte und abgedeckte Ereignisse, Tiefe, Sekundär-SNR, Status von
  gerade/ungerade, Sekundäreinbruch, Tiefenstabilität und SAP/PDCSAP, Zahl der Sektoren, Lichtschwerpunkt (p-Wert,
  Versatz, Grenze), Rotation, Morphologie (`f_dur`, `t23/t14`, `k`), Periode, Dauer, Tmag, Teff, Sternradius, -masse.
  Fehlende Werte bleiben fehlend (kein Ersatzwert, der als Messung gelten könnte).
- **Bewertung einmal** auf Test + Bestätigung zusammen und getrennt für Sterne der K-Zwerg-Survey: AUC, mittlere
  Präzision, Brier-Wert, Kalibrierungskurve (10 Stufen, erwarteter Kalibrierungsfehler ECE).
- **Kriterium für eine Einführung** (mit Freigabe): AUC des besten Modells auf Test + Bestätigung mindestens 0,03 über
  dem heutigen Evidenzwert, auf dem K-Zwerg-Teil nicht schlechter, und ECE ≤ 0,05. Sonst bleibt der heutige Wert.
- **Grenzen:** TOIs sind von SPOC/QLP gefunden und im Mittel stärker als unsere Survey-Signale (Verschiebung der
  Verteilung); die Anteile hängen von der Mischung der Labels ab (etwa 1 : 1) und sind keine Planetenwahrscheinlichkeit
  am Himmel; TFOPWG-Urteile können sich ändern (Stand der Liste festgehalten).

## Erste Beobachtung (Probelauf)

Heiße Jupiter mit sehr starkem Signal (TOI-102, SNR 1.283) fallen in der Morphologie-Prüfung durch, weil der
Sekundäreinbruch eine feste SNR-Schwelle (≥ 7) überschreitet. Bei starken Signalen wäre das Tiefenverhältnis von
Sekundär- zu Haupteinbruch das bessere Maß. Für die meist schwachen K-Zwerg-Signale wenig relevant; als Verbesserung
der Prüfung vorgemerkt.

## Ergebnis (2026-12-31)

`results/ml_2026-12-31/evaluation.json`. 2.726 Signale mit Merkmalen (1.413 Planeten, 1.313 Fehlalarme); Training auf
1.601 (Entwicklung), Bewertung einmal auf 1.125 (Test + Bestätigung), davon 113 auf K-Zwergen der Survey.

| Test + Bestätigung | AUC | mittlere Präzision | Brier | ECE |
|---|---|---|---|---|
| heutiger Evidenzwert | 0,729 | 0,755 | – | – |
| logistische Regression | 0,915 | 0,906 | 0,114 | 0,024 |
| **Gradient Boosting** | **0,953** | **0,950** | **0,080** | **0,019** |
| K-Zwerge: heute / Boosting | 0,773 / 0,973 | 0,938 / 0,993 | – / 0,056 | – / 0,070 |

**Alle Kriterien erfüllt** (AUC +0,22; K-Zwerge nicht schlechter; ECE 0,019).

**Kontrolle auf Abkürzungen (nachträglich, ändert das Urteil nicht):** In der TOI-Tabelle fehlt der Sternradius bei
109 Fehlalarmen, aber nur 9 Planeten (Masse 244 / 31, Teff 26 / 0). Ohne Sternparameter und Tmag: AUC 0,941
(K-Zwerge 0,956); nur Signal- und Prüfmerkmale: 0,910 (0,946). Der Gewinn ist echt; die Fehlstellen der TOI-Tabelle
dürfen in der Produktion aber nicht genutzt werden.

## Unabhängige Prüfung am eigenen Benchmark (vorab festgelegt am 2026-12-31, vor dem Lauf)

- **Modell:** Gradient Boosting mit den Signal- und Prüfmerkmalen ohne Sternparameter aus der TOI-Tabelle
  (`rstar`, `mstar`, `teff`, `tmag` entfernt), Hyperparameter wie oben gewählt, trainiert auf allen Entwicklungsdaten,
  isotonisch kalibriert.
- **Daten:** die 89 Signale der Evidenzwert-Validierung (`special/benchmark`, Labels aus NASA ps, Prša 2022, Fetherolf
  2023 und Kontrollsternen; enthält aktive und Kontrollsterne). Signale von Sternen, die im ML-Entwicklungsdatensatz
  vorkommen, werden ausgeschlossen.
- **Kriterium:** AUC des Modells auf diesen Signalen höher als die des heutigen vollständigen Werts auf denselben
  Signalen, und höchstens so viele echte Planeten unter 0,5 wie heute unter 60 Punkten.

### Ergebnis unabhängige Prüfung (2026-12-31): nicht bestätigt

`results/benchmark_test_2026-12-31/evaluation.json`. 56 Signale (34 Planeten, 16 Doppelsterne, 5 aktive, 1 Kontrollstern;
Sterne aus dem ML-Entwicklungsdatensatz ausgeschlossen).

- AUC Modell **0,902** gegenüber heutigem Wert **0,840** (Kriterium 1 erfüllt).
- Echte Planeten unter 0,5: **2** gegenüber 1 unter 60 Punkten heute (Kriterium 2 **nicht** erfüllt): TIC 34085383
  (3,5 d; Modell 0,31, heute 90) und TIC 52368076 (4,7 d; 0,31, heute 87). Umgekehrt TIC 279741379 (35,6 d): Modell
  0,95, heute 58.
- Mittelwerte je Klasse: Modell Planeten 0,87 / Doppelsterne 0,34 / aktive 0,19; heute 81 / 71 / 54 Punkte.
- **Urteil: keine Einführung.** Beide Verfahren machen unterschiedliche Fehler.
- **Nächster Schritt (neu vorab festzulegen):** Training um K-Zwerg-typische Fehlalarme erweitern (Doppelstern- und
  Variablenkataloge), Kombination aus heutigem Wert und Modell testen, Prüfung vorausschauend an TOIs, die nach dem
  2026-12-31 ein TFOPWG-Urteil erhalten.

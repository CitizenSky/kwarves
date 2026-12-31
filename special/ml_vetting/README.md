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

# Vertiefte Prüfung TIC 459928783

Stand 20.12.2026. Gerechnet aus 11 Sektoren (SPOC 2 min: S14, S20, S26, S47; TESS-SPOC 10/3,3 min: S40, S53, S59,
S60, S73, S74, S79) mit `special/deep_validation/deep_check.py`. Nur lesend; Pipeline, Datenbank und Matrix
unverändert.

Ausgangslage im Dashboard: E 59,2, konservative HZ (Grenzfall zu ZU_KALT), P = 359,16 d, 3 Transits,
Rp ≈ 3,8 R⊕, kein Katalogeintrag.

## Ergebnis: **WAHRSCHEINLICH FALSCH POSITIV** (Artefakt der PDC-Korrektur)

Die drei Einbrüche gibt es nur im korrigierten PDCSAP-Fluss. Im unkorrigierten SAP-Fluss derselben Sektoren ist
an keiner der drei Stellen ein Einbruch zu sehen. Die Verdünnung durch Nachbarsterne ist dabei vernachlässigbar
(CROWDSAP 0,985–0,999). Ein echter Transit von etwa 2.200 ppm müsste deshalb im SAP-Fluss fast gleich tief sein.

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | SAP gegen PDCSAP | Box-Tiefe PDCSAP 2.470 / 2.045 / 2.168 ppm; SAP 5 ± 100 / −524 ± 188 / 129 ± 104 ppm (E0 S20, E3 S59, E4 S73) | **SAP ohne Einbruch** |
| 1 | Gegenprobe ±2 d, quadratische Basislinie | PDCSAP 3.600 / 5.415 / 4.831 ppm, SAP −468 / −563 / 101 ppm | bestätigt |
| 2 | Form | PDCSAP zeigt Wellen über Dutzende Stunden mit ±2 ppt; in S20 langsamer Abfall und sprunghafter Anstieg; in S73 breite Mulde. Im SAP fehlen diese Wellen | kein Transitprofil |
| 3 | Dauer | T14 = 9,7 / 23 / 20 h; maximal möglich bei zentralem Transit ≈ 10,3 h; Jackknife 20,4 h gegen 9,7 h | uneinheitlich, zu lang |
| 4 | Lücken (`near_gap`) | E3 und E4 an Lücken; E0 mit 7 markierten Momentum-Dumps innerhalb von 0,5 d | 3 von 3 auffällig |
| 5 | Centroid | E3: x −15σ, y −7σ | auffällig |
| 6 | Aliasse | P/3 = 119,7 d passt genauso gut (χ² 0,76) | Periode nicht eindeutig |
| 6 | Sekundäreinbruch | Phase 0,5: 45 ± 83 ppm | ok |
| 7 | Gleicher CCD | 6 % (S20) bzw. 18 % (S73) der anderen Sterne mit SNR ≥ 3 zur selben Zeit | schwach auffällig |
| 7 | Gaia | Überschussrauschen ohne Bahnlösung | offen |

## Fazit

Das Signal entsteht in der PDC-Korrektur, nicht am Stern: Der SAP-Fluss ist an allen drei Stellen flach. Dazu
kommen eine zu lange und uneinheitliche Dauer, Lücken bzw. Momentum-Dumps an allen drei Ereignissen und eine
nicht eindeutige Periode. Die lokale Evidenz von 59,2 stützt sich allein auf den PDCSAP-Fluss.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.
- `sap_vs_pdc.png`: SAP und PDCSAP der drei Ereignisse nebeneinander (±2 d).

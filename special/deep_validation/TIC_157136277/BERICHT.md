# Vertiefte Prüfung TIC 157136277

Stand 20.12.2026. Gerechnet aus 5 Sektoren (TESS-SPOC S10; SPOC 2 min S36, S63, S90, S100) mit
`special/deep_validation/deep_check.py`, dazu eine direkte Ansicht von SAP und PDCSAP an allen drei Ereignissen.
Nur lesend; Pipeline, Datenbank und Matrix unverändert.

Ausgangslage im Dashboard: E 57,4, optimistische HZ innen, P = 163,48 d, Tiefe ≈ 2,1 ppt, Rp ≈ 4,1 R⊕;
Teff 5.029 K, R★ 0,824 R☉; kein Katalogeintrag, kein TOI. Fremdlicht vernachlässigbar (TIC 0,4 %, CROWDSAP
≥ 0,988).

## Ergebnis: **FALSCH POSITIV** (Sternrotation und Datenlücken)

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | SAP gegen PDCSAP | Box-Tiefe PDCSAP 3.641 / 1.171 / 3.514 ppm; SAP 12 ± 89 / −114 ± 86 / 126 ± 83 ppm (E4 S36, E13 S90, E15 S100) | **SAP ohne Einbruch** |
| 2 | Lichtkurve | Starke Schwankung von mehreren ppt; die Rotationssuche findet 9,27 d (Leistung 0,60). E4 liegt am Datenbeginn, E13 auf einer steilen Flanke, E15 im Tiefpunkt einer Mulde mit einer Datenlücke in der Mitte | **kein Transitprofil** |
| 3 | Tiefe | χ² = 505 bei 2 Freiheitsgraden | uneinheitlich |
| 3 | Dauer | T14 = 20,7 / 11,8 / 16,3 h | uneinheitlich |
| 4 | Lücken (`near_gap`) | alle drei; E4 0,65 d vom Sektorrand; E13 und E15 mit je 4 Momentum-Dumps innerhalb von 0,5 d | 3 von 3 |
| 5 | Centroid | E4 −5,8σ / 3,9σ; E13 und E15 je 43–51σ | **stark verschoben** |
| 6 | Gerade/ungerade | 4,0σ | auffällig |
| 7 | Fremdlicht | 0,4 %; die Schwankung kommt also vom Stern selbst | – |

## Fazit

Die drei Ereignisse sind keine Transits. Sie entstehen aus der starken Rotationsschwankung des Sterns (≈ 9,3 d)
zusammen mit Datenlücken und Momentum-Dumps. Im unkorrigierten SAP-Fluss ist an keiner der drei Stellen ein
kastenförmiger Einbruch zu sehen.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.
- `sap_vs_pdc.png`: SAP und PDCSAP der drei Ereignisse (±2 d).

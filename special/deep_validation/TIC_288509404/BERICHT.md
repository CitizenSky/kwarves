# Vertiefte Prüfung TIC 288509404

Stand 20.12.2026. Gerechnet aus 26 Sektoren (SPOC und TESS-SPOC, S14–S86) mit
`special/deep_validation/deep_check.py`, dazu eine direkte Ansicht von SAP und PDCSAP an allen fünf Epochen. Nur
lesend; Pipeline, Datenbank und Matrix unverändert.

Ausgangslage im Dashboard: E 57,4, konservative HZ, P = 305,42 d, Tiefe ≈ 530 ppm, Rp ≈ 1,8 R⊕; Teff 5.111 K,
R★ 0,729 R☉; kein Katalogeintrag, kein TOI. Fremdlicht vernachlässigbar (TIC 0,2 %, CROWDSAP ≥ 0,988).

## Ergebnis: **SIGNAL NICHT BELEGT** (eher kein Planet)

## Prüfpunkte

| # | Epoche | Sektor | Tiefe PDCSAP | Tiefe SAP | T14 | Befund |
|---|---|---|---|---|---|---|
| E0 | 0 | S18 | 869 ± 91 ppm | 464 ± 313 ppm | 8,6 h | direkt nach einer Datenlücke (`near_gap`), Centroid ±67σ; im SAP ein Trend statt eines Einbruchs |
| E2 | 2 | S40 | 332 ± 97 ppm | 278 ± 100 ppm | 3,5 h | sauber, aber nur 3,4σ |
| E3 | 3 | S51 | 1.061 ± 183 ppm | 1.683 ± 334 ppm | 14,0 h | breiter Einbruch, Centroid −7σ |
| E5 | 5 | S74 | 545 ± 105 ppm | 110 ± 111 ppm | 12,2 h | an einer Lücke; im SAP eine Rampe am Datenbeginn, kein Einbruch |
| E6 | 6 | S85 | – | – | – | zur Transitzeit keine Daten (der Wert −1.777 ppm ist ein Randeffekt an der Lücke; kein Gegenbeleg) |

| Prüfung | Werte | Bewertung |
|---|---|---|
| Zeitpunkte | Abweichung von einer festen Periode +64 / −86 / +182 / +119 min (3,3–7,6σ) | **keine feste Periode** |
| Tiefen | χ² = 69 bei 4 Freiheitsgraden | uneinheitlich |
| Dauer | 3,5–14 h; maximal bei zentralem Transit ≈ 9,4 h | uneinheitlich |
| Gleicher CCD | S18: 28 % der anderen Sterne mit SNR ≥ 3 | Systematik in S18 |
| Gerade/ungerade, Rotation | 0,9σ; keine Rotation | ok |

## Fazit

- Die vier Ereignisse ergeben keinen einheitlichen Transit.
- E0 und E5 sind wahrscheinlich Systematik an Datenlücken: Im SAP-Fluss fehlt der Einbruch, und bei E0 springt
  der Centroid.
- Übrig bleiben E2 und E3. Sie passen weder in der Tiefe (330 gegen 1.060 ppm) noch in der Dauer (3,5 gegen 14 h)
  noch zeitlich zu einer festen Periode zusammen.
- Ein kleiner Planet bei diesem Stern ist damit nicht ausgeschlossen. Das Signal in den Daten belegt ihn aber
  nicht.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.
- `sap_vs_pdc.png`: SAP und PDCSAP an allen fünf Epochen (±2 d).

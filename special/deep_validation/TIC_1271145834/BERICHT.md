# Vertiefte Prüfung TIC 1271145834

Stand 20.12.2026. Gerechnet aus 42 QLP-Sektoren (S14–S86) mit `special/deep_validation/deep_check.py`. Nur
lesend; Pipeline, Datenbank und Matrix unverändert.

Ausgangslage im Dashboard: E 58,0, konservative HZ, P = 129,55 d, 3 Ereignisse, Tiefe ≈ 3 %, Rp ≈ 11,7 R⊕;
Teff 4.205 K, R★ 0,607 R☉; kein Katalogeintrag, kein TOI. Fremdlicht laut TIC: **4,2** (der Nachbarfluss im
Messfeld ist rund viermal so groß wie der des Sterns selbst).

## Ergebnis: **FALSCH POSITIV** (keine Periodizität, Systematik oder Fremdquelle)

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | Periode | Epochen −9 (S14), −7 (S23) und −1 (S52) haben Daten, zeigen aber keinen Einbruch: 4.149 ± 2.397 / −734 ± 1.394 / 4.956 ± 1.749 ppm statt ≈ 30.000 ppm | **Periode widerlegt** |
| 1 | Andere Perioden | Die Epochen mit Einbruch (0, 5, 6) liegen 5 und 1 Perioden auseinander, also kommt kein Teiler der Periode in Frage; P/3 passt nicht (χ² 689) | keine Periode |
| 2 | Tiefe | 27.449 ± 1.124 / 37.924 ± 6.315 / 40.451 ± 2.159 ppm; χ² 80 bei 2 Freiheitsgraden | uneinheitlich |
| 3 | Dauer | T14 = 19,8 / 26,7 / 6,9 h; maximal bei zentralem Transit ≈ 6,4 h | zu lang, uneinheitlich |
| 4 | Lücken (`near_gap`) | alle drei Ereignisse; E0 0,42 d vor dem Sektorrand; E5 und E6 mit je 3 Momentum-Dumps innerhalb von 0,5 d | 3 von 3 |
| 5 | Centroid | 21σ / 44σ / 26σ in beiden Achsen | **stark verschoben** |
| 5 | Gleicher CCD | S56: 40 % der anderen Sterne mit SNR ≥ 3, 20 % sogar stärker als das Ziel | **Systematik** |
| 5 | Fremdlicht | TIC-Kontamination 4,2: Ein echter 3-%-Einbruch des Sterns wäre unverdünnt ≈ 15 % (kein Planet); bei einem Nachbarn als Quelle ist der Stern nicht beteiligt | ungünstig |
| 6 | Größe | Rp ≈ 12,7 R⊕ aus der Faltung, ohne Korrektur für die Verdünnung | keine Erdgröße |

## Fazit

Das Signal ist kein periodischer Transit: Bei drei Epochen mit Daten fehlt der Einbruch, der bei dieser Tiefe
deutlich sichtbar sein müsste. Die drei Ereignisse liegen alle an Lücken oder Momentum-Dumps. Sie verschieben den
Centroid stark, und in S56 zeigen viele Sterne auf demselben CCD gleichzeitig einen Einbruch. Das Messfeld ist
zudem von Nachbarlicht dominiert. Wahrscheinlich sind es Systematik und Nachbarsterne.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.

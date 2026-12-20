# Vertiefte Prüfung TIC 325421515

Stand 20.12.2026. Gerechnet aus 7 QLP-Sektoren (S11, S38, S65, S99–S102) mit
`special/deep_validation/deep_check.py`, dazu eine direkte Ansicht von SAP und SYS_RM/KSPSAP an allen vier
Epochen. Nur lesend; Pipeline, Datenbank und Matrix unverändert.

Ausgangslage im Dashboard: E 56,8, optimistische HZ innen, P = 60,88 d, Tiefe ≈ 3,7 ppt, Rp ≈ 4,2 R⊕;
Teff 3.994 K, R★ 0,623 R☉; kein Katalogeintrag, kein TOI. **TIC-Kontamination 1,43**: Im Messfeld ist mehr
Nachbarlicht als Licht des Sterns selbst. QLP korrigiert das nicht, die echte Tiefe am Stern wäre also etwa
2,4-mal größer.

## Ergebnis: **SIGNAL NICHT BELEGT** (eher kein Planet; Systematik oder Fremdquelle)

## Prüfpunkte

| Epoche | Sektor | Tiefe SYS_RM | Tiefe SAP | Befund |
|---|---|---|---|---|
| −12 | S38 | −145 ± 762 ppm | −145 ± 762 ppm | Daten vorhanden (48 Punkte im Transitfenster), **kein Einbruch**; erwartet ≈ 4.000 ppm (≈ 5σ) |
| 0 | S65 | 4.787 ± 767 ppm | 4.696 ± 772 ppm | verrauscht; im SAP eher eine Stufe als ein Kasten; Centroid 7σ / 6σ |
| 16 | S99 | 5.175 ± 386 ppm | 5.180 ± 386 ppm | 0,54 d nach Sektorbeginn (Rampe); **60 %** der anderen Sterne auf dem CCD mit SNR ≥ 3 |
| 17 | S101 | 2.788 ± 390 ppm | 653 ± 384 ppm | an einer Lücke mit 2 Momentum-Dumps; Centroid −20σ / −16σ; 41 % der anderen Sterne mit SNR ≥ 3 |

| Prüfung | Werte | Bewertung |
|---|---|---|
| Zeitpunkte | O−C +5 / −37 / **+165 min (4,7σ)** | keine feste Periode |
| Tiefen | χ² = 47 bei 3 Freiheitsgraden | uneinheitlich |
| Gerade/ungerade | 4,2σ (3,1 gegen 6,0 ppt) | auffällig |
| Aliasse | P/2 und P/3 passen nicht | – |
| Sekundärscan | stärkste Werte nur in 2 Epochen mit χ² > 3.600 (Ausreißer) | kein Befund |
| Rotation | 13,2 d (Leistung 0,18) | schwach |

## Fazit

- Bei einer Epoche mit Daten (S38) fehlt der Einbruch.
- Von den drei übrigen liegen zwei an Sektorrand oder Lücke. Dort zeigen auch viele andere Sterne auf demselben CCD
  zur gleichen Zeit einen Einbruch.
- Das dritte (S65) ist verrauscht und im SAP-Fluss stufenförmig.
- Dazu kommen ein Zeitversatz von 4,7σ, ein Unterschied zwischen geraden und ungeraden Ereignissen von 4,2σ und
  ein von Nachbarlicht dominiertes Messfeld.
- Ein Planet ist nicht ausgeschlossen, aber nicht belegt.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.
- `events_raw.png`: SYS_RM/KSPSAP und SAP an allen vier Epochen (±2 d).

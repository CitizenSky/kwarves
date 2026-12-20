# Vertiefte Prüfung TIC 47006970

Stand 20.12.2026. Gerechnet aus 5 QLP-Sektoren (S8, S35, S62, S89, S99) mit `special/deep_validation/deep_check.py`;
Nachbarn aus Gaia DR3. Nur lesend; Pipeline, Datenbank und Matrix unverändert.

Ausgangslage im Dashboard: E 56,8, konservative HZ, P = 106,28 d, Tiefe ≈ 5 ppt, Rp ≈ 4,8 R⊕; Teff 4.102 K,
R★ 0,621 R☉; kein Katalogeintrag, kein TOI.

## Ergebnis: **FALSCH POSITIV** (Licht eines hellen Nachbarn, Systematik)

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | Nachbar | Gaia DR3 3820591117389958016 in **7,8″** Abstand, RP 8,65 gegen 11,92 mag (ΔRP −3,26, rund 20-mal heller); TIC-Kontamination 17,6 | **Messfeld vom Nachbarn bestimmt** |
| 1 | Folge | Läge der Einbruch von 5,8 ppt am Zielstern, wäre er dort ≈ 11 % tief (≈ 20 R⊕, kein Planet). Liegt er am Nachbarn, betrifft er den Zielstern nicht | in beiden Fällen kein Planet hier |
| 2 | SAP gegen SYS_RM | SYS_RM 7.727 / 5.941 / 5.176 ppm; SAP 7.675 / **−2.986** / **30.976** ppm | widersprüchlich |
| 3 | Centroid | −20σ / −24σ; −12σ / −10σ; −35σ / −39σ | **stark verschoben** |
| 4 | Lücken (`near_gap`) | E7 und E10 an Lücken mit 3 bzw. 2 Momentum-Dumps; E0 1,2 d vom Sektorrand | 2 von 3 |
| 5 | Gleicher CCD | 25 % / 50 % / 12 % der anderen Sterne mit SNR ≥ 3 | Systematik |
| 6 | Tiefe, O−C, gerade/ungerade | χ² 0,9 bei 2 Freiheitsgraden; O−C ≤ 0,7σ; 0,4σ | unauffällig |
| 6 | Dauer | T14 ≈ 19 h (Faltung) gegen maximal ≈ 9 h bei zentralem Transit | zu lang |

## Fazit

Die Zeitpunkte passen zwar gut zu einer festen Periode. Das Messfeld wird aber von einem rund 20-mal helleren Stern
in 7,8″ Abstand bestimmt. Der SAP-Fluss widerspricht sich, der Centroid ist stark verschoben, und zwei Ereignisse
liegen an Lücken. Selbst wenn der Einbruch echt am Zielstern läge, wäre er unverdünnt rund 11 % tief und damit
für einen Planeten zu groß. Ein mögliches Signal des hellen Nachbarn ist nicht Gegenstand dieser Prüfung.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.

# Prüfung TIC 272747439

Stand 20.12.2026. B-Kandidat der HZ-Einordnung. Grundlage: `deep_check.py` (automatische Vorprüfung), direkte
Ansicht von SAP und PDCSAP und PRF-Szenenfit (`special/deep_validation/prf_fit.py`) für S16 (SPOC-TPF, Kamera 3/
CCD 3) und S77 (TESS-SPOC-TPF, Kamera 2/CCD 2). Nur lesend.

Ausgangslage: E 55,6, konservative HZ, P = 165,28 d, 3 Ereignisse (S16, S77, S83), Tiefe ≈ 1,6 ppt, Rp ≈ 3,0 R⊕;
Gaia RUWE 1,16; TIC-Kontamination 0,06; kein TOI, keine Aufnahmen.

## Lichtkurve

| Epoche | Sektor | Tiefe PDCSAP | Tiefe SAP | Befund |
|---|---|---|---|---|
| 0 | S16 | 1.209 ± 257 ppm | 1.360 ± 241 ppm | ordentlich, SNR 4,7 |
| 4 | S40 | 302 ± 286 ppm | – | kein Einbruch (≈ 4,5σ zu flach) |
| 10 | S77 | 2.270 ± 390 ppm | 1.612 ± 357 ppm | ordentlich, SNR 5,8; Centroid 4,6σ |
| 11 | S83 | 1.472 ± 238 ppm | **−830 ± 449 ppm** | an einer Lücke mit 3 Momentum-Dumps; im SAP eine Beule statt eines Einbruchs → Artefakt |

## PRF-Szenenfit

| Sektor | Tiefe am Zielstern (Differenzbild) | Fehler aus Schein-Epochen | Befund |
|---|---|---|---|
| S16 | **−52 ppm** | ± 681 ppm | kein Einbruch am Zielstern; der Zielstern verbessert den Fit nicht (χ² 452,0 gegen 452,6 ohne Quelle) |
| S77 | 1.434 ppm | ± 2.115 ppm | zu verrauscht |

Die besten Einzelquellen liegen in beiden Sektoren am Bildrand (150–166″); das ist Systematik, kein Befund.

## Fazit: **OFFEN, SCHWACH**

- Von drei Ereignissen ist eines (S83) ein Artefakt.
- Das Ereignis in S16 ist im Differenzbild am Zielstern nicht zu sehen (1,8σ unter der Lichtkurventiefe); S77 ist
  auf Pixelebene zu verrauscht.
- In S40 fehlt der Einbruch trotz Daten.
- Ein Planet ist nicht ausgeschlossen, aber kaum belegt. Der Kandidat bleibt aktiv; die PRF-Prüfung steht als
  „offen“ in `dashboard/data/hz-deep-search/method-checks.json`. Neue Sektoren sollten zeigen, ob sich das Signal
  wiederholt.

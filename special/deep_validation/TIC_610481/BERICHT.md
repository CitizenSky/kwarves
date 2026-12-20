# Prüfung TIC 610481

Stand 20.12.2026. B-Kandidat der HZ-Einordnung. Grundlage: `deep_check.py` aus der automatischen Vorprüfung und
eine direkte Ansicht von SAP und PDCSAP (`special/deep_validation/b_tier_events_2026-12-20.png`). Nur lesend.

Ausgangslage: E 35,4, optimistische HZ innen, P = 66,74 d, 2 Ereignisse (S32, S98, 27 Perioden auseinander),
Tiefe ≈ 5,7 ppt, Rp ≈ 5,6 R⊕; TIC-Kontamination 0,34; kein TOI.

| Epoche | Sektor | Tiefe PDCSAP | Tiefe SAP | Befund |
|---|---|---|---|---|
| 0 | S32 | 5.767 ± 571 ppm | 2.089 ± 456 ppm | 0,02 d vor dem Sektorende (`near_gap`); im SAP ein Drittel |
| 27 | S98 | 4.178 ± 1.084 ppm | 3.809 ± 1.087 ppm | einzeln schwach (SNR 3,9), 1,9 h; Centroid −20σ / +10σ |

## Fazit: **SIGNAL NICHT BELEGT** (eher kein Planet)

- Das Ereignis in S32 ist ein Randeffekt am Sektorende.
- Übrig bleibt ein einzelnes schwaches Ereignis mit stark verschobenem Centroid. Daraus lässt sich keine Periode
  bestimmen; die Periode von 66,7 d ist nicht belegt.

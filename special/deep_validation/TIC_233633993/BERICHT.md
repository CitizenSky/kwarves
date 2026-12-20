# Prüfung TIC 233633993 (TOI-2083)

Stand 20.12.2026. Nur lesend; Pipeline, Datenbank und Matrix unverändert.

## Ausgangslage

- HZ-Kandidat: E 35,4, P = 282,1 d, HZ-Stufe C.
- Die automatische Vorprüfung fand nur ein Ereignis mit Einbruch („wenige Ereignisse“).
- Der Stern ist **TOI-2083**. TOI-2083.01 ist ein Planetenkandidat (PC) mit P = 17,9696 d, 1.231 ppm, 4,2 h,
  ≈ 3,1 R⊕. ExoFOP vermerkt: „Centroid scattered between sectors; crowded field“.

## Ergebnis

| Epoche | Sektor | BTJD | Tiefe (SAP) | Abstand zum nächsten TOI-2083.01-Transit |
|---|---|---|---|---|
| 0 | S59 | 2935,789 | 2.015 ± 235 ppm (1.882 ± 223 ppm) | **0,4 h** |
| 2 | S80 | 3500,014 | 335 ± 387 ppm (kein Einbruch, an einer Lücke) | – |

Der einzige Einbruch ist ein Transit des bekannten inneren Kandidaten TOI-2083.01. Die Periode von 282,1 d entstand
aus diesem einen Ereignis; 282,1 / 17,97 = 15,7 ist keine ganze Zahl.

## Fazit: **KEIN EIGENES SIGNAL**

Unser HZ-Signal ist ein Transit von TOI-2083.01 (17,97 d). Es gibt keinen Hinweis auf einen zweiten, äußeren Planeten.
Die automatische Vorprüfung bekommt dafür das harte Warnzeichen `TOI_TRANSIT` (eigener PR).

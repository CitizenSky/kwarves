# Pixel- und PRF-Prüfung TIC 201493744

Stand 20.12.2026. B-Kandidat der HZ-Einordnung (saubere Lichtkurven-Vorprüfung, Gaia unauffällig). Nur lesend;
Pipeline, Datenbank und Matrix unverändert.

## Ausgangslage

- E 52,2, optimistische HZ innen, P = 82,65 d (2 Transits, S33 und S98; P/2 nicht ausgeschlossen).
- Die Einbrüche sind 5–7 ppt tief und nur ≈ 2,1 h lang (bei zentralem Transit bis ≈ 6,3 h möglich), in SAP und
  PDCSAP gleich. Rp ≈ 6,8 R⊕.
- Gaia: Parallaxe 7,36 mas (≈ 444 ly), RUWE 1,05.

## Vorgehen

- `special/deep_validation/prf_fit.py` auf den TESS-SPOC-TPF von S33 (Kamera 3/CCD 2).
- Für S98 gibt es keinen TPF; dort ein TESScut-Ausschnitt (13 × 13 Pixel, Kamera 3/CCD 1).

## Ergebnis

| Sektor | Tiefe Zielstern | Vergleichsstern | Δχ² Ziel − Vergleich | Streuung (max.) in Schein-Epochen | Bewertung |
|---|---|---|---|---|---|
| S33 (TPF) | **6.025 ± 590 ppm** | Gaia DR3 2886304201433355264 (58,9″, ΔRP 2,62) | **−127,1** | 1,7 (4,6) | Zielstern statt Nachbar |
| S98 (TESScut) | **4.538 ± 1.038 ppm** | Gaia DR3 2886301315215631872 (165,8″, Bildrand) | +15,7 | 10,7 (51,9) | nicht signifikant; Bildrand |

**Gebundener Begleiter in 3,7″:** Gaia DR3 2886304029632639616.

- **Gebunden:** Parallaxe 7,34 ± 0,12 gegen 7,36 ± 0,01 mas; Eigenbewegung −60,2 / −46,4 gegen −59,9 / −46,0 mas/a.
  Bei 3,7″ und ≈ 136 pc liegt er rund 500 AE vom K-Zwerg entfernt.
- **Art:** G = 18,04, BP−RP = 3,01, absolute G-Helligkeit ≈ 12,4: ein später M-Zwerg mit ≈ 0,17 M☉ und ≈ 0,2 R☉.
- **PRF-Fit:** Er erklärt den Einbruch in S33 genauso gut wie der Zielstern (χ² 119,4 gegen 123,2). 3,7″ sind nur
  0,18 TESS-Pixel; der PRF-Fit kann die beiden nicht trennen.
- **Dauer:** Bei einem zentralen Transit vor dem M-Zwerg wären bei dieser Periode ≈ 2,9 h möglich, beobachtet sind
  ≈ 2,1 h; das passt gut. Am K-Zwerg ginge es nur als fast streifender Transit (maximal 6,3 h).
- **Größe:** Am M-Zwerg wäre der Einbruch ≈ 26 % tief, ein Bedeckungsdoppelstern oder ein Riesenplanet. Beides
  läge nicht in der HZ des K-Zwergs.

## Fazit: **NICHT ENTSCHIEDEN; WAHRSCHEINLICH VOM GEBUNDENEN M-ZWERG**

- Weiter entfernte Nachbarn sind ausgeschlossen.
- Der Einbruch kommt entweder vom K-Zwerg (dann fast streifend) oder vom gebundenen M-Zwerg 3,7″ daneben (dann
  passt die Dauer, aber ≈ 26 % tief, kein HZ-Planet). Das Szenario „gebundenes Dreifachsystem“ ist damit nicht
  ausgeschlossen, sondern wahrscheinlich.
- Klären kann das nur eine Beobachtung, die 3,7″ trennt: Bodenphotometrie bei gutem Seeing oder hochauflösende
  Aufnahmen.

Dateien:

- `prf_fit.png`, `prf_fit.json`: Fit für S33 und S98.
- `prf_fit_s98_vs_edge.json`: S98 gegen den Stern am Bildrand.
- `report.json`, `events.png`: `deep_check.py`.
- `gaia_pm.csv`: Gaia-Quellen mit Eigenbewegung.

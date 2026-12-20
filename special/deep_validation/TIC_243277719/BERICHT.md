# Vertiefte Prüfung TIC 243277719

Stand 20.12.2026. Gerechnet aus 42 Sektoren (SPOC und TESS-SPOC, S14–S86) mit
`special/deep_validation/deep_check.py`, dazu eine eigene Nachmessung von SAP und PDCSAP. Dafür wurde je Ereignis
eine lokale Basislinie über ±1,5 d gelegt (linear und quadratisch), und die Fehler wurden aus der Streuung von
8-h-Mitteln außerhalb des Transits bestimmt (rotes Rauschen). Nur lesend; Pipeline, Datenbank und Matrix
unverändert.

Ausgangslage im Dashboard: E 56,8, konservative HZ, P = 224,03 d, Tiefe ≈ 650 ppm, Rp ≈ 2,0 R⊕; Teff 4.708 K,
R★ 0,719 R☉; kein Katalogeintrag, kein TOI. Fremdlicht vernachlässigbar (TIC 0,5 %, CROWDSAP ≥ 0,994).

## Ergebnis: **SIGNAL NICHT BELEGT** (Grenzfall; vermutlich durch die PDC-Korrektur verstärkt)

## Was dafür spricht

| Prüfung | Werte | Bewertung |
|---|---|---|
| Zeitpunkte | O−C −1 / +5 / −1 min (≤ 0,1σ) | sehr gut, aber bei 3 Ereignissen und 2 angepassten Parametern kein starkes Argument |
| Tiefe (`deep_check`) | 528 ± 119 / 580 ± 109 / 819 ± 246 ppm; χ² 1,1 bei 2 Freiheitsgraden | konsistent |
| Lücken | keine (`near_gap` nein, keine Momentum-Dumps) | ok |
| Gleicher CCD | 2 % / 3 % / 12 % der anderen Sterne mit SNR ≥ 3 | ok |
| Aliasse | P/2 und P/3 ausgeschlossen | ok |
| Sekundäreinbruch | Phase 0,5: 66 ± 45 ppm | ok |
| Rotation | schwach (34,7 d, Leistung 0,08) | ok |

## Was dagegen spricht

| Prüfung | Werte | Bewertung |
|---|---|---|
| SAP gegen PDCSAP (Nachmessung, quadratische Basislinie) | PDCSAP 355 ± 133 / 1.102 ± 348 / 802 ± 230 ppm, gewichtet **529 ± 109 ppm**; SAP −31 ± 257 / −210 ± 306 / 191 ± 57 ppm, gewichtet **169 ± 54 ppm** | **≈ 3σ Unterschied** bei vernachlässigbarem Fremdlicht |
| Form | In S56 baut der PDCSAP eine breite Mulde über ±20 h auf, die im SAP fehlt; in S80 ist der SAP-Einbruch nur etwa ein Viertel so tief | PDC-Anteil wahrscheinlich |
| Dauer | T14 je Ereignis 7,0 / 15,0 / 11,2 h, Faltung 12,2 ± 1,2 h; maximal ≈ 8,7 h bei zentralem Transit | **zu lang (≈ 2,9σ)** |
| Centroid | E5: −5,7σ / −10,8σ | auffällig |
| Stärke | SNR je Ereignis 4,4 / 5,3 / 3,3 | jedes einzeln schwach |

## Fazit

Ein echter, flacher Transit ist nicht ausgeschlossen. Im unkorrigierten SAP-Fluss bleibt aber nur etwa ein Drittel
der Tiefe übrig, obwohl kaum Fremdlicht im Messfeld liegt. Dazu kommen die zu lange Dauer und der Centroid-Befund
in S56. Das Signal ist damit nicht belegt. Für einen Planeten mit ≈ 2 R⊕ wäre eine unabhängige Bestätigung durch
spätere Sektoren nötig.

Dateien:

- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzelereignisse und Faltung.
- `sap_vs_pdc.png`: PDCSAP und SAP der drei Ereignisse nach Abzug der quadratischen Basislinie (±1,5 d).

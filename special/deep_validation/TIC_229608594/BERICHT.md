# Vertiefte Prüfung TIC 229608594 (TOI-2298.01)

Stand 19.12.2026. Gerechnet aus 40 SPOC-Sektoren (2 min, PDCSAP) mit `special/deep_validation/deep_check.py`. Nur
lesend; Pipeline, Datenbank und Matrix unverändert.

## Ergebnis: **SIGNAL PLAUSIBLE**, nicht bestätigt

TIC 229608594 ist **TOI-2298.01**: Planetenkandidat (TFOPWG „PC“), seit 30.09.2020, entdeckt von Planet Hunters
TESS als Einzeltransit. Unsere Pipeline hat das Signal unabhängig wiedergefunden. Transitzeit (BTJD 1960,03), Tiefe
(1.975 gegen 1.990 ppm) und Dauer stimmen mit dem TESS-Projekt überein.

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | Tiefe | Faltung 1.975 ± 94 ppm; je Transit 2.137 ± 150 / 2.281 ± 297 / 1.703 ± 140 / 1.688 ± 188 ppm; χ² = 13,6 bei 3 Freiheitsgraden | ok / leicht auffällig |
| 1 | Rp | ≈ 3,2 R⊕ (TOI: 2,90 R⊕) | ok |
| 2 | R★ | TIC 0,66 R☉; Gaia FLAME 0,655 R☉; 83,9 pc | ok |
| 2 | HZ | L 0,13–0,146 L☉, a 0,485 AE, S = 0,55–0,62 S⊕ (konservative HZ) | ok |
| 3 | O−C | +3 / +36 / −13 / +8 min (≤ 1,8σ) | ok |
| 3 | Periode | **146,5778 ± 0,0006 d**; ExoFOP-Nutzerwert (2022-11-18) 146,5821 ± 0,0013 d | ok |
| 4 | Dauer | 7,0 / 7,6 / 7,7 h, maximal möglich bei zentralem Transit ≈ 7,3 h | ok |
| 4 | Lücken | S24 und S56 sauber; S51 am Sektorrand, S83 mit Lagekorrekturen (`near_gap`) | 2 von 4 auffällig |
| 5 | Nachbarsterne (Gl. 3) | Stern bei 19,6″ bräuchte 17 %, bei 37,8″ 18 %, fast gleich heller Stern bei 58,9″ nur 0,4 % Bedeckung | **offen** |
| 5 | Centroid | S24 sauber, S56 5,7σ, S83 −13σ | uneinheitlich |
| 5 | Gleicher CCD | kein anderer Stern mit ebenso starkem Einbruch in S24/S56/S83 | ok |
| 6 | Aliasse | P/2 und P/3 durch Daten ohne Einbruch ausgeschlossen; 2P ausgeschlossen (gerade und ungerade Epochen mit Transit) | ok |
| 6 | Gerade/ungerade | 1,2σ | ok |
| 6 | Sekundäreinbruch | Phase 0,5: 33 ± 51 ppm; Scan: nur Ausreißer an Lücken | ok |
| 6 | Rotation | nur schwache Perioden (27–32 d) | ok |
| 7 | Gaia, RV | RUWE 1,11, keine Bahnlösung; keine RV | ok / offen |

## ExoFOP (gelesen am 19.12.2026)

- TESS-Projekt (2026-11-02): „background contamination in s24; possible IS; still a single as of s60“.
- Periode 146,5821 ± 0,0013 d von einem Nutzer hochgeladen (2022-11-18; „Period constrained by transits in secs.
  18,24,56“). Unsere Periode ist also nicht neu.
- Speckle NESSI@WIYN: vermuteter Begleiter bei 0,076″ (Δmag 1,82, „merely suspected detection“); AstraLux und SAI:
  nichts Helleres als Δ 3,8–4,7 mag innerhalb 1″.
- Spektren TRES und Keck HIRES; keine RV-Zeitreihe.

## Folgen

- Als **Referenz-Kandidat** im Dashboard geführt (Unterkategorie „Referenz – bekannte Kandidaten, nicht bestätigt“
  unter dem Archiv bestätigter Planeten). Kein bestätigter Planet: Evidenz und Status bleiben unverändert.
- Offen: Pixelprüfung (TESScut/TPF) für S24 und S56 wegen der Nachbarsterne.

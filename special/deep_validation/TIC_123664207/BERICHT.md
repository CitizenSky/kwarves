# Vertiefte Prüfung TIC 123664207 (TOI-2493.01)

Stand 20.12.2026. Gerechnet aus 7 Sektoren (TESS-SPOC S6; SPOC 2 min S33, S87, S98, S107, S108, S109) mit
`special/deep_validation/deep_check.py`. Nur lesend; Pipeline, Datenbank und Matrix unverändert.

Ausgangslage im Dashboard: E 58,6, optimistische HZ innen, P = 79,03 d, 3 Transits, Rp ≈ 2,3 R⊕, Teff 4.242 K,
R★ 0,652 R☉, M★ 0,66 M☉; Katalog „Bekanntes System; lokales Signal nicht zugeordnet“.

## Ergebnis: **SIGNAL PLAUSIBEL**, nicht bestätigt

TIC 123664207 ist **TOI-2493.01**. ExoFOP führt dort nur einen Einzeltransit aus Sektor 33 (BTJD 2225,806; Tiefe
1.704 ± 247 ppm; ohne Periode; Nutzer-Upload „PC“, 2,93 R⊕). Dieser Transit ist Epoche 9 unserer Ephemeride.
Zwei weitere Transits in S98 und S107 legen die Periode auf **79,0301 ± 0,0004 d** fest. Auf ExoFOP steht keine
Periode, und eine Websuche ergab keine Veröffentlichung dazu. Das ist kein Beleg, dass die Periode neu ist.

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | Tiefe | Box je Transit 1.303 ± 157 / 1.479 ± 167 / 1.255 ± 159 ppm; χ² = 1,04 bei 2 Freiheitsgraden; Faltung 1.690 ± 137 ppm | ok |
| 1 | SAP gegen PDCSAP | SAP 1.382 ± 159 / 1.172 ± 168 / 1.320 ± 158 ppm | **ok, stimmt überein** |
| 1 | Rp | ≈ 2,9 R⊕ aus der Faltung | ok |
| 2 | Ephemeride | P = 79,03008 ± 0,00036 d; O−C +2 / −37 / +3 min (≤ 2,1σ) | ok |
| 3 | Dauer | T14 je Transit 6,3 / 8,3 / 5,8 h, Faltung 7,2 ± 0,6 h; maximal bei zentralem Transit ≈ 5,8 h | **leicht zu lang (≈ 2,4σ)** |
| 4 | Lücken (`near_gap`) | keine; keine Momentum-Dumps innerhalb von 0,5 d | ok |
| 5 | Centroid | ≤ 2,3σ | ok |
| 5 | Gleicher CCD | 0–4 % der anderen Sterne mit SNR ≥ 3 zur selben Zeit | ok |
| 6 | Aliasse | P/2 und P/3 ausgeschlossen (Epochen mit Daten ohne Einbruch, χ² 156 bzw. 100) | ok |
| 6 | Gerade/ungerade | 0,7σ | ok |
| 6 | Sekundäreinbruch | Phase 0,5: −460 ± 106 ppm (kein Einbruch); stärkster Scan-Wert Phase 0,40 mit χ² 94 zwischen Epochen (Ausreißer), Phase 0,855 nur 4,5σ bei 131 Versuchen und 2 Epochen | ok / beobachten |
| 6 | Rotation | nur schwache Perioden (28–35 d, Leistung ≤ 0,09) | ok |
| 7 | Gaia | RUWE 1,18, `non_single_star` 0; Fremdlicht laut TIC 0,5 % | ok |
| 7 | Nachbarsterne (Gl. 3) | Innerhalb 2 Pixel (42″) bräuchte ein Nachbar ≥ 31 % Bedeckung. Plausibel wären nur weiter entfernte: 72,0″ (ΔRP 3,98) 5,2 %, 98,8″ (ΔRP 3,95) 5,1 %, 106,3″ (ΔRP 1,79) 0,7 % | **offen** |

## Fazit

- **Was dafür spricht:** Drei saubere Transits mit gleicher Tiefe in SAP und PDCSAP, keine Lücken, kein
  auffälliger Centroid, keine Aliasse und kein Sekundäreinbruch. Das Signal stimmt mit dem bekannten Einzeltransit
  von TOI-2493.01 überein.
- **Was offen bleibt:**
  - Die Dauer ist etwas länger als für einen zentralen Transit um diesen Stern möglich (≈ 2,4σ). Möglich sind eine
    exzentrische Bahn, ein etwas größerer Stern oder ein Blend.
  - Die Nachbarn in 3–5 Pixeln Abstand sind nur über den Centroid eingeschränkt.
- **Nächste Schritte:**
  - Pixel- und PRF-Prüfung: erledigt am 20.12.2026; der Transit liegt am Zielstern (siehe unten).
  - Die Periode von 79,03 d könnte als Hinweis an ExoFOP gehen, aber nur nach Freigabe durch Koni. Es gibt keine
    automatische Freigabe.

## Pixel- und PRF-Prüfung (20.12.2026)

So wurde gerechnet:

- **Methode:** dieselbe wie bei TOI-2298.01, mit `special/deep_validation/prf_fit.py` auf die SPOC-TPFs der drei
  Transit-Sektoren.
- **Geometrie:** Die Sektoren liegen auf drei verschiedenen Kamera/CCD-Kombinationen: S33 auf 2/1, S98 auf 2/2,
  S107 auf 4/4.
- **Modell:** offizielle TESS-PRF-Modelle von MAST (start_s0004) und 151 Gaia-DR3-Quellen innerhalb 170″ mit
  Eigenbewegung.
- **Bildbewegung und Fehler:** Die Bildbewegung ist als eigener Term angepasst; die Fehler stammen aus 31–60
  Schein-Epochen ohne Transit.
- **Gemeinsamer Fit:** Zielstern und der Nachbar bei 106,3″ (Gaia DR3 2917842489888373504, ΔRP 1,79). Dieser
  Nachbar bräuchte nur 0,7 % Bedeckung und ist deshalb der plausibelste Fremdstern.
- **Δχ²:** χ²(nur Zielstern) − χ²(nur Nachbar). Negative Werte sprechen für den Zielstern.

| Sektor | Kamera/CCD | Tiefe Zielstern | Tiefe Nachbar 106″ (im eigenen Fluss) | Δχ² | Streuung (max.) ohne Transit | beste Einzelquelle |
|---|---|---|---|---|---|---|
| S33 | 2/1 | **1.676 ± 329 ppm** | 963 ± 852 ppm | **−48,8** | 2,2 (7,0) | Zielstern |
| S98 | 2/2 | 1.355 ± 771 ppm | −345 ± 2.384 ppm | **−40,4** | 9,0 (57,8) | Zielstern |
| S107 | 4/4 | **1.552 ± 331 ppm** | −1.415 ± 755 ppm | **−35,1** | 2,2 (6,4) | Zielstern |
| **Gewichtet** | | **1.593 ± 223 ppm (7,1σ)** | ≈ −370 ± 550 ppm | | | |

Zur Einordnung:

- **Zielstern:** In allen drei Sektoren erklärt er das Differenzbild am besten. Das gilt nicht nur gegenüber dem
  Nachbarn bei 106″, sondern gegenüber jeder einzelnen Gaia-Quelle im Bild. In S33 und S107 liegt der Abstand weit
  außerhalb der Streuung der Schein-Epochen. Die Tiefe von 1.593 ± 223 ppm passt zur Lichtkurve.
- **Nachbar bei 106″:** Er müsste etwa 7.000 ppm in seinem eigenen Fluss zeigen; gemessen sind etwa
  −370 ± 550 ppm. Damit ist er ausgeschlossen.
- **Nachbarn bei 72″ und 98,8″:** Sie wären mit 5 % Bedeckung möglich gewesen, sind in den Einzelquellen-Fits aber
  in keinem Sektor unter den besten.
- **Bildränder:** In S98 und S33 bleibt das Szenen-Residuum an einer Bildecke groß, weil dort ein heller Stern nur
  teilweise im Bild liegt. Das betrifft den Zielstern nicht.
- **Enge Begleiter:** Was näher als etwa 1″ am Stern liegt, kann der PRF-Fit nicht trennen. ExoFOP hat dafür
  Speckle-Aufnahmen (Gemini/Zorro, 2023-01-08): kein Begleiter bis Δ 6,89 mag (832 nm) bzw. Δ 5,87 mag (562 nm) bei
  0,5″. Ein solcher Begleiter bräuchte über 30 % Bedeckung. Außerdem gibt es AO-Aufnahmen (Shane/ShARCS) und
  Spektren (Keck HIRES, CHIRON, TRES) ohne gemeldete Auffälligkeiten.

### Fazit Pixelprüfung: **TRANSIT AM ZIELSTERN**

Der Nachbarstern-Fall ist damit weitgehend ausgeschlossen. Offen bleiben:

- die etwas zu lange Dauer (≈ 2,4σ);
- eine Massenbestimmung über die Radialgeschwindigkeit (RV);
- ein sehr enger, ungetrennter Begleiter unter etwa 0,1″.

Dateien:

- `prf_fit.png` / `prf_fit.json`: drei Reihen je Sektor (Bild, Szenen-Residuum, Differenz/σ mit Modellkonturen).
- `gaia_pm.csv`: Gaia-Quellen mit Eigenbewegung.
- `report.json`: Ergebnisse von `deep_check.py`.
- `events.png`: Einzeltransits und Faltung.
- `gaia.csv`: Gaia-DR3-Quellen innerhalb 126″.

# Pixel- und PRF-Prüfung TIC 370716860

Stand 20.12.2026. B-Kandidat der HZ-Einordnung (saubere Lichtkurven-Vorprüfung, Gaia unauffällig). Nur lesend;
Pipeline, Datenbank und Matrix unverändert.

## Ausgangslage

- E 45,0, konservative HZ, P = 269,61 d (2 Transits, S56 und S76; P/2 und P/3 nicht ausgeschlossen), Tiefe
  ≈ 1 ppt, Rp ≈ 3,0 R⊕.
- Teff aus dem TIC, Gaia-Parallaxe 13,22 mas (≈ 247 ly), RUWE 0,75. TIC-Kontamination 0,25.
- Die beiden Einbrüche sind scharf, etwa 2,2 h lang und in SAP und PDCSAP gleich. Bei zentralem Transit wären
  bis ≈ 10 h möglich.
- Das Feld ist sehr dicht: 1.408 Gaia-Quellen innerhalb 216″.

## Vorgehen

- `special/deep_validation/prf_fit.py` auf die TESS-SPOC-TPFs von S56 (Kamera 3/CCD 2) und S76 (Kamera 4/CCD 4).
- Offizielle PRF-Modelle; Gaia-Quellen mit Eigenbewegung; Fehler aus Schein-Epochen ohne Transit.

## Ergebnis

| Sektor | Kamera/CCD | Tiefe Zielstern (nur mit Nachbar bei 35″) | Tiefe Zielstern (gemeinsam mit Stern bei 42,3″) | Tiefe Stern 42,3″ (eigener Fluss) | Δχ² Ziel − 42,3″ | Streuung (max.) in Schein-Epochen |
|---|---|---|---|---|---|---|
| S56 | 3/2 | 1.086 ± 398 ppm | 292 ± 448 ppm | 19 ± 6 % | **+165,9** | 24,7 (115) |
| S76 | 4/4 | 1.695 ± 425 ppm | 186 ± 323 ppm | 97 ± 33 % | **+150,6** | 39,1 (215) |

Zur Einordnung:

- In beiden Sektoren erklärt **Gaia DR3 1981041574965788800** das Differenzbild am besten: 42,3″ entfernt, ΔRP 6,09,
  Parallaxe 0,23 mas, also ein Hintergrundstern in rund 4 kpc. Seine χ² liegt bei 155 / 165 gegen 321 / 315 für
  den Zielstern.
- Für den beobachteten Einbruch bräuchte dieser Stern ≈ 26 % Bedeckung; das ist für einen Bedeckungsdoppelstern
  typisch.
- Werden Zielstern und dieser Stern gemeinsam gefittet, ist der Einbruch am Zielstern mit null verträglich.
- Die beiden Sektoren liegen auf verschiedenen Kameras und CCDs mit anderer Bildorientierung. Ein Bildfehler würde
  deshalb nicht in beiden auf denselben Himmelsort fallen.
- Die übrigen besten Einzelquellen liegen ebenfalls bei 40–43″, also in derselben Gegend.

## Fazit: **WAHRSCHEINLICH FALSCH POSITIV** (Bedeckungsdoppelstern im Hintergrund)

Der Einbruch liegt in beiden Sektoren beim schwachen Hintergrundstern 42,3″ entfernt, nicht am Zielstern. In S56
liegt das Ergebnis über allen Schein-Epochen; in S76 ist es kleiner als deren Maximum, zeigt aber auf denselben
Stern. Endgültig klären könnte es eine Transitbeobachtung vom Boden, bei der 42″ leicht getrennt werden.

Dateien:

- `prf_fit.png`, `prf_fit.json`: Fit mit dem Nachbarn bei 35″.
- `prf_fit_vs_42arcsec.json`: Fit mit dem Stern bei 42,3″.
- `report.json`, `events.png`: `deep_check.py`.
- `gaia_pm.csv`: Gaia-Quellen mit Eigenbewegung.

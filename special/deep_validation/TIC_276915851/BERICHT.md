# Vertiefte Prüfung TIC 276915851

Stand 19.12.2026. Gerechnet aus allen 12 lokalen QLP-Sektoren (S15, 16, 41, 55, 56, 57, 75, 76, 77, 82, 83, 84),
`SAP_FLUX` mit lokalem Polynom-Detrending (`special/deep_validation/validate_276915851.py`). Pipeline-Parameter,
Datenbank und Matrix wurden nicht verändert.

## Ergebnis: **LIKELY FALSE POSITIVE** – exzentrischer Bedeckungsdoppelstern

Das Signal ist echt, astrophysikalisch und streng periodisch, stammt aber nicht von einem Planeten:

- Hauptbedeckung 18,0 % tief, Rp ≈ 2,8–3,0 R_J (0,29–0,31 R☉), zu groß für einen Planeten.
- **Sekundäreinbruch bei Phase 0,798**, in allen vier Epochen, 3,6–3,8 % tief, 27–46σ: ein exzentrischer
  Bedeckungsdoppelstern. Ein Planet in der habitablen Zone kann keinen 3,7 % tiefen Sekundäreinbruch erzeugen.
- Gaia DR3 meldet unabhängig eine **Zweikörper-Bahnlösung** (NSS), RUWE 2,85, `non_single_star` = 3.

## Prüfpunkte

| # | Prüfung | Werte | Bewertung |
|---|---|---|---|
| 1 | Tiefe (Faltung) | Median 17,6 %, Trapez 18,0 ± 0,06 % (Pipeline 13,8 %, anderer Fluss) | auffällig |
| 1 | Tiefe je Einzeltransit | 18,0 / 17,0 / 17,8 / 19,4 % (je ±0,1 %); χ² = 511 bei 3 Freiheitsgraden, nicht konstant (vermutlich Blende/Verdünnung je Sektor) | auffällig |
| 1 | Rp = √δ · R★ | 31,4 R⊕ = 2,8 R_J = 0,29 R☉ | auffällig |
| 2 | R★ TIC | 0,677 R☉, Teff 4.446 K, logg 4,62, Tmag 11,75 | ok |
| 2 | R★ Gaia DR3 | Parallaxe 7,994 mas (125,1 pc = 408 ly), G = 12,45, BP−RP = 1,43; FLAME 0,695 R☉, GSP-Phot 0,717 R☉, Stefan-Boltzmann 0,73 R☉ | ok |
| 2 | Rp bei Gaia-R★ | 34,0 R⊕ = 3,0 R_J | auffällig |
| 2 | HZ | L = 0,161–0,189 L☉, a = 0,352 AE, S = 1,30–1,53 S⊕: formal OPT_HZ_INNEN, für einen Stern als Begleiter ohne Bedeutung | – |
| 3 | O−C | −0,9 / +1,4 / +0,7 / −0,6 min (−1,3 / +2,5 / +1,0 / −1,6σ), kein Driften | ok |
| 3 | Ephemeride | P = 91,094203 ± 0,000026 d, T0 = 2852,58852 ± 0,0002 BTJD | ok |
| 4 | Form | T14 7,6–7,8 h je Ereignis, gefaltet 7,69 h; tF/tT 0,36–0,38 | ok |
| 4 | Jackknife | Tiefe 17,4–18,5 %, T14 7,66–7,72 h | ok |
| 4 | Lücken/Rand/Flags | E0 (S56) 0,48 d vor dem Sektorrand, 7 markierte Punkte in ±0,5 d; übrige 3,0–3,8 d vom Rand; Lücken ≤ 1 h | E0 auffällig |
| 4 | Zusätzlicher Transit | 4. Transit in S16 (Epoche −12); die Pipeline las nur 8 der 12 Sektoren | Hinweis |
| 5 | P/2, P/3 | Zwischen-Epochen haben Daten ohne Einbruch: ausgeschlossen | ok |
| 5 | 2P = 182,19 d | Alle Transits auf geraden Epochen, ungerade ohne Daten: nicht unterscheidbar | nicht prüfbar |
| 5 | TESS-Artefakt | P/27,4 d = 3,32; P/13,7 d = 6,65 | ok |
| 6 | Gerade/ungerade | nur gerade Epochen beobachtet | nicht prüfbar |
| 6 | Phase 0,5 | 0,02 ± 0,04 %, kein Einbruch | ok |
| 6 | **Phase 0,798** | **3,81 / 3,68 / 3,63 / 3,75 % (27–46σ), je 18,37 d vor dem Haupttransit** | **entscheidend** |
| 6 | Rotation | stärkste Periode 19,16 d (Power 0,17), nicht bei P oder P/2 | ok |
| 6 | Centroid (SAP_X/Y) | Versatz im Transit 9–33σ je Sektor, Richtung wechselnd; ohne Pixeldaten nicht eindeutig | auffällig |
| 7 | Gaia | RUWE 2,85, NSS-Zweikörperbahn, `non_single_star` = 3 | auffällig |

Ein scheinbarer Einbruch bei Phase 0,32–0,36 im groben Phasen-Scan stammt aus Punkten an Sektorrändern (Ende S57,
Anfang S75, Ende S84; Rampen im SAP-Fluss) und ist kein astrophysikalisches Signal.

## Folgen

- Als Fehlalarm archiviert (`main/data/manual_verdicts.json`, Ursache `ECCENTRIC_ECLIPSING_BINARY`).
- Hinweis für die Pipeline: Für diesen Stern wurden nur 8 von 12 lokal vorhandenen QLP-Sektoren eingelesen.

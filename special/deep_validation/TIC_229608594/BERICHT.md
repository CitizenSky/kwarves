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
- Pixel- und PRF-Prüfung (20.12.2026): siehe unten. Ergebnis offen, eher Zielstern; der Verdacht auf einen Blend
  aus der einfachen Pixelprüfung hält der PRF-Analyse nicht stand, ist aber auch nicht ausgeschlossen.

## Pixel- und PRF-Prüfung (20.12.2026)

Grundlage sind die SPOC-Target-Pixel-Files der vier Transit-Sektoren S24, S51, S56 und S83 (je 11 × 11 Pixel).
Nur gelesen und gerechnet; Pipeline, Datenbank und Dashboard sind unverändert.

### Schritt 1: Differenzbild (`pixel_check.py`)

Das Differenzbild vergleicht die Pixel vor und nach dem Transit mit den Pixeln im Transit, mit einer linearen
Basislinie je Pixel.

| Sektor | Befund |
|---|---|
| S24 | Schwerpunkt des Differenzbilds nahe am Zielstern, schwach; unentschieden |
| S51 | Transit am Sektorrand, nur 54 Messpunkte im Transit; nicht verwertbar |
| S56 | Relative Tiefe im Nachbarpixel 8.158 ± 1.192 ppm, im Zielpixel 1.114 ± 356 ppm (7,3×); Schwerpunkt 0,2 px vom Stern bei 19,6″ |
| S83 | Durch Bildbewegung (Lagekorrekturen) gestört |

Zwischenergebnis war ein Blend-Verdacht für den Stern bei 19,6″ (Gaia DR3 2267279842189300608, ΔRP 4,79). Die
Pixel sind aber 21″ groß, deshalb folgte die PRF-Analyse.

### Schritt 2: PRF-Szenenfit (`prf_fit.py`)

So wurde gerechnet:

- **PRF-Modell:** offizielle TESS-PRF-Modelle von MAST (`prf_fitsfiles/start_s0004`, gültig ab Sektor 4). Für jede
  Kamera und jeden CCD wird zwischen den vier nächsten Gitterpunkten bilinear interpoliert.
- **Sterne:** alle 107 Gaia-DR3-Quellen innerhalb 170″, mit Eigenbewegung auf die Beobachtungsepoche gerechnet.
- **Szene außerhalb des Transits:**
  - Gemeinsame Verschiebung unter einem Pixel.
  - Freie Flüsse für die hellen Sterne; die schwachen Sterne bilden eine Vorlage mit Gaia-Verhältnissen.
  - Ein konstanter Hintergrund.
  - Restabweichung je Sektor 0,3–1 % des hellsten Pixels; keine Spiegelung des PRF nötig.
- **Differenzbild:** angepasst als Summe aus den PRFs von Zielstern und Nachbar, der Bildbewegung (Ableitungen der
  Szene nach x und y) und einer Konstanten.
- **Fehler:** derselbe Fit an 31–39 Schein-Epochen ohne Transit im selben Sektor. Diese Fehler sind 1,5–4-mal
  größer als die rein statistischen, weil die Systematik dominiert.
- **Δχ²** ist χ²(nur Zielstern) − χ²(nur Nachbar). Negative Werte sprechen für den Zielstern. Als Maßstab dienen die
  Streuung und das Maximum desselben Werts in den Schein-Epochen.

In der Tabelle ist die Nachbar-Tiefe auf den Fluss des Zielsterns umgerechnet. Sie zeigt also, wie viel des
gemessenen Einbruchs vom Nachbarn käme. Bei einem Blend müssten es etwa 1.975 ppm sein.

| Sektor | Tiefe Zielstern | Anteil Nachbar | Δχ² | Streuung (max.) in Schein-Epochen | Bewertung |
|---|---|---|---|---|---|
| S24 | **2.273 ± 643 ppm** | −479 ± 482 ppm | **−28,8** | 4,2 (17,2) | klar Zielstern |
| S51 | 2.137 ± 814 ppm | nicht bestimmbar | −2,1 | 11,0 (29,6) | unentschieden |
| S56 | 83 ± 1.053 ppm | 1.381 ± 783 ppm | +40,6 | 28,5 (143) | schwach Nachbar, im Rauschen |
| S83 | −531 ± 1.341 ppm | 1.805 ± 903 ppm | +81,8 | 36,3 (202) | schwach Nachbar, im Rauschen |
| **Gewichtet** | **1.578 ± 431 ppm (3,7σ)** | **337 ± 374 ppm** | | | eher Zielstern |

Zur Einordnung:

- **Zielstern:** Die gewichtete Tiefe von 1.578 ± 431 ppm passt zur Lichtkurventiefe von 1.975 ± 94 ppm (0,9σ).
  Die vier Sektoren sind untereinander verträglich (χ² = 6,1 bei 3 Freiheitsgraden).
- **Nachbar bei 19,6″:** Sein gewichteter Anteil von 337 ± 374 ppm liegt 4,4σ unter den 1.975 ppm, die ein Blend
  bräuchte. Dieser Ausschluss stützt sich fast nur auf S24. Zudem widersprechen sich die Sektoren beim Nachbarn
  (χ² = 7,3 bei 2 Freiheitsgraden).
- **S56 und S83:** Beide liegen auf derselben Kamera und demselben CCD (4/2) mit fast gleicher Geometrie. Ihre
  Neigung zum Nachbarn liegt innerhalb dessen, was die Schein-Epochen ohne Transit auch zeigen. Die 7,3-fache
  Nachbarpixel-Tiefe aus Schritt 1 entspricht im PRF-Fit nur etwa 1,4σ.
- **ExoFOP:** Das TESS-Projekt vermerkt „background contamination in s24“. Im PRF-Fit ist gerade S24 der Sektor,
  der am klarsten für den Zielstern spricht.

### Fazit Pixelprüfung: **OFFEN, eher Zielstern**

- Die PRF-Analyse bestätigt den Blend-Verdacht aus Schritt 1 nicht. Der einzige Sektor mit klarem Ergebnis (S24)
  zeigt den Einbruch am Zielstern, deutlich über dem Rauschen der Schein-Epochen.
- Ganz ausschließen lässt sich der Nachbar bei 19,6″ nicht, weil S56 und S83 leicht zu ihm tendieren und die
  Sektoren beim Nachbarn nicht zusammenpassen.
- Entscheiden kann das eine bodengebundene Transitbeobachtung: 19,6″ sind dort leicht getrennt, und der nächste
  Transit ist berechenbar (P = 146,5778 d). Ebenso könnten künftige TESS-Sektoren mit anderer Kamera oder anderem
  CCD helfen.
- Die Statusangabe bleibt unverändert: Referenz-Kandidat, nicht bestätigt.

Dateien:

- `pixel_check.png` / `.json`: Differenzbilder.
- `prf_fit.png` / `.json`: drei Reihen je Sektor (Bild, Szenen-Residuum, Differenz/σ mit Modellkonturen).
- `gaia_pm.csv`, `neighbours.json`: Gaia-Quellen.

Aufruf:

```
python special/deep_validation/prf_fit.py gaia_pm.csv PRF_DIR OUT 2267279837892767488 2267279842189300608 146.5778158 1813.4515151 0.317 TPF...
```

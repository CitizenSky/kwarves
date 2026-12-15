# Pixel- und Schwerpunktprüfung der fünf Einzeltransit-Kandidaten

Stand 2026-12-14 · experimentell, Teil von HZ Deep Search · Produktion bleibt unverändert.
Skript: `special/hz_deep_search/pixel_centroid_review.py` · Daten: `dashboard/data/hz-deep-search/pixel_centroid_review.json`
· Abbildungen: `dashboard/data/hz-deep-search/pixel/`.

Grundlage ist die Prüfliste aus `SINGLE_TRANSIT_REVIEW.md` (Abschnitt 6): TIC 149912916, 191402176, 20704268,
229707225 und 315809345. Geprüft wurde jeweils das Hauptereignis. Dazu kamen alle weiteren Ereignisse des Sterns
mit rotem SNR ≥ 6 ohne Flankeneinbruch, zusammen 11 Ereignisse.

## 1. Verfahren (je Ereignis)

| Test | Umsetzung | Fehlerabschätzung |
|---|---|---|
| Daten | TESS-FFI-Ausschnitt 17 × 17 px (TESScut) des Sektors, der das Ereignis enthält; SPOC-2-min-Lichtkurve, wo vorhanden | – |
| Szenenmodell | pixelintegrierte Gauß-PSF an jedem TIC-Stern bis ΔTmag 8, gemeinsamer Versatz, Breite, Skala, Hintergrund | – |
| Differenzbild | je Pixel quadratische Basislinie + Kasten über dem Transitkern | Pixelrauschen aus 30–70 Kontrollfenstern desselben Sektors |
| Quellentest | PSF-Fit an jedem Stern (nur Amplitude) und an freier Position; nötige Bedeckungstiefe je Stern | Positionsfehler aus Fit von Modell + Kontroll-Differenzbildern |
| Schwerpunkt | flussgewichteter Schwerpunkt (r = 2 px), gemessen gegen erwartet je möglicher Quelle | Kontrollfenster |
| Tiefe gegen Apertur | r = 1; 1,5; 2; 2,5 px | Kontrollfenster |
| Systematik | Momentum-Dumps, Datenlücken am Ereignis, Ausrichtungssprung (Bildschwerpunkt), Einbruch anderer Sterne, Hintergrund, Quellenposition in erster gegen zweite Hälfte | Kontrollfenster |
| Lückengleiche Kontrollen | gleiche Messung an anderen, ebenso langen Lücken desselben Sektors im gleichen Abstand zum Lückenrand | – |
| SPOC 2 min | SAP- und PDCSAP-Tiefe, MOM_CENTR-Verschiebung | Kontrollfenster |

**Urteil:** SYSTEMATIC_SUSPECT, wenn das Ereignis an einer Lücke bzw. einem Momentum-Dump liegt oder die
Ausrichtung springt. NOT_DETECTED_IN_FFI, wenn die zitterunempfindliche Großapertur-Photometrie (FFI r = 2,5 px,
SPOC-SAP) keinen Einbruch ≥ 3σ zeigt. Erst danach folgt der Quellentest: ON_TARGET_COMPATIBLE, OFF_TARGET oder
UNRESOLVED.

## 2. Ergebnis

| TIC | Hauptereignis (BTJD, Sektor) | Abstand zur Lücke | Großapertur r = 2,5 px | SPOC SAP / PDCSAP | Urteil |
|---|---|---|---|---|---|
| 149912916 | 3319,14 · S74 | 2,9 h vor 5,2-h-Lücke (Momentum-Dump) | −1234 ± 374 ppm (Aufhellung) | – | SYSTEMATIC_SUSPECT |
| 191402176 | 2995,25 · S62 | 3,6 h nach 5,2-h-Lücke, Ausrichtung schwingt nach | 490 ± 262 ppm (1,9σ) | – | SYSTEMATIC_SUSPECT |
| 20704268 | 1791,64 · S18 | 1 d nach Sektorbeginn, 6 h nach 7-h-Lücke, Helligkeitsrampe | nicht messbar (Rampe) | 2403 ± 281 / 794 ± 148 ppm, Schwerpunkt springt 0,12 px (z ≈ 670) | SYSTEMATIC_SUSPECT |
| 229707225 | 2672,17 · S50 | 1,8 h vor 4,5-h-Lücke (Momentum-Dump) | 172 ± 165 ppm (1σ) | 286 ± 141 / 1348 ± 205 ppm | SYSTEMATIC_SUSPECT |
| 315809345 | 3629,64 · S85 | 2,8 h vor 5,3-h-Lücke (Momentum-Dump) | −591 ± 194 ppm | – | SYSTEMATIC_SUSPECT |

Nebenereignisse: Die drei Ereignisse an Lücken (191402176 bei 2266,02, 229707225 bei 3616,64, 315809345 bei
3465,52) und eines mit Ausrichtungssprung (229707225 bei 3543,75) sind ebenfalls SYSTEMATIC_SUSPECT. Die beiden
Ereignisse fern von Lücken (149912916 bei 2605,99 mit 28 ± 179 ppm statt 1004 ppm; 315809345 bei 2868,07 mit
114 ± 105 ppm statt 902 ppm) sind in den FFI nicht vorhanden (NOT_DETECTED_IN_FFI).

**Gemeinsames Muster:** Alle fünf Hauptereignisse liegen 1,8–6 h neben einer 4,5–7 h langen Datenlücke. In jedem
Fall springt der Schwerpunkt über die Lücke um 0,02–0,12 px. Die Differenzbilder zeigen Dipole (Plus und Minus in
Nachbarpixeln) statt einer PSF-förmigen Abschwächung. Die Tiefe hängt stark von der Apertur ab, teils mit
Vorzeichenwechsel (z. B. 229707225: r = 1 px 6533 ppm, r = 2,5 px 172 ppm). In großen Aperturen verschwindet der
Einbruch. Bei 229707225 erscheint er nur in PDCSAP (1348 ppm), nicht in SAP (286 ± 141 ppm). Die Korrektur hat den
Einbruch also erst erzeugt oder verstärkt.

Ein Quellentest (Zielstern gegen Nachbar) ist unter diesen Umständen nicht aussagekräftig. Die Werte in der
JSON-Datei (Versatz, Δχ², nötige Tiefen) sind deshalb nur dokumentiert, nicht bewertet.

## 3. Folgerungen

1. **Keiner der fünf Kandidaten übersteht die Pixelprüfung.** Die Prüfliste ist abgearbeitet; kein Ereignis eignet
   sich als Einzeltransit-Kandidat für eine HZ-Bahn. Das passt zur statistischen Einordnung (14 Treffer bei ≈ 11
   erwarteten Zufallstreffern).
2. **Schwachstelle der Einzeltransit-Neubewertung:** Ereignisse am Rand von Datenlücken bzw. Momentum-Dumps werden
   nicht abgefangen. Die Kontroll-Lichtkurven, aus denen die Schwelle je Stern stammt, legen Ereignisse nicht gezielt
   an Lücken. Deshalb unterschätzen sie diese Fehlerart.
3. **Vorschlag (noch nicht umgesetzt):** In `single_transit_review.py` Ereignisse verwerfen oder kennzeichnen,
   deren Fenster (Dauer/2 + 0,3 d) eine Lücke > 1 h oder einen Momentum-Dump enthält. Dazu eine Schwerpunkt- bzw.
   Ausrichtungsspalte als Ausschluss nutzen. Danach die 14 Einzeltransit- und 105 Langperioden-Hinweise neu
   auszählen.
4. Die produktive Bewertung bleibt unverändert. Alle fünf stehen dort ohnehin auf NEEDS_MORE_DATA.

## 4. Grenzen

- Pro Ereignis nur ein Sektor und wenige lückengleiche Kontrollen (1–5). Die Kontrollen sind ein Hinweis, keine
  Statistik.
- Das Gauß-PSF-Modell ersetzt nicht die offizielle PRF. Für die hier entscheidenden Befunde (Lücke, Sprung,
  Aperturabhängigkeit, SAP gegen PDCSAP) ist kein PSF-Modell nötig.
- „Mit dem Zielstern vereinbar“ wäre keine Bestätigung gewesen: Ein Hintergrundstern innerhalb eines TESS-Pixels
  (21″) lässt sich so nicht ausschließen.

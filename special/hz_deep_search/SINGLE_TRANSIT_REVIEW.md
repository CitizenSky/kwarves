# Einzeltransit-Neubewertung der HZ-Kandidaten (nach Venner et al. 2026)

Stand 2026-12-13 · experimentell, Teil von HZ Deep Search · Produktion bleibt unverändert.

Referenz: Venner et al. 2026, ApJL, „A Cool Earth-sized Planet Candidate Transiting a Tenth Magnitude K-dwarf
From K2“, arXiv:2601.19870, doi:10.3847/2041-8213/adf06f.

## 1. Was das Paper zeigt (für uns relevant)

| Punkt | HD 137010 b (K2) | Folgerung für Kwarves (TESS) |
|---|---|---|
| Fund | per Augenschein (Planet Hunters K2), kein automatischer Filter | Automatische Suche nötig, aber mit Prüfung jedes Ereignisses |
| Transit | 225 ± 10 ppm, T14 ≈ 9,8 h, b < 0,85 | HZ-Transits um K-Zwerge dauern 6–12 h: lange Fenster nötig |
| Präzision | CDPP(6,5 h) ≈ 8,5 ppm (V = 10,1) | Unsere CDPP(1 h) Median ≈ 410 ppm → Faktor ≈ 20 schlechter |
| SNR | weiß 30, Matched Filter 11 (rotes Rauschen) | rotes Rauschen halbiert bis drittelt das SNR; immer mit β rechnen |
| Periode | aus Dauer + Sterndichte, Kipping-Prior, e = 0: 355 (+200/−59) d | Perioden aus Einzeltransit nur als Verteilung, nie als Wert |
| Validierung | mit einem Ereignis „nicht möglich“ | keine Bestätigung aus Einzeltransits |

## 2. Bestand

- 471 aktive HZ-Kandidaten (KONSERVATIVE_HZ, OPT_HZ_INNEN); alle mit lokaler Lichtkurve (CSV) und
  Original-FITS im Inventar (FITS auf externer Platte „Astro“).
- Produktive Transitzahl: 0 (10), 1 (126), 2 (108), 3 (157), 4 (48), ≥ 5 (22).
- Produktive Einzeltransit-Suche: NO_EVENT 298, SYSTEMATICS_ONLY 150, SINGLE_TRANSIT 17, DUO_TRANSIT 4, MULTI 2.
- CDPP(1 h) der HZ-Sterne: 10 %-Quantil 180 ppm, Median 413 ppm, 90 % 829 ppm.

## 3. Physikalische Nachweisgrenze (entscheidend)

Mindestradius für einen einzelnen HZ-Transit (T ≈ 9 h) mit SNR 7 bei weißem Rauschen:
Median **2,4 R⊕**, bestes Zehntel **1,6 R⊕**; nur 39 von 470 Sternen erreichen < 1,5 R⊕, 108 < 2 R⊕.
Mit rotem Rauschen liegt die Grenze höher. **Ein erdgroßer Einzeltransit wie HD 137010 b ist in unseren
TESS-Daten nicht nachweisbar.** Die Neubewertung kann realistisch Super-Erden und Sub-Neptune (≥ 1,5–2 R⊕)
mit langen Perioden finden, und sie muss die Grenze je Stern ausweisen.

## 4. Vergleich mit der bestehenden Methodik / Schwachstellen

| Bestehend | Schwachstelle | Erweiterung (neue Ebene) |
|---|---|---|
| Einzeltransit-Suche: Box-Filter, SNR ≥ 7 fest | Fehlalarme bei vielen Sektoren 29–84 % (HZ Deep Search 4b) | Schwelle je Stern aus Kontroll-Lichtkurven |
| Dauern 1,4 h–16,8 h, ohne Physik | Dauer nicht an Sterndichte gekoppelt | Dauern aus Kepler III für HZ-Perioden, b = 0–0,9 |
| Kastenform | Transitform ungenutzt | Trapez mit Ein-/Austritt aus Rp/R* |
| SNR aus Streuung je Sektor | rotes Rauschen nur als Kennzeichen | SNR mit Rotrauschfaktor β je Segment |
| Periode aus Lücken (Grid) | keine Unsicherheit der Periode | Periodenverteilung aus Dauer, Dichte, b-Prior + Fenster |
| keine Nachweisgrenze | Fehlen eines Signals nicht einordenbar | Rp_min je Stern („unzureichende Daten“) |

## 5. Neue Bewertungsklassen (zusätzlich, ersetzt nichts)

PERIODIC_CANDIDATE · SINGLE_TRANSIT_CANDIDATE · LONG_PERIOD_HINT · INSUFFICIENT_DATA · NO_SIGNAL.
Jeder Kandidat erhält Messwerte mit Unsicherheiten (Tiefe ± σ, Dauer, SNR weiß/rot, β, CDPP, Rp ± σ,
Periodenverteilung 16/50/84 %, Nachweisgrenze Rp_min, Kontroll-Maximum des Sterns). Keine Bestätigung, keine
Punktperiode aus einem Einzelereignis.

## 6. Ergebnis (2026-12-13, 471 aktive HZ-Kandidaten, 40 Kontroll-Lichtkurven je Stern)

| Neue Klasse | Anzahl |
|---|---|
| PERIODIC_CANDIDATE (produktives Signal über der Kontrollschwelle des Sterns) | 9 |
| SINGLE_TRANSIT_CANDIDATE | 14 |
| LONG_PERIOD_HINT | 105 |
| NO_SIGNAL (Daten gut genug, nichts gefunden) | 73 |
| INSUFFICIENT_DATA (Nachweisgrenze > 2,5 R⊕) | 270 |

**Statistische Einordnung:** Die Schwelle je Stern ist das Maximum aus 40 Kontrollen, ein Zufallstreffer über ihr hat
also etwa 1/41 Wahrscheinlichkeit pro Stern. Bei 471 Sternen sind **≈ 11 Zufallstreffer zu erwarten; gefunden 14**.
Kein Einzeltransit liegt mehr als 22 % über der Schwelle seines Sterns. → Es gibt **keinen einzeln überzeugenden
Einzeltransit-Kandidaten**; die Liste ist eine Prüfliste, keine Fundliste.

**Behalten ihre Bewertung (periodisch, über eigener Kontrollschwelle):** TIC 229608594, 288509404, 229942262,
188835467, 141533801, 123664207, 45584616; dazu 229788204 und 305466446 mit sehr tiefen Einbrüchen (SNR 240 bzw. 124,
eher Doppelsterne; 229788204 6 % tief und V-förmig).
**Verlieren an Gewicht:** 6 produktiv periodische Kandidaten liegen unter der Rauschschwelle ihres eigenen Sterns,
u. a. TIC 243277719 (SNR 8,1 bei Schwelle ≈ 7–10), 142321415, 262609754, 56626987, 407544108, 28308696.

**Prüfliste Einzeltransit, physikalisch zur HZ passend** (Dauer 9–12 h, Rp 2–3 R⊕, Periode im HZ-Bereich):
TIC 149912916 (10,1 h, 2,9 R⊕, P 215–787 d), 191402176 (11,7 h, 2,3 R⊕, 400–1075 d), 20704268 (9,4 h, 2,1 R⊕, 296–881 d),
229707225 (10,2 h, 2,8 R⊕, 516–1527 d), 315809345 (11,3 h, 3,7 R⊕, 400–1164 d). Alle nur 1–12 % über der Schwelle.
**Nicht HZ-tauglich trotz Treffer:** kurze Dauern 2–3,5 h (170105959, 31137039, 58542531: P ≈ 25–60 d, also wärmere
Bahnen); 307850255 (6,4 mmag, 6,5 R⊕, an der Schwelle eines sehr verrauschten Sterns).

**Bisher ausgeschlossen, neu ansehen:** 7 Sterne mit produktiv NO_EVENT erscheinen als Einzeltransit-Kandidat, 39 als
Hinweis auf lange Periode – vor allem bei Sternen, deren produktive Einzeltransit-Suche nur „Systematik“ meldete.

**Fazit:** Die Methode von Venner et al. ist übertragbar (Dauer aus Sterndichte, rotes Rauschen, Periode als
Verteilung), stößt aber an die TESS-Präzision: erdgroße HZ-Planeten sind mit Einzeltransits nicht erreichbar, und
bei 2–3 R⊕ bleiben Einzelereignisse statistisch an der Rauschgrenze. Wert der Analyse: ehrliche Nachweisgrenzen je
Stern, Abwertung von Signalen unter dem eigenen Rauschniveau und eine kurze Prüfliste für Pixel-/Zentroid-Prüfung
und neue TESS-Sektoren. Keine Integration in die Hauptbewertung ohne diese Prüfungen.

## 7. Pixel- und Schwerpunktprüfung der Prüfliste (2026-12-14)

Details: `PIXEL_CENTROID_REVIEW.md`. Alle fünf Kandidaten (149912916, 191402176, 20704268, 229707225, 315809345)
sind **SYSTEMATIC_SUSPECT**. Ihre Hauptereignisse liegen 1,8–6 h neben Datenlücken bzw. Momentum-Dumps mit
Ausrichtungssprung. Die Differenzbilder zeigen Dipole, die Tiefe hängt stark von der Apertur ab, und in der
Großapertur bzw. SPOC-SAP bleibt kein Einbruch ≥ 3σ. Die Prüfliste enthält damit keinen tragfähigen Kandidaten.
Offene Erweiterung: Ereignisse an Lücken in dieser Neubewertung ausschließen.

## 8. Neuauszählung mit Lückenfilter (2026-12-15, näherungsweise)

Neues Kennzeichen `NEAR_SHORT_GAP`: Eine Lücke ≥ 1 h innerhalb von Dauer/2 + 0,3 d schließt ein Ereignis aus.
Näherungsweise angewendet auf die gespeicherten Ergebnisse (`gap_recount.py`, Lücken aus SPOC-Daten je Sektor).
Starke Ereignisse liegen 4,5-mal so oft an Lücken wie zufällige Zeitpunkte (55–56 % gegen 12 %).
Ergebnis: Einzeltransit-Kandidaten 14 → 5 (357527549, 229669447, 422210466, 369266096, 328010476; alle knapp an
der Schwelle, 3–5 R⊕). Hinweise auf lange Perioden 105 → 43, NO_SIGNAL 73 → 91, INSUFFICIENT_DATA 270 → 323.
Exakte Zahlen nach einem neuen lokalen Lauf. Details: `ARBEITSPROTOKOLL.md`.

**Nachtrag (2026-12-15):** Statt der eigenen Regel `NEAR_SHORT_GAP` gilt jetzt die produktive Prüfung
`single_transit_search.near_gap` (Lücke > 0,1 d innerhalb von 2 × Dauer + 0,1 d), als `NEAR_DATA_GAP`.
Neu gerechnet: Einzeltransit-Kandidaten 14 → **4** (357527549, 229669447, 369266096, 328010476), Hinweise auf
lange Perioden 105 → 41, NO_SIGNAL 73 → 91, INSUFFICIENT_DATA 270 → 326.

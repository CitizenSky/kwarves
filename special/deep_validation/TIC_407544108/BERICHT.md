# Vertiefte Validierung TIC 407544108

Stand 18.12.2026. Nur Prüfung: Datenbank, Matrix, Evidenz, öffentliche Tier-Liste und ExoFOP-Status bleiben
unverändert. Kandidaten sind keine Bestätigungen.

## Ergebnis: **LIKELY FALSE POSITIVE** (Systematik an Datenlücken)

Die drei Einbrüche sind echte Helligkeitsänderungen in den Daten: Bei zufälligen Epochen mit gleicher Periode
erreichen 165 Versuche höchstens SNR 11,4 gegenüber 18,2. Mehrere unabhängige Befunde zeigen aber, dass sie sehr
wahrscheinlich instrumentell sind und nicht von einem Planeten stammen:

1. **Alle drei Ereignisse liegen unmittelbar vor einer Datenlücke** (Lücken von je ~5,2 h ab +3,5 h, +8,7 h und
   +0,4 h nach Transitmitte). Die produktive Lückenprüfung `single_transit_search.near_gap` schlägt bei allen drei an.
   Bei diesem Stern liegt ein zufälliger Zeitpunkt in 23 % der Fälle so nah an einer Lücke; alle drei zufällig dort
   ≈ 1,3 %.
2. **Die Dauer ist für einen Planeten unphysikalisch.** Trapezanpassung an die Faltung: t14 = 23,5 ± 1,4 h. Bei
   diesem Stern (R = 0,844 R☉, M = 0,77 M☉) dauert ein zentraler Transit auf Kreisbahn bei 175,8 d höchstens ≈ 9,4 h.
   Die Ereignisse enden nicht, sie brechen an der Lücke ab.
3. **SAP und PDCSAP widersprechen sich** in Sektor 77 (418 gegen 178 ppm). Gleichzeitig steigt dort der Hintergrund
   im Transitfenster stark an (+1.220, 35σ, Streulicht).
4. **Andere Sterne auf demselben CCD zeigen zur selben Zeit Einbrüche:** in S83 47 %, in S77 33 %, in S57 9 % mit
   SNR ≥ 3. In jedem Sektor gibt es andere Sterne mit einem mindestens gleich starken Einbruch. Die Stichprobe ist
   klein (9–19 Sterne).
5. Kleine, aber signifikante Bewegungen des Lichtschwerpunkts (bis 8σ, ~0,001 px) fallen mit den Lücken zusammen.
   Das passt zu Systematik, nicht zu einem Nachbarstern (siehe Punkt 5 der Prüfliste).

Die Pipeline führte `dataGapRisk = LOW`. Das gilt für die gefaltete Hypothese, nicht für die Lage der Einzelereignisse;
die Einzelereignisse eines periodischen Signals werden bisher nicht mit `near_gap` geprüft (siehe offene Punkte).

## Prüfpunkte

| # | Prüfung | Befund | Bewertung |
|---|---|---|---|
| 1 | Drei Einzelereignisse (S57/E6, S77/E9, S83/E10) | PDCSAP 316 / 418 / 323 ppm (SNR 9,7 / 14,1 / 6,8 lokal); alle an einer Lücke, S83 zur Hälfte in der Lücke | Systematik wahrscheinlich |
| 2 | SAP gegen PDCSAP | S57 368/316, **S77 178/418**, S83 398/323 ppm; rotes Rauschen im SAP bis Faktor 2,2 | inkonsistent (S77) |
| 3 | Form, Dauer, Tiefe, Zeitlage | t14 23,5 h ≫ 9,4 h; Tiefe der Faltung 365 ± 24 ppm (Pipeline 174 ppm, andere Grundlinie); tF/tT 0,32 ± 0,08, U/V-Form aber nicht belastbar, weil alle Ereignisse an der Lücke abgeschnitten sind; Mitte um +1,3 h verschoben | unphysikalisch für einen Planeten |
| 4 | Aktivität, Rotation | keine durchgehende Rotationsperiode (stärkste Perioden je Sektor 2,4–13 d, schwach); SAP-Perioden um 12–13 d entsprechen dem TESS-Umlauf; Streuung PDCSAP 150–670 ppm | keine Aktivitätserklärung nötig, offen |
| 5 | Blend, Quelle | Kontamination CROWDSAP 0,97–0,98; alle Gaia-Nachbarn bis 120″ ≥ 11 mag schwächer: Bedeckungstiefe > 100 % nötig (Venner et al. Gl. 3) → Doppelstern im Hintergrund für aufgelöste Quellen **ausgeschlossen**; unaufgelöste Begleiter < ~1″ bleiben offen | kein Blend aufgelöster Quellen |
| 6 | Gerade/ungerade, Sekundäreinbruch | gerade (E6, E10) 319 ± 24 ppm, ungerade (E9) 418 ± 30 ppm: 2,6σ, nur ein ungerades Ereignis; keine Daten bei Phase 0,5 | nicht aussagekräftig / offen |
| 7 | Gaia, RV | RUWE 0,84, keine Bahnlösung (NSS 0), Zusatzrauschen 1,8σ: kein Hinweis auf einen Begleiter; keine öffentlichen RV (DACE), keine HGCA-Auswertung | Begleiter nicht nachgewiesen; RV offen |
| 8 | Gefaltete Lichtkurve (unabhängig) | **SYSTEMATICS_LIKELY**: Einbruch vor Lücken, Dauer unphysikalisch, Form nicht bestimmbar (Ereignisse abgeschnitten) | – |

## Unsicherheiten

- Die Vergleichsstichprobe auf demselben CCD ist klein (9–19 lokal vorhandene Sterne je Sektor).
- Die Tiefe hängt stark von der Grundlinie ab (174 ppm Pipeline, 316–418 ppm hier). Der Einbruch ist nicht sauber
  von der Rampe an der Lücke zu trennen.
- Ein echter Planet mit zufällig ungünstiger Zeitlage ist nicht ausgeschlossen (≈ 1,3 % für die Lage allein). Die
  Dauer und der Widerspruch zwischen SAP und PDCSAP kommen aber hinzu.
- Fehlende Messungen (RV, Sekundäreinbruch, unaufgelöste Begleiter) sind kein Argument gegen einen Planeten.
  Ausschlaggebend sind hier positive Systematik-Befunde.

## Offene Punkte

1. Pixelprüfung (Target Pixel Files bzw. TESScut) der drei Fenster: zeigt der Einbruch dieselbe Lage im Bild wie der
   Stern, oder ist er im Hintergrund/Streulicht?
2. Weitere TESS-Sektoren abwarten: Ein echter Transit muss auch fern von Lücken erscheinen. Die nächsten Epochen
   liegen bei BTJD 3753,6 und 3929,5.
3. Vorschlag für die Pipeline: Einzelereignisse periodischer Kandidaten mit `near_gap` prüfen und die Bewertung
   „Systematik“ in der Admin-Ansicht darauf stützen. Hier wäre der Fall sonst als „keine Datenlücke“ durchgegangen.
4. Keine ExoFOP-Meldung, keine Änderung der öffentlichen Tier-Liste. Ob der Kandidat in der eigenen Kachel „Eher kein
   Planet“ oder im Fehlalarm-Archiv landet, entscheidet Koni.

## Dateien

- `special/deep_validation/deep_validate.py`: Prüfung aus den Original-Lichtkurven (Ereignisse, SAP/PDCSAP, Lücken,
  Lichtschwerpunkt/Hintergrund, Faltung und Trapez, gerade/ungerade, Phase 0,5, Rotation, Phasen-Zufallstest).
- `special/deep_validation/common_mode.py`: Vergleich mit anderen Sternen auf demselben CCD.
- `report.json`, `common_mode.json`, `events.png`, `fold.png`, `phase_scramble.png` in diesem Ordner.
- Aufruf: `python deep_validate.py 407544108 <FITS-Ordner> <Ausgabe> 175.834208 1819.455917 0.468 0.844 0.77`

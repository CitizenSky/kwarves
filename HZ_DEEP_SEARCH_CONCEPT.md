# HZ Deep Search – Forschungskonzept

Laufende Arbeitsschritte: `special/hz_deep_search/ARBEITSPROTOKOLL.md`.

Stand 2026-12-06 · experimenteller Modus `HZ_DEEP_SEARCH` · Arbeitstitel des eigenen Verfahrens: **KPCD**
(Kwarves Physical Coherence Detection).

## 1. Ziel und Erfolgskriterium

Kleine Planeten (0,5–2 R⊕) in der habitablen Zone von K-Hauptreihensternen bis 500 ly empfindlicher finden als die
produktive BLS-Suche, **ohne höhere Fehlalarmrate**. Eine höhere Kandidatenzahl allein ist kein Erfolg. Maßstab:
Nachweisrate bei fester Fehlalarmrate, gemessen mit Injection-Recovery auf echten TESS-Daten und an Kontrollen.
Fehlende oder physikalisch nicht messbare Daten sind nie Evidenz gegen einen Planeten.

## 2. Trennung von der Produktion

| Bereich | Produktion | HZ Deep Search |
|---|---|---|
| Code | `main/`, `special/`, Pipeline | `special/hz_deep_search/` |
| Daten | Datenbank, `candidates-summary.json`, Detaildateien | nur `dashboard/data/hz-deep-search/` |
| Bewertung | Matrix, Score, Rang, Status | eigene Kennzahlen, nie zurückgeschrieben |
| Seite | `index.html` | `hz-deep-search.html` (Passwort als Sichtschutz, `noindex`) |

Absicherung: `main/tests/test_hz_deep_search.py` vergleicht Prüfsummen der Produktionsdateien vor und nach jedem
Experimentlauf.

## 3. Bestand: was die Pipeline schon kann

| Baustein | Datei | Rolle in HZ Deep Search |
|---|---|---|
| Periodische Suche (BLS, native v3) | `main/run_project_reassessment.py` u. a. | Referenzverfahren |
| Einzeltransit-Suche ohne Periode, Periodenableitung, HZ-Gewichte | `main/single_transit_search.py` | Basis KPCD Schritt 1, 2, 5 |
| Pixelanalyse (FFI-Cutouts, Differenzbilder, PRF-Quellentests) | `special/hz_followup_batch.py`, `special/hz_deep_followup.py` | räumliche Signalzuordnung |
| Injection-Recovery | `survey/injection_recovery.py` | Validierungsrahmen (zu verallgemeinern) |
| TTV, O-C | `main/ttv_analyse.py` | TTV; TDV fehlt |
| Gaia-DR3-Astrometrie, Begleiter, RV-Machbarkeit, DACE/HARPS | `special/`, `main/` | Doppelstern-Hypothese |
| HZ nach Kopparapu 2014 mit 1σ-Klassenbereich | `main/habitable_zone.py` | HZ-Einstufung |
| TLS | installiert | Vergleichsverfahren |

Fehlt: GP-Rauschmodell (celerite2), Detrending-Vergleich (wotan), Bayes-Modellvergleich mit Nachbarsternen
(TRICERATOPS-artig), TDV, allgemeiner Fehlalarm-Rahmen (invertierte/verwürfelte Kontrollen).

## 4. Physikalische Nachweisgrenzen (Beispiel TIC 243277719)

Werte aus `dashboard/data/hz-deep-search/targets.json` (M* 0,75 M☉, a 0,656 AU, d 69 pc):

- RV-Halbamplitude für 2–8 M⊕: **0,26–1,0 m/s** → mit Archivdaten nicht messbar.
- Astrometrisches Signal: **0,08–0,3 µas** → rund 100× unter der Gaia-Epochengenauigkeit, auch mit DR4 nicht messbar.
- Folge: Astrometrie und RV dienen nur dem **Ausschluss massereicher Begleiter** (Doppelstern-Hypothese), nicht dem
  Planetennachweis. „Nicht messbar“ wird so ausgewiesen, nie als Gegenbeleg.
- Transitwahrscheinlichkeit 0,5 %; Dauer zentral 9,0 h, gemessen 4,8 h → bei Kreisbahn b ≈ 0,87 (fast streifend)
  oder exzentrische Bahn.
- Photometrie ist der einzige Nachweisweg; die Grenze setzt die TESS-Rauschgrenze bei wenigen Transits.

## 5. Methoden (Bewertung)

| Verfahren | Nutzen für lange Perioden, wenige Transits | Aufwand M4 | Einschätzung |
|---|---|---|---|
| BLS | Referenz, schwach bei < 3 Transits | gering | bleibt Vergleich |
| TLS [1] | realistische Transitform, etwas empfindlicher | mittel (CPU) | einbauen |
| CETRA [2] | > 20 % mehr schwache Transits als TLS (Autorenangabe) | **braucht NVIDIA/CUDA** | auf dem M4 nicht lauffähig; Idee (lineare Suche → Faltung) in KPCD übernehmen |
| GTLS [3] | GPU-TLS | NVIDIA | nur Literatur |
| Matched Filter / lineare Suche | Einzelereignisse ohne Periode | gering | vorhanden, kalibrieren |
| Wavelet, Autokorrelation | Systematik und Rotation trennen | gering | als Störmodell prüfen |
| GP-Regression | korreliertes Rauschen, Aktivität | mittel | einbauen (celerite2) |
| Bayes-Modellvergleich, FPP [4] | Planet vs. Doppelstern vs. Nachbarstern | mittel | Ansatz übernehmen, eigene Priors |
| Einzel-/Duotransit-Perioden [5] | erlaubte Periodenaliase und Wahrscheinlichkeiten | mittel | Kern von KPCD Schritt 5 |
| Monte Carlo, Injection-Recovery | Kalibrierung | hoch (Batch) | Pflicht vor jedem Vergleich |
| TTV/TDV | Begleiter, Bahnform | gering | TDV ergänzen |

## 6. KPCD – Entwurf

1. **Ereignisse:** Einzeltransit-Kandidaten aus der linearen Suche (vorhanden), mit individueller Signifikanz auf
   sektorweise kalibriertem Rauschen.
2. **Physikalische Kohärenz:** gemeinsames Modell für alle Ereignisse eines Sterns: eine Tiefe (Rp/R*), eine Form,
   eine Dauer, die über Kepler III und die Sterndichte (TIC R*, M*) zu jeder Testperiode passen muss.
3. **Lücken-Likelihood:** für jede erlaubte Periode wird geprüft, ob nicht gesehene Transits in Beobachtungslücken
   liegen oder in Daten, in denen sie sichtbar sein müssten (dann Strafterm). Das beantwortet direkt „3 von 5“.
4. **Konkurrierende Hypothesen:** Planet, Doppelstern (auch Nachbarstern, Pixelzuordnung), Sternaktivität (GP),
   instrumentelle Systematik (Sektor-/Kamerakorrelation), Rauschen (empirisch aus Kontrollen).
5. **Keine Doppelzählung:** Tiefe, SNR und Form gehen nur über eine gemeinsame Likelihood ein, nicht als addierte
   Punkte. Abhängige Kenngrößen werden nicht getrennt belohnt.
6. **Ergebnis:** Posterior über Perioden (Aliasliste mit Wahrscheinlichkeit), Hypothesenwahrscheinlichkeiten,
   empirische Fehlalarmwahrscheinlichkeit aus Kontrollen.

Neu gegenüber der Literatur wäre die Kombination aus Lücken-Likelihood, Dichtekohärenz, Pixelzuordnung und einer auf
K-Zwerge kalibrierten empirischen Fehlalarmrate. Einzelbausteine sind bekannt [4][5]; die aktuelle Arbeit zur
Periodenauflösung von HZ-TOIs [6] ist vor Schritt 5 zu lesen.

## 7. Validierung

- **Positive Kontrollen:** Injektionen in echte Lichtkurven (0,5–2 R⊕, HZ-Perioden der jeweiligen Sterne);
  bestätigte Planeten aus dem Archiv, soweit vorhanden.
- **Negative Kontrollen:** 47 archivierte Fehlalarme inkl. 43 Kontaktdoppelsterne; invertierte Lichtkurven
  (Fluss gespiegelt) und zeitlich verwürfelte Sektoren als Nullverteilung.
- **Kennzahlen:** Nachweisrate bei fester Fehlalarmrate, Fehlalarme je Stern, Periodengenauigkeit (Alias richtig?),
  Rechenzeit, Speicher. Offen: Zielwert, z. B. ≤ 1 % Fehlalarme je Stern in den Kontrollen.

## 8. Hardware (Apple M4, 16 GB)

- Pro Stern: GP, TLS über lange Perioden, KPCD-Modell im Bereich Sekunden bis Minuten.
- Engpass Injection-Recovery: ~10⁴ Versuche je Stern sind für Dutzende Ziele über Nacht machbar, nicht für Tausende →
  Vorauswahl (199 HZ-Kandidaten + Kontrollgruppe).
- Keine NVIDIA-GPU: CUDA-Verfahren (CETRA, GTLS) nur als Ideengeber. Apple-GPU (Metal) erst bei Bedarf prüfen.
- Speicher unkritisch bei sternweiser Verarbeitung; Plattenplatz begrenzt (Pipeline räumt alte Läufe auf).

## 9. Umsetzungsreihenfolge

1. ✅ Unterseite, getrennte Daten, TIC 243277719, Trennungstest (Commit 9d1fa289d).
2. ✅ Dieses Konzept.
3. ✅ Fehlalarm-/Vollständigkeitsrahmen (`special/hz_deep_search/calibration.py`): Injektionen 0,5–2 R⊕ auf
   HZ-Perioden des Sterns, Kontrollen gespiegelt und zeitlich verschoben, Raten für SNR 5–8.
   Erstes Ergebnis TIC 243277719 (200 Versuche, Einzeltransit-Suche): Vollständigkeit bei SNR ≥ 7 für
   1,5–2 R⊕ 25 %, für 1–1,5 R⊕ 0 %, für < 1 R⊕ 0 %; bei SNR ≥ 5 für 1,5–2 R⊕ 70 %. Ein 2-R⊕-HZ-Transit
   erreicht einzeln nur SNR ≈ 7, die drei echten Ereignisse des Kandidaten liegen einzeln darunter
   (Erklärung für `SYSTEMATICS_ONLY`). Fehlalarme bisher nur aus je einer Kontrolle: zu dünn, nächster Schritt
   sind viele Kontrollrealisierungen und mehrere Sterne. 0,36 s pro Suche.
4. ✅ Methodenvergleich bei gleicher Fehlalarmrate (`special/hz_deep_search/compare.py`): Schwelle je Methode aus
   41 Kontroll-Lichtkurven (40 verschoben, 1 gespiegelt), Vollständigkeit aus 100 Injektionen, TIC 243277719:
   - BLS auf HZ-Perioden (1-h-Bins, 2,5 s/Suche): FAP 5 % → 12 % gesamt, 32 % für 1,5–2 R⊕; FAP 1 % → 4 % / 11 %.
   - Einzeltransit-Suche (0,8 s/Suche): FAP 5 % → 6 % / 16 %; FAP 1 % → 1 % / 3 %.
   - Unter 1,5 R⊕ findet keine Methode etwas.
   - Wichtig: bei der produktiven Schwelle SNR 7 liefert die Einzeltransit-Suche in 29 % der Kontroll-
     Lichtkurven dieses Sterns ein sauberes Fehlereignis (BLS: 5 %). Vorbehalt: ein Stern; die zeitliche
     Verschiebung erzeugt an der Nahtstelle jedes Segments einen Sprung, der Fehlereignisse begünstigen kann →
     Kontrolle verbessern (Segmente tauschen statt rollen) und auf mehrere Sterne ausweiten, bevor daraus eine
     Änderung der Produktion abgeleitet wird.
   - TLS: eine Suche über 42 Sektoren und HZ-Perioden dauerte > 25 min (abgebrochen) → auf dem M4 nicht
     kalibrierbar; nur mit stark reduziertem Gitter oder nach Vorauswahl einsetzbar.
4b. ✅ Verbesserte Kontrolle (Nahtstelle der Verschiebung als echte Datenlücke) und 7 HZ-Sterne (Teff 3950–4850 K,
   3–42 Sektoren; 60 Injektionen, 31 Kontrollen je Stern). Vollständigkeit bei FAP 5 %:
   - Einzeltransit-Suche im Mittel 12 % (1,5–2 R⊕: 22 %), BLS 6 % (9 %). Stark sternabhängig: Bei einem kühlen,
     kleinen Stern mit 3 Sektoren (TIC 352786602) findet die Einzeltransit-Suche 51 % (81 % für 1,5–2 R⊕), BLS nichts;
     bei vielen Sektoren ist BLS meist besser. Die Verfahren ergänzen sich.
   - Fehlalarme bei der produktiven Schwelle SNR 7 (Anteil der Kontroll-Lichtkurven mit sauberem Ereignis):
     Einzeltransit-Suche im Mittel 17 %, aber 29 % bzw. 84 % bei den beiden Sternen mit 42 Sektoren; BLS 3 %.
     Die 29 % für TIC 243277719 bleiben mit der verbesserten Kontrolle bestehen.
   - Folgerung: Eine feste SNR-Schwelle ist bei langen Datenreihen zu niedrig (Look-elsewhere-Effekt wächst mit der
     Zahl der geprüften Zeitpunkte). Schwellen müssen je Stern aus seinen Kontrollen kalibriert werden. Für die
     Produktion: Einzeltransit-Ereignisse von Sternen mit vielen Sektoren nicht ohne sternweise Kalibrierung als
     Evidenz werten (Vorschlag, noch nicht umgesetzt).
5. ✅ KPCD Stufe 1 (`special/hz_deep_search/kpcd.py`): Seeds aus dem Box-Filter (SNR ≥ 3), Periodenhypothesen aus
   Seed-Paaren, Dauer aus Kepler III und Sterndichte (b = 0–0,9), jede vorhergesagte Transitzeit gemessen
   (Lücken tragen nichts bei, fehlende Transits in guten Daten senken die gemeinsame Tiefe), Rotrauschfaktor je
   Segment, Statistik S = gemeinsames SNR − √max(0, χ² − dof). Synthetiktest: 4 Transits mit Einzel-SNR 4,6 gefunden.
   Härtetest TIC 243277719:
   - Bei P = 224,03 d fallen nur 3 vorhergesagte Transits in Daten (1935,2 / 2831,3 / 3503,4 BTJD); die übrigen liegen
     in Lücken. „3 von 5“ war eine grobe Schätzung aus der Sektorzahl – es fehlt kein Transit.
   - Tiefen 499 / 368 / 614 ppm, χ² 1,6/2 (stimmig); S = 6,2 (gemeinsames SNR mit Rotrauschen, Produktion 8,1).
   - Aliase: 112 d und 75 d abgelehnt (vorhergesagte Transits in guten Daten fehlen, χ² 14/7 bzw. 20/7);
     448 d möglich, erklärt aber den Einbruch bei 3503 nicht.
   - Die freie Suche (50–700 d) findet in dieser Lichtkurve Paare von ~12-h-Einbrüchen mit S bis 12 → S ist erst mit
     der Kontrollverteilung des Sterns bewertbar (Schritt 5b).
5b. ✅ Vergleich mit KPCD auf 3 Sternen (40 Injektionen, 21 Kontrollen; Vollständigkeit bei FAP 1 %):
   TIC 352786602 (3 Sektoren): Einzeltransit 48 %, BLS 0 %, KPCD 0 %; TIC 27694703 (13): Einzeltransit 8 %, BLS 25 %,
   KPCD 3 %; TIC 243277719 (42): Einzeltransit 3 %, BLS 15 % (FAP 5 %), KPCD 5 % (FAP 5 %).
   KPCD Stufe 1 ist noch schlechter: Zwei-Transit-Hypothesen sind ohne Gegenprobe zu leicht (Kontrollen erreichen
   S 9–11), Seeds nur die 40 stärksten Einbrüche der ganzen Lichtkurve, bei wenigen Sektoren meist nur ein Transit.
   Stufe 1b: Look-elsewhere-Korrektur nach Zahl der Hypothesen und gedeckten Transits, Seeds je Segment,
   Formprüfung gegen lange Systematik-Einbrüche.
   **Befund TIC 243277719:** gegen die eigenen Kontrollen nicht signifikant – KPCD S 6,2 bei Kontrollmaximum 11,4
   (alle ≥ 7), BLS auf HZ-Perioden SDE 4,3 (beste Periode 283 d statt 224 d) bei Kontrollmaximum 6,8. Kein Gegenbeweis
   (schwache Planeten können im Rauschen liegen), aber die produktive Einstufung ist eher optimistisch.
   Keine Änderung der Produktion ohne Entscheidung des Projekts.
5c. ✅ KPCD Stufe 1b (Seeds je Segment, Flankentest, Abschlag für Zwei-Transit-Hypothesen), gleiche Injektionen und
   Kontrollen wie 5b; Vollständigkeit bei FAP 1 % (KPCD 1 → 1b; zum Vergleich BLS / Einzeltransit):
   - TIC 243277719 (42 Sektoren): 5 % → **12,5 %** (1,5–2 R⊕: 29 %); BLS 10 %, Einzeltransit 2,5 % → KPCD 1b hier am besten.
   - TIC 27694703 (13 Sektoren): 2,8 % → 2,8 %; BLS 25 % → BLS klar besser.
   - TIC 352786602 (3 Sektoren): 0 % → 0 %; Einzeltransit 48 % (meist nur ein Transit sichtbar, KPCD braucht zwei).
   - Rechenzeit bei 42 Sektoren 48 s pro Suche (mehr Seeds).
   Folgerung: KPCD lohnt sich bei langen Datenreihen mit vielen Lücken, BLS bei mittleren, die Einzeltransit-Suche
   bei wenigen Sektoren. Ziel für Stufe 2: Verfahren je Stern nach Datenlage kombinieren, mit gemeinsamer,
   je Stern kalibrierter Fehlalarmrate.
5d. ✅ Einzeltransit-Neubewertung aller 471 HZ-Kandidaten nach Venner et al. 2026 (`SINGLE_TRANSIT_REVIEW.md`):
   14 Einzeltransit-Kandidaten bei ≈ 11 erwarteten Zufallstreffern, Prüfliste mit 5 Kandidaten.
5e. ✅ Pixel- und Schwerpunktprüfung der 5 (`PIXEL_CENTROID_REVIEW.md`): alle SYSTEMATIC_SUSPECT, die Ereignisse
   liegen neben Momentum-Dump-Lücken mit Ausrichtungssprung.
5f. ✅ Lückenfilter `NEAR_SHORT_GAP` in der Neubewertung; Neuauszählung siehe `ARBEITSPROTOKOLL.md`.
6. KPCD Stufe 2: Hypothesenvergleich, Pixelzuordnung, GP, TDV.
7. Kalibrierung, dann Anwendung auf die 199 HZ-Kandidaten; Ergebnisse nur auf der Unterseite.

Offene Entscheidungen: Zielwert Fehlalarmrate; Erweiterung des Sternbestands auf 500 ly.

## Quellen

1. Hippke & Heller 2019, Transit Least Squares, A&A 623, A39.
2. Smith et al. 2025, CETRA: A fast, sensitive exoplanet transit detection algorithm implemented for GPUs,
   MNRAS 539, 297 – https://arxiv.org/abs/2503.20875
3. GTLS: A GPU-accelerated method for periodic transit detection – https://arxiv.org/abs/2607.00348
4. Giacalone et al. 2021, TRICERATOPS, AJ 161, 24 – https://arxiv.org/abs/2002.00691
5. Osborn et al., MonoTools (Open Source); Duotransit-Arbeit in MNRAS 528, 1841 (2024) –
   https://academic.oup.com/mnras/article/528/2/1841/7589620
6. Are habitable-zone TESS Objects of Interest really there? Period resolution from the full archive –
   https://arxiv.org/abs/2611.03019 (noch zu lesen)
7. Kopparapu et al. 2014, ApJL 787, L29 (HZ-Grenzen).

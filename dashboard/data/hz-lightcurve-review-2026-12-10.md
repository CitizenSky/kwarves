# HZ-Lichtkurvensichtung vom 10. Dezember 2026

344 aktive Kandidaten, davon 216 in `KONSERVATIVE_HZ` und 128 in `OPT_HZ_INNEN`. Die Tabelle zählt ausschließlich diese Kandidaten. **199** manuelle Zuordnungen ändern sich.

| Manuelle Kachel | Vorher | Nach Sichtung |
| --- | ---: | ---: |
| Favorit | 58 | 1 |
| Beobachten | 31 | 117 |
| Eigene Prüfung | 223 | 207 |
| Eigene Zweifel | 32 | 19 |

## Datenbasis und Aussagegrenzen

Alle 344 publizierten Zeitreihen- und Faltplots wurden anhand ihrer Bilddaten ausgewertet und gegen den im Projekt hinterlegten SHA-256 geprüft. Der Transitzoom wurde separat nach seiner zentralen Absenkung, den Flanken und der Basislinie ausgewertet. Das Bildprofil ist eine Näherung aus dargestellten Medianen oder der Punktwolke. Überplotten und die begrenzte Grafikauflösung beeinflussen die Formdiagnose. Die veröffentlichte Ephemeride bleibt die zu testende Hypothese und wird hier nicht neu gefittet.

Der Originalabruf ergab **2419 von 5812 FITS-Produkten** und 339 unabhängig messbare Primärfenster. Für **103 TICs** war der projektseitig dokumentierte Satz vollständig abrufbar, für **41** teilweise und für **200** blieb der Originalabruf aus. Fehlende FITS wurden nach Wiederholungsversuchen über MAST und den STScI-S3-Spiegel als Zugriffslücke erfasst. „Vollständig“ bezieht sich auf den dokumentierten Produktsatz. Auch dieser kann beobachtete Sektoren auslassen. Kandidaten mit Zugriffslücken haben einen vorläufigen Befund. Wo nötig ergänzen die publizierten signierten Ereignistiefen und deren Fehler die Sichtung. Diese Felder sind als publizierte Messwerte gekennzeichnet. Pipeline-Scores und Pipeline-Urteile wurden nicht für die Zuordnung verwendet.

## Messung und Entscheidungsregeln

- Originale TESS-SPOC- und TESS-SPOC-FFI-Lichtkurven mit `QUALITY = 0`. PDCSAP ist die primäre Messreihe, SAP dient als Gegenkontrolle. Die Originalsektoren sind pro Kandidat durch den [Rohdaten- und Messwertnachweis im gepinnten Detailstand](https://github.com/CitizenSky/kwarves/tree/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/candidate-details) nachvollziehbar. Überschneidende Produkte zählen nicht als unabhängige Primärereignisse.
- Ein Primärfenster umfasst ±0,5 veröffentlichte Dauer um die erwartete Mitte. Es braucht mindestens drei gültige Messungen, mindestens die Hälfte der nominellen Kadenzabdeckung und mindestens vier Basispunkte je Seite. Eine lokale robuste Gerade nutzt die Bereiche zwischen 0,9 und 4 Transitdauern beiderseits. Tiefe ist die Differenz der Medianresiduen in und außerhalb des Fensters. MAD und lokale Autokorrelation gehen in den Fehler ein. Tiefen sind in ppt angegeben, wobei 1 ppt 0,1 Prozent entspricht.
- Die Faltkurve benutzt die detrendeten Fenster in 32 Bins über ±2 Dauern. Die Formdiagnose vergleicht Mitte, Flanken und die beiden Basislinien. Sie ist eine Morphologieprüfung bei der verfügbaren Kadenz. Diagnostische SNR sind keine kalibrierten Entdeckungswahrscheinlichkeiten. Bei mindestens zehn ausreichend besetzten Kontrollphasen verbreitert deren robuste SNR-Streuung die Fehler. Tiefenkonsistenz wird mit dem skalierten reduzierten χ² dokumentiert.
- Die Sekundärsuche tastet die Phasen 0,05 bis 0,95 in Schritten von 0,05 bei fester Dauer ab. Ein Fensterraster kann schmale Einbrüche zwischen den Phasen übersehen. Hintergrund (`SAP_BKG`), Momentenzentroid und SAP dienen zur Prüfung von Systematik. Die 6-h-PDCSAP-Streuung beschreibt die Variabilität, weist aber keine Rotation oder Sternaktivität eindeutig nach. Für eine Quellenlokalisation wären Pixel-Differenzbilder und weitere Beobachtungen erforderlich.
- **Favorit** setzt mindestens drei lokale Nachweise mit SNR ≥ 3 in mindestens zwei Sektoren, Falt-SNR ≥ 8, eine zentrierte Form und konsistente Tiefen voraus. Ausgeprägte Sekundär-, Odd/Even-, SAP-, Zentroid-, Hintergrund- oder Blendhinweise stehen einer Favorisierung entgegen. **Eigene Zweifel** beruht auf starker Gegenevidenz im verfügbaren Datensatz, etwa einer wiederholten tiefen Sekundärfinsternis, stark unterschiedlichen alternierenden Tiefen, simultanen Systematikbefunden mit SAP-Widerspruch oder empfindlichen Nullmessungen bei erwarteter Wiederholung. **Beobachten** gilt bei unzureichender Beobachtungsabdeckung. **Eigene Prüfung** gilt für schwache oder widersprüchliche Befunde sowie bei Zugriffslücken, die eine entscheidende Nachmessung verhindern.

Dashboard-Stand [`0863ad4e8fcb`](https://github.com/CitizenSky/kwarves/commit/0863ad4e8fcbe6818bf6c30bb810b5d87c8702b7). Lichtkurven- und Detailstand [`7802779f876e`](https://github.com/CitizenSky/kwarves/commit/7802779f876eb5dd4bfe988a6e5216e47ce89eb9).

## Kandidatenprotokolle

### TIC 610481 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 66,739484 d, Epoch = 2200,04258 BTJD, Fenster = 1,64 h. Fehlende Sektoren (Abruf): 32, 98, 106.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 4002,0087 / 98 / 4,15 ± 0,56.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_610481_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_610481_events.svg)

### TIC 3837495 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 0 Transitfenster messbar, in den veröffentlichten Ereignismessungen 1. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 1/3 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 119,997425 d, Epoch = 1421,89496 BTJD, Fenster = 2,88 h. Fehlende Sektoren (Abruf): 30, 70.
- **Faltung und Form** · Publizierter Transitzoom: schmaler zentraler Einbruch, Form mehrdeutig (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3221,8563 / 70 / 1,27 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 0,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,26 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: nicht messbar. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_3837495_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_3837495_events.svg)

### TIC 5704218 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 180,189527 d, Epoch = 1545,33409 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 9, 35, 36, 62. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 89, 99.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1545,3341 / 9 / 0,30 ± 0,13; 2266,0922 / 35 / 0,66 ± 0,26.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_5704218_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_5704218_events.svg)

### TIC 5796376 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 111,516668 d, Epoch = 1355,42653 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 2, 29, 42, 70. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 92, 96.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1355,4265 / 2 / 0,70 ± 0,15.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_5796376_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_5796376_events.svg)

### TIC 9632433 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 0 Transitfenster messbar, in den veröffentlichten Ereignismessungen 2. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 1/3 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 90,862410 d, Epoch = 1374,87101 BTJD, Fenster = 2,04 h. Fehlende Sektoren (Abruf): 2, 92.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1374,8710 / 2 / 2,33 ± 1,16; 3828,1561 / 92 / 1,94 ± 0,44.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 0,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,39 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: nicht messbar. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_9632433_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_9632433_events.svg)

### TIC 9756496 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 117,363606 d, Epoch = 1423,44346 BTJD, Fenster = 7,20 h. Fehlende Sektoren (Abruf): 2, 29, 42, 69.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3183,8975 / 69 / 0,98 ± 0,26.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_9756496_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_9756496_events.svg)

### TIC 11659588 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 74,470727 d, Epoch = 1559,14762 BTJD, Fenster = 7,34 h. Fehlende Sektoren (Abruf): 8, 34, 35. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 61, 62, 88, 89.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2229,3842 / 34 / 4,47 ± 0,83.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 0,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_11659588_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_11659588_events.svg)

### TIC 12473789 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Daten** · 3/3 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 82,435175 d, Epoch = 1366,40143 BTJD, Fenster = 7,89 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 96.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 2, 29. Tiefe 1,19 ± 0,16 ppt, diagnostisches SNR 7,3, medianes Rauschen außerhalb des Fensters 2,25 ppt, reduziertes χ² der Tiefen 17,74. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1366,4014 / 2 / 0,78 ± 0,19; 2108,3180 / 29 / 2,34 ± 0,32.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe 0,60 ppt, SNR 4,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: 4,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,34 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_12473789_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_12473789_events.svg)

### TIC 13073157 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 71,318133 d, Epoch = 1380,81385 BTJD, Fenster = 0,81 h. Fehlende Sektoren (Abruf): 2, 29. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 69, 96.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2093,9952 / 29 / 1,71 ± 0,45.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 0,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_13073157_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_13073157_events.svg)

### TIC 13099953 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Daten** · 9/9 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 115,854558 d, Epoch = 1770,83021 BTJD, Fenster = 1,95 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 17, 85. Tiefe 2,94 ± 0,50 ppt, diagnostisches SNR 5,9, medianes Rauschen außerhalb des Fensters 2,54 ppt, reduziertes χ² der Tiefen 4,21. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1770,8302 / 17 / 2,14 ± 0,63; 3624,5031 / 85 / 4,26 ± 0,81.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,70, Tiefe 0,46 ppt, SNR 1,3. Bei Phase 0,50 SNR 0,3 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,27 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_13099953_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_13099953_events.svg)

### TIC 14076858 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 57,476718 d, Epoch = 2470,32297 BTJD, Fenster = 5,53 h. Fehlende Sektoren (Abruf): 42, 43, 44. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 71.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2470,3230 / 42 / 13,55 ± 5,03.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_14076858_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_14076858_events.svg)

### TIC 14078777 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 4/4 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 55,558337 d, Epoch = 2475,30321 BTJD, Fenster = 2,04 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 43, 71. Tiefe 6,45 ± 0,86 ppt, diagnostisches SNR 7,5, medianes Rauschen außerhalb des Fensters 5,78 ppt, reduziertes χ² der Tiefen 15,70. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2475,3032 / 43 / 4,25 ± 1,03; 3253,1199 / 71 / 11,77 ± 1,60.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,70, Tiefe 2,47 ppt, SNR 2,9. Bei Phase 0,50 SNR -3,2 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 8,84 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2475,3032, 3253,1199. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_14078777_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_14078777_events.svg)

### TIC 15460279 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 110,595278 d, Epoch = 1775,86604 BTJD, Fenster = 3,83 h. Fehlende Sektoren (Abruf): 15, 55, 82.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3545,3905 / 82 / 3,14 ± 0,64.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 4,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_15460279_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_15460279_events.svg)

### TIC 15551280 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 3/3 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 107,505030 d, Epoch = 1765,92443 BTJD, Fenster = 1,72 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 17, 84. Tiefe 1,07 ± 0,16 ppt, diagnostisches SNR 6,8, medianes Rauschen außerhalb des Fensters 1,11 ppt, reduziertes χ² der Tiefen 1,68. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1765,9244 / 17 / 1,40 ± 0,30; 3593,5099 / 84 / 0,94 ± 0,19.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,15, Tiefe 0,10 ppt, SNR 0,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,3.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,70 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_15551280_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_15551280_events.svg)

### TIC 16744225 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 91,075766 d, Epoch = 1739,21189 BTJD, Fenster = 0,84 h. Fehlende Sektoren (Abruf): 15, 55, 56, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken nur teilweise belegt (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2832,1211 / 56 / 2,56 ± 0,75; 3560,7272 / 83 / 2,15 ± 0,81.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_16744225_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_16744225_events.svg)

### TIC 17924694 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 113,924175 d, Epoch = 1725,38840 BTJD, Fenster = 7,49 h. Fehlende Sektoren (Abruf): 15, 56, 82.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1725,3884 / 15 / 0,70 ± 0,19; 3548,1752 / 82 / 0,09 ± 0,19.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 2,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_17924694_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_17924694_events.svg)

### TIC 20658832 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 102,187382 d, Epoch = 1887,25399 BTJD, Fenster = 1,20 h. Fehlende Sektoren (Abruf): 20, 44, 45, 46, 47.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2602,5657 / 47 / 5,68 ± 2,96.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 2,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_20658832_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_20658832_events.svg)

### TIC 20704268 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 106,901581 d, Epoch = 1791,65763 BTJD, Fenster = 8,70 h. Fehlende Sektoren (Abruf): 18, 58.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,6576 / 18 / 0,73 ± 0,12.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_20704268_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_20704268_events.svg)

### TIC 24456654 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 84,686495 d, Epoch = 1522,63384 BTJD, Fenster = 3,08 h. Fehlende Sektoren (Abruf): 5, 32. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_24456654_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_24456654_events.svg)

### TIC 25132999 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „keine klare zentrale Absenkung gegenüber beiden Basislinien“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 17 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/42 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 56,582062 d, Epoch = 1335,13447 BTJD, Fenster = 3,34 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 29, 30, 31, 32, 33, 34, 35, 36, 37, 39, 61, 62, 63, 64, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 96, 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/17 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1335,1345 / 1 / 0,50 ± 0,23; 1391,7165 / 3 / 0,38 ± 0,32; 1448,2986 / 5 / -0,02 ± 0,19; 1561,4627 / 9 / 0,05 ± 0,18; 1618,0448 / 11 / -0,19 ± 0,27; 1674,6268 / 13 / 0,68 ± 0,37; 2127,2833 / 30 / 0,14 ± 0,30; 2183,8654 / 32 / -0,59 ± 0,17; 2240,4475 / 34 / 0,35 ± 0,24; 2297,0295 / 36 / 0,52 ± 0,51; 3032,5963 / 63 / 0,22 ± 0,22; 3089,1784 / 65 / 1,11 ± 0,59; 3145,7604 / 67 / -0,14 ± 0,28; 3202,3425 / 69 / 0,17 ± 0,46; 3768,1631 / 90 / 3,55 ± 0,50; 3937,9093 / 97 / 0,19 ± 0,61; 3994,4914 / 98 / 0,98 ± 0,23.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_25132999_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_25132999_events.svg)

### TIC 26768448 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, spitz oder schmal, Form mehrdeutig, Hintergrund- oder Zentroidbefund.
- **Daten** · 6/6 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 49,164386 d, Epoch = 2526,39364 BTJD, Fenster = 1,20 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: spitz oder schmal, Form mehrdeutig.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 46. Tiefe 1,68 ± 0,34 ppt, diagnostisches SNR 5,0, medianes Rauschen außerhalb des Fensters 1,86 ppt, reduziertes χ² der Tiefen 40,39. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2575,5580 / 46 / 3,45 ± 0,44; 3263,8594 / 72 / -0,92 ± 0,53.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,40, Tiefe 0,38 ppt, SNR 1,1. Bei Phase 0,50 SNR 0,5 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,52 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2575,5580. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_26768448_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_26768448_events.svg)

### TIC 26889462 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 63,611521 d, Epoch = 1784,80992 BTJD, Fenster = 3,24 h. Fehlende Sektoren (Abruf): 17, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1784,8099 / 17 / 0,36 ± 0,11; 3629,5440 / 85 / 0,47 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_26889462_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_26889462_events.svg)

### TIC 27312226 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 104,764142 d, Epoch = 1778,27556 BTJD, Fenster = 7,20 h. Fehlende Sektoren (Abruf): 14, 15, 16, 56.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2825,9170 / 56 / 0,74 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 2,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27312226_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27312226_events.svg)

### TIC 27454012 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/12 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 206,230170 d, Epoch = 1715,47796 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 14, 15, 40, 41, 54, 55, 56, 74, 75, 81, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1715,4780 / 15 / 3,70 ± 0,51; 3365,3193 / 75 / -0,10 ± 0,06; 3571,5495 / 83 / 3,82 ± 0,86.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27454012_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27454012_events.svg)

### TIC 27694703 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 13/13 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 206,948659 d, Epoch = 1715,39433 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 15, 76, 83. Tiefe 0,58 ± 0,05 ppt, diagnostisches SNR 10,6, medianes Rauschen außerhalb des Fensters 0,83 ppt, reduziertes χ² der Tiefen 4,77. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1715,3943 / 15 / 0,44 ± 0,09; 3370,9836 / 76 / 0,54 ± 0,09; 3577,9323 / 83 / 0,86 ± 0,11.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,18 ppt, SNR 2,3. Bei Phase 0,50 SNR 0,8 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 3,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,12 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3577,9323. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27694703_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27694703_events.svg)

### TIC 27986872 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 104,076813 d, Epoch = 1397,57506 BTJD, Fenster = 4,68 h. Fehlende Sektoren (Abruf): 3. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 30.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1397,5751 / 3 / 0,44 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 0,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27986872_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_27986872_events.svg)

### TIC 28308696 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/11 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 148,382446 d, Epoch = 1734,69722 BTJD, Fenster = 4,06 h. Fehlende Sektoren (Abruf): 14, 15, 41, 54, 55, 56, 74, 75, 76, 81, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1734,6972 / 15 / 0,33 ± 0,11; 2773,3743 / 54 / 1,06 ± 0,12; 3366,9041 / 75 / 0,26 ± 0,06; 3515,2866 / 81 / 0,13 ± 0,07.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 2,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28308696_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28308696_events.svg)

### TIC 28548532 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 1 Transitfenster messbar, in den veröffentlichten Ereignismessungen 2. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 1/2 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 53,050493 d, Epoch = 2838,47727 BTJD, Fenster = 1,90 h. Fehlende Sektoren (Abruf): 56.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 1,57 ± 0,54 ppt, diagnostisches SNR 2,9, medianes Rauschen außerhalb des Fensters 2,34 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3581,1842 / 83 / 1,57 ± 0,54.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2838,4773 / 56 / 1,44 ± 0,51; 3581,1842 / 83 / 1,52 ± 0,43.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,33 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28548532_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28548532_events.svg)

### TIC 28690841 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 2/2 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 109,160371 d, Epoch = 1791,50617 BTJD, Fenster = 3,03 h. 1 archivseitige Dateien mit abweichender SHA-256.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 58. Tiefe 0,57 ± 0,21 ppt, diagnostisches SNR 2,7, medianes Rauschen außerhalb des Fensters 1,83 ppt, reduziertes χ² der Tiefen 6,72. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,5062 / 18 / -0,05 ± 0,32; 2883,1099 / 58 / 1,06 ± 0,28.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,20, Tiefe 0,23 ppt, SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,02 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28690841_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28690841_events.svg)

### TIC 28800676 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 60,866548 d, Epoch = 1824,83859 BTJD, Fenster = 4,13 h. Fehlende Sektoren (Abruf): 19, 59, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1824,8386 / 19 / 0,58 ± 0,16; 2920,4364 / 59 / 0,21 ± 0,19.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28800676_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_28800676_events.svg)

### TIC 29106824 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 75,288387 d, Epoch = 2480,07636 BTJD, Fenster = 5,52 h. Fehlende Sektoren (Abruf): 42, 43, 70, 71.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2480,0764 / 43 / 14,70 ± 3,87.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_29106824_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_29106824_events.svg)

### TIC 29900813 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 184,574726 d, Epoch = 1398,19243 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 3, 30, 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1398,1924 / 3 / 0,12 ± 0,07; 2136,4913 / 30 / 0,79 ± 0,18; 3982,2386 / 97 / 0,48 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_29900813_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_29900813_events.svg)

### TIC 30097038 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 77,988572 d, Epoch = 1623,91379 BTJD, Fenster = 1,20 h. Fehlende Sektoren (Abruf): 11, 37, 64.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2325,8109 / 37 / 1,24 ± 0,47.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,35 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_30097038_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_30097038_events.svg)

### TIC 31137039 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 68,187139 d, Epoch = 1609,59441 BTJD, Fenster = 2,21 h. Fehlende Sektoren (Abruf): 11, 38, 64.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1609,5944 / 11 / 4,20 ± 0,58; 2359,6529 / 38 / -0,17 ± 0,32; 3041,5243 / 64 / 6,25 ± 1,46.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 3,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_31137039_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_31137039_events.svg)

### TIC 33766245 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 378,876274 d, Epoch = 1680,57750 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 61, 62, 63, 64, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1680,5775 / 13 / 0,01 ± 0,10; 2059,4538 / 27 / 0,84 ± 0,15; 3196,0826 / 69 / 0,79 ± 0,10.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_33766245_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_33766245_events.svg)

### TIC 34309649 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 62,375183 d, Epoch = 1451,51072 BTJD, Fenster = 1,63 h. Fehlende Sektoren (Abruf): 5, 32.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_34309649_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_34309649_events.svg)

### TIC 36204552 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, kein symmetrisch zentrierter Einbruch nach dem Profiltest, abweichende SAP-Tiefe, erhöhtes Blendrisiko.
- **Daten** · 3/3 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 80,156830 d, Epoch = 1521,20298 BTJD, Fenster = 1,20 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 88.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 34. Tiefe 3,97 ± 0,65 ppt, diagnostisches SNR 6,1, medianes Rauschen außerhalb des Fensters 6,05 ppt, reduziertes χ² der Tiefen 4,83. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2242,6144 / 34 / 4,07 ± 0,65; 2964,0259 / 61 / -15,75 ± 9,00.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,68 ppt, SNR 2,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: 2,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,63 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 6,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: 34.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_36204552_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_36204552_events.svg)

### TIC 36646910 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 1/2 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 84,667069 d, Epoch = 2461,19182 BTJD, Fenster = 1,90 h. Fehlende Sektoren (Abruf): 42. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 92.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 70. Tiefe 2,74 ± 0,36 ppt, diagnostisches SNR 7,5, medianes Rauschen außerhalb des Fensters 1,57 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3223,1954 / 70 / 2,74 ± 0,36.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3223,1954 / 70 / 2,55 ± 0,30.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 0,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,49 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3223,1954. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_36646910_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_36646910_events.svg)

### TIC 37069130 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 109,418158 d, Epoch = 2699,18064 BTJD, Fenster = 3,16 h. Fehlende Sektoren (Abruf): 51. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 91.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2699,1806 / 51 / 0,54 ± 0,14.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 3,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_37069130_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_37069130_events.svg)

### TIC 37906789 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 116,895322 d, Epoch = 1547,21656 BTJD, Fenster = 2,04 h. Fehlende Sektoren (Abruf): 5, 32, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 4002,0183 / 98 / 0,88 ± 0,24.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_37906789_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_37906789_events.svg)

### TIC 38127198 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 84,675868 d, Epoch = 1438,07337 BTJD, Fenster = 2,04 h. Fehlende Sektoren (Abruf): 5, 32.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1438,0734 / 5 / 2,75 ± 0,32.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_38127198_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_38127198_events.svg)

### TIC 39023739 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 82,947869 d, Epoch = 1847,76073 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 20, 47. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 60.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1847,7607 / 20 / 0,36 ± 0,10.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 0,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_39023739_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_39023739_events.svg)

### TIC 42096782 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, nicht aufgelöst, Hintergrund- oder Zentroidbefund. Die zentrale Absenkung wird von wenigen Punkten in Sektor 40 getragen. Eine belastbare U-/V-Form bleibt offen.
- **Daten** · 3/3 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 102,858564 d, Epoch = 1697,32310 BTJD, Fenster = 0,79 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Messpunktwolke). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 40. Tiefe 8,80 ± 0,32 ppt, diagnostisches SNR 27,9, medianes Rauschen außerhalb des Fensters 0,51 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2417,3330 / 40 / 8,80 ± 0,32.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe 0,04 ppt, SNR 0,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,31 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2417,3330. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_42096782_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_42096782_events.svg)

### TIC 47579336 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/18 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 100,742434 d, Epoch = 1774,21797 BTJD, Fenster = 8,70 h. Fehlende Sektoren (Abruf): 14, 15, 25, 26, 40, 41, 52, 53, 54, 55, 59, 74, 75, 79, 80, 81, 82, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2781,6423 / 54 / 3,45 ± 0,62; 3486,8393 / 80 / 7,04 ± 1,27.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 3,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_47579336_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_47579336_events.svg)

### TIC 49594667 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 82,387138 d, Epoch = 2120,27414 BTJD, Fenster = 7,20 h. Fehlende Sektoren (Abruf): 3, 30, 97, 104, 105, 106, 107.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2120,2741 / 30 / 0,04 ± 0,11.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_49594667_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_49594667_events.svg)

### TIC 51615594 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Zweifel**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 3/3 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 82,477762 d, Epoch = 1637,57499 BTJD, Fenster = 2,68 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 12. Tiefe 0,74 ± 0,15 ppt, diagnostisches SNR 4,8, medianes Rauschen außerhalb des Fensters 0,96 ppt, reduziertes χ² der Tiefen 0,81. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1637,5750 / 12 / 0,88 ± 0,22; 2379,8749 / 39 / 0,60 ± 0,21.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Bei Phase 0,50 SNR 1,2 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,9.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,74 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_51615594_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_51615594_events.svg)

### TIC 51755001 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 99,633572 d, Epoch = 3514,16223 BTJD, Fenster = 3,04 h. Fehlende Sektoren (Abruf): 81.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3514,1622 / 81 / 3,12 ± 0,93.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_51755001_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_51755001_events.svg)

### TIC 51774068 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, Hintergrund- oder Zentroidbefund.
- **Daten** · 1/1 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 100,387117 d, Epoch = 3530,05996 BTJD, Fenster = 4,30 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 81. Tiefe 3,62 ± 0,16 ppt, diagnostisches SNR 22,4, medianes Rauschen außerhalb des Fensters 1,36 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3530,0600 / 81 / 3,62 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,40 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3530,0600. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_51774068_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_51774068_events.svg)

### TIC 52028150 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 53,202155 d, Epoch = 1535,20927 BTJD, Fenster = 2,25 h. Fehlende Sektoren (Abruf): 8, 9, 35.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1535,2093 / 8 / 2,46 ± 0,47.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_52028150_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_52028150_events.svg)

### TIC 52058617 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 73,857353 d, Epoch = 2071,69031 BTJD, Fenster = 4,52 h. Fehlende Sektoren (Abruf): 28, 29, 68, 69.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2071,6903 / 28 / 0,85 ± 0,22.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 0,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_52058617_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_52058617_events.svg)

### TIC 52075663 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 84,725487 d, Epoch = 1438,04560 BTJD, Fenster = 7,20 h. Fehlende Sektoren (Abruf): 2, 27, 28, 67, 68.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3132,5553 / 67 / 0,39 ± 0,24.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_52075663_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_52075663_events.svg)

### TIC 55264818 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, nicht aufgelöst, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 4/6 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 78,362554 d, Epoch = 2489,33967 BTJD, Fenster = 1,29 h. Fehlende Sektoren (Abruf): 71, 72.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Messpunktwolke). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 43. Tiefe 4,46 ± 0,69 ppt, diagnostisches SNR 6,5, medianes Rauschen außerhalb des Fensters 0,84 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2489,3397 / 43 / 4,46 ± 0,69.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2489,3397 / 43 / 3,87 ± 0,55.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe -0,18 ppt, SNR -0,7. Bei Phase 0,50 SNR -0,3 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,79 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2489,3397. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_55264818_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_55264818_events.svg)

### TIC 55745991 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „keine klare zentrale Absenkung gegenüber beiden Basislinien“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/39 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 262,589976 d, Epoch = 1559,28669 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 62, 63, 64, 65, 66, 67, 68, 69, 87, 89, 90, 93, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1559,2867 / 9 / 0,45 ± 0,16; 2084,4666 / 28 / 0,41 ± 0,18; 3134,8265 / 67 / 1,15 ± 0,22.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 3,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_55745991_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_55745991_events.svg)

### TIC 56626987 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/8 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 108,191375 d, Epoch = 1834,42028 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 19, 43, 44, 59, 70, 71, 86, 1751.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1834,4203 / 19 / 1,96 ± 0,52; 2483,5685 / 43 / 1,84 ± 0,35; 2916,3340 / 59 / 3,83 ± 1,28; 3240,9082 / 71 / 1,88 ± 0,53.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_56626987_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_56626987_events.svg)

### TIC 58542531 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 83,085988 d, Epoch = 1892,51615 BTJD, Fenster = 3,43 h. Fehlende Sektoren (Abruf): 19, 43, 44, 70, 71.
- **Faltung und Form** · Publizierter Transitzoom: Transitmitte oder beidseitige Basislinie im Plot unzureichend besetzt (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_58542531_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_58542531_events.svg)

### TIC 60254972 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 114,506442 d, Epoch = 1522,87016 BTJD, Fenster = 1,12 h. Fehlende Sektoren (Abruf): 7, 34, 44, 45, 46, 71, 72.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2553,4281 / 46 / 0,77 ± 0,24; 3240,4668 / 71 / 0,59 ± 0,37.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_60254972_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_60254972_events.svg)

### TIC 63239935 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 48,794519 d, Epoch = 2529,89116 BTJD, Fenster = 0,55 h. Fehlende Sektoren (Abruf): 45, 46.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2529,8912 / 45 / 3,45 ± 0,76.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_63239935_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_63239935_events.svg)

### TIC 64032649 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 87,964429 d, Epoch = 2126,75004 BTJD, Fenster = 7,49 h. Fehlende Sektoren (Abruf): 4, 30. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2126,7500 / 30 / 0,46 ± 0,08.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 0,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_64032649_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_64032649_events.svg)

### TIC 66320112 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 94,666161 d, Epoch = 1844,40373 BTJD, Fenster = 6,69 h. Fehlende Sektoren (Abruf): 19, 59, 73, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3643,0608 / 86 / 2,10 ± 0,46.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_66320112_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_66320112_events.svg)

### TIC 66992669 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 95,283682 d, Epoch = 1733,93653 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 15, 41, 55, 56, 75, 76, 82.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1733,9365 / 15 / 1,52 ± 0,20; 3353,7591 / 75 / 0,43 ± 0,12; 3544,3265 / 82 / 0,54 ± 0,47.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_66992669_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_66992669_events.svg)

### TIC 67422395 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, nicht aufgelöst, Hintergrund- oder Zentroidbefund.
- **Daten** · 3/3 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 110,254615 d, Epoch = 1791,42342 BTJD, Fenster = 2,45 h. 1 archivseitige Dateien mit abweichender SHA-256.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 18. Tiefe 1,76 ± 0,20 ppt, diagnostisches SNR 8,9, medianes Rauschen außerhalb des Fensters 1,13 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,4234 / 18 / 1,76 ± 0,20.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe -0,15 ppt, SNR -1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,51 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1791,4234. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_67422395_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_67422395_events.svg)

### TIC 68340481 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, kein symmetrisch zentrierter Einbruch nach dem Profiltest, Hintergrund- oder Zentroidbefund.
- **Daten** · 7/7 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 109,828204 d, Epoch = 2061,15518 BTJD, Fenster = 1,29 h. 1 archivseitige Dateien mit abweichender SHA-256.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 80. Tiefe 0,71 ± 0,07 ppt, diagnostisches SNR 10,2, medianes Rauschen außerhalb des Fensters 0,76 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3488,9218 / 80 / 0,71 ± 0,07.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe 0,11 ppt, SNR 1,8. Bei Phase 0,50 SNR 1,3 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,13 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3488,9218. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_68340481_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_68340481_events.svg)

### TIC 68582245 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 85,918798 d, Epoch = 1894,76438 BTJD, Fenster = 7,20 h. Fehlende Sektoren (Abruf): 20, 45, 47, 60.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2582,1148 / 47 / 0,16 ± 0,64.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 2,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_68582245_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_68582245_events.svg)

### TIC 70523973 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 100,713969 d, Epoch = 1404,45509 BTJD, Fenster = 4,17 h. Fehlende Sektoren (Abruf): 3, 30, 97, 104, 105, 106, 107.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1404,4551 / 3 / 1,03 ± 0,21; 4224,4462 / 105 / 0,73 ± 0,31.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_70523973_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_70523973_events.svg)

### TIC 70964316 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 84,670750 d, Epoch = 1522,75170 BTJD, Fenster = 1,90 h. Fehlende Sektoren (Abruf): 5, 32, 106.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_70964316_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_70964316_events.svg)

### TIC 72729895 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 70,626231 d, Epoch = 3943,18073 BTJD, Fenster = 8,42 h. Fehlende Sektoren (Abruf): 3, 30, 97, 105, 106, 107.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1400,6364 / 3 / 0,63 ± 0,39; 3943,1807 / 97 / 1,29 ± 0,25; 4225,6856 / 105 / 5,34 ± 0,91.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 3,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_72729895_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_72729895_events.svg)

### TIC 72841627 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 2/2 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 102,267896 d, Epoch = 1566,98160 BTJD, Fenster = 8,27 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 36. Tiefe 0,56 ± 0,12 ppt, diagnostisches SNR 4,5, medianes Rauschen außerhalb des Fensters 0,64 ppt, reduziertes χ² der Tiefen 18,27. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1566,9816 / 9 / -0,00 ± 0,18; 2282,8569 / 36 / 1,06 ± 0,17.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Gerade–ungerade diagnostische Tiefendifferenz in σ: 4,3.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,24 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_72841627_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_72841627_events.svg)

### TIC 73494569 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 54,381614 d, Epoch = 2682,28061 BTJD, Fenster = 8,42 h. Fehlende Sektoren (Abruf): 49, 50, 76, 77.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3389,2416 / 76 / 0,43 ± 0,06.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_73494569_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_73494569_events.svg)

### TIC 73647809 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 4/4 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 58,863804 d, Epoch = 1576,30284 BTJD, Fenster = 8,11 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 100, 101.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 10, 64. Tiefe 1,16 ± 0,10 ppt, diagnostisches SNR 12,1, medianes Rauschen außerhalb des Fensters 1,30 ppt, reduziertes χ² der Tiefen 5,50. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1576,3028 / 10 / 0,93 ± 0,13; 3047,8979 / 64 / 1,38 ± 0,13.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,50, Tiefe 0,29 ppt, SNR 3,3. Bei Phase 0,50 SNR 3,3 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 2,3.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,28 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3047,8979. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_73647809_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_73647809_events.svg)

### TIC 89701967 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 99,429425 d, Epoch = 1535,72145 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 8, 10, 35, 36, 37, 61. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 62, 63, 64, 89, 90.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1535,7215 / 8 / 0,53 ± 0,19; 2331,1568 / 37 / 0,13 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_89701967_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_89701967_events.svg)

### TIC 91968683 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, Hintergrund- oder Zentroidbefund.
- **Daten** · 5/5 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 86,363796 d, Epoch = 1935,11866 BTJD, Fenster = 3,72 h. 1 archivseitige Dateien mit abweichender SHA-256.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 45. Tiefe 0,64 ± 0,06 ppt, diagnostisches SNR 10,4, medianes Rauschen außerhalb des Fensters 0,46 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2539,6652 / 45 / 0,64 ± 0,06.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 0,21 ppt, SNR 4,5. Bei Phase 0,50 SNR -0,4 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,20 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2539,6652. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_91968683_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_91968683_events.svg)

### TIC 99679628 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 100,014041 d, Epoch = 1848,28013 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 20, 26, 40, 47, 53, 60.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1848,2801 / 20 / 4,07 ± 1,13; 2748,4065 / 53 / 6,24 ± 0,87; 2948,4346 / 60 / 4,39 ± 3,11.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 4,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_99679628_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_99679628_events.svg)

### TIC 112399049 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 61,826627 d, Epoch = 1678,56932 BTJD, Fenster = 3,43 h. Fehlende Sektoren (Abruf): 13, 27.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken nur teilweise belegt (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1678,5693 / 13 / 1,50 ± 0,75; 2049,5291 / 27 / 7,51 ± 1,03.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_112399049_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_112399049_events.svg)

### TIC 114804968 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 364,548223 d, Epoch = 1359,70998 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 2, 29.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1359,7100 / 2 / 0,22 ± 0,12; 2088,8064 / 29 / 0,24 ± 0,08.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_114804968_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_114804968_events.svg)

### TIC 123268840 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, kein symmetrisch zentrierter Einbruch nach dem Profiltest, Hintergrund- oder Zentroidbefund.
- **Daten** · 6/6 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 90,035907 d, Epoch = 2136,37081 BTJD, Fenster = 8,27 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 30, 97. Tiefe 1,03 ± 0,10 ppt, diagnostisches SNR 10,1, medianes Rauschen außerhalb des Fensters 1,56 ppt, reduziertes χ² der Tiefen 15,87. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2136,3708 / 30 / 0,68 ± 0,13; 3937,0889 / 97 / 1,50 ± 0,16.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,23 ppt, SNR 2,2. Bei Phase 0,50 SNR -3,4 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,30 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -3,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2136,3708. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_123268840_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_123268840_events.svg)

### TIC 136999714 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 4/4 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 181,743395 d, Epoch = 1741,05040 BTJD, Fenster = 8,62 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 4 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 16, 22, 49, 76. Tiefe 32,19 ± 1,49 ppt, diagnostisches SNR 21,6, medianes Rauschen außerhalb des Fensters 10,28 ppt, reduziertes χ² der Tiefen 4,04. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1741,0504 / 16 / 34,86 ± 1,98; 1922,7938 / 22 / 35,61 ± 3,85; 2649,7674 / 49 / 20,82 ± 3,72; 3376,7409 / 76 / 30,50 ± 4,26.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Gerade–ungerade diagnostische Tiefendifferenz in σ: -2,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 11,92 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1922,7938, 2649,7674. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_136999714_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_136999714_events.svg)

### TIC 138008469 · OPT_HZ_INNEN
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 8/8 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 203,480838 d, Epoch = 1746,84708 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 76, 83. Tiefe 4,36 ± 0,14 ppt, diagnostisches SNR 31,8, medianes Rauschen außerhalb des Fensters 1,54 ppt, reduziertes χ² der Tiefen 6,19. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1746,8471 / 16 / 3,30 ± 1,86; 3374,6938 / 76 / 4,59 ± 0,15; 3578,1746 / 83 / 3,37 ± 0,32.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 1,56 ppt, SNR 12,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: -3,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,28 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 15,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3374,6938, 3578,1746. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_138008469_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_138008469_events.svg)

### TIC 139996019 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 182,667310 d, Epoch = 1346,44107 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 1, 28, 68, 104, 105.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1346,4411 / 1 / 14,54 ± 3,29; 2077,1103 / 28 / 8,01 ± 3,89; 3173,1142 / 68 / 15,53 ± 5,24.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 0,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_139996019_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_139996019_events.svg)

### TIC 140636189 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 42/42 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 369,227772 d, Epoch = 1685,44023 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 27, 68. Tiefe 1,42 ± 0,20 ppt, diagnostisches SNR 7,0, medianes Rauschen außerhalb des Fensters 0,99 ppt, reduziertes χ² der Tiefen 6,54. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2054,6680 / 27 / 1,18 ± 0,28; 3162,3513 / 68 / 3,11 ± 0,51; 3900,8069 / 95 / 0,99 ± 0,36.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 0,35 ppt, SNR 2,2. Bei Phase 0,50 SNR 0,5 (4 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,56 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3162,3513. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_140636189_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_140636189_events.svg)

### TIC 140685673 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund.
- **Daten** · 9/9 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 87,588089 d, Epoch = 1897,33814 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 25, 79. Tiefe 1,40 ± 0,22 ppt, diagnostisches SNR 6,2, medianes Rauschen außerhalb des Fensters 1,38 ppt, reduziertes χ² der Tiefen 0,26. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1984,9262 / 25 / 1,60 ± 0,44; 3298,7476 / 73 / 1,19 ± 0,43; 3473,9237 / 79 / 1,57 ± 0,43; 3649,0999 / 86 / 1,19 ± 0,52.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,65, Tiefe 0,39 ppt, SNR 1,3. Bei Phase 0,50 SNR -0,6 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,09 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3473,9237. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_140685673_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_140685673_events.svg)

### TIC 141089763 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Zweifel**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 34/34 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 351,013268 d, Epoch = 1545,44154 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 67, 87, 88, 89, 90, 93, 94, 95, 96, 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: schmaler zentraler Einbruch, Form mehrdeutig (Medianmarken). Unabhängige lokale Faltung: spitz oder schmal, Form mehrdeutig.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 34. Tiefe 2,08 ± 0,55 ppt, diagnostisches SNR 3,8, medianes Rauschen außerhalb des Fensters 1,25 ppt, reduziertes χ² der Tiefen 12,45. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1545,4415 / 9 / 1,33 ± 0,59; 2247,4681 / 34 / 7,06 ± 1,52.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,54 ppt, SNR 1,0. Bei Phase 0,50 SNR -0,3 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,69 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141089763_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141089763_events.svg)

### TIC 141533801 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/10 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 85,273347 d, Epoch = 1853,32082 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 19, 20, 26, 40, 47, 59, 60, 73, 74, 79.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1853,3208 / 20 / 0,97 ± 0,37; 2023,8675 / 26 / 2,83 ± 0,83; 2961,8743 / 60 / 2,36 ± 0,51; 3473,5144 / 79 / 2,31 ± 0,49.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 3,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141533801_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141533801_events.svg)

### TIC 141709422 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 231,020954 d, Epoch = 1465,86610 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 39, 61, 62, 63, 64, 65, 67, 68, 69, 87, 88, 89, 90, 94, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3083,0128 / 65 / 7,53 ± 1,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,35 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141709422_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141709422_events.svg)

### TIC 141899106 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 118,586463 d, Epoch = 1544,08329 BTJD, Fenster = 2,12 h. Fehlende Sektoren (Abruf): 8, 9, 35, 36, 61, 62. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 89.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2967,1209 / 61 / 0,14 ± 0,09.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 3,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141899106_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_141899106_events.svg)

### TIC 142321415 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 71,037199 d, Epoch = 1734,39039 BTJD, Fenster = 8,11 h. Fehlende Sektoren (Abruf): 14, 15, 21, 22, 41, 76. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 48, 49, 75.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1734,3904 / 15 / 1,25 ± 0,30; 1876,4648 / 21 / 1,06 ± 0,33; 2444,7624 / 41 / -0,36 ± 0,28; 3368,2460 / 76 / 4,47 ± 0,43.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 2,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_142321415_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_142321415_events.svg)

### TIC 142588306 · KONSERVATIVE_HZ
**Favorit** · bisher **Eigene Prüfung**. Mehrfach nachgewiesener, tiefenkonsistenter Einbruch in mehreren Sektoren mit zentriertem Faltprofil. Weiterführende Prüfung der Quelle und möglicher Periodenaliasse sinnvoll. Im veröffentlichten Zoom liegt die Absenkung mittig und erstreckt sich über mehrere Medianintervalle.
- **Daten** · 11/11 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 129,912147 d, Epoch = 1786,80308 BTJD, Fenster = 6,90 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 41, 60, 75. Tiefe 2,64 ± 0,30 ppt, diagnostisches SNR 8,8, medianes Rauschen außerhalb des Fensters 2,47 ppt, reduziertes χ² der Tiefen 1,21. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2436,3638 / 41 / 2,12 ± 0,59; 2956,0124 / 60 / 3,09 ± 0,42; 3345,7488 / 75 / 2,20 ± 0,63.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,50, Tiefe 0,29 ppt, SNR 1,4. Bei Phase 0,50 SNR 1,4 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,8.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,50 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_142588306_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_142588306_events.svg)

### TIC 142614975 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 11/11 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 115,633879 d, Epoch = 1722,03996 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 40, 53, 75. Tiefe 0,52 ± 0,05 ppt, diagnostisches SNR 10,5, medianes Rauschen außerhalb des Fensters 0,94 ppt, reduziertes χ² der Tiefen 19,58. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2415,8432 / 40 / 0,35 ± 0,08; 2762,7449 / 53 / 0,33 ± 0,08; 3340,9143 / 75 / 1,04 ± 0,10.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe 0,15 ppt, SNR 2,9. Bei Phase 0,50 SNR -0,8 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -2,9.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,13 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2415,8432. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_142614975_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_142614975_events.svg)

### TIC 148969083 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 2/8 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 177,376232 d, Epoch = 1749,45283 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 15, 21, 22, 41, 48.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 75. Tiefe 2,93 ± 0,18 ppt, diagnostisches SNR 16,3, medianes Rauschen außerhalb des Fensters 1,46 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3345,8389 / 75 / 2,93 ± 0,18.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3345,8389 / 75 / 2,62 ± 0,35.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 0,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,14 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 10,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_148969083_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_148969083_events.svg)

### TIC 149126060 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 21/33 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 197,073238 d, Epoch = 1338,70968 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 1, 2, 3, 5, 6, 7, 8, 9, 10, 11, 12, 13. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 4, 87, 88, 89, 90, 93, 94, 95, 96, 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 37, 66. Tiefe 0,95 ± 0,13 ppt, diagnostisches SNR 7,4, medianes Rauschen außerhalb des Fensters 0,75 ppt, reduziertes χ² der Tiefen 22,88. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2127,0026 / 30 / 0,32 ± 0,18; 2324,0759 / 37 / 0,94 ± 0,23; 3112,3688 / 66 / 2,67 ± 0,30.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1535,7829 / 8 / 0,51 ± 0,14; 2127,0026 / 30 / 0,23 ± 0,13; 2324,0759 / 37 / 0,30 ± 0,15; 3112,3688 / 66 / 2,40 ± 0,49.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,25, Tiefe 0,16 ppt, SNR 1,8. Bei Phase 0,50 SNR -0,8 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: 5,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,33 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 7,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3112,3688. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149126060_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149126060_events.svg)

### TIC 149303310 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/38 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 207,424809 d, Epoch = 1437,94518 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 27, 29, 30, 31, 32, 33, 34, 35, 36, 37, 39, 61, 63, 64, 66, 67, 68, 69, 87, 88, 90, 93, 94, 95, 96, 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1645,3700 / 12 / 1,31 ± 0,56; 2060,2196 / 27 / 0,41 ± 0,11; 3927,0429 / 96 / 7,43 ± 1,39.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 4,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149303310_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149303310_events.svg)

### TIC 149303312 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, nicht aufgelöst, zusätzlicher Phaseneinbruch, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, erhöhtes Blendrisiko.
- **Daten** · 13/13 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 222,728420 d, Epoch = 2242,43142 BTJD, Fenster = 4,75 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 61, 63, 64, 66, 67, 68, 69, 87, 88, 90, 93, 94, 95, 96.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 98. Tiefe 18,38 ± 0,67 ppt, diagnostisches SNR 27,4, medianes Rauschen außerhalb des Fensters 4,03 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 4024,2588 / 98 / 18,38 ± 0,67.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 5,16 ppt, SNR 11,3. Bei Phase 0,50 SNR -5,3 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 11,21 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 24,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD 4024,2588. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: 98.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149303312_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149303312_events.svg)

### TIC 149903902 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 145,122417 d, Epoch = 1908,53942 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 18, 43, 44, 70, 71, 86, 1751.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2489,0291 / 43 / 0,22 ± 0,11; 3650,0084 / 86 / 3,23 ± 0,34.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149903902_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149903902_events.svg)

### TIC 149912916 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Favorit**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 7/7 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 180,318820 d, Epoch = 1696,21955 BTJD, Fenster = 8,64 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 14, 21, 74. Tiefe 1,72 ± 0,08 ppt, diagnostisches SNR 21,8, medianes Rauschen außerhalb des Fensters 1,44 ppt, reduziertes χ² der Tiefen 43,55. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1696,2195 / 14 / 2,92 ± 0,15; 1876,5384 / 21 / 0,97 ± 0,16; 2597,8136 / 47 / 0,48 ± 0,20; 3319,0889 / 74 / 1,78 ± 0,14.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe -0,04 ppt, SNR -0,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: -9,9.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,40 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 13,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1696,2195, 3319,0889. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149912916_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_149912916_events.svg)

### TIC 150032983 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 0 Transitfenster messbar, in den veröffentlichten Ereignismessungen 3. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 8/28 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 258,915532 d, Epoch = 1558,37132 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 2, 5, 6, 8, 9, 12, 28, 29, 32, 35, 36, 38, 39, 87, 88, 89, 90, 93, 94, 95. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1558,3713 / 9 / 0,27 ± 0,07; 2076,2024 / 28 / 0,10 ± 0,08; 3888,6111 / 95 / 0,71 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Bei Phase 0,50 SNR 0,1 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 3,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,42 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: nicht messbar. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_150032983_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_150032983_events.svg)

### TIC 150393302 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 9/42 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 314,829596 d, Epoch = 1395,96240 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 8, 9, 10, 11, 12, 13, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 87, 88, 89, 90, 93, 94, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 61. Tiefe 3,50 ± 0,23 ppt, diagnostisches SNR 15,2, medianes Rauschen außerhalb des Fensters 0,98 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2970,1104 / 61 / 3,50 ± 0,23.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2340,4512 / 38 / 0,17 ± 0,07; 2970,1104 / 61 / 0,59 ± 0,34; 3914,5992 / 96 / 0,71 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Bei Phase 0,50 SNR -1,0 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,00 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 9,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2970,1104. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_150393302_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_150393302_events.svg)

### TIC 154719289 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 0 eigenständig signifikante Ereignisse, Nachweis in 0 Sektoren, geringes diagnostisches Falt-SNR, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 3/11 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 103,980092 d, Epoch = 1900,37864 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 19, 20, 26, 40, 52, 53, 59, 60.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 0,22 ± 0,10 ppt, diagnostisches SNR 2,1, medianes Rauschen außerhalb des Fensters 0,68 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3460,0800 / 79 / 0,22 ± 0,10.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2732,2194 / 52 / 0,11 ± 0,05; 2940,1796 / 60 / 0,19 ± 0,05; 3460,0800 / 79 / 0,24 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,42 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_154719289_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_154719289_events.svg)

### TIC 154822699 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 83,649417 d, Epoch = 1744,79257 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 16.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1744,7926 / 16 / 1,09 ± 0,38.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 0,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_154822699_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_154822699_events.svg)

### TIC 154935473 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen.
- **Daten** · 5/5 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 180,874475 d, Epoch = 1781,93379 BTJD, Fenster = 7,97 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 17, 84. Tiefe 0,88 ± 0,07 ppt, diagnostisches SNR 12,1, medianes Rauschen außerhalb des Fensters 0,97 ppt, reduziertes χ² der Tiefen 15,63. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1781,9338 / 17 / 1,19 ± 0,11; 2867,1806 / 57 / 0,22 ± 0,14; 3590,6785 / 84 / 1,01 ± 0,14.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe -0,04 ppt, SNR -0,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,93 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_154935473_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_154935473_events.svg)

### TIC 157766565 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 184,643011 d, Epoch = 1831,47036 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 26, 53, 54, 74, 80, 81.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2016,1134 / 26 / 1,14 ± 0,24; 2754,6854 / 53 / -0,06 ± 0,07; 3493,2575 / 80 / 0,57 ± 0,06.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 4,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_157766565_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_157766565_events.svg)

### TIC 157769145 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/8 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 177,217862 d, Epoch = 1724,59889 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 14, 20, 21, 40, 41, 53, 60, 74.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3319,5596 / 74 / 2,30 ± 0,80.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_157769145_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_157769145_events.svg)

### TIC 159239198 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 0 eigenständig signifikante Ereignisse, Nachweis in 0 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 18/18 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 74,631699 d, Epoch = 1717,93540 BTJD, Fenster = 8,11 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 0,89 ± 0,26 ppt, diagnostisches SNR 3,4, medianes Rauschen außerhalb des Fensters 2,25 ppt, reduziertes χ² der Tiefen 0,50. 3 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1867,1988 / 20 / 1,37 ± 0,53; 2016,4622 / 26 / 1,00 ± 0,54; 2613,5158 / 48 / 0,66 ± 0,49; 2762,7792 / 53 / 0,53 ± 0,57.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 0,34 ppt, SNR 1,0. Bei Phase 0,50 SNR 0,1 (5 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,63 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 5. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- **Grenze** · Kein eigenständig signifikanter Transit in den abgedeckten Fenstern. Die Diagnose gilt bei der im Ereignisprotokoll angegebenen Empfindlichkeit.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_159239198_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_159239198_events.svg)

### TIC 159508433 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 0 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/22 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 214,141514 d, Epoch = 1826,73912 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 18, 19, 21, 25, 26, 40, 41, 47, 48, 52, 53, 55, 59, 60, 73, 74, 75, 79, 82, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1826,7391 / 19 / 0,53 ± 0,31; 3325,7297 / 74 / 1,33 ± 0,49; 3539,8712 / 82 / 0,81 ± 0,31.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_159508433_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_159508433_events.svg)

### TIC 159511230 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/26 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 204,657089 d, Epoch = 1801,19838 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 14, 15, 18, 19, 20, 21, 22, 25, 26, 41, 47, 48, 52, 53, 55, 59, 60, 73, 74, 75, 78, 79, 80, 81, 82, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2005,8555 / 25 / 0,79 ± 0,33; 2619,8267 / 48 / 0,20 ± 0,19; 3438,4551 / 78 / 2,52 ± 0,71; 3643,1122 / 86 / 11,88 ± 3,37.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,35 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_159511230_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_159511230_events.svg)

### TIC 160120337 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/14 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 137,734022 d, Epoch = 1810,91139 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 14, 19, 20, 21, 25, 26, 40, 41, 47, 52, 53, 59, 73, 74.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2912,7836 / 59 / 0,79 ± 0,24; 3325,9856 / 74 / 2,04 ± 0,93.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160120337_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160120337_events.svg)

### TIC 160160793 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 14/17 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 139,286808 d, Epoch = 1689,88148 BTJD, Fenster = 8,11 h. Fehlende Sektoren (Abruf): 19, 20, 21.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 60, 86. Tiefe 1,21 ± 0,14 ppt, diagnostisches SNR 8,5, medianes Rauschen außerhalb des Fensters 1,83 ppt, reduziertes χ² der Tiefen 9,15. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1689,8815 / 14 / 0,49 ± 0,23; 2943,4628 / 60 / 1,39 ± 0,21; 3639,8968 / 86 / 2,12 ± 0,32.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1689,8815 / 14 / 0,25 ± 0,16; 2943,4628 / 60 / 0,68 ± 0,16; 3639,8968 / 86 / 0,96 ± 0,41.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe 0,26 ppt, SNR 2,2. Bei Phase 0,50 SNR 0,9 (2 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,30 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2943,4628. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160160793_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160160793_events.svg)

### TIC 160395623 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/23 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 167,275494 d, Epoch = 1786,32283 BTJD, Fenster = 8,61 h. Fehlende Sektoren (Abruf): 14, 15, 16, 19, 20, 21, 22, 26, 40, 41, 47, 48, 49, 53, 56, 60, 73, 74, 75, 76, 79, 80, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2957,2513 / 60 / 0,79 ± 0,25; 3291,8023 / 73 / 1,40 ± 0,38; 3459,0778 / 79 / 1,40 ± 0,26.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 2,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160395623_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160395623_events.svg)

### TIC 160438364 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 0 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/23 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 263,617680 d, Epoch = 1707,36379 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 19, 20, 21, 22, 25, 26, 40, 41, 47, 48, 49, 52, 53, 59, 60, 73, 74, 75, 76, 79, 82. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1707,3638 / 14 / 0,18 ± 0,07; 2761,8345 / 53 / 0,19 ± 0,08; 3552,6876 / 82 / 0,22 ± 0,07.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160438364_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160438364_events.svg)

### TIC 160439174 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 134,347267 d, Epoch = 1820,12466 BTJD, Fenster = 4,17 h. Fehlende Sektoren (Abruf): 16, 48.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2626,2083 / 48 / 1,62 ± 0,54.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 2,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160439174_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160439174_events.svg)

### TIC 160491400 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/33 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 193,093191 d, Epoch = 1744,40442 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 19, 20, 22, 23, 25, 26, 40, 47, 48, 49, 50, 52, 53, 54, 55, 56, 59, 60, 73, 74, 75, 76, 77, 79, 80, 81, 82, 83, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1744,4044 / 16 / 2,72 ± 1,25; 1937,4976 / 23 / 1,40 ± 0,31; 3482,2431 / 80 / 2,86 ± 0,42.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 7,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160491400_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160491400_events.svg)

### TIC 160600404 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „keine klare zentrale Absenkung gegenüber beiden Basislinien“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/26 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 156,956723 d, Epoch = 1707,32476 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 14, 15, 18, 19, 20, 21, 22, 25, 26, 40, 41, 48, 49, 52, 53, 55, 59, 60, 73, 75, 76, 79, 80, 81, 82, 86.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1707,3248 / 14 / 1,82 ± 0,55; 1864,2815 / 20 / 1,63 ± 2,15; 2021,2382 / 26 / 0,79 ± 0,43; 2649,0651 / 49 / 2,02 ± 1,12; 2806,0218 / 55 / 1,08 ± 1,01.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 6,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160600404_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_160600404_events.svg)

### TIC 163259581 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 108,086148 d, Epoch = 1660,65698 BTJD, Fenster = 8,11 h. Fehlende Sektoren (Abruf): 10, 37.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2309,1739 / 37 / 1,02 ± 0,23.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 0,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_163259581_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_163259581_events.svg)

### TIC 164364307 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/10 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 133,375228 d, Epoch = 1999,00032 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 25, 26, 40, 51, 52, 53, 74, 78, 79, 80.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1999,0003 / 25 / 0,40 ± 0,14; 2399,1260 / 40 / -0,05 ± 0,09; 3332,7526 / 74 / 1,28 ± 0,35; 3466,1278 / 79 / 2,27 ± 0,72.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_164364307_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_164364307_events.svg)

### TIC 165602000 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 113,653895 d, Epoch = 1725,55608 BTJD, Fenster = 7,97 h. Fehlende Sektoren (Abruf): 15, 55, 56, 75, 76, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1725,5561 / 15 / 0,37 ± 0,10; 3544,0184 / 82 / 0,14 ± 0,05.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_165602000_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_165602000_events.svg)

### TIC 165602023 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 68,700964 d, Epoch = 1725,29394 BTJD, Fenster = 8,29 h. Fehlende Sektoren (Abruf): 15, 55, 56, 75, 76, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1725,2939 / 15 / 1,45 ± 0,59; 3580,2200 / 83 / -0,00 ± 0,03.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_165602023_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_165602023_events.svg)

### TIC 166012365 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 10/10 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 121,872941 d, Epoch = 1761,45708 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 16, 21, 75. Tiefe 1,54 ± 0,10 ppt, diagnostisches SNR 15,3, medianes Rauschen außerhalb des Fensters 2,46 ppt, reduziertes χ² der Tiefen 21,60. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1761,4571 / 16 / 1,31 ± 0,20; 1883,3300 / 21 / 1,65 ± 0,20; 2614,5677 / 48 / 0,51 ± 0,20; 3345,8053 / 75 / 2,76 ± 0,20.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 1,40 ppt, SNR 9,7. Bei Phase 0,50 SNR 0,9 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,3.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,98 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1761,4571, 1883,3300. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_166012365_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_166012365_events.svg)

### TIC 167756732 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 113,486451 d, Epoch = 1518,82829 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 5, 6, 32, 33.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2199,7470 / 32 / 2,73 ± 0,74.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 3,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_167756732_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_167756732_events.svg)

### TIC 170105959 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 3/3 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 54,961859 d, Epoch = 1491,99838 BTJD, Fenster = 8,11 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 87, 88.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 7, 33. Tiefe 1,45 ± 0,10 ppt, diagnostisches SNR 14,0, medianes Rauschen außerhalb des Fensters 0,97 ppt, reduziertes χ² der Tiefen 0,98. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1491,9984 / 7 / 1,51 ± 0,12; 2206,5026 / 33 / 1,27 ± 0,21.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 0,30 ppt, SNR 4,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,85 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 10,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1491,9984. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_170105959_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_170105959_events.svg)

### TIC 176870369 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 7 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 175,188260 d, Epoch = 1397,76386 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 28, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 61, 62, 63, 64, 65, 66, 67, 68, 69, 87, 88, 90, 93, 94, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/7 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1397,7639 / 3 / 0,25 ± 0,19; 1572,9521 / 10 / 1,51 ± 0,65; 2273,7052 / 35 / 0,10 ± 0,10; 2974,4582 / 61 / 1,15 ± 0,21; 3149,6465 / 67 / 0,06 ± 0,19; 3675,2112 / 87 / 0,26 ± 0,15; 3850,3995 / 93 / 1,40 ± 0,55.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,35 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_176870369_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_176870369_events.svg)

### TIC 177286445 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 173,658730 d, Epoch = 1454,63549 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 5, 32.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1454,6355 / 5 / 1,23 ± 0,51.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 0,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_177286445_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_177286445_events.svg)

### TIC 179324612 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 78,399894 d, Epoch = 1654,89739 BTJD, Fenster = 1,99 h. Fehlende Sektoren (Abruf): 11, 38, 64.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_179324612_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_179324612_events.svg)

### TIC 191402176 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 244,976594 d, Epoch = 1538,05863 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 8, 9, 35, 62.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1538,0586 / 8 / -0,01 ± 0,14; 2272,9884 / 35 / 0,05 ± 0,10; 3007,9182 / 62 / 0,42 ± 0,11.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR -0,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_191402176_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_191402176_events.svg)

### TIC 198161957 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „keine klare zentrale Absenkung gegenüber beiden Basislinien“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 169,964136 d, Epoch = 1787,25901 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 84, 85, 86. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 16.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2807,0438 / 55 / -0,07 ± 0,12; 3316,9362 / 74 / 0,24 ± 0,08; 3486,9004 / 80 / 0,50 ± 0,12; 3656,8645 / 86 / 0,17 ± 0,08.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 1,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198161957_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198161957_events.svg)

### TIC 198183714 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, kein symmetrisch zentrierter Einbruch nach dem Profiltest, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 15/41 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 264,808785 d, Epoch = 1802,11690 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 47, 48, 49, 50, 51, 52, 53, 54, 55, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 57. Tiefe 0,43 ± 0,10 ppt, diagnostisches SNR 4,2, medianes Rauschen außerhalb des Fensters 1,49 ppt, reduziertes χ² der Tiefen 1,11. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2861,3520 / 57 / 0,53 ± 0,14; 3390,9696 / 76 / 0,31 ± 0,15.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2596,5433 / 47 / 0,32 ± 0,12; 2861,3520 / 57 / 0,24 ± 0,11; 3390,9696 / 76 / 0,44 ± 0,22; 3655,7784 / 86 / 0,68 ± 0,17.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 0,11 ppt, SNR 1,0. Bei Phase 0,50 SNR -1,5 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,25 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2861,3520. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198183714_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198183714_events.svg)

### TIC 198204954 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 0 eigenständig signifikante Ereignisse, Nachweis in 0 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 43/43 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 268,836439 d, Epoch = 1691,81297 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 1,14 ± 0,26 ppt, diagnostisches SNR 4,5, medianes Rauschen außerhalb des Fensters 2,41 ppt, reduziertes χ² der Tiefen 0,56. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1691,8130 / 14 / 0,98 ± 0,51; 1960,6494 / 24 / 1,56 ± 0,60; 2767,1587 / 53 / 0,72 ± 0,48; 3573,6680 / 83 / 1,43 ± 0,48.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe 0,44 ppt, SNR 1,6. Bei Phase 0,50 SNR 0,8 (4 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,71 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- **Grenze** · Kein eigenständig signifikanter Transit in den abgedeckten Fenstern. Die Diagnose gilt bei der im Ereignisprotokoll angegebenen Empfindlichkeit.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198204954_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198204954_events.svg)

### TIC 198389292 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/29 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 332,771337 d, Epoch = 1795,48878 BTJD, Fenster = 8,54 h. Fehlende Sektoren (Abruf): 17, 20, 23, 24, 25, 26, 40, 47, 50, 51, 52, 53, 54, 56, 57, 58, 59, 60, 73, 74, 77, 78, 79, 80, 81, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2793,8028 / 54 / 11,83 ± 2,82.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 3,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198389292_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198389292_events.svg)

### TIC 198389335 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 13/29 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 164,436919 d, Epoch = 1869,46436 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 17, 20, 23, 24, 25, 26, 40, 47, 50, 51, 52, 53, 54, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 57, 81. Tiefe 0,40 ± 0,04 ppt, diagnostisches SNR 10,1, medianes Rauschen außerhalb des Fensters 0,57 ppt, reduziertes χ² der Tiefen 25,51. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2856,0859 / 57 / 0,20 ± 0,05; 3513,8336 / 81 / 0,60 ± 0,06.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2033,9013 / 26 / 0,27 ± 0,09; 2856,0859 / 57 / 0,10 ± 0,04; 3513,8336 / 81 / 0,24 ± 0,05.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,65, Tiefe 0,03 ppt, SNR 0,6. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,09 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -1,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3513,8336. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198389335_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198389335_events.svg)

### TIC 198538981 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/29 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 228,286932 d, Epoch = 1791,59301 BTJD, Fenster = 8,29 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 21, 22, 23, 24, 41, 47, 48, 49, 50, 51, 54, 55, 56, 57, 74, 75, 76, 77, 78, 81, 82, 83, 84, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,5930 / 18 / 0,89 ± 0,15; 3389,6015 / 76 / 1,04 ± 0,15; 3617,8885 / 85 / 0,29 ± 0,10.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 1,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198538981_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_198538981_events.svg)

### TIC 199615266 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 17/17 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 191,659187 d, Epoch = 1739,04696 BTJD, Fenster = 8,64 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 23, 86. Tiefe 1,19 ± 0,15 ppt, diagnostisches SNR 7,8, medianes Rauschen außerhalb des Fensters 2,48 ppt, reduziertes χ² der Tiefen 1,65. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1930,7061 / 23 / 1,29 ± 0,24; 3463,9796 / 79 / 0,78 ± 0,28; 3655,6388 / 86 / 1,47 ± 0,28.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,55, Tiefe 0,41 ppt, SNR 2,7. Bei Phase 0,50 SNR -0,4 (4 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,34 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_199615266_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_199615266_events.svg)

### TIC 199660855 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, abweichende SAP-Tiefe.
- **Daten** · 43/43 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 132,200803 d, Epoch = 1788,49891 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 6 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 22, 81. Tiefe 2,34 ± 0,35 ppt, diagnostisches SNR 6,7, medianes Rauschen außerhalb des Fensters 1,62 ppt, reduziertes χ² der Tiefen 3,31. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1920,6997 / 22 / 3,37 ± 0,70; 2581,7037 / 47 / 0,23 ± 0,78; 2713,9045 / 51 / 0,85 ± 1,31; 2846,1053 / 56 / 1,65 ± 1,06; 3374,9085 / 76 / 2,22 ± 0,90; 3507,1093 / 81 / 4,08 ± 0,76.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,60, Tiefe 0,78 ppt, SNR 2,2. Bei Phase 0,50 SNR -2,4 (6 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 3,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,76 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 5. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_199660855_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_199660855_events.svg)

### TIC 200781247 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 92,657752 d, Epoch = 1474,26665 BTJD, Fenster = 7,20 h. Fehlende Sektoren (Abruf): 30.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2122,8709 / 30 / 1,21 ± 0,66.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 0,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_200781247_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_200781247_events.svg)

### TIC 204614039 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 108,037678 d, Epoch = 1502,50543 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 4, 31, 108. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2150,7315 / 31 / 0,16 ± 0,05; 4311,4851 / 108 / 0,11 ± 0,07.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_204614039_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_204614039_events.svg)

### TIC 206558169 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 243,782492 d, Epoch = 1472,37761 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 1, 2, 28, 29, 68, 69. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 95, 96, 103, 104.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3178,8551 / 68 / 1,01 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 0,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_206558169_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_206558169_events.svg)

### TIC 207396766 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, zusätzlicher Phaseneinbruch, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 12/18 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 190,206395 d, Epoch = 1720,86750 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 15, 16, 22, 23, 24, 25.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 50, 85. Tiefe 3,64 ± 0,15 ppt, diagnostisches SNR 24,3, medianes Rauschen außerhalb des Fensters 1,38 ppt, reduziertes χ² der Tiefen 19,44. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2671,8995 / 50 / 6,08 ± 0,57; 3622,9315 / 85 / 3,46 ± 0,16.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1720,8675 / 15 / 3,05 ± 0,89; 1911,0739 / 22 / 0,15 ± 0,15; 2671,8995 / 50 / 1,20 ± 0,45; 3622,9315 / 85 / 1,91 ± 0,27.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,15, Tiefe 3,41 ppt, SNR 11,5. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: 4,4.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 3,82 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 16,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3622,9315. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_207396766_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_207396766_events.svg)

### TIC 207439025 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 19/19 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 194,824412 d, Epoch = 1721,37170 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 15, 79. Tiefe 1,88 ± 0,30 ppt, diagnostisches SNR 6,2, medianes Rauschen außerhalb des Fensters 1,68 ppt, reduziertes χ² der Tiefen 2,21. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1721,3717 / 15 / 2,53 ± 0,50; 1916,1961 / 22 / 1,05 ± 0,51; 3474,7914 / 79 / 2,07 ± 0,56.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,35, Tiefe 0,65 ppt, SNR 1,8. Bei Phase 0,50 SNR 0,3 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,83 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_207439025_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_207439025_events.svg)

### TIC 219079744 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, kein symmetrisch zentrierter Einbruch nach dem Profiltest, zusätzlicher Phaseneinbruch, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 4/8 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 67,452679 d, Epoch = 1956,57734 BTJD, Fenster = 8,11 h. Fehlende Sektoren (Abruf): 24, 26, 51, 52.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 53, 78. Tiefe 0,75 ± 0,08 ppt, diagnostisches SNR 9,0, medianes Rauschen außerhalb des Fensters 0,73 ppt, reduziertes χ² der Tiefen 0,01. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2766,0095 / 53 / 0,76 ± 0,15; 3440,5363 / 78 / 0,75 ± 0,10.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1956,5773 / 24 / 0,59 ± 0,13; 2024,0300 / 26 / 0,13 ± 0,11; 2698,5568 / 51 / -0,04 ± 0,13; 2766,0095 / 53 / 0,13 ± 0,11; 3440,5363 / 78 / 0,53 ± 0,13.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 0,48 ppt, SNR 6,3. Bei Phase 0,50 SNR -4,8 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,42 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219079744_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219079744_events.svg)

### TIC 219421457 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 85,078465 d, Epoch = 1464,33691 BTJD, Fenster = 8,44 h. Fehlende Sektoren (Abruf): 4, 5, 6, 31, 32, 33.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2144,9646 / 31 / 0,69 ± 0,12.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219421457_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219421457_events.svg)

### TIC 219760573 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 39/39 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 169,828043 d, Epoch = 1775,08296 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 23, 54, 86. Tiefe 0,95 ± 0,13 ppt, diagnostisches SNR 7,2, medianes Rauschen außerhalb des Fensters 2,27 ppt, reduziertes χ² der Tiefen 3,95. 3 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1944,9110 / 23 / 1,15 ± 0,23; 2794,0512 / 54 / 1,62 ± 0,31; 3473,3634 / 79 / 0,24 ± 0,29; 3643,1914 / 86 / 0,80 ± 0,24.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,25, Tiefe 0,23 ppt, SNR 2,1. Bei Phase 0,50 SNR -0,1 (5 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,4.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,26 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 6. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3643,1914. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219760573_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219760573_events.svg)

### TIC 219775509 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, kein symmetrisch zentrierter Einbruch nach dem Profiltest, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 20/40 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 163,235502 d, Epoch = 1708,91813 BTJD, Fenster = 7,17 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 56, 57, 58, 59, 60, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 75. Tiefe 0,90 ± 0,13 ppt, diagnostisches SNR 6,8, medianes Rauschen außerhalb des Fensters 1,09 ppt, reduziertes χ² der Tiefen 66,50. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2688,3311 / 50 / 0,23 ± 0,16; 3341,2731 / 75 / 2,64 ± 0,25.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1708,9181 / 14 / 0,50 ± 0,12; 2688,3311 / 50 / 0,26 ± 0,12; 3341,2731 / 75 / 1,69 ± 0,31.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,28 ppt, SNR 2,8. Bei Phase 0,50 SNR -1,0 (2 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 0,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,20 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219775509_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219775509_events.svg)

### TIC 219794282 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 271,829826 d, Epoch = 1694,81974 BTJD, Fenster = 6,18 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 26, 40, 41, 47, 48, 49, 50, 51, 53, 54, 55, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1694,8197 / 14 / 0,57 ± 0,22; 1966,6496 / 24 / 0,77 ± 0,23; 3325,7987 / 74 / 1,22 ± 0,22; 3597,6285 / 84 / 4,25 ± 1,00.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219794282_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219794282_events.svg)

### TIC 219815508 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/33 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 192,241726 d, Epoch = 1790,08577 BTJD, Fenster = 8,62 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 20, 21, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 57, 59, 60, 73, 74, 75, 80, 81, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2751,2944 / 53 / 0,73 ± 0,33; 2943,5361 / 60 / 1,73 ± 0,27; 3520,2613 / 81 / 3,71 ± 0,54.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219815508_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219815508_events.svg)

### TIC 219857101 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Zweifel**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 39/39 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 284,784027 d, Epoch = 1941,01261 BTJD, Fenster = 4,94 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 54. Tiefe 10,95 ± 3,50 ppt, diagnostisches SNR 3,1, medianes Rauschen außerhalb des Fensters 4,24 ppt, reduziertes χ² der Tiefen nicht messbar. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2795,3647 / 54 / 10,95 ± 3,50.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,50, Tiefe 0,48 ppt, SNR 1,9. Bei Phase 0,50 SNR 1,9 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,37 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219857101_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219857101_events.svg)

### TIC 219868113 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/39 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 283,718997 d, Epoch = 1927,10879 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 40, 47, 48, 49, 50, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2778,2658 / 54 / 0,29 ± 0,19; 3345,7038 / 75 / 0,35 ± 0,14; 3629,4228 / 85 / 0,78 ± 0,23.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219868113_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_219868113_events.svg)

### TIC 220415088 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 41/41 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 349,341616 d, Epoch = 1372,62560 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 28. Tiefe 6,80 ± 1,65 ppt, diagnostisches SNR 4,1, medianes Rauschen außerhalb des Fensters 3,14 ppt, reduziertes χ² der Tiefen 0,13. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1372,6256 / 2 / 4,29 ± 13,28; 2071,3088 / 28 / 7,61 ± 2,30; 3119,3337 / 66 / 6,01 ± 2,40.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,35, Tiefe 2,16 ppt, SNR 1,8. Bei Phase 0,50 SNR -0,4 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,25 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_220415088_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_220415088_events.svg)

### TIC 224309126 · OPT_HZ_INNEN
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 8/8 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 136,286442 d, Epoch = 1762,15559 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 51, 77. Tiefe 0,72 ± 0,05 ppt, diagnostisches SNR 14,5, medianes Rauschen außerhalb des Fensters 0,75 ppt, reduziertes χ² der Tiefen 0,03. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2716,1607 / 51 / 0,72 ± 0,06; 3397,5929 / 77 / 0,71 ± 0,08.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,28 ppt, SNR 6,1. Bei Phase 0,50 SNR -1,1 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,33 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2716,1607, 3397,5929. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_224309126_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_224309126_events.svg)

### TIC 224604816 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 41/41 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 296,447249 d, Epoch = 1906,19349 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 22. Tiefe 2,72 ± 0,49 ppt, diagnostisches SNR 5,5, medianes Rauschen außerhalb des Fensters 1,56 ppt, reduziertes χ² der Tiefen 0,38. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1906,1935 / 22 / 3,00 ± 0,66; 2795,5352 / 54 / 2,07 ± 0,88; 3388,4297 / 76 / 3,02 ± 1,28.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 0,93 ppt, SNR 2,0. Bei Phase 0,50 SNR -1,6 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,47 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_224604816_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_224604816_events.svg)

### TIC 224608227 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/43 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 165,779476 d, Epoch = 1750,27907 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1916,0585 / 22 / 1,95 ± 0,21; 2413,3970 / 40 / 0,02 ± 0,15; 2744,9559 / 53 / 0,70 ± 0,40; 3573,8533 / 83 / 0,92 ± 0,21.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 1,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_224608227_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_224608227_events.svg)

### TIC 229406743 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 0 Transitfenster messbar, in den veröffentlichten Ereignismessungen 3. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 2/26 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 260,893921 d, Epoch = 1706,24881 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1706,2488 / 14 / 2,24 ± 1,16; 1967,1427 / 24 / 1,16 ± 0,54; 2749,8245 / 53 / 2,88 ± 0,64.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 2,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,97 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: nicht messbar. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229406743_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229406743_events.svg)

### TIC 229585132 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/42 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 180,867092 d, Epoch = 1760,51404 BTJD, Fenster = 7,97 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1760,5140 / 16 / 0,71 ± 0,45; 2845,7166 / 56 / 2,04 ± 0,46; 3388,3179 / 76 / 2,10 ± 0,51; 3569,1850 / 83 / 0,25 ± 0,09.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 2,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229585132_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229585132_events.svg)

### TIC 229608594 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Hintergrund- oder Zentroidbefund.
- **Daten** · 40/40 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 146,576510 d, Epoch = 1813,47043 BTJD, Fenster = 6,24 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 24, 56, 83. Tiefe 1,66 ± 0,16 ppt, diagnostisches SNR 10,6, medianes Rauschen außerhalb des Fensters 1,91 ppt, reduziertes χ² der Tiefen 2,19. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1960,0469 / 24 / 2,12 ± 0,28; 2839,5060 / 56 / 1,60 ± 0,27; 3572,3886 / 83 / 1,32 ± 0,26.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,22 ppt, SNR 1,7. Bei Phase 0,50 SNR 1,2 (9 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,59 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3572,3886. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229608594_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229608594_events.svg)

### TIC 229647419 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 37/37 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 252,725221 d, Epoch = 1886,53576 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 56, 60, 73, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 21, 58, 86. Tiefe 1,81 ± 0,22 ppt, diagnostisches SNR 8,2, medianes Rauschen außerhalb des Fensters 2,67 ppt, reduziertes χ² der Tiefen 19,20. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1886,5358 / 21 / 1,40 ± 0,41; 2644,7114 / 49 / 0,10 ± 0,39; 2897,4366 / 58 / 5,56 ± 0,65; 3655,6123 / 86 / 2,64 ± 0,41.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 0,30 ppt, SNR 1,3. Bei Phase 0,50 SNR -0,0 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -2,9.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,37 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2897,4366, 3655,6123. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229647419_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229647419_events.svg)

### TIC 229650995 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/42 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 234,013174 d, Epoch = 1855,04449 BTJD, Fenster = 7,97 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2791,0972 / 54 / 0,65 ± 0,82; 3493,1367 / 80 / 20,14 ± 2,50.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 3,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229650995_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229650995_events.svg)

### TIC 229669447 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 185,012882 d, Epoch = 1695,61109 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 15.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1695,6111 / 14 / 6,01 ± 1,80.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229669447_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229669447_events.svg)

### TIC 229674413 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/37 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 244,742918 d, Epoch = 1902,46936 BTJD, Fenster = 7,86 h. Fehlende Sektoren (Abruf): 14, 15, 16, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 55, 56, 58, 59, 60, 73, 74, 75, 77, 78, 79, 80, 82, 83, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1902,4694 / 22 / 0,96 ± 0,48; 2391,9552 / 40 / 0,21 ± 0,28; 3615,6698 / 85 / 0,78 ± 0,24.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229674413_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229674413_events.svg)

### TIC 229705174 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, abweichende SAP-Tiefe.
- **Daten** · 38/38 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 191,603864 d, Epoch = 1714,16796 BTJD, Fenster = 8,76 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 21.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 50, 85. Tiefe 4,43 ± 0,72 ppt, diagnostisches SNR 6,1, medianes Rauschen außerhalb des Fensters 2,25 ppt, reduziertes χ² der Tiefen 0,55. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1714,1680 / 15 / 3,46 ± 1,82; 1905,7718 / 22 / 3,59 ± 1,41; 2672,1873 / 50 / 4,41 ± 1,27; 3630,2066 / 85 / 5,85 ± 1,40.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,25, Tiefe 3,83 ppt, SNR 2,1. Bei Phase 0,50 SNR -0,1 (5 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 5,48 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229705174_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229705174_events.svg)

### TIC 229707225 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 0 Transitfenster messbar, in den veröffentlichten Ereignismessungen 3. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 16/40 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 323,762660 d, Epoch = 1684,43246 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 22, 23, 25, 26, 40, 41, 47, 48, 49, 50, 52, 53, 54, 55, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1684,4325 / 14 / 0,07 ± 0,18; 2008,1951 / 25 / 0,68 ± 0,30; 3627,0084 / 85 / 1,07 ± 0,12.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,30 ppt, SNR 3,7. Bei Phase 0,50 SNR 3,8 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,43 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: nicht messbar. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229707225_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229707225_events.svg)

### TIC 229775402 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund.
- **Daten** · 40/40 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 140,603653 d, Epoch = 1799,28780 BTJD, Fenster = 8,11 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 23, 75, 85. Tiefe 1,05 ± 0,16 ppt, diagnostisches SNR 6,5, medianes Rauschen außerhalb des Fensters 2,25 ppt, reduziertes χ² der Tiefen 1,08. 4 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1939,8915 / 23 / 0,80 ± 0,26; 3345,9280 / 75 / 1,06 ± 0,29; 3627,1353 / 85 / 1,39 ± 0,30.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 0,12 ppt, SNR 1,1. Bei Phase 0,50 SNR -1,4 (4 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,30 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 6. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3345,9280. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229775402_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229775402_events.svg)

### TIC 229788204 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Zweifel**. Der veröffentlichte Zoom zeigt einen ausgeprägten V-förmigen Einbruch und in der Mitte eine deutlich flachere Punktgruppe. In den unabhängig gemessenen Ereignissen liegt die mittlere Tiefe bei 51,43 ppt und die Gerade–Ungerade-Differenz bei rund 4,2 σ. Zusammen mit den Zentroid- oder Hintergrundbefunden ist ein Bedeckungsdoppelstern oder ein Fremdsignal plausibel.
- **Daten** · 40/40 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 93,834527 d, Epoch = 1733,85814 BTJD, Fenster = 3,37 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: spitz oder schmal, Form mehrdeutig.
- **Einzelereignisse und Rauschen** · 6 verwertbare Fenster, 6 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 15, 22, 26, 53, 57, 74. Tiefe 51,43 ± 0,19 ppt, diagnostisches SNR 267,4, medianes Rauschen außerhalb des Fensters 3,21 ppt, reduziertes χ² der Tiefen 10,12. 5 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1733,8581 / 15 / 52,45 ± 0,47; 1921,5272 / 22 / 53,09 ± 0,45; 2015,3617 / 26 / 49,95 ± 0,45; 2766,0379 / 53 / 52,21 ± 0,46; 2859,8725 / 57 / 51,07 ± 0,45; 3329,0451 / 74 / 48,98 ± 0,57.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,21 ppt, SNR 1,3. Bei Phase 0,50 SNR -0,7 (11 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -4,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,43 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 6. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1733,8581, 2766,0379, 3329,0451. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229788204_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229788204_events.svg)

### TIC 229902009 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Beobachten**. In den abrufbaren Originalen sind 0 Transitfenster messbar, in den veröffentlichten Ereignismessungen 1. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 2/3 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 94,026214 d, Epoch = 2699,46909 BTJD, Fenster = 4,13 h. Fehlende Sektoren (Abruf): 51.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2699,4691 / 51 / 0,79 ± 0,11.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,18 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: nicht messbar. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229902009_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229902009_events.svg)

### TIC 229942262 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 178,348565 d, Epoch = 1689,38000 BTJD, Fenster = 7,97 h. Fehlende Sektoren (Abruf): 14, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1689,3800 / 14 / 1,90 ± 0,40; 1867,7286 / 20 / 1,78 ± 0,74; 2402,7743 / 40 / 0,95 ± 0,57; 3294,5171 / 73 / 1,16 ± 0,22; 3472,8656 / 79 / 1,75 ± 0,25.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 5,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229942262_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229942262_events.svg)

### TIC 229968101 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 93,871713 d, Epoch = 1755,46098 BTJD, Fenster = 4,48 h. Fehlende Sektoren (Abruf): 16.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1755,4610 / 16 / 0,81 ± 0,44.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 0,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229968101_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_229968101_events.svg)

### TIC 230064215 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, erhöhtes Blendrisiko, unvollständiger FITS-Abruf.
- **Daten** · 14/20 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 329,788851 d, Epoch = 1871,48815 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 21, 22, 23.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 57, 81. Tiefe 6,54 ± 0,40 ppt, diagnostisches SNR 16,5, medianes Rauschen außerhalb des Fensters 3,92 ppt, reduziertes χ² der Tiefen 21,14. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2860,8547 / 57 / 5,31 ± 0,48; 3520,4324 / 81 / 9,24 ± 0,71.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1871,4882 / 21 / 0,78 ± 0,34; 2860,8547 / 57 / 3,42 ± 1,10; 3520,4324 / 81 / 4,71 ± 0,90.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,25, Tiefe 0,91 ppt, SNR 4,6. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 3,16 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 11,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2860,8547. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: 57, 81.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230064215_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230064215_events.svg)

### TIC 230073581 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „keine klare zentrale Absenkung gegenüber beiden Basislinien“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 14 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/42 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 65,056919 d, Epoch = 1683,70348 BTJD, Fenster = 4,68 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/14 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1683,7035 / 14 / 0,16 ± 0,05; 1878,8742 / 21 / -0,01 ± 0,04; 2008,9881 / 25 / 0,02 ± 0,07; 2399,3296 / 40 / 0,01 ± 0,03; 2659,5573 / 49 / 0,08 ± 0,06; 2724,6142 / 52 / -0,34 ± 0,09; 2789,6711 / 54 / -0,02 ± 0,08; 2854,7280 / 57 / 0,00 ± 0,04; 2919,7849 / 59 / -0,01 ± 0,06; 3310,1265 / 73 / -0,02 ± 0,03; 3375,1834 / 76 / 0,22 ± 0,05; 3440,2403 / 78 / -0,04 ± 0,08; 3570,3541 / 83 / -0,06 ± 0,04; 3635,4110 / 85 / 0,11 ± 0,04.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 2,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230073581_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230073581_events.svg)

### TIC 230083084 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 24/39 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 261,670610 d, Epoch = 1791,78446 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 84, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 56, 75. Tiefe 0,94 ± 0,06 ppt, diagnostisches SNR 16,6, medianes Rauschen außerhalb des Fensters 0,72 ppt, reduziertes χ² der Tiefen 49,96. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2838,4669 / 56 / 1,40 ± 0,09; 3361,8081 / 75 / 0,60 ± 0,07.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,7845 / 18 / 0,43 ± 0,15; 2838,4669 / 56 / 1,24 ± 0,14; 3361,8081 / 75 / 0,21 ± 0,13.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,30, Tiefe 0,15 ppt, SNR 2,9. Bei Phase 0,50 SNR -1,7 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,15 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3361,8081. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230083084_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230083084_events.svg)

### TIC 230089758 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 39/39 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 217,738906 d, Epoch = 1792,10877 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 57, 82. Tiefe 1,04 ± 0,10 ppt, diagnostisches SNR 10,8, medianes Rauschen außerhalb des Fensters 1,91 ppt, reduziertes χ² der Tiefen 17,16. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1792,1088 / 18 / 0,38 ± 0,16; 2880,8033 / 57 / 1,06 ± 0,16; 3534,0200 / 82 / 1,81 ± 0,18.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,27 ppt, SNR 3,6. Bei Phase 0,50 SNR -1,7 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,41 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2880,8033, 3534,0200. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230089758_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230089758_events.svg)

### TIC 230113062 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, abweichende SAP-Tiefe.
- **Daten** · 41/41 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 202,775587 d, Epoch = 1695,48474 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 51, 74, 81. Tiefe 1,70 ± 0,15 ppt, diagnostisches SNR 11,6, medianes Rauschen außerhalb des Fensters 2,55 ppt, reduziertes χ² der Tiefen 11,65. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1695,4847 / 14 / 0,65 ± 0,28; 2709,3627 / 51 / 1,19 ± 0,32; 3317,6894 / 74 / 2,02 ± 0,28; 3520,4650 / 81 / 2,91 ± 0,29.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,55, Tiefe 0,19 ppt, SNR 1,6. Bei Phase 0,50 SNR 0,4 (4 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 2,7.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,35 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 7,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230113062_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230113062_events.svg)

### TIC 230132258 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Beobachten**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/39 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 253,046437 d, Epoch = 1812,48511 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 17, 18, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1812,4851 / 18 / 0,83 ± 0,11; 3330,7637 / 74 / 0,11 ± 0,30; 3583,8102 / 83 / 1,83 ± 0,28.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230132258_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_230132258_events.svg)

### TIC 231737088 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/10 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 154,324435 d, Epoch = 1422,13552 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 4, 5, 6, 7, 27, 31, 33, 37, 64, 67. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 87, 94, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1422,1355 / 4 / 0,89 ± 0,26; 2039,4333 / 27 / 0,32 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,35 mit SNR 1,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_231737088_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_231737088_events.svg)

### TIC 231796489 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/31 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 192,374305 d, Epoch = 1523,88464 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 2, 3, 4, 5, 6, 7, 8, 9, 10, 12, 13, 27, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 61, 62, 63, 65, 66, 67, 68, 69.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1523,8846 / 8 / 0,80 ± 0,20.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 1,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_231796489_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_231796489_events.svg)

### TIC 231810586 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/25 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 275,844654 d, Epoch = 1326,63807 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 3, 4, 5, 6, 7, 10, 11, 13, 27, 28, 30, 31, 32, 33, 34, 37, 38, 61, 64, 65, 66, 67, 68, 97. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 87, 88, 93, 94, 95, 96, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1326,6381 / 1 / 1,92 ± 0,81; 1602,4827 / 11 / 1,10 ± 0,57; 2154,1720 / 31 / 0,45 ± 0,88; 2981,7060 / 61 / 2,81 ± 0,51.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 3,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_231810586_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_231810586_events.svg)

### TIC 232607090 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 0 eigenständig signifikante Ereignisse, Nachweis in 0 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 42/42 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 169,728408 d, Epoch = 1776,25302 BTJD, Fenster = 10,61 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 24.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 2,21 ± 0,75 ppt, diagnostisches SNR 2,9, medianes Rauschen außerhalb des Fensters 2,53 ppt, reduziertes χ² der Tiefen 0,21. 4 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1945,9814 / 23 / 1,54 ± 1,28; 3473,5371 / 79 / 2,51 ± 1,28; 3643,2655 / 86 / 2,62 ± 1,35.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,62 ppt, SNR 1,3. Bei Phase 0,50 SNR -0,3 (6 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,3.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,86 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 5. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- **Grenze** · Kein eigenständig signifikanter Transit in den abgedeckten Fenstern. Die Diagnose gilt bei der im Ereignisprotokoll angegebenen Empfindlichkeit.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232607090_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232607090_events.svg)

### TIC 232615300 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 0 Transitfenster messbar, in den veröffentlichten Ereignismessungen 3. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 21/42 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 351,609181 d, Epoch = 1871,50759 BTJD, Fenster = 8,64 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 56, 57, 58, 59, 60, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1871,5076 / 21 / 0,26 ± 0,13; 2926,3351 / 59 / 0,54 ± 0,18; 3629,5535 / 85 / 0,70 ± 0,17.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,50, Tiefe 0,13 ppt, SNR 1,3. Bei Phase 0,50 SNR 1,3 (3 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,25 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: nicht messbar. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232615300_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232615300_events.svg)

### TIC 232617398 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 41/41 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 376,735714 d, Epoch = 1985,78895 BTJD, Fenster = 7,30 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 52, 80. Tiefe 1,66 ± 0,24 ppt, diagnostisches SNR 7,0, medianes Rauschen außerhalb des Fensters 2,09 ppt, reduziertes χ² der Tiefen 0,72. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2739,2604 / 52 / 1,46 ± 0,34; 3492,7318 / 80 / 1,86 ± 0,33.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,55, Tiefe 0,21 ppt, SNR 1,2. Bei Phase 0,50 SNR -0,6 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,29 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232617398_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232617398_events.svg)

### TIC 232620850 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 42/42 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 311,214087 d, Epoch = 1762,73415 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 74, 85. Tiefe 0,58 ± 0,09 ppt, diagnostisches SNR 6,3, medianes Rauschen außerhalb des Fensters 0,64 ppt, reduziertes χ² der Tiefen 2,73. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2696,3764 / 51 / 0,33 ± 0,14; 3318,8046 / 74 / 0,80 ± 0,16; 3630,0187 / 85 / 0,71 ± 0,18.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,25, Tiefe 0,12 ppt, SNR 1,2. Bei Phase 0,50 SNR 0,1 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,8.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,17 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 4. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232620850_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232620850_events.svg)

### TIC 232967521 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 9/9 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 240,216181 d, Epoch = 1906,15500 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 22, 48, 75. Tiefe 5,77 ± 0,44 ppt, diagnostisches SNR 13,0, medianes Rauschen außerhalb des Fensters 3,06 ppt, reduziertes χ² der Tiefen 9,94. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1906,1550 / 22 / 4,47 ± 0,54; 2626,8035 / 48 / 8,15 ± 0,83; 3347,4521 / 75 / 11,41 ± 2,36.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,15, Tiefe 3,12 ppt, SNR 4,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: 3,4.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 7,35 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1906,1550, 3347,4521. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232967521_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_232967521_events.svg)

### TIC 233192384 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung, Flanken asymmetrisch“. Im veröffentlichten Ereignisdatensatz erreichen 0 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/16 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 240,637744 d, Epoch = 1691,34395 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 20, 21, 22, 23, 40, 41, 47, 48, 49, 74, 75, 76, 77.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1691,3439 / 14 / 0,46 ± 0,29; 2413,2572 / 40 / 0,58 ± 0,24; 3375,8082 / 76 / 0,31 ± 0,12.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 3,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233192384_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233192384_events.svg)

### TIC 233501030 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, abweichende SAP-Tiefe.
- **Daten** · 40/40 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 363,262490 d, Epoch = 1748,54814 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 57.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 16, 56, 83. Tiefe 3,47 ± 0,37 ppt, diagnostisches SNR 9,5, medianes Rauschen außerhalb des Fensters 1,72 ppt, reduziertes χ² der Tiefen 9,00. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1748,5481 / 16 / 2,15 ± 0,54; 2838,3356 / 56 / 3,34 ± 0,71; 3564,8606 / 83 / 5,92 ± 0,71.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 1,04 ppt, SNR 2,9. Bei Phase 0,50 SNR 0,6 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 3,4.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,53 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233501030_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233501030_events.svg)

### TIC 233503280 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 234,455279 d, Epoch = 1791,52498 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 58, 59, 60, 73, 74, 75, 76, 77, 79, 80, 81, 82, 83, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,5250 / 18 / 6,22 ± 0,71; 2025,9803 / 26 / 0,56 ± 0,50; 2729,3461 / 52 / 0,52 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 3,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233503280_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233503280_events.svg)

### TIC 233509325 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 16/16 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 125,761149 d, Epoch = 1807,77148 BTJD, Fenster = 5,38 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 78. Tiefe 0,91 ± 0,26 ppt, diagnostisches SNR 3,5, medianes Rauschen außerhalb des Fensters 2,00 ppt, reduziertes χ² der Tiefen 2,31. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2436,5772 / 41 / 0,76 ± 0,43; 3316,9053 / 74 / 0,53 ± 0,39; 3442,6664 / 78 / 1,96 ± 0,56.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,34 ppt, SNR 1,2. Bei Phase 0,50 SNR 1,0 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,3.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,59 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233509325_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233509325_events.svg)

### TIC 233529988 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/16 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 269,024282 d, Epoch = 1900,42950 BTJD, Fenster = 2,00 h. Fehlende Sektoren (Abruf): 18, 19, 20, 21, 22, 23, 24, 26, 40, 47, 48, 49, 50, 52, 55, 77.
- **Faltung und Form** · Publizierter Transitzoom: Transitmitte oder beidseitige Basislinie im Plot unzureichend besetzt (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 3,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233529988_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233529988_events.svg)

### TIC 233534164 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 41/41 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 187,763043 d, Epoch = 1827,81124 BTJD, Fenster = 7,30 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 74.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 40, 53. Tiefe 1,11 ± 0,22 ppt, diagnostisches SNR 5,0, medianes Rauschen außerhalb des Fensters 2,72 ppt, reduziertes χ² der Tiefen 0,80. 3 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2015,5743 / 26 / 0,68 ± 0,41; 2391,1004 / 40 / 1,38 ± 0,44; 2766,6265 / 53 / 1,24 ± 0,33.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,13 ppt, SNR 0,9. Bei Phase 0,50 SNR -0,6 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,26 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233534164_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233534164_events.svg)

### TIC 233604931 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Favorit**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 41/41 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 262,407318 d, Epoch = 1945,39104 BTJD, Fenster = 7,30 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: spitz oder schmal, Form mehrdeutig.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 23, 52, 81. Tiefe 1,00 ± 0,12 ppt, diagnostisches SNR 8,5, medianes Rauschen außerhalb des Fensters 1,86 ppt, reduziertes χ² der Tiefen 24,07. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1945,3910 / 23 / 0,67 ± 0,18; 2732,6130 / 52 / 0,73 ± 0,18; 3519,8350 / 81 / 3,24 ± 0,34.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe 0,27 ppt, SNR 2,6. Bei Phase 0,50 SNR 0,7 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -2,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,22 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 6,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1945,3910, 3519,8350. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233604931_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233604931_events.svg)

### TIC 233711812 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 358,586502 d, Epoch = 1837,25376 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 55, 56, 57, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1837,2538 / 19 / 0,13 ± 0,06; 2913,0133 / 59 / 0,56 ± 0,08; 3630,1863 / 85 / 0,29 ± 0,07.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 2,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233711812_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233711812_events.svg)

### TIC 233725865 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 41/41 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 339,614925 d, Epoch = 1848,08241 BTJD, Fenster = 7,97 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 20, 57, 82. Tiefe 0,67 ± 0,06 ppt, diagnostisches SNR 10,6, medianes Rauschen außerhalb des Fensters 0,94 ppt, reduziertes χ² der Tiefen 7,20. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1848,0824 / 20 / 0,40 ± 0,10; 2866,9272 / 57 / 0,77 ± 0,12; 3546,1570 / 82 / 0,94 ± 0,11.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,30, Tiefe 0,09 ppt, SNR 1,9. Bei Phase 0,50 SNR -0,9 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 3,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,16 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -2,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2866,9272, 3546,1570. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233725865_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233725865_events.svg)

### TIC 233943166 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/12 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 168,921482 d, Epoch = 1849,18313 BTJD, Fenster = 6,90 h. Fehlende Sektoren (Abruf): 14, 15, 16, 55, 56, 57, 75, 76, 77, 82, 83, 84.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2862,7120 / 57 / 1,62 ± 0,33; 3369,4765 / 76 / 6,56 ± 2,73; 3538,3979 / 82 / 0,18 ± 0,30.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233943166_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_233943166_events.svg)

### TIC 235680190 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/31 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 145,079504 d, Epoch = 1802,17363 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 54, 57, 58, 75, 76, 78, 80, 81, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2672,6507 / 50 / 0,93 ± 0,23.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235680190_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235680190_events.svg)

### TIC 235682056 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, nicht aufgelöst, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 9/35 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 175,815582 d, Epoch = 1791,64474 BTJD, Fenster = 7,90 h. Fehlende Sektoren (Abruf): 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 40, 41, 47, 48, 50, 51, 52, 53, 54, 55, 57, 58, 60, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 76. Tiefe 1,67 ± 0,15 ppt, diagnostisches SNR 10,8, medianes Rauschen außerhalb des Fensters 1,02 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3373,9850 / 76 / 1,67 ± 0,15.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,6447 / 18 / 1,09 ± 0,18; 1967,4603 / 24 / 0,45 ± 0,21; 2670,7226 / 50 / -0,10 ± 0,09; 3373,9850 / 76 / 0,86 ± 0,15.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 0,21 ppt, SNR 3,0. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 2,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,35 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 7,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235682056_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235682056_events.svg)

### TIC 235709903 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 15/31 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 299,042520 d, Epoch = 1859,57446 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 15, 18, 19, 21, 22, 24, 25, 26, 47, 48, 49, 51, 52, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 75. Tiefe 10,59 ± 1,77 ppt, diagnostisches SNR 6,0, medianes Rauschen außerhalb des Fensters 4,03 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3354,7871 / 75 / 10,59 ± 1,77.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3354,7871 / 75 / 7,68 ± 1,17.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,60, Tiefe 0,01 ppt, SNR 0,1. Bei Phase 0,50 SNR 2,7 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,70 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235709903_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235709903_events.svg)

### TIC 235934066 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 26/26 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 119,326459 d, Epoch = 1775,14537 BTJD, Fenster = 6,49 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 41.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 74, 78. Tiefe 0,65 ± 0,11 ppt, diagnostisches SNR 5,8, medianes Rauschen außerhalb des Fensters 1,55 ppt, reduziertes χ² der Tiefen 3,59. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2013,7983 / 26 / 0,26 ± 0,18; 3326,3893 / 74 / 0,86 ± 0,18; 3445,7158 / 78 / 0,93 ± 0,23.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 0,29 ppt, SNR 2,4. Bei Phase 0,50 SNR 1,0 (5 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,19 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -1,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3326,3893, 3445,7158. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235934066_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_235934066_events.svg)

### TIC 236760047 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 105,669226 d, Epoch = 2442,93468 BTJD, Fenster = 2,85 h. Fehlende Sektoren (Abruf): 41.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2442,9347 / 41 / 1,66 ± 0,58.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_236760047_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_236760047_events.svg)

### TIC 236769137 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen.
- **Daten** · 37/37 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 276,322237 d, Epoch = 1887,34929 BTJD, Fenster = 7,30 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 21, 82. Tiefe 2,38 ± 0,38 ppt, diagnostisches SNR 6,2, medianes Rauschen außerhalb des Fensters 1,42 ppt, reduziertes χ² der Tiefen 4,86. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1887,3493 / 21 / 2,26 ± 0,45; 2439,9938 / 41 / 2,24 ± 1,01; 2716,3160 / 51 / 1,18 ± 1,16; 3545,2827 / 82 / 10,73 ± 2,28.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,60, Tiefe 0,97 ppt, SNR 2,2. Bei Phase 0,50 SNR 3,1 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,15 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_236769137_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_236769137_events.svg)

### TIC 237097979 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 5 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 185,220973 d, Epoch = 1771,33349 BTJD, Fenster = 5,69 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 5/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1771,3335 / 17 / 1,81 ± 0,44; 1956,5545 / 24 / 2,14 ± 0,33; 2697,4384 / 51 / 1,16 ± 0,24; 3438,3222 / 78 / 3,50 ± 0,85; 3623,5432 / 85 / 3,31 ± 0,78.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 3,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237097979_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237097979_events.svg)

### TIC 237235316 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 0 von 7 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 115,966077 d, Epoch = 1696,27572 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 52, 53, 54, 55, 56, 57, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/7 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1696,2757 / 14 / 0,25 ± 0,15; 1812,2418 / 18 / 1,16 ± 0,42; 2739,9704 / 52 / 0,04 ± 0,08; 2855,9365 / 57 / 0,16 ± 0,10; 3319,8008 / 74 / 0,66 ± 0,33; 3435,7669 / 78 / 0,69 ± 0,24; 3551,7330 / 82 / 0,26 ± 0,12.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 2,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237235316_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237235316_events.svg)

### TIC 237301234 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung, Flanken asymmetrisch“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/27 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 144,939322 d, Epoch = 1842,44686 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 16, 17, 18, 19, 20, 23, 24, 25, 26, 40, 47, 50, 52, 53, 57, 58, 59, 60, 73, 74, 77, 78, 79, 80, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1987,3862 / 25 / 0,98 ± 0,43; 2857,0221 / 57 / 0,23 ± 0,18; 3291,8401 / 73 / 1,41 ± 0,41; 3436,7794 / 78 / 0,39 ± 0,47.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237301234_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237301234_events.svg)

### TIC 237306300 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Tiefenunterschied gerade/ungerade, Hintergrund- oder Zentroidbefund.
- **Daten** · 26/26 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 115,289519 d, Epoch = 1820,96584 BTJD, Fenster = 8,27 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 6 verwertbare Fenster, 4 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 19, 40, 74, 78. Tiefe 0,20 ± 0,02 ppt, diagnostisches SNR 10,2, medianes Rauschen außerhalb des Fensters 0,35 ppt, reduziertes χ² der Tiefen 6,20. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1820,9658 / 19 / 0,31 ± 0,04; 1936,2554 / 23 / 0,06 ± 0,05; 2397,4134 / 40 / 0,14 ± 0,04; 2858,5715 / 57 / 0,06 ± 0,05; 3319,7296 / 74 / 0,27 ± 0,05; 3435,0191 / 78 / 0,30 ± 0,05.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 0,05 ppt, SNR 2,2. Bei Phase 0,50 SNR 1,9 (5 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -4,4.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,07 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -4,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2397,4134, 3319,7296. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237306300_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_237306300_events.svg)

### TIC 240122276 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/9 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 159,613177 d, Epoch = 1985,40424 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 20, 43, 44, 45, 60, 71, 72, 73, 1751.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2943,0833 / 60 / 0,21 ± 0,09; 3262,3097 / 72 / 1,25 ± 0,18; 4060,3755 / 1751 / 0,25 ± 0,10.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 2,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_240122276_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_240122276_events.svg)

### TIC 240682712 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 5/5 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 56,552321 d, Epoch = 1785,93060 BTJD, Fenster = 8,11 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 17, 57. Tiefe 1,20 ± 0,22 ppt, diagnostisches SNR 5,6, medianes Rauschen außerhalb des Fensters 0,73 ppt, reduziertes χ² der Tiefen 0,16. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1785,9306 / 17 / 1,14 ± 0,28; 2860,4247 / 57 / 1,34 ± 0,36; 3595,6049 / 84 / 0,78 ± 1,14.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,40, Tiefe 0,39 ppt, SNR 1,6. Bei Phase 0,50 SNR 1,7 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,97 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_240682712_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_240682712_events.svg)

### TIC 243277719 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/42 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 224,032839 d, Epoch = 1711,15467 BTJD, Fenster = 4,75 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1935,1875 / 23 / 0,52 ± 0,14; 2831,3189 / 56 / 0,60 ± 0,13; 3503,4174 / 80 / 0,81 ± 0,14.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_243277719_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_243277719_events.svg)

### TIC 243332185 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/20 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 99,565702 d, Epoch = 1779,64757 BTJD, Fenster = 8,61 h. Fehlende Sektoren (Abruf): 14, 15, 16, 23, 26, 40, 41, 53, 54, 55, 56, 60, 73, 74, 75, 76, 80, 81, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2775,3046 / 54 / 0,11 ± 0,08; 3372,6988 / 76 / 2,10 ± 0,20.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_243332185_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_243332185_events.svg)

### TIC 244178536 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 183,770484 d, Epoch = 1390,25487 BTJD, Fenster = 8,64 h. Fehlende Sektoren (Abruf): 3, 30, 42, 43, 70.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1390,2549 / 3 / 0,18 ± 0,04; 2125,3368 / 30 / -0,01 ± 0,07; 2492,8778 / 43 / 0,17 ± 0,05; 3227,9597 / 70 / 0,27 ± 0,05.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR -0,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_244178536_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_244178536_events.svg)

### TIC 247701954 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 82,902554 d, Epoch = 1638,88075 BTJD, Fenster = 2,23 h. Fehlende Sektoren (Abruf): 12, 39.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1638,8807 / 12 / 1,15 ± 0,28; 2385,0037 / 39 / 1,24 ± 0,20.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_247701954_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_247701954_events.svg)

### TIC 255745149 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 15/15 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 174,029012 d, Epoch = 1441,29824 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 29, 87, 88, 93, 96, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 62. Tiefe 1,64 ± 0,37 ppt, diagnostisches SNR 4,4, medianes Rauschen außerhalb des Fensters 1,26 ppt, reduziertes χ² der Tiefen 2,20. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1441,2982 / 5 / 1,29 ± 0,44; 3007,5593 / 62 / 2,51 ± 0,70.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,40, Tiefe 0,56 ppt, SNR 1,7. Bei Phase 0,50 SNR -0,1 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,61 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_255745149_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_255745149_events.svg)

### TIC 256000578 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 103,269198 d, Epoch = 1710,16518 BTJD, Fenster = 8,61 h. Fehlende Sektoren (Abruf): 14, 15, 16, 41, 55, 56, 82.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken nur teilweise belegt (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2846,1264 / 56 / 1,59 ± 0,31.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 2,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_256000578_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_256000578_events.svg)

### TIC 257052108 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 74,112613 d, Epoch = 1739,05848 BTJD, Fenster = 8,11 h. Fehlende Sektoren (Abruf): 15, 16.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1739,0585 / 16 / 1,72 ± 0,35.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 2,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_257052108_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_257052108_events.svg)

### TIC 261655664 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 7/7 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 137,099374 d, Epoch = 1386,71081 BTJD, Fenster = 10,61 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 94, 95.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 13. Tiefe 0,68 ± 0,09 ppt, diagnostisches SNR 7,7, medianes Rauschen außerhalb des Fensters 1,13 ppt, reduziertes χ² der Tiefen nicht messbar. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1660,9096 / 13 / 0,68 ± 0,09.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,18 ppt, SNR 3,5. Bei Phase 0,50 SNR -0,0 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,18 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_261655664_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_261655664_events.svg)

### TIC 262609754 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/39 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 276,073642 d, Epoch = 1545,50627 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 28, 30, 31, 32, 33, 34, 35, 36, 37, 38, 61, 62, 63, 64, 67, 68, 69, 87, 88, 89, 90, 94, 95, 96, 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1545,5063 / 9 / 1,68 ± 0,34; 3201,9481 / 69 / 3,06 ± 0,59; 3754,0954 / 90 / 4,46 ± 0,43.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 3,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_262609754_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_262609754_events.svg)

### TIC 264077667 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „keine klare zentrale Absenkung gegenüber beiden Basislinien“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/18 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 204,243696 d, Epoch = 1862,28013 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 17, 18, 19, 20, 24, 26, 40, 52, 53, 58, 59, 60, 73, 77, 78, 79, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1862,2801 / 20 / 0,41 ± 0,16; 2883,4986 / 58 / 0,22 ± 0,24; 3291,9860 / 73 / 0,48 ± 0,14.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_264077667_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_264077667_events.svg)

### TIC 265140463 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, abweichende SAP-Tiefe.
- **Daten** · 6/6 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 138,622749 d, Epoch = 1725,44899 BTJD, Fenster = 6,90 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 94, 101, 102.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 66. Tiefe 3,90 ± 0,21 ppt, diagnostisches SNR 18,4, medianes Rauschen außerhalb des Fensters 0,86 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3111,6765 / 66 / 3,90 ± 0,21.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,65, Tiefe 0,53 ppt, SNR 6,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,80 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 11,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_265140463_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_265140463_events.svg)

### TIC 267137437 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 190,982785 d, Epoch = 1853,30878 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 15, 16, 55.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2808,2227 / 55 / 0,30 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_267137437_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_267137437_events.svg)

### TIC 267577658 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/11 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 187,947456 d, Epoch = 1809,75035 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 26, 53, 54, 55, 59, 74, 75, 80, 82. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 41.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2749,4876 / 53 / 0,37 ± 0,07; 3313,3300 / 74 / 0,48 ± 0,06; 3501,2775 / 80 / 0,12 ± 0,08.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_267577658_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_267577658_events.svg)

### TIC 270211145 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 358,926029 d, Epoch = 1555,19992 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 8, 35, 62, 99.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2273,0520 / 35 / 0,22 ± 0,13; 2990,9040 / 62 / 0,50 ± 0,36; 4067,6821 / 99 / 2,02 ± 0,39.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR -0,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_270211145_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_270211145_events.svg)

### TIC 270491910 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 22/22 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 242,969059 d, Epoch = 1896,14823 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 4 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 21, 57, 75, 84. Tiefe 1,51 ± 0,07 ppt, diagnostisches SNR 21,0, medianes Rauschen außerhalb des Fensters 1,21 ppt, reduziertes χ² der Tiefen 20,55. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1896,1482 / 21 / 1,88 ± 0,13; 2868,0245 / 57 / 1,01 ± 0,14; 3353,9626 / 75 / 2,50 ± 0,19; 3596,9316 / 84 / 1,04 ± 0,13.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,60, Tiefe 0,37 ppt, SNR 3,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: -4,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,37 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3353,9626, 3596,9316. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_270491910_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_270491910_events.svg)

### TIC 270707738 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 242,689720 d, Epoch = 1525,58932 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 8, 34, 61. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 88, 99.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1525,5893 / 8 / 0,04 ± 0,09; 2253,6585 / 34 / 2,28 ± 0,41; 2981,7276 / 61 / 0,92 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_270707738_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_270707738_events.svg)

### TIC 271658714 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Daten** · 7/7 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 185,959135 d, Epoch = 1696,22243 BTJD, Fenster = 8,76 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 55. Tiefe 0,82 ± 0,16 ppt, diagnostisches SNR 5,0, medianes Rauschen außerhalb des Fensters 2,70 ppt, reduziertes χ² der Tiefen 38,71. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1696,2224 / 14 / -4,52 ± 1,32; 2440,0590 / 41 / 0,45 ± 0,17; 2811,9772 / 55 / 4,50 ± 0,49.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe -0,36 ppt, SNR -1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 9,22 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_271658714_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_271658714_events.svg)

### TIC 272358084 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 24/24 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 189,596985 d, Epoch = 1464,84592 BTJD, Fenster = 5,69 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 61, 89. Tiefe 1,60 ± 0,20 ppt, diagnostisches SNR 7,9, medianes Rauschen außerhalb des Fensters 2,15 ppt, reduziertes χ² der Tiefen 10,32. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2981,6218 / 61 / 0,97 ± 0,28; 3740,0097 / 89 / 2,28 ± 0,29.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 0,29 ppt, SNR 2,0. Bei Phase 0,50 SNR 0,7 (4 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,48 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -4,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3740,0097. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_272358084_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_272358084_events.svg)

### TIC 272541377 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/9 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 177,434636 d, Epoch = 1849,24997 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 17, 18, 24, 57, 58, 77, 78, 84, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3446,1617 / 78 / 0,22 ± 0,11; 3623,5963 / 85 / 1,42 ± 0,19.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 0,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_272541377_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_272541377_events.svg)

### TIC 272747439 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung, Flanken asymmetrisch“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/29 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 165,275723 d, Epoch = 1747,09264 BTJD, Fenster = 6,24 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 19, 20, 21, 23, 26, 40, 41, 47, 49, 50, 53, 54, 56, 57, 60, 73, 74, 76, 77, 79, 80, 81, 82, 83, 84.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1747,0926 / 16 / 1,09 ± 0,30; 2408,1955 / 40 / 0,37 ± 0,33; 3399,8499 / 77 / 2,04 ± 0,42; 3565,1256 / 83 / 1,37 ± 0,27.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 2,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_272747439_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_272747439_events.svg)

### TIC 278199697 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/15 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 105,704938 d, Epoch = 1430,70633 BTJD, Fenster = 4,34 h. Fehlende Sektoren (Abruf): 4, 7, 11, 12, 13, 27, 34, 37, 38, 39, 61, 64, 65, 66, 67. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 87, 88, 93, 94.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1430,7063 / 4 / 0,72 ± 0,21; 2382,0508 / 39 / 0,02 ± 0,07; 3121,9853 / 66 / 0,75 ± 0,22.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_278199697_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_278199697_events.svg)

### TIC 279088442 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 176,899500 d, Epoch = 1491,10989 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 28, 29, 30, 31, 32, 33, 35, 36, 37, 38, 39, 61, 62, 63, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2198,7079 / 32 / 0,13 ± 0,07; 3083,2054 / 65 / 0,62 ± 0,10.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279088442_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279088442_events.svg)

### TIC 279216761 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 28/28 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 272,250382 d, Epoch = 1449,80845 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 4, 61, 63, 64, 66, 67, 69, 87, 88, 89, 90, 93, 94, 96, 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 35, 65. Tiefe 10,51 ± 0,91 ppt, diagnostisches SNR 11,5, medianes Rauschen außerhalb des Fensters 4,26 ppt, reduziertes χ² der Tiefen 20,72. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1449,8084 / 5 / 1,63 ± 5,24; 2266,5596 / 35 / 6,55 ± 1,15; 3083,3107 / 65 / 18,62 ± 1,57.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe 2,18 ppt, SNR 2,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: -5,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 4,94 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 8,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2266,5596, 3083,3107. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279216761_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279216761_events.svg)

### TIC 279479997 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/12 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 223,147805 d, Epoch = 1496,21153 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 7, 8, 9, 29, 33, 35, 36, 39, 61, 62, 66, 69.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1496,2115 / 7 / 0,22 ± 0,12; 2388,8027 / 39 / 2,56 ± 0,82.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279479997_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279479997_events.svg)

### TIC 279911284 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/13 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 191,080099 d, Epoch = 1811,76832 BTJD, Fenster = 7,97 h. Fehlende Sektoren (Abruf): 14, 15, 26, 40, 41, 53, 54, 55, 74, 75, 80, 81, 82.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2767,1688 / 53 / 0,06 ± 0,05; 3340,4091 / 75 / 0,80 ± 0,17; 3531,4892 / 81 / 1,14 ± 0,32.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279911284_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_279911284_events.svg)

### TIC 280069440 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 0 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/38 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 183,473081 d, Epoch = 1788,18470 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 51, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 76, 78, 79, 81, 82, 83, 84, 85, 86. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 75.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1971,6578 / 24 / 0,47 ± 0,23; 2889,0232 / 58 / 0,37 ± 0,16; 3439,4424 / 78 / 0,29 ± 0,23; 3622,9155 / 85 / 1,03 ± 0,35.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_280069440_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_280069440_events.svg)

### TIC 280070817 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 0 eigenständig signifikante Ereignisse, Nachweis in 0 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 42/42 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 304,574066 d, Epoch = 1724,86048 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 2,39 ± 0,70 ppt, diagnostisches SNR 3,4, medianes Rauschen außerhalb des Fensters 1,86 ppt, reduziertes χ² der Tiefen 0,15. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2029,4345 / 26 / 2,51 ± 1,00; 2943,1567 / 60 / 2,78 ± 1,38; 3552,3049 / 82 / 1,75 ± 1,39.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,25, Tiefe 0,83 ppt, SNR 1,7. Bei Phase 0,50 SNR -2,5 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,43 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 4. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- **Grenze** · Kein eigenständig signifikanter Transit in den abgedeckten Fenstern. Die Diagnose gilt bei der im Ereignisprotokoll angegebenen Empfindlichkeit.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_280070817_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_280070817_events.svg)

### TIC 280699328 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 147,216883 d, Epoch = 1341,41930 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 1, 13, 27, 66, 67. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 95.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1341,4193 / 1 / 0,24 ± 0,12; 3108,0219 / 66 / 1,32 ± 0,14.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_280699328_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_280699328_events.svg)

### TIC 281764250 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 2/5 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 77,955738 d, Epoch = 1371,27652 BTJD, Fenster = 8,29 h. Fehlende Sektoren (Abruf): 2, 28, 29. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 96.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 68. Tiefe 2,76 ± 0,17 ppt, diagnostisches SNR 16,4, medianes Rauschen außerhalb des Fensters 0,61 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3164,2585 / 68 / 2,76 ± 0,17.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1371,2765 / 2 / 0,29 ± 0,07; 3164,2585 / 68 / 2,26 ± 0,34.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Bei Phase 0,50 SNR -1,2 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,19 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 7,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_281764250_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_281764250_events.svg)

### TIC 284480690 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/22 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 108,511678 d, Epoch = 1718,11713 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 19, 20, 21, 23, 24, 26, 40, 41, 47, 49, 50, 51, 53, 54, 55, 84, 85, 86. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 80, 81, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1718,1171 / 15 / 0,25 ± 0,18; 1826,6288 / 19 / 0,45 ± 0,20; 1935,1405 / 23 / 0,24 ± 0,20; 2586,2106 / 47 / 0,67 ± 0,19; 2803,2339 / 55 / 0,76 ± 0,26.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_284480690_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_284480690_events.svg)

### TIC 287152027 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 37/37 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 364,031238 d, Epoch = 1987,91326 BTJD, Fenster = 6,05 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 51, 78. Tiefe 1,24 ± 0,13 ppt, diagnostisches SNR 9,3, medianes Rauschen außerhalb des Fensters 1,89 ppt, reduziertes χ² der Tiefen 16,29. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1987,9133 / 25 / 0,70 ± 0,25; 2715,9757 / 51 / 0,90 ± 0,19; 3444,0382 / 78 / 2,62 ± 0,28.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,60, Tiefe 0,24 ppt, SNR 2,2. Bei Phase 0,50 SNR 1,0 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,29 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3444,0382. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_287152027_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_287152027_events.svg)

### TIC 288162518 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 9/14 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 260,896525 d, Epoch = 1900,64088 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 19, 20, 21, 26.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 41, 60, 79. Tiefe 1,39 ± 0,11 ppt, diagnostisches SNR 12,7, medianes Rauschen außerhalb des Fensters 1,27 ppt, reduziertes χ² der Tiefen 67,43. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2422,4339 / 41 / 0,72 ± 0,13; 2944,2270 / 60 / 6,56 ± 0,60; 3466,0200 / 79 / 2,66 ± 0,22.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2422,4339 / 41 / 0,23 ± 0,08; 2944,2270 / 60 / 2,41 ± 0,40; 3466,0200 / 79 / 1,46 ± 0,29.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe 0,24 ppt, SNR 2,4. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,38 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 11,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2944,2270, 3466,0200. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288162518_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288162518_events.svg)

### TIC 288241123 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, nicht aufgelöst, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 13/24 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 214,394721 d, Epoch = 1858,41917 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 18, 19, 20, 21, 25, 26, 47, 48, 51, 52.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 59. Tiefe 2,19 ± 0,16 ppt, diagnostisches SNR 14,0, medianes Rauschen außerhalb des Fensters 1,08 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2930,3928 / 59 / 2,19 ± 0,16.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1858,4192 / 20 / 0,19 ± 0,11; 2715,9981 / 51 / 0,86 ± 0,19; 2930,3928 / 59 / 1,18 ± 0,27.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 0,17 ppt, SNR 2,5. Bei Phase 0,50 SNR -5,4 (2 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,68 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 14,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2930,3928. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288241123_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288241123_events.svg)

### TIC 288509314 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/19 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 202,369770 d, Epoch = 1816,54099 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 18, 19, 20, 21, 24, 25, 26, 40, 41, 47, 48, 51, 52, 53, 59, 73, 75, 79.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2018,9108 / 26 / -0,23 ± 0,35; 2423,6503 / 41 / 0,71 ± 0,48.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288509314_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288509314_events.svg)

### TIC 288509404 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/26 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 305,424259 d, Epoch = 1791,55303 BTJD, Fenster = 7,86 h. Fehlende Sektoren (Abruf): 14, 18, 19, 20, 21, 24, 25, 26, 40, 41, 47, 48, 51, 52, 53, 58, 59, 60, 73, 74, 75, 78, 79, 81, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,5530 / 18 / 0,69 ± 0,11; 2402,4015 / 40 / 0,27 ± 0,10; 2707,8258 / 51 / 0,78 ± 0,23; 3318,6743 / 74 / 0,73 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 0,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288509404_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288509404_events.svg)

### TIC 288524497 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung, Flanken asymmetrisch“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/28 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 255,477248 d, Epoch = 1921,59934 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 18, 19, 20, 21, 24, 25, 26, 40, 41, 47, 48, 51, 52, 53, 54, 55, 58, 59, 60, 73, 74, 75, 78, 79, 81, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2432,5538 / 41 / 0,07 ± 0,07; 2943,5083 / 60 / 0,92 ± 0,28; 3454,4628 / 79 / 0,38 ± 0,09.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288524497_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_288524497_events.svg)

### TIC 290001300 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 3/8 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 131,625518 d, Epoch = 1752,83041 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 14, 26, 40, 53, 54.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 74. Tiefe 1,97 ± 0,14 ppt, diagnostisches SNR 14,4, medianes Rauschen außerhalb des Fensters 0,95 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3332,3366 / 74 / 1,97 ± 0,14.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2016,0814 / 26 / 0,33 ± 0,12; 2410,9580 / 40 / 0,25 ± 0,10; 3332,3366 / 74 / 0,27 ± 0,08.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Bei Phase 0,50 SNR -6,3 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,69 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 8,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3332,3366. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_290001300_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_290001300_events.svg)

### TIC 290182727 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, nicht aufgelöst, Hintergrund- oder Zentroidbefund.
- **Daten** · 9/9 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 377,373729 d, Epoch = 1889,12237 BTJD, Fenster = 7,59 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 35. Tiefe 17,67 ± 3,03 ppt, diagnostisches SNR 5,8, medianes Rauschen außerhalb des Fensters 3,48 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2266,4961 / 35 / 17,67 ± 3,03.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe -0,96 ppt, SNR -0,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 10,13 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2266,4961. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_290182727_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_290182727_events.svg)

### TIC 294399068 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, nicht aufgelöst, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 21/42 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 202,035517 d, Epoch = 1503,13971 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 87, 88, 89, 90, 93, 94, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 66. Tiefe 1,75 ± 0,28 ppt, diagnostisches SNR 6,4, medianes Rauschen außerhalb des Fensters 0,67 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3119,4238 / 66 / 1,75 ± 0,28.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2109,2463 / 29 / 0,09 ± 0,19; 2311,2818 / 37 / 0,07 ± 0,06; 3119,4238 / 66 / 0,98 ± 0,20; 3725,5304 / 89 / 0,87 ± 0,14; 3927,5659 / 96 / 0,53 ± 0,22.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,65, Tiefe 0,33 ppt, SNR 2,0. Bei Phase 0,50 SNR 1,8 (3 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,63 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 6,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_294399068_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_294399068_events.svg)

### TIC 297522593 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 182,981320 d, Epoch = 1712,05269 BTJD, Fenster = 7,59 h. Fehlende Sektoren (Abruf): 15, 55. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 56, 75, 76, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken nur teilweise belegt (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1712,0527 / 15 / 0,37 ± 0,13; 2809,9406 / 55 / 0,55 ± 0,29.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR -0,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_297522593_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_297522593_events.svg)

### TIC 298967567 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 121,694846 d, Epoch = 1732,99896 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 15, 26, 40, 41, 53, 54, 55.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1732,9990 / 15 / 0,48 ± 0,20.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_298967567_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_298967567_events.svg)

### TIC 299943923 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 0 eigenständig signifikante Ereignisse, Nachweis in 0 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 42/42 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 292,720435 d, Epoch = 1469,22305 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 3,08 ± 1,29 ppt, diagnostisches SNR 2,4, medianes Rauschen außerhalb des Fensters 2,25 ppt, reduziertes χ² der Tiefen 0,02. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1469,2231 / 6 / 3,37 ± 1,96; 2054,6639 / 27 / 2,94 ± 2,27; 2347,3844 / 38 / 2,75 ± 2,60.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,35, Tiefe 1,41 ppt, SNR 1,4. Bei Phase 0,50 SNR -0,5 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,82 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- **Grenze** · Kein eigenständig signifikanter Transit in den abgedeckten Fenstern. Die Diagnose gilt bei der im Ereignisprotokoll angegebenen Empfindlichkeit.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_299943923_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_299943923_events.svg)

### TIC 300036332 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/18 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 235,222974 d, Epoch = 1393,34401 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 1, 2, 5, 6, 8, 9, 10, 12, 27, 28, 29, 30, 32, 35, 36, 38, 39, 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3980,7967 / 97 / 6,94 ± 2,12.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 3,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_300036332_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_300036332_events.svg)

### TIC 300449995 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 95,117750 d, Epoch = 3974,41210 BTJD, Fenster = 1,89 h. Fehlende Sektoren (Abruf): 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_300449995_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_300449995_events.svg)

### TIC 304260735 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 176,980482 d, Epoch = 1761,93270 BTJD, Fenster = 5,55 h. Fehlende Sektoren (Abruf): 15, 16, 55. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 56, 75, 76, 82, 83.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2823,8156 / 55 / 1,27 ± 0,34.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR -0,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_304260735_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_304260735_events.svg)

### TIC 304340446 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 309,322716 d, Epoch = 1666,20484 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 13, 39, 66. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 101, 102, 103.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1666,2048 / 13 / 0,25 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 0,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_304340446_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_304340446_events.svg)

### TIC 305466446 · OPT_HZ_INNEN
**Eigene Zweifel** · bisher **Eigene Zweifel**. Gerade und ungerade Ereignisse unterscheiden sich deutlich in der Tiefe. Die doppelte Periode und eine binäre Herkunft sind zu prüfen. In der Gesamtfaltung erscheinen weitere regelmäßig verteilte tiefe Einbrüche. Das spricht zusätzlich für einen Periodenalias.
- **Daten** · 13/13 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 128,698869 d, Epoch = 1718,11418 BTJD, Fenster = 2,91 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: spitz oder schmal, Form mehrdeutig.
- **Einzelereignisse und Rauschen** · 4 verwertbare Fenster, 4 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 15, 24, 57, 76. Tiefe 29,75 ± 0,13 ppt, diagnostisches SNR 229,7, medianes Rauschen außerhalb des Fensters 1,69 ppt, reduziertes χ² der Tiefen 4691,34. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1718,1142 / 15 / 31,23 ± 0,30; 1975,5119 / 24 / 44,59 ± 0,26; 2876,4040 / 57 / 40,11 ± 0,25; 3391,1995 / 76 / 7,07 ± 0,24.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,65, Tiefe 0,34 ppt, SNR 1,9. Bei Phase 0,50 SNR 1,4 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -61,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,24 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 15,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1718,1142, 1975,5119, 2876,4040, 3391,1995. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_305466446_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_305466446_events.svg)

### TIC 307850255 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, nicht aufgelöst, Hintergrund- oder Zentroidbefund.
- **Daten** · 8/8 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 306,705027 d, Epoch = 1653,13536 BTJD, Fenster = 7,30 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 35. Tiefe 7,22 ± 0,23 ppt, diagnostisches SNR 31,7, medianes Rauschen außerhalb des Fensters 0,97 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2266,5454 / 35 / 7,22 ± 0,23.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,70, Tiefe -0,02 ppt, SNR -0,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,99 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -19,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2266,5454. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_307850255_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_307850255_events.svg)

### TIC 309714149 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/15 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 263,159554 d, Epoch = 1336,34633 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 8, 9, 10, 11, 28, 35, 36, 37, 38, 61, 62, 63, 64, 68. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 88, 89, 90.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1336,3463 / 1 / 2,02 ± 0,47; 3178,4632 / 68 / 0,38 ± 0,14.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 3,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_309714149_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_309714149_events.svg)

### TIC 311233561 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/39 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 191,717998 d, Epoch = 1930,38788 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1930,3879 / 23 / 0,83 ± 0,21; 2697,2599 / 51 / -0,17 ± 0,17; 2888,9779 / 58 / 0,34 ± 0,21; 3464,1319 / 79 / 0,20 ± 0,08.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_311233561_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_311233561_events.svg)

### TIC 312986327 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Favorit**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 7/7 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 190,610560 d, Epoch = 2181,87606 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 53, 60, 74. Tiefe 2,12 ± 0,11 ppt, diagnostisches SNR 19,2, medianes Rauschen außerhalb des Fensters 1,89 ppt, reduziertes χ² der Tiefen 33,16. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2753,7077 / 53 / 1,03 ± 0,17; 2944,3183 / 60 / 2,72 ± 0,19; 3325,5394 / 74 / 3,02 ± 0,22.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,15, Tiefe 0,24 ppt, SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: -8,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,73 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 12,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2753,7077, 2944,3183, 3325,5394. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_312986327_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_312986327_events.svg)

### TIC 315572066 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, abweichende SAP-Tiefe.
- **Daten** · 9/9 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 162,907756 d, Epoch = 1772,73257 BTJD, Fenster = 5,48 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 77, 83. Tiefe 5,67 ± 0,31 ppt, diagnostisches SNR 18,3, medianes Rauschen außerhalb des Fensters 2,13 ppt, reduziertes χ² der Tiefen 14,12. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1772,7326 / 17 / 1,26 ± 0,89; 3401,8101 / 77 / 6,28 ± 0,35; 3564,7179 / 83 / 6,33 ± 1,00.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,41 ppt, SNR 3,0. Bei Phase 0,50 SNR -8,3 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,7.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 4,43 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 16,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_315572066_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_315572066_events.svg)

### TIC 315809345 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung, Flanken asymmetrisch“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/19 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 138,735511 d, Epoch = 1773,26584 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 17, 18, 19, 24, 25, 26, 52, 53, 57, 58, 59, 60, 73, 77, 78, 79, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1773,2658 / 17 / 0,20 ± 0,09; 2744,4144 / 53 / 0,96 ± 0,25; 2883,1499 / 58 / -0,13 ± 0,09; 3438,0920 / 78 / 0,53 ± 0,17.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_315809345_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_315809345_events.svg)

### TIC 320501933 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 188,163241 d, Epoch = 1822,53922 BTJD, Fenster = 7,97 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 53, 54, 55, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1822,5392 / 19 / -0,01 ± 0,17; 2010,7025 / 26 / 1,93 ± 0,28; 2763,3554 / 53 / 0,38 ± 0,33; 3516,0084 / 81 / 3,08 ± 0,51.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 3,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_320501933_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_320501933_events.svg)

### TIC 320502459 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Favorit**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 42/42 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 256,911365 d, Epoch = 1839,77391 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 57, 76. Tiefe 1,77 ± 0,22 ppt, diagnostisches SNR 7,9, medianes Rauschen außerhalb des Fensters 2,01 ppt, reduziertes χ² der Tiefen 7,70. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1839,7739 / 19 / 0,91 ± 0,32; 2867,4194 / 57 / 2,54 ± 0,44; 3381,2421 / 76 / 2,79 ± 0,46.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe 0,67 ppt, SNR 3,8. Bei Phase 0,50 SNR 0,2 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,45 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 4. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2867,4194, 3381,2421. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_320502459_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_320502459_events.svg)

### TIC 320525700 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR.
- **Daten** · 40/40 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 337,761380 d, Epoch = 1876,45800 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 21, 83. Tiefe 2,86 ± 0,53 ppt, diagnostisches SNR 5,4, medianes Rauschen außerhalb des Fensters 1,40 ppt, reduziertes χ² der Tiefen 1,98. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1876,4580 / 21 / 2,25 ± 0,61; 2889,7421 / 58 / 5,30 ± 3,64; 3565,2649 / 83 / 4,59 ± 1,09.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,68 ppt, SNR 1,4. Bei Phase 0,50 SNR 0,2 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 2,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,11 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_320525700_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_320525700_events.svg)

### TIC 321439183 · OPT_HZ_INNEN
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 73,536196 d, Epoch = 1930,33241 BTJD, Fenster = 2,04 h. Fehlende Sektoren (Abruf): 23, 49, 50, 76, 77.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1930,3324 / 23 / 0,80 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 2,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_321439183_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_321439183_events.svg)

### TIC 321983787 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, zusätzlicher Phaseneinbruch, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 8/12 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 201,583757 d, Epoch = 1751,21637 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 16, 17, 18, 24.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 83. Tiefe 3,97 ± 0,48 ppt, diagnostisches SNR 8,2, medianes Rauschen außerhalb des Fensters 1,44 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3565,4702 / 83 / 3,97 ± 0,48.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3565,4702 / 83 / 4,11 ± 0,60.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,40, Tiefe 0,93 ppt, SNR 6,7. Bei Phase 0,50 SNR -3,9 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 6,67 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_321983787_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_321983787_events.svg)

### TIC 322949041 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 1 Transitfenster messbar, in den veröffentlichten Ereignismessungen 4. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 4/10 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 103,231377 d, Epoch = 1645,44178 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 11, 12, 13, 27, 38, 39. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 94.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 0,23 ± 0,08 ppt, diagnostisches SNR 3,0, medianes Rauschen außerhalb des Fensters 0,77 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3090,6811 / 65 / 0,23 ± 0,08.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1645,4418 / 12 / 0,21 ± 0,10; 2058,3673 / 27 / 0,19 ± 0,08; 2368,0614 / 39 / 0,17 ± 0,06; 3090,6811 / 65 / 0,19 ± 0,06.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,55, Tiefe 0,07 ppt, SNR 1,3. Bei Phase 0,50 SNR 1,9 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,14 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_322949041_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_322949041_events.svg)

### TIC 323602337 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 99,145875 d, Epoch = 1602,54350 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 11, 37, 38. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 10, 64, 65, 99, 100.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1602,5435 / 11 / 0,80 ± 0,30.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 2,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_323602337_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_323602337_events.svg)

### TIC 326210387 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/26 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 214,424163 d, Epoch = 1712,12864 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 14, 15, 18, 19, 20, 21, 22, 25, 26, 40, 41, 48, 49, 52, 53, 55, 59, 60, 73, 74, 75, 76, 79, 80, 81, 82.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1712,1286 / 15 / 1,14 ± 0,19.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 2,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_326210387_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_326210387_events.svg)

### TIC 328176195 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 173,652109 d, Epoch = 1752,35949 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 16, 17.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1752,3595 / 16 / 0,52 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_328176195_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_328176195_events.svg)

### TIC 334299305 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Tiefenstreuung zwischen Ereignissen, zusätzlicher Phaseneinbruch, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 13/13 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 185,519726 d, Epoch = 1988,79553 BTJD, Fenster = 8,64 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 25, 79. Tiefe 1,59 ± 0,10 ppt, diagnostisches SNR 15,2, medianes Rauschen außerhalb des Fensters 1,63 ppt, reduziertes χ² der Tiefen 39,48. 3 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1988,7955 / 25 / 1,11 ± 0,14; 2916,3942 / 59 / 0,71 ± 0,24; 3472,9533 / 79 / 3,02 ± 0,19.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,20, Tiefe 0,56 ppt, SNR 7,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: -4,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,54 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 4. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 11,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3472,9533. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_334299305_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_334299305_events.svg)

### TIC 334844739 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 81,126709 d, Epoch = 1630,51799 BTJD, Fenster = 5,97 h. Fehlende Sektoren (Abruf): 11, 38, 65.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3090,7987 / 65 / 1,42 ± 0,29.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 4,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_334844739_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_334844739_events.svg)

### TIC 335682966 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 11/11 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 170,186978 d, Epoch = 1721,07566 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 15, 21, 77. Tiefe 0,69 ± 0,07 ppt, diagnostisches SNR 10,2, medianes Rauschen außerhalb des Fensters 1,44 ppt, reduziertes χ² der Tiefen 8,04. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1721,0757 / 15 / 0,37 ± 0,12; 1891,2626 / 21 / 0,72 ± 0,11; 3422,9454 / 77 / 1,05 ± 0,13.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,15, Tiefe 0,12 ppt, SNR 1,8. Bei Phase 0,50 SNR 0,1 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,3.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,62 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 6,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3422,9454. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_335682966_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_335682966_events.svg)

### TIC 337103559 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Zweifel**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend. Der Zoom zeigt eine einzelne über mehrere Kadenzen abfallende und wieder ansteigende Struktur in Sektor 24.
- **Daten** · 5/5 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 103,472987 d, Epoch = 1749,55636 BTJD, Fenster = 6,67 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Messpunktwolke). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 24. Tiefe 7,64 ± 0,71 ppt, diagnostisches SNR 10,8, medianes Rauschen außerhalb des Fensters 0,69 ppt, reduziertes χ² der Tiefen nicht messbar. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1956,5023 / 24 / 7,64 ± 0,71.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 0,30 ppt, SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,02 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -1,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_337103559_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_337103559_events.svg)

### TIC 338433089 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 10/10 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 271,831560 d, Epoch = 1808,47611 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 58, 78. Tiefe 1,55 ± 0,09 ppt, diagnostisches SNR 16,4, medianes Rauschen außerhalb des Fensters 1,35 ppt, reduziertes χ² der Tiefen 56,12. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1808,4761 / 18 / 0,42 ± 0,15; 2895,8023 / 58 / 1,93 ± 0,14; 3439,4655 / 78 / 3,14 ± 0,23.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,08 ppt, SNR 0,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,63 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 11,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2895,8023, 3439,4655. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_338433089_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_338433089_events.svg)

### TIC 339733542 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/17 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 110,701436 d, Epoch = 1408,50765 BTJD, Fenster = 8,11 h. Fehlende Sektoren (Abruf): 3, 6, 7, 8, 9, 10, 13, 27, 30, 33, 34, 35, 36, 37, 67, 68, 69. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 61, 62, 63, 87, 88, 89, 90, 94, 95, 96, 97.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1519,2091 / 8 / 0,44 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_339733542_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_339733542_events.svg)

### TIC 340007359 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/34 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 175,719066 d, Epoch = 1382,14841 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 1, 3, 4, 6, 7, 8, 9, 10, 11, 13, 27, 28, 30, 31, 33, 34, 35, 36, 37, 38, 61, 62, 63, 64, 67, 68, 69, 87, 88, 89, 90, 94, 95, 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1557,8675 / 9 / 1,03 ± 0,31; 2260,7437 / 35 / 1,40 ± 0,30; 3666,4963 / 87 / 4,65 ± 0,63.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340007359_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340007359_events.svg)

### TIC 340215894 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 11/11 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 107,374182 d, Epoch = 1407,72598 BTJD, Fenster = 8,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 3,15 ± 1,06 ppt, diagnostisches SNR 3,0, medianes Rauschen außerhalb des Fensters 2,39 ppt, reduziertes χ² der Tiefen 0,30. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1515,1002 / 7 / 2,98 ± 1,10; 2266,7194 / 35 / 5,09 ± 3,73.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,60, Tiefe 0,70 ppt, SNR 1,4. Bei Phase 0,50 SNR 0,5 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 4,81 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -5,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340215894_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340215894_events.svg)

### TIC 340461602 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Favorit**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 14/14 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 195,187342 d, Epoch = 1571,54712 BTJD, Fenster = 7,97 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 87, 88, 89, 90, 94, 95, 97.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 10, 67. Tiefe 1,19 ± 0,11 ppt, diagnostisches SNR 10,8, medianes Rauschen außerhalb des Fensters 1,30 ppt, reduziertes χ² der Tiefen 2,24. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1571,5471 / 10 / 1,32 ± 0,14; 3133,0459 / 67 / 0,98 ± 0,18.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe 0,19 ppt, SNR 2,1. Bei Phase 0,50 SNR -0,0 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,29 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 6,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1571,5471, 3133,0459. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340461602_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340461602_events.svg)

### TIC 340928613 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Beobachten**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, Hintergrund- oder Zentroidbefund.
- **Daten** · 5/5 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 233,644649 d, Epoch = 1709,80416 BTJD, Fenster = 8,76 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 66. Tiefe 5,64 ± 0,27 ppt, diagnostisches SNR 20,6, medianes Rauschen außerhalb des Fensters 1,95 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3111,6720 / 66 / 5,64 ± 0,27.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe -0,27 ppt, SNR -1,6. Bei Phase 0,50 SNR -0,3 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,81 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3111,6720. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340928613_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_340928613_events.svg)

### TIC 341573000 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund, erhöhtes Blendrisiko.
- **Daten** · 5/5 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 56,060826 d, Epoch = 2439,09305 BTJD, Fenster = 3,04 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 14, 20.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 60. Tiefe 0,39 ± 0,11 ppt, diagnostisches SNR 3,5, medianes Rauschen außerhalb des Fensters 0,56 ppt, reduziertes χ² der Tiefen 0,52. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2943,6405 / 60 / 0,46 ± 0,15; 3336,0663 / 74 / 0,29 ± 0,17.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,50, Tiefe 0,06 ppt, SNR 0,6. Bei Phase 0,50 SNR 0,6 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,7.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,20 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 2,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2943,6405. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: 60.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_341573000_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_341573000_events.svg)

### TIC 349157651 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/44 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 372,936432 d, Epoch = 1535,35458 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 10, 11, 12, 13, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 61, 62, 63, 64, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 95, 96, 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1535,3546 / 8 / 1,98 ± 0,60; 3027,1003 / 63 / 1,19 ± 0,30; 3772,9732 / 90 / 7,68 ± 0,59.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_349157651_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_349157651_events.svg)

### TIC 349533787 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 117,539714 d, Epoch = 1984,93260 BTJD, Fenster = 4,17 h. Fehlende Sektoren (Abruf): 25, 26, 52, 53. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 79, 80.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1984,9326 / 25 / 1,16 ± 0,30.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_349533787_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_349533787_events.svg)

### TIC 350481337 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 236,946878 d, Epoch = 1555,71297 BTJD, Fenster = 8,62 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 28, 30, 31, 32, 33, 34, 35, 36, 37, 38, 61, 62, 63, 64, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 95, 97. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2266,5536 / 35 / 6,36 ± 0,71; 2977,3942 / 61 / 6,53 ± 0,90; 3688,2349 / 87 / 0,19 ± 0,10.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 4,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_350481337_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_350481337_events.svg)

### TIC 350841389 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 250,660911 d, Epoch = 3936,15818 BTJD, Fenster = 2,18 h. Fehlende Sektoren (Abruf): 97. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 28, 29, 30, 31, 32, 33, 34, 35, 37, 38, 39, 61, 62, 63, 64, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 95, 96, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 1,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_350841389_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_350841389_events.svg)

### TIC 352545606 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 116,045059 d, Epoch = 1669,90216 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 13, 27, 94.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1669,9022 / 13 / 0,16 ± 0,12; 3874,7583 / 94 / 0,45 ± 0,13.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_352545606_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_352545606_events.svg)

### TIC 352786602 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 102,319428 d, Epoch = 1851,41499 BTJD, Fenster = 8,21 h. Fehlende Sektoren (Abruf): 17, 57, 84.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2874,6093 / 57 / 0,25 ± 0,09.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_352786602_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_352786602_events.svg)

### TIC 353807040 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 6 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 129,497901 d, Epoch = 1697,26996 BTJD, Fenster = 8,61 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/6 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1826,7679 / 19 / -0,03 ± 0,29; 1956,2658 / 24 / 1,17 ± 0,31; 2603,7553 / 47 / 0,05 ± 0,12; 2862,7511 / 57 / 7,47 ± 1,20; 3380,7427 / 76 / 0,72 ± 0,33; 3510,2406 / 81 / -0,05 ± 0,12.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_353807040_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_353807040_events.svg)

### TIC 353855166 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 14/40 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 300,387274 d, Epoch = 1711,48829 BTJD, Fenster = 8,64 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 54, 55, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 59, 81. Tiefe 0,45 ± 0,04 ppt, diagnostisches SNR 12,3, medianes Rauschen außerhalb des Fensters 0,45 ppt, reduziertes χ² der Tiefen 2,87. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2913,0374 / 59 / 0,38 ± 0,05; 3513,8119 / 81 / 0,51 ± 0,05.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2011,8756 / 26 / 0,20 ± 0,07; 2612,6501 / 48 / 0,01 ± 0,04; 2913,0374 / 59 / 0,24 ± 0,04; 3513,8119 / 81 / 0,15 ± 0,04.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,15, Tiefe 0,05 ppt, SNR 1,5. Bei Phase 0,50 SNR 0,7 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,10 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 7,0. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3513,8119. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_353855166_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_353855166_events.svg)

### TIC 353990274 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 31/31 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 264,024393 d, Epoch = 1705,06884 BTJD, Fenster = 7,86 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 1,60 ± 0,51 ppt, diagnostisches SNR 3,1, medianes Rauschen außerhalb des Fensters 4,84 ppt, reduziertes χ² der Tiefen 0,27. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1705,0688 / 14 / 1,38 ± 0,67; 2761,1664 / 53 / 1,91 ± 0,79.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,80, Tiefe 0,26 ppt, SNR 0,8. Bei Phase 0,50 SNR -0,7 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,39 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_353990274_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_353990274_events.svg)

### TIC 356108698 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/43 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 322,460984 d, Epoch = 1856,17059 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2823,5535 / 55 / 9,90 ± 1,55; 3468,4755 / 79 / 2,01 ± 1,04.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 2,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356108698_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356108698_events.svg)

### TIC 356735969 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 4 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 337,517175 d, Epoch = 1695,91696 BTJD, Fenster = 4,32 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 75, 76, 77, 78, 79, 81, 82, 83, 84, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1695,9170 / 14 / 1,06 ± 0,22; 2033,4341 / 26 / 0,63 ± 0,18; 2708,4685 / 51 / 2,29 ± 0,27; 3383,5028 / 76 / 0,01 ± 0,21.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,50 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356735969_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356735969_events.svg)

### TIC 356784787 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/40 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 256,888887 d, Epoch = 1840,20404 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 54, 55, 56, 57, 58, 59, 73, 74, 75, 76, 77, 78, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1840,2040 / 19 / 0,96 ± 0,12; 2867,7596 / 57 / 0,49 ± 0,25; 3381,5374 / 76 / 0,57 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356784787_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356784787_events.svg)

### TIC 356976911 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, abweichende SAP-Tiefe, unvollständiger FITS-Abruf.
- **Daten** · 16/41 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 290,117131 d, Epoch = 1876,12311 BTJD, Fenster = 7,86 h. Fehlende Sektoren (Abruf): 14, 15, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 41, 47, 49, 50, 51, 52, 53, 54, 55, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 74. Tiefe 3,02 ± 0,21 ppt, diagnostisches SNR 14,1, medianes Rauschen außerhalb des Fensters 1,39 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3326,7088 / 74 / 3,02 ± 0,21.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1876,1231 / 21 / 0,06 ± 0,11; 2746,4745 / 53 / 0,38 ± 0,13; 3326,7088 / 74 / 2,36 ± 0,40; 3616,8259 / 85 / 0,72 ± 0,13.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,40, Tiefe 0,26 ppt, SNR 2,5. Bei Phase 0,50 SNR -4,0 (2 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,24 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 10,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356976911_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_356976911_events.svg)

### TIC 357527549 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „keine klare zentrale Absenkung gegenüber beiden Basislinien“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/41 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 215,227603 d, Epoch = 1720,79416 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 59, 60, 73, 74, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1720,7942 / 15 / 0,26 ± 0,16; 1936,0218 / 23 / 0,17 ± 0,19; 2581,7046 / 47 / 0,59 ± 0,16; 3442,6150 / 78 / 0,38 ± 0,23; 3657,8426 / 86 / 0,15 ± 0,17.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_357527549_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_357527549_events.svg)

### TIC 357950905 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 164,539599 d, Epoch = 2012,07924 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 26, 53, 54, 74, 80, 81.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2012,0792 / 26 / 10,04 ± 1,39; 3492,9356 / 80 / 19,83 ± 5,50.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 0,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_357950905_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_357950905_events.svg)

### TIC 358402454 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 8/34 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 135,618907 d, Epoch = 1331,30142 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 9, 10, 11, 12, 13, 30, 39, 63, 64, 65, 66, 67, 69, 87, 90, 93, 94, 95, 96. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 97, 98.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 31. Tiefe 0,71 ± 0,18 ppt, diagnostisches SNR 3,9, medianes Rauschen außerhalb des Fensters 1,00 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2145,0149 / 31 / 0,71 ± 0,18.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1331,3014 / 1 / 0,35 ± 0,14; 1602,5392 / 11 / 0,26 ± 0,16; 2145,0149 / 31 / 0,61 ± 0,18.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,50 ppt, SNR 3,4. Bei Phase 0,50 SNR 0,1 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,41 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2145,0149. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_358402454_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_358402454_events.svg)

### TIC 359495162 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/30 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 194,745690 d, Epoch = 1864,75860 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 18, 19, 22, 25, 26, 40, 41, 48, 49, 52, 53, 54, 55, 56, 58, 59, 60, 73, 74, 75, 76, 79, 80, 81, 82, 83, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2643,7414 / 49 / 3,76 ± 0,95; 2838,4870 / 56 / 5,67 ± 0,91; 3617,4698 / 85 / 2,98 ± 0,96.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_359495162_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_359495162_events.svg)

### TIC 365942869 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 8/8 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 205,045398 d, Epoch = 1804,83584 BTJD, Fenster = 8,76 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 78, 86. Tiefe 0,94 ± 0,07 ppt, diagnostisches SNR 12,9, medianes Rauschen außerhalb des Fensters 0,85 ppt, reduziertes χ² der Tiefen 2,09. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1804,8358 / 18 / 0,58 ± 0,20; 3445,1990 / 78 / 1,04 ± 0,12; 3650,2444 / 86 / 0,95 ± 0,11.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 0,19 ppt, SNR 3,6. Bei Phase 0,50 SNR 4,7 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,36 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 9,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3650,2444. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_365942869_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_365942869_events.svg)

### TIC 366119074 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, abweichende SAP-Tiefe.
- **Daten** · 25/25 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 200,272373 d, Epoch = 1743,18666 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 75, 82. Tiefe 1,81 ± 0,31 ppt, diagnostisches SNR 5,9, medianes Rauschen außerhalb des Fensters 1,47 ppt, reduziertes χ² der Tiefen 0,00. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2744,5485 / 53 / 1,85 ± 0,85; 3345,3656 / 75 / 1,81 ± 0,44; 3545,6380 / 82 / 1,81 ± 0,49.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,30, Tiefe 0,32 ppt, SNR 1,3. Bei Phase 0,50 SNR -0,9 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,35 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 4,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_366119074_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_366119074_events.svg)

### TIC 366592696 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Favorit**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 15/15 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 192,042517 d, Epoch = 1901,12480 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 57, 78, 85. Tiefe 1,11 ± 0,06 ppt, diagnostisches SNR 17,2, medianes Rauschen außerhalb des Fensters 1,02 ppt, reduziertes χ² der Tiefen 38,66. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2861,3374 / 57 / 0,65 ± 0,10; 3437,4649 / 78 / 1,89 ± 0,11; 3629,5075 / 85 / 0,82 ± 0,14.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 0,06 ppt, SNR 0,9. Bei Phase 0,50 SNR -1,3 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -8,7.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,29 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 13,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2861,3374, 3437,4649, 3629,5075. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_366592696_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_366592696_events.svg)

### TIC 366824976 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/14 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 143,784779 d, Epoch = 1897,38030 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 17, 18, 19, 24, 25, 52, 57, 58, 59, 78, 79, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2903,8737 / 58 / 3,93 ± 1,45; 3479,0129 / 79 / 8,32 ± 2,01; 3622,7976 / 85 / 6,55 ± 2,45.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,35 mit SNR 3,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_366824976_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_366824976_events.svg)

### TIC 367820832 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Favorit**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 10/10 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 152,129422 d, Epoch = 1791,95922 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 18, 79, 85. Tiefe 3,82 ± 0,13 ppt, diagnostisches SNR 28,7, medianes Rauschen außerhalb des Fensters 1,78 ppt, reduziertes χ² der Tiefen 8,46. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,9592 / 18 / 3,39 ± 0,21; 3465,3829 / 79 / 4,81 ± 0,28; 3617,5123 / 85 / 3,68 ± 0,21.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,05, Tiefe 0,60 ppt, SNR 4,8. Bei Phase 0,50 SNR 8,1 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 4,0.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,34 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 20,5. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1791,9592, 3465,3829, 3617,5123. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_367820832_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_367820832_events.svg)

### TIC 367837910 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 38/38 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 294,902458 d, Epoch = 1871,49991 BTJD, Fenster = 8,76 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 75. Tiefe 2,27 ± 0,47 ppt, diagnostisches SNR 4,9, medianes Rauschen außerhalb des Fensters 1,74 ppt, reduziertes χ² der Tiefen 1,07. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1871,4999 / 21 / 2,62 ± 0,88; 3346,0122 / 75 / 2,01 ± 0,56; 3640,9147 / 86 / 6,58 ± 3,26.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,40, Tiefe 0,23 ppt, SNR 1,0. Bei Phase 0,50 SNR -0,3 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,9.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,38 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,7. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_367837910_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_367837910_events.svg)

### TIC 368185632 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/11 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 84,170180 d, Epoch = 1693,43375 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 14, 20, 21, 26, 40, 41, 47, 53, 60, 73, 74.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1693,4337 / 14 / 0,84 ± 0,28; 1861,7741 / 20 / 0,53 ± 0,17; 2030,1145 / 26 / -0,05 ± 0,21; 2955,9864 / 60 / -0,08 ± 0,07; 3292,6672 / 73 / 1,46 ± 0,22.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,80 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_368185632_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_368185632_events.svg)

### TIC 370039529 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/42 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 227,776991 d, Epoch = 1490,46325 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 27, 28, 29, 30, 31, 32, 33, 34, 35, 36, 37, 38, 39, 61, 63, 64, 65, 66, 67, 68, 69, 87, 88, 89, 90, 93, 94, 95, 96.
- **Faltung und Form** · Publizierter Transitzoom: schmaler zentraler Einbruch, Form mehrdeutig (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3084,9022 / 65 / 0,18 ± 0,14; 3768,2332 / 90 / 0,95 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 1,4. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_370039529_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_370039529_events.svg)

### TIC 370716860 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 269,608567 d, Epoch = 1769,94465 BTJD, Fenster = 1,83 h. Fehlende Sektoren (Abruf): 16, 56, 57, 76, 77, 83, 84.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2848,3789 / 56 / 1,22 ± 0,16; 3387,5961 / 76 / 0,88 ± 0,16.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 0,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_370716860_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_370716860_events.svg)

### TIC 371708452 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/11 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 116,715677 d, Epoch = 1891,51349 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 19, 20, 25, 26, 40, 53, 59, 60, 73, 79, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2008,2292 / 25 / 0,69 ± 0,24; 2941,9546 / 60 / -0,01 ± 0,22; 3292,1016 / 73 / 1,31 ± 0,26.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 0,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_371708452_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_371708452_events.svg)

### TIC 372361075 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 138,849670 d, Epoch = 1759,15404 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 13, 27, 67, 94. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 101, 102, 104.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2036,8534 / 27 / 0,17 ± 0,03; 3147,6507 / 67 / 0,24 ± 0,07.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_372361075_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_372361075_events.svg)

### TIC 373015604 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 92,404991 d, Epoch = 1643,08651 BTJD, Fenster = 1,38 h. Fehlende Sektoren (Abruf): 12, 13, 39, 66. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 100.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2382,3264 / 39 / 0,33 ± 0,11.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_373015604_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_373015604_events.svg)

### TIC 374170940 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 94,957116 d, Epoch = 1652,08891 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 12, 13, 27, 39, 65, 66, 67. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 94.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1652,0889 / 12 / 0,29 ± 0,11; 3076,4457 / 65 / 1,10 ± 0,20.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_374170940_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_374170940_events.svg)

### TIC 376591561 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Zweifel**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 11/11 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 200,253021 d, Epoch = 1857,43865 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 20, 79, 86. Tiefe 2,36 ± 0,15 ppt, diagnostisches SNR 15,7, medianes Rauschen außerhalb des Fensters 1,87 ppt, reduziertes χ² der Tiefen 1,88. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1857,4387 / 20 / 1,62 ± 0,41; 3459,4628 / 79 / 2,49 ± 0,23; 3659,7158 / 86 / 2,45 ± 0,23.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 2,34 ppt, SNR 11,4. Bei Phase 0,50 SNR 4,2 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,06 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 9,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3459,4628, 3659,7158. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_376591561_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_376591561_events.svg)

### TIC 376871934 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund.
- **Daten** · 43/43 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 238,628193 d, Epoch = 1718,20014 BTJD, Fenster = 6,05 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 5 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 76. Tiefe 0,62 ± 0,11 ppt, diagnostisches SNR 5,6, medianes Rauschen außerhalb des Fensters 1,57 ppt, reduziertes χ² der Tiefen 1,92. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1718,2001 / 15 / 0,28 ± 0,21; 1956,8283 / 24 / 0,59 ± 0,23; 2672,7129 / 50 / 0,69 ± 0,24; 3388,5975 / 76 / 1,41 ± 0,35; 3627,2257 / 85 / 0,67 ± 0,27.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,40, Tiefe 0,57 ppt, SNR 3,3. Bei Phase 0,50 SNR -0,6 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 1,4.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,23 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3388,5975. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_376871934_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_376871934_events.svg)

### TIC 376973804 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, geringes diagnostisches Falt-SNR.
- **Daten** · 31/31 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 208,661977 d, Epoch = 1794,30963 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 25. Tiefe 0,42 ± 0,11 ppt, diagnostisches SNR 4,0, medianes Rauschen außerhalb des Fensters 1,05 ppt, reduziertes χ² der Tiefen 1,11. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2002,9716 / 25 / 0,63 ± 0,20; 2837,6195 / 56 / 0,25 ± 0,17; 3463,6054 / 79 / 0,46 ± 0,20.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,30, Tiefe 0,14 ppt, SNR 1,3. Bei Phase 0,50 SNR -1,0 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: -0,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,14 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_376973804_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_376973804_events.svg)

### TIC 377292963 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, zusätzlicher Phaseneinbruch, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 40/40 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 297,256159 d, Epoch = 1839,75924 BTJD, Fenster = 7,86 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 19, 41, 52. Tiefe 1,61 ± 0,07 ppt, diagnostisches SNR 22,0, medianes Rauschen außerhalb des Fensters 1,06 ppt, reduziertes χ² der Tiefen 13,99. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1839,7592 / 19 / 1,78 ± 0,11; 2434,2716 / 41 / 1,19 ± 0,11; 2731,5277 / 52 / 2,34 ± 0,21.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 0,48 ppt, SNR 8,8. Bei Phase 0,50 SNR 0,3 (5 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 3,7.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,99 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 4. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 12,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2731,5277. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_377292963_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_377292963_events.svg)

### TIC 379321961 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Zu wenige verwertbare oder eigenständig signifikante Transitfenster für einen Wiederholungsnachweis. Ein zusätzlicher beobachteter Transit ist entscheidend.
- **Daten** · 6/6 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 89,131640 d, Epoch = 1861,02497 BTJD, Fenster = 6,90 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 1,72 ± 0,82 ppt, diagnostisches SNR 2,1, medianes Rauschen außerhalb des Fensters 2,07 ppt, reduziertes χ² der Tiefen 0,04. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2930,6046 / 59 / 1,93 ± 1,30; 3465,3945 / 79 / 1,58 ± 1,05.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,85, Tiefe 1,22 ppt, SNR 1,5. Bei Phase 0,50 SNR -0,4 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,26 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_379321961_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_379321961_events.svg)

### TIC 381858289 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 143,131621 d, Epoch = 1460,53165 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 1, 27, 67, 68. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 94, 95, 102, 103, 104.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3178,1111 / 68 / 0,42 ± 0,15.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_381858289_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_381858289_events.svg)

### TIC 387758786 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 13/18 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 129,735865 d, Epoch = 1748,39345 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 16, 17, 18, 24, 25.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 59, 78, 83. Tiefe 0,87 ± 0,11 ppt, diagnostisches SNR 8,2, medianes Rauschen außerhalb des Fensters 1,40 ppt, reduziertes χ² der Tiefen 4,81. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2916,0162 / 59 / 0,68 ± 0,18; 3434,9597 / 78 / 0,60 ± 0,19; 3564,6956 / 83 / 1,34 ± 0,19.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2007,8652 / 25 / 0,25 ± 0,14; 2916,0162 / 59 / 0,42 ± 0,15; 3434,9597 / 78 / 0,43 ± 0,19; 3564,6956 / 83 / 0,71 ± 0,18.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,48 ppt, SNR 3,9. Bei Phase 0,50 SNR 1,2 (4 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: -3,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,40 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3564,6956. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_387758786_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_387758786_events.svg)

### TIC 388198210 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, abweichende SAP-Tiefe.
- **Daten** · 18/18 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 209,401499 d, Epoch = 1407,86562 BTJD, Fenster = 8,76 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 89, 93, 95, 96, 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 65. Tiefe 7,52 ± 0,32 ppt, diagnostisches SNR 23,3, medianes Rauschen außerhalb des Fensters 1,74 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3083,0776 / 65 / 7,52 ± 0,32.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,42 ppt, SNR 2,7. Bei Phase 0,50 SNR -0,2 (1 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,11 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 11,9. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_388198210_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_388198210_events.svg)

### TIC 388301196 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 79,742730 d, Epoch = 1746,35139 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 16, 17, 24, 57, 77, 84.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1746,3514 / 16 / 0,18 ± 0,07; 2862,7496 / 57 / 0,99 ± 0,15; 3420,9487 / 77 / 0,07 ± 0,05.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 2,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_388301196_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_388301196_events.svg)

### TIC 394416151 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, nicht aufgelöst, zusätzlicher Phaseneinbruch, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 2/2 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 109,670327 d, Epoch = 2036,67411 BTJD, Fenster = 10,61 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 94, 101, 103, 104.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: nicht aufgelöst.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 67. Tiefe 2,62 ± 0,28 ppt, diagnostisches SNR 9,4, medianes Rauschen außerhalb des Fensters 1,26 ppt, reduziertes χ² der Tiefen nicht messbar. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3133,3774 / 67 / 2,62 ± 0,28.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 0,58 ppt, SNR 7,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,95 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 7,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3133,3774. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_394416151_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_394416151_events.svg)

### TIC 397132679 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 11/11 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 108,669892 d, Epoch = 1836,08098 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 59, 79. Tiefe 1,77 ± 0,22 ppt, diagnostisches SNR 8,0, medianes Rauschen außerhalb des Fensters 1,45 ppt, reduziertes χ² der Tiefen 5,76. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1836,0810 / 19 / 0,90 ± 0,35; 2922,7799 / 59 / 2,70 ± 0,41; 3466,1294 / 79 / 1,96 ± 0,39.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,50, Tiefe 0,55 ppt, SNR 1,7. Bei Phase 0,50 SNR 1,7 (2 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,6.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,58 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,6. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3466,1294. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_397132679_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_397132679_events.svg)

### TIC 397139411 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/12 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 261,337979 d, Epoch = 1885,06149 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 19, 20, 25, 26, 40, 52, 53, 59, 60, 73, 79, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2407,7375 / 40 / 0,64 ± 0,22; 2930,4134 / 59 / 2,01 ± 0,45; 3453,0894 / 79 / 2,05 ± 0,20.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 2,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_397139411_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_397139411_events.svg)

### TIC 397367857 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 0 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 91,461115 d, Epoch = 1790,74221 BTJD, Fenster = 2,88 h. Fehlende Sektoren (Abruf): 18, 42, 43, 44, 58, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2522,4311 / 44 / 0,49 ± 0,30; 2888,2756 / 58 / -0,05 ± 0,10; 3619,9645 / 85 / -0,00 ± 0,11.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 2,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_397367857_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_397367857_events.svg)

### TIC 398305344 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 8/11 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 101,940897 d, Epoch = 1883,66857 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 24, 52, 53.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 58, 73, 85. Tiefe 9,65 ± 0,86 ppt, diagnostisches SNR 11,2, medianes Rauschen außerhalb des Fensters 6,78 ppt, reduziertes χ² der Tiefen 11,93. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2903,0775 / 58 / 14,90 ± 2,64; 3310,8411 / 73 / 27,62 ± 4,31; 3616,6638 / 85 / 8,15 ± 0,94.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2903,0775 / 58 / 2,79 ± 0,85; 3310,8411 / 73 / 2,34 ± 0,90; 3616,6638 / 85 / 4,72 ± 1,34.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,30, Tiefe 6,33 ppt, SNR 8,3. Bei Phase 0,50 SNR -7,8 (2 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 3,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: -4,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 13,00 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 10,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2903,0775, 3310,8411, 3616,6638. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: 73, 85.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_398305344_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_398305344_events.svg)

### TIC 399733476 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 147,933430 d, Epoch = 1439,74812 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 3, 30, 42, 43, 70.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2475,2821 / 43 / 0,14 ± 0,08; 3214,9493 / 70 / 0,88 ± 0,27.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_399733476_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_399733476_events.svg)

### TIC 404105081 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/12 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 123,208746 d, Epoch = 1833,01831 BTJD, Fenster = 8,95 h. Fehlende Sektoren (Abruf): 16, 17, 18, 24, 56, 57, 58, 76, 78, 83, 84, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1956,2271 / 24 / 2,78 ± 0,36; 3434,7320 / 78 / 1,48 ± 0,25.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_404105081_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_404105081_events.svg)

### TIC 405504412 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. In den abrufbaren Originalen sind 1 Transitfenster messbar, in den veröffentlichten Ereignismessungen 3. Zunächst die fehlenden Sektoren nachmessen, dann den Bedarf für weitere Beobachtungen beurteilen.
- **Daten** · 7/10 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 89,092943 d, Epoch = 1762,55331 BTJD, Fenster = 3,87 h. Fehlende Sektoren (Abruf): 48, 49, 50. 1 archivseitige Dateien mit abweichender SHA-256.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe -0,01 ± 0,06 ppt, diagnostisches SNR -0,2, medianes Rauschen außerhalb des Fensters 0,38 ppt, reduziertes χ² der Tiefen nicht messbar. 2 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 3366,2263 / 75 / -0,01 ± 0,06.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1762,5533 / 16 / 0,63 ± 0,08; 1940,7392 / 23 / 0,75 ± 0,18; 3366,2263 / 75 / 0,05 ± 0,06.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,15, Tiefe 0,13 ppt, SNR 2,4. Bei Phase 0,50 SNR 0,8 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,55 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,26 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -0,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_405504412_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_405504412_events.svg)

### TIC 407123648 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/4 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 128,703500 d, Epoch = 1637,74423 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 12, 39, 65, 66. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93, 100, 101, 102.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1637,7442 / 12 / 4,80 ± 1,31.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,70 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_407123648_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_407123648_events.svg)

### TIC 407544108 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/11 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 175,834208 d, Epoch = 1819,45592 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 16, 17, 24, 56, 57, 58, 76, 77, 78, 83, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2874,4612 / 57 / 0,19 ± 0,05; 3401,9638 / 77 / 0,14 ± 0,04; 3577,7980 / 83 / 0,19 ± 0,04.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_407544108_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_407544108_events.svg)

### TIC 415634814 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 90,091360 d, Epoch = 1900,07214 BTJD, Fenster = 8,11 h. Fehlende Sektoren (Abruf): 20, 44, 45, 47, 71, 72, 1751.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2530,7117 / 45 / 0,99 ± 0,31; 3251,4425 / 71 / 0,44 ± 0,21; 4062,2648 / 1751 / 1,60 ± 0,20.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 3,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_415634814_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_415634814_events.svg)

### TIC 415733394 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Zweifel**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund.
- **Daten** · 9/9 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 178,690803 d, Epoch = 1688,49778 BTJD, Fenster = 11,23 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 6 verwertbare Fenster, 6 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 14, 20, 40, 47, 53, 73. Tiefe 20,86 ± 1,11 ppt, diagnostisches SNR 18,8, medianes Rauschen außerhalb des Fensters 20,69 ppt, reduziertes χ² der Tiefen 12,12. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1688,4978 / 14 / 22,09 ± 1,44; 1867,1886 / 20 / 55,57 ± 8,27; 2403,2610 / 40 / 37,05 ± 5,39; 2581,9518 / 47 / 12,22 ± 1,99; 2760,6426 / 53 / 37,55 ± 6,99; 3296,7150 / 73 / 67,83 ± 15,95.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,95, Tiefe 6,25 ppt, SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: -3,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 32,71 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 0,1. Hintergrund-/Zentroidauffälligkeiten bei BTJD 1867,1886, 2403,2610, 3296,7150. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_415733394_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_415733394_events.svg)

### TIC 416689347 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 8/8 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 104,402032 d, Epoch = 1787,37875 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 56, 75, 83. Tiefe 1,72 ± 0,22 ppt, diagnostisches SNR 7,7, medianes Rauschen außerhalb des Fensters 1,21 ppt, reduziertes χ² der Tiefen 1,50. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2831,3991 / 56 / 2,30 ± 0,45; 3353,4092 / 75 / 1,80 ± 0,40; 3562,2133 / 83 / 1,35 ± 0,33.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,10, Tiefe 1,05 ppt, SNR 4,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,5.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,84 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 6,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3353,4092. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_416689347_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_416689347_events.svg)

### TIC 417617494 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/15 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 280,193980 d, Epoch = 1792,06006 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 18, 19, 20, 25, 26, 40, 47, 52, 53, 59, 60, 73, 74, 79, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1792,0601 / 18 / 0,89 ± 0,37; 2912,8360 / 59 / 0,21 ± 0,15; 3473,2239 / 79 / 1,89 ± 0,41.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_417617494_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_417617494_events.svg)

### TIC 417772501 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 111,499777 d, Epoch = 1940,61915 BTJD, Fenster = 8,27 h. Fehlende Sektoren (Abruf): 20, 40, 47, 53, 60, 74. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 14.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2944,1171 / 60 / 2,06 ± 0,52.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,25 mit SNR 2,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_417772501_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_417772501_events.svg)

### TIC 420174351 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 0 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/38 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 197,196276 d, Epoch = 1759,85223 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 40, 41, 47, 48, 49, 50, 52, 53, 54, 55, 56, 57, 59, 60, 73, 74, 75, 77, 79, 80, 81, 82, 83, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1759,8522 / 16 / 2,04 ± 1,31; 1957,0485 / 24 / 2,16 ± 0,80; 2943,0299 / 60 / 0,38 ± 0,84; 3337,4224 / 74 / -0,04 ± 0,09; 3534,6187 / 82 / 0,45 ± 0,33.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 2,2. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_420174351_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_420174351_events.svg)

### TIC 420658458 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/12 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 75,979876 d, Epoch = 1861,87541 BTJD, Fenster = 4,17 h. Fehlende Sektoren (Abruf): 18, 19, 25, 26, 53, 58, 59, 73, 78, 79, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2013,8352 / 26 / 0,45 ± 0,10; 3457,4528 / 79 / 0,29 ± 0,05.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 4,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_420658458_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_420658458_events.svg)

### TIC 420731335 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 1 eigenständig signifikante Ereignisse, Nachweis in 1 Sektoren, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 7/11 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 157,533087 d, Epoch = 1840,34502 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 19, 20, 25, 26.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 1 verwertbare Fenster, 1 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 60. Tiefe 2,24 ± 0,22 ppt, diagnostisches SNR 10,2, medianes Rauschen außerhalb des Fensters 1,76 ppt, reduziertes χ² der Tiefen nicht messbar. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2943,0766 / 60 / 2,24 ± 0,22.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1840,3450 / 19 / 1,05 ± 0,31; 1997,8781 / 25 / 0,53 ± 0,15; 2943,0766 / 60 / 0,67 ± 0,36.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,55, Tiefe 0,31 ppt, SNR 1,7. Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 3,1. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 1,88 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 1. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 1,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2943,0766. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_420731335_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_420731335_events.svg)

### TIC 424388719 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/38 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 217,220331 d, Epoch = 1839,98784 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 23, 24, 25, 26, 40, 41, 47, 48, 49, 50, 51, 52, 53, 54, 55, 56, 57, 58, 60, 74, 75, 76, 78, 80, 81, 82, 83, 84, 85, 86. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 73.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1839,9878 / 19 / 3,34 ± 1,02; 3360,5302 / 75 / 3,45 ± 0,84; 3577,7505 / 83 / 1,69 ± 0,30.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,40 mit SNR 3,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_424388719_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_424388719_events.svg)

### TIC 425861843 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/2 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 248,837221 d, Epoch = 1634,58115 BTJD, Fenster = 7,30 h. Fehlende Sektoren (Abruf): 12, 39.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1634,5811 / 12 / 0,43 ± 0,16; 2381,0928 / 39 / 0,36 ± 0,14.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_425861843_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_425861843_events.svg)

### TIC 426150508 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 2 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/8 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 187,264756 d, Epoch = 1938,22849 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 18, 42, 43, 44, 58, 70, 71, 85.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3249,0818 / 71 / 0,18 ± 0,10; 3623,6113 / 85 / 3,06 ± 0,34.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,15 mit SNR 2,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_426150508_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_426150508_events.svg)

### TIC 436248822 · OPT_HZ_INNEN
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/3 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 59,453825 d, Epoch = 1525,01266 BTJD, Fenster = 1,20 h. Fehlende Sektoren (Abruf): 6, 71, 72. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 98.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung, Flanken asymmetrisch (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 3249,1736 / 71 / 2,64 ± 0,41.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 1,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_436248822_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_436248822_events.svg)

### TIC 436945778 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/5 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 91,619226 d, Epoch = 2503,98569 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 44, 45, 71, 72, 1751.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2503,9857 / 44 / 0,27 ± 0,09; 3236,9395 / 71 / 0,19 ± 0,12; 4061,5125 / 1751 / 0,35 ± 0,11.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,45 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_436945778_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_436945778_events.svg)

### TIC 441593323 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 5 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/7 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 92,729177 d, Epoch = 1928,77407 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 20, 26, 40, 53, 60, 73, 74.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/5 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2021,5032 / 26 / 0,59 ± 0,18; 2392,4199 / 40 / -0,07 ± 0,14; 2763,3367 / 53 / 1,76 ± 0,70; 2948,7950 / 60 / 0,47 ± 0,25; 3319,7117 / 74 / 0,38 ± 0,15.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,85 mit SNR 0,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441593323_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441593323_events.svg)

### TIC 441732126 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 15/38 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 149,293514 d, Epoch = 1787,20655 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 40, 47, 48, 49, 50, 51, 52, 53, 55, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 56, 83. Tiefe 1,19 ± 0,14 ppt, diagnostisches SNR 8,5, medianes Rauschen außerhalb des Fensters 1,56 ppt, reduziertes χ² der Tiefen 3,69. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2832,2611 / 56 / 1,05 ± 0,16; 3578,7287 / 83 / 1,70 ± 0,30.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1936,5001 / 23 / 0,32 ± 0,17; 2682,9676 / 50 / 0,62 ± 0,15; 2832,2611 / 56 / 0,68 ± 0,23; 3578,7287 / 83 / 1,07 ± 0,49.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,55, Tiefe 0,24 ppt, SNR 3,2. Bei Phase 0,50 SNR -2,9 (2 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,65 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: -1,9.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,64 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 8,3. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2832,2611, 3578,7287. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441732126_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441732126_events.svg)

### TIC 441790989 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, geringes diagnostisches Falt-SNR, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 30/41 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 286,957680 d, Epoch = 1919,18769 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 14, 15, 16, 17, 18, 19, 20, 21, 22, 24, 26.
- **Faltung und Form** · Publizierter Transitzoom: keine klare zentrale Absenkung gegenüber beiden Basislinien (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 75, 86. Tiefe 1,15 ± 0,14 ppt, diagnostisches SNR 8,0, medianes Rauschen außerhalb des Fensters 1,75 ppt, reduziertes χ² der Tiefen 0,25. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2780,0607 / 54 / 0,98 ± 0,34; 3353,9761 / 75 / 1,25 ± 0,21; 3640,9338 / 86 / 1,11 ± 0,25.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/4 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1919,1877 / 22 / 0,37 ± 0,13; 2780,0607 / 54 / 0,52 ± 0,32; 3353,9761 / 75 / 0,63 ± 0,27; 3640,9338 / 86 / 0,78 ± 0,20.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,75, Tiefe 0,34 ppt, SNR 3,2. Bei Phase 0,50 SNR -1,7 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,20 mit SNR 1,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,2.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,40 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: -2,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD 3353,9761, 3640,9338. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441790989_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441790989_events.svg)

### TIC 441794714 · KONSERVATIVE_HZ
**Beobachten** · bisher **Eigene Prüfung**. Die veröffentlichten Ereignismessungen decken 0 Fenster ab. 0 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/1 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 129,055043 d, Epoch = 2023,12956 BTJD, Fenster = 1,51 h. Fehlende Sektoren (Abruf): 26.
- **Faltung und Form** · Publizierter Transitzoom: Transitmitte oder beidseitige Basislinie im Plot unzureichend besetzt (Messpunktwolke). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 0/0 mit SNR ≥ 3.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441794714_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_441794714_events.svg)

### TIC 445800588 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Offene Befunde: 2 eigenständig signifikante Ereignisse, Hintergrund- oder Zentroidbefund, unvollständiger FITS-Abruf.
- **Daten** · 8/11 publizierte FITS-Produkte abrufbar. FITS teilweise verfügbar. P = 116,446645 d, Epoch = 1895,33578 BTJD, Fenster = 10,61 h. Fehlende Sektoren (Abruf): 19, 20, 26.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 60, 73. Tiefe 2,05 ± 0,13 ppt, diagnostisches SNR 15,5, medianes Rauschen außerhalb des Fensters 1,76 ppt, reduziertes χ² der Tiefen 0,61. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2943,3556 / 60 / 2,18 ± 0,21; 3292,6955 / 73 / 1,97 ± 0,17.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2011,7824 / 26 / 0,92 ± 0,32; 2943,3556 / 60 / 0,47 ± 0,21; 3292,6955 / 73 / 0,81 ± 0,25.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,45, Tiefe 0,56 ppt, SNR 4,8. Bei Phase 0,50 SNR -5,5 (1 Fenster). Ergänzend stärkster publizierter Phasenpunkt 0,30 mit SNR 1,3. Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,8.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,85 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 3. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2943,3556, 3292,6955. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_445800588_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_445800588_events.svg)

### TIC 453287630 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 2 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/6 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 65,516124 d, Epoch = 1614,17425 BTJD, Fenster = 8,44 h. Fehlende Sektoren (Abruf): 11, 12, 37, 38, 39, 66.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/2 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2334,8516 / 38 / 1,72 ± 0,19; 3121,0451 / 66 / 0,87 ± 0,24.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,35 mit SNR 1,8. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_453287630_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_453287630_events.svg)

### TIC 453514780 · KONSERVATIVE_HZ
**Eigene Zweifel** · bisher **Eigene Prüfung**. Wiederholte transitsynchrone Hintergrund- oder Zentroidänderungen und ein Widerspruch zwischen SAP und PDCSAP stützen einen instrumentellen oder fremden Ursprung.
- **Daten** · 8/8 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 187,955632 d, Epoch = 1768,24082 BTJD, Fenster = 11,23 h. Zusätzlich schon im publizierten Produktsatz fehlend: Sektoren 93.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 2 verwertbare Fenster, 2 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 37, 65. Tiefe 0,68 ± 0,06 ppt, diagnostisches SNR 11,9, medianes Rauschen außerhalb des Fensters 0,60 ppt, reduziertes χ² der Tiefen 27,49. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 2332,1077 / 37 / 0,41 ± 0,08; 3083,9302 / 65 / 1,01 ± 0,08.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,08 ppt, SNR 1,7. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,19 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 0. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 12,8. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2332,1077, 3083,9302. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_453514780_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_453514780_events.svg)

### TIC 459928783 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 3 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/11 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 359,160479 d, Epoch = 1853,14414 BTJD, Fenster = 8,64 h. Fehlende Sektoren (Abruf): 14, 20, 26, 40, 47, 53, 59, 60, 73, 74, 79.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 3/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1853,1441 / 20 / 1,70 ± 0,43; 2930,6256 / 59 / 1,95 ± 0,65; 3289,7861 / 73 / 2,49 ± 0,28.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,60 mit SNR 1,0. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_459928783_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_459928783_events.svg)

### TIC 467331893 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Eigene Prüfung**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 1 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/17 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 374,956267 d, Epoch = 1792,04454 BTJD, Fenster = 11,23 h. Fehlende Sektoren (Abruf): 17, 18, 19, 24, 25, 26, 52, 57, 58, 59, 73, 77, 78, 79, 84, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1792,0445 / 18 / 0,28 ± 0,09; 2916,9133 / 59 / 0,40 ± 0,14; 3291,8696 / 73 / 0,54 ± 0,18.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,10 mit SNR 3,5. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_467331893_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_467331893_events.svg)

### TIC 470085893 · KONSERVATIVE_HZ
**Eigene Prüfung** · bisher **Favorit**. Die veröffentlichte Kurve zeigt „zentrale Absenkung mit beidseitigen Flanken“. Im veröffentlichten Ereignisdatensatz erreichen 2 von 3 Fenstern SNR ≥ 3. Tiefe, alternative Phasen und Instrumentdiagnostik erfordern den erneuten Abruf der Originale.
- **Daten** · 0/15 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 174,248752 d, Epoch = 1897,81073 BTJD, Fenster = 7,97 h. Fehlende Sektoren (Abruf): 18, 19, 24, 25, 26, 52, 53, 58, 59, 60, 73, 78, 79, 85, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 2/3 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 2943,3032 / 60 / 1,26 ± 0,20; 3291,8007 / 73 / 0,76 ± 0,36; 3466,0495 / 79 / 2,43 ± 0,72.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,90 mit SNR 3,9. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470085893_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470085893_events.svg)

### TIC 470148871 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: 0 eigenständig signifikante Ereignisse, Nachweis in 0 Sektoren, geringes diagnostisches Falt-SNR, kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Daten** · 15/15 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 115,449819 d, Epoch = 1791,07676 BTJD, Fenster = 10,61 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: kein symmetrisch zentrierter Einbruch nach dem Profiltest.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 0 mit SNR ≥ 3 nach Rauschskalierung in Sektoren keine. Tiefe 2,40 ± 0,70 ppt, diagnostisches SNR 3,4, medianes Rauschen außerhalb des Fensters 1,53 ppt, reduziertes χ² der Tiefen 1,93. 1 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1791,0768 / 18 / 3,32 ± 1,25; 2021,9764 / 26 / -0,32 ± 1,56; 3291,9244 / 73 / 2,94 ± 1,01.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,30, Tiefe 1,24 ppt, SNR 1,6. Bei Phase 0,50 SNR 0,1 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,7.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 2,10 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 4. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 3,2. Hintergrund-/Zentroidauffälligkeiten bei BTJD keine. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- **Grenze** · Kein eigenständig signifikanter Transit in den abgedeckten Fenstern. Die Diagnose gilt bei der im Ereignisprotokoll angegebenen Empfindlichkeit.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470148871_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470148871_events.svg)

### TIC 470150601 · OPT_HZ_INNEN
**Eigene Prüfung** · bisher **Favorit**. Offene Befunde: Tiefenstreuung zwischen Ereignissen, Hintergrund- oder Zentroidbefund, abweichende SAP-Tiefe.
- **Daten** · 16/16 publizierte FITS-Produkte abrufbar. FITS-Satz vollständig abgerufen. P = 122,023906 d, Epoch = 1799,02754 BTJD, Fenster = 8,44 h.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige lokale Faltung: zentrierter Einbruch mit beidseitiger Basislinie.
- **Einzelereignisse und Rauschen** · 3 verwertbare Fenster, 3 mit SNR ≥ 3 nach Rauschskalierung in Sektoren 18, 58, 85. Tiefe 1,07 ± 0,09 ppt, diagnostisches SNR 11,7, medianes Rauschen außerhalb des Fensters 0,99 ppt, reduziertes χ² der Tiefen 6,99. 0 unzureichend besetzte Fenster.
  - BTJD / Sektor / Tiefe ± Fehler (ppt): 1799,0275 / 18 / 1,06 ± 0,14; 2897,2427 / 58 / 1,64 ± 0,19; 3629,3861 / 85 / 0,73 ± 0,15.
- **Sekundäreinbrüche** · Stärkster wiederholt abgedeckter Phasenpunkt 0,90, Tiefe 0,14 ppt, SNR 1,8. Bei Phase 0,50 SNR 0,1 (3 Fenster). Gerade–ungerade diagnostische Tiefendifferenz in σ: 0,1.
- **Variabilität und Systematik** · Robuste PDCSAP-Streuung der 6-h-Mediane 0,20 ppt. Zentrale Fenster mit markierten Kadenzpunkten: 2. SAP–PDCSAP-Tiefendifferenz (PDCSAP minus SAP) in σ: 5,4. Hintergrund-/Zentroidauffälligkeiten bei BTJD 2897,2427. Sektoren mit CROWDSAP < 0,65 unter den Nachweisen: keine.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470150601_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470150601_events.svg)

### TIC 470240686 · KONSERVATIVE_HZ
**Beobachten** · bisher **Beobachten**. Die veröffentlichten Ereignismessungen decken 1 Fenster ab. 1 davon erreichen SNR ≥ 3. Für eine Prüfung der Wiederholung fehlt weitere TESS-Abdeckung.
- **Daten** · 0/11 publizierte FITS-Produkte abrufbar. FITS fehlen. P = 231,350026 d, Epoch = 1839,72635 BTJD, Fenster = 8,76 h. Fehlende Sektoren (Abruf): 18, 19, 24, 25, 26, 52, 58, 73, 78, 79, 86.
- **Faltung und Form** · Publizierter Transitzoom: zentrale Absenkung mit beidseitigen Flanken (Medianmarken). Unabhängige Faltung aus FITS nicht verfügbar.
- **Einzelereignisse und Rauschen** · Keine unabhängige Tiefen- oder Streuungsmessung verfügbar.
  - Publizierte Einzelmessungen als Zusatzbeleg: 1/1 mit SNR ≥ 3. BTJD / Sektor / Tiefe ± Fehler (ppt): 1839,7263 / 19 / 5,94 ± 1,34.
- **Sekundäreinbrüche** · Keine unabhängige Sekundärphase mit mindestens zwei Fenstern messbar. Ergänzend stärkster publizierter Phasenpunkt 0,75 mit SNR 1,6. Gerade–ungerade diagnostische Tiefendifferenz in σ: nicht messbar.
- **Variabilität und Systematik** · Ohne Originalprodukte sind Hintergrund, Zentroid, SAP-Abgleich und Sterntätigkeit in dieser Sichtung nicht belastbar beurteilbar.
- [TESS-Photometrie und Phasenfaltung](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470240686_lightcurve.png) · [Einzelereignisplot](https://github.com/CitizenSky/kwarves/blob/7802779f876eb5dd4bfe988a6e5216e47ce89eb9/dashboard/lightcurves/v3_TIC_470240686_events.svg)

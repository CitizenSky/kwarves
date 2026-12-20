# PLATO in Kwarves

Stand: 2026-12-02. Ziel: eine gemeinsame Plattform aus Gaia DR3/DR4, TESS und PLATO für erdgroße
Planeten in der habitablen Zone von K-Sternen.

## Datenarten

| Art | Quelle | Stand |
|---|---|---|
| Katalog, verfügbar | LOPS2PIC2.2.0.1 im PLATO ArXiv (PAX), Tabelle `pic_go.pic_target_go` | 289.253 Zielsterne des ersten Langzeitfelds LOPS2, Stand 05.02.2026 |
| Katalog, verfügbar | asPIC1.1 (Montalto et al. 2021, VizieR J/A+A/653/A98, MAST HLSP) | ganzer Himmel, 2,7 Mio. Sterne, auf Gaia DR2 basierend |
| Simulation | PSLS (PyPI), PlatoSim/PLATOnium (Zugang auf Anfrage), PlatoSim_FieldGen | Testdaten, keine Beobachtungen |
| Zukünftige Beobachtung | PLATO-Lichtkurven (L1/L2) über PAX | Start voraussichtlich 2027; erste Produkte etwa neun Monate nach dem ersten Quartal |

## Zugriff

- TAP/ADQL ohne Login: `https://pax.esac.esa.int/tap/tap/sync` (Schemas `pic_go`, `uplink_sps`).
- Python: `astroquery.esa.plato` (`search_pic_target_go`, `search_pic_contaminant_go`).
- Dateien laut `uplink_sps.pic_file`: Zielsterne (98 MB), Kontaminanten (19,8 GB),
  Data Definition und Release Notes (PDF).
- Abgleich: PIC-Spalte `StarName` = `Gaia DR3 <source_id>`, also derselbe Schlüssel wie bei Gaia DR3/DR4 und TIC.
- Bit-Masken nach dem LOPS2PIC2.2.0.1 Data Definition Document (02.02.2026). Das Rauschen
  `BOLrandomSysNSRNCAM_T` gilt auf Systemebene für die tatsächlich beobachtenden Kameras (Note 7).

## Skripte

- `special/plato_pic.py`: Flags entschlüsseln, Erd-SNR, Status (`OBSERVED_IN_LOPS2`, `IN_PIC_CAMERA_GAP`, `NOT_IN_PIC`).
- `special/run_plato_pic.py`: Abgleich aller Dashboard-Kandidaten in kleinen ADQL-Abfragen (150 IDs je Abfrage).
  `--publish-summary` schreibt `plato_pic_results.json` hierher.
- `main/publish_plato_pic.py`: trägt `platoPic` ins Dashboard ein. Läuft als Schritt von
  `run_project_reassessment.py` (seit 02.12.2026 veröffentlicht).
- Dashboard: Filter „PLATO-Feld“, Badge „PL“, PLATO-Zeilen in der Kandidatenkarte und eine Tabelle auf der
  Analyse-Seite. Ohne veröffentlichte PLATO-Daten bleibt alles unsichtbar.

## Ergebnis des Abgleichs (2.049 Kandidaten)

- 101 im Feld beobachtet, 19 im PIC, aber in einer Kameralücke, 1.929 nicht im LOPS2-PIC.
- Ein erdgroßer Transit (3 × 10 h) erreicht bei 95 der 101 beobachteten Sterne SNR ≥ 7,1 (Prognose aus der PIC-Rauschangabe).
- HZ-Kandidaten im Feld: TIC 167756732 (konservative HZ, Hauptstichprobe P1, 18 Kameras, Erd-SNR ≈ 67),
  TIC 141899106 (konservative HZ, P1, 6 Kameras), TIC 25132999 (erdähnlicher Kandidat, P5, 6 Kameras, Erd-SNR ≈ 11).

## Nächste Integrationsschritte

1. Erledigt: `publish_plato_pic.py` läuft im Pipeline-Lauf, die Ergebnisse sind veröffentlicht.
2. Einleseprogramm für PLATO-Lichtkurven nach dem Muster von `load_product`, sodass Transitsuche und
   Einzeltransit-Suche auf TESS und PLATO gleich laufen. Zuerst mit PSLS-Simulationen testen.
3. Langperioden-Kandidaten im Feld (80–300 d) vormerken. LOPS2 wird mindestens zwei Jahre beobachtet.
4. Gaia-DR4-Begleiterlösungen und die PIC-Doppelstern-Flags gemeinsam als Filter gegen False Positives nutzen.
5. Erledigt: PIC-Prüfhinweise (Doppelstern, Blend/Qualität, Variabilität, bekannte Planeten, abweichender Sternradius)
   erscheinen als Warnungen in der Kandidatenkarte, ohne Evidenzpunkte (`reviewHints` in `publish_plato_pic.py`).

## Zielliste für kleine HZ-Planeten (seit 20.12.2026)

- `special/plato/plato_hz_targets.py` ordnet unsere Sterne im Feld LOPS2 nach ihrer Eignung für die Suche nach
  kleinen HZ-Planeten. Ergebnis: `plato_hz_targets.json`, für den Admin-Bereich
  `dashboard/data/hz-deep-search/plato-targets.json` (Ansicht „PLATO-Zielliste“).
- **HZ-Abdeckung:** Anteil der konservativen HZ mit mindestens 2 bzw. 3 Transits in zwei Jahren LOPS2.
- **Nachweisbarkeit:** kleinster Planetenradius bei SNR 7,1 am inneren Rand und in der Mitte der HZ. Grundlage sind
  das PIC-Rauschen aller beobachtenden Kameras, der Sternradius und eine mittlere Transitdauer (Stoßparameter
  gemittelt). Granulation und Aktivität sind nicht enthalten; die echte Grenze liegt höher.
- **Sauber:** keine Gaia-Bahnlösung, RUWE < 1,4, kein PIC-Hinweis auf Doppelstern, Blend oder Variabilität, keine
  Begleiter oder starke Aktivität (Jitter > 10 m/s) in den Archiv-RVs.
- **Datenstand:** Der PIC-Abgleich (`run_plato_pic.py`) deckt bisher nur die 2.049 Kandidaten von Anfang Dezember
  ab. Die 7.882 später aufgenommenen Survey-Sterne fehlen noch; am 20.12.2026 war der PAX-Dienst nicht erreichbar.
  Sobald er antwortet, `run_plato_pic.py --publish-summary` und danach `plato_hz_targets.py --publish` erneut
  ausführen.

tess_sector_lists.py
====================

Zweck:
  Findet neue TESS-Sektoren für alle Kandidaten und lädt fehlende Lichtkurven nach. Statt einer MAST-Abfrage pro
  Stern (check_new_tess_sectors.py, 9.836 Abfragen) liest es eine Liste pro Sektor. Seit 2026-12-28 Schritt jeder
  Etappe in bin/kwarves_pipeline.sh.

Datenquellen und Reihenfolge:
  | Was | 1. Wahl | Ausweichquelle |
  |---|---|---|
  | Welche Sektoren gibt es? | Verzeichnis der Download-Listen bei MAST (archive.stsci.edu) | Ordnerliste der AWS-Kopie |
  | Welche Sterne hat ein Sektor? | Sammel-Downloadliste je Sektor bei MAST | Dateiliste des Sektors in der AWS-Kopie |
  | Lichtkurve selbst | AWS-Kopie (stpubdata.s3.amazonaws.com) | MAST-Download (mast.stsci.edu) |

  - SPOC 2-min: Listen tesscurl_sector_N_lc.sh, AWS tess/public/tid/sNNNN/<TIC als 4×4 Ziffern>/.
  - TESS-SPOC FFI: Listen hlsp_tess-spoc_tess_phot_sNNNN_tess_v1_dl-lc.sh, AWS mast/hlsp/tess-spoc/sNNNN/.
  - Die AWS-Kopie (AWS Open Data, Bucket stpubdata, ohne Anmeldung) enthält dieselben Dateien unter denselben Namen,
    läuft aber auf eigenen Servern und funktioniert auch, wenn die MAST-Schnittstelle ausfällt.
  - Stand 2026-12-28: SPOC bei MAST S1–109, bei AWS S1–110; TESS-SPOC bei MAST S1–86, bei AWS S1–81. Neuere
    TESS-SPOC-Sektoren kommen deshalb von MAST.
  - Gleiche Sektoren aus beiden Quellen sind identisch geprüft (S96: 12.994 Lichtkurven, gleiche Sterne).
  - Fremdprodukte (QLP, TASOC, TGLC u. a.) werden nicht geladen.

Ablauf:
  1. Sektorlisten laden. Fertige Sektoren bleiben im Zwischenspeicher /Volumes/Astro/tess_sector_lists; neu geholt
     werden nur fehlende Listen und die beiden neuesten Sektoren je Produkt (nach 7 Tagen).
  2. tess_sector_inventory aktualisieren, mit denselben Regeln wie check_new_tess_sectors.save_inventory: Sektoren
     kommen nur hinzu, ein Stern mit neuem Sektor wird RECHECK_NEW_SECTOR (nicht bei FP, FP_ART, FALSE_POSITIVE,
     COMPLETED_CONFIRMED).
  3. Fehlende Lichtkurven in die lightkurve-Ablage laden (~/.lightkurve/cache/mastDownload/TESS bzw. /HLSP), zuerst
     HZ-Kandidaten (KONSERVATIVE_HZ, OPT_HZ_INNEN, OPT_HZ_AUSSEN), dann nach Evidenz. SPOC 2-min vor TESS-SPOC.
  4. Zeitgrenze: Das Skript hört sauber auf. Vorhandene Dateien und Listen werden beim nächsten Lauf übersprungen,
     es beginnt also nicht von vorn.

Wichtige Ausgaben:
  - tess_sector_inventory und Status RECHECK_NEW_SECTOR in der Datenbank.
  - Lichtkurven im lightkurve-Cache.
  - Bericht (--report): Zusammenfassung, Sterne mit neuen Sektoren, geladene und fehlgeschlagene Dateien.

Nicht betroffen:
  Score, Evidenz, Tier-Liste und Bewertung. Das Skript beschafft nur Daten; neu bewertet wird in der Etappe danach.

Typische Nutzung:
  cd /Users/koni/astro_projects/scripts
  python3 main/tess_sector_lists.py --dry-run                  # nur zählen, nichts schreiben oder laden
  python3 main/tess_sector_lists.py --budget-minutes 30 --report ../logs/sektorlisten.json
  python3 main/tess_sector_lists.py --no-download              # nur Sektortabelle aktualisieren

Rückfallweg:
  check_new_tess_sectors.py (Einzelabfrage pro Stern) bleibt erhalten und kann von Hand laufen.

Tests:
  python3 -m pytest -q main/tests/test_tess_sector_lists.py    (ohne Netzwerk)

Archiv-Check auf GitHub (main/watch_astro_data.py, Job „watch“ in .github/workflows/deploy.yml):
  | Was | Reihenfolge |
  |---|---|
  | Neue TESS-Sektoren | MAST-API; bei Ausfall die neuesten 3 SPOC-Sektoren aus der AWS-Kopie |
  | Neueste Gaia-Veröffentlichung | ESA-TAP → AIP-TAP → ESA-Downloadablage → VizieR-Spiegel Harvard → AWS-Kopie (gaia/gaia_drN) |
  Der CDS-Spiegel in Straßburg antwortete am 2026-12-28 nicht und ist deshalb nicht eingetragen. Sind alle Quellen
  aus, endet der Check ohne Fehler und ohne Änderung (seit #132).

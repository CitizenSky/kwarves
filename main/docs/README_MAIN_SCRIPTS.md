Hauptskripte im Ordner scripts/main
===================================

Dieser Ordner enthaelt die regelmaessig wichtigen Analyse- und Betriebsskripte.
Spezialskripte liegen unter:

  /Users/koni/astro_projects/scripts/special

Archivierte oder kandidatenspezifische Einmalskripte liegen unter:

  /Users/koni/astro_projects/archive/scripts

Suche nach neuen Kandidaten (seit 2026-12): survey/run_survey.py, siehe survey/README.md.
Survey-Funde ins Dashboard übernehmen: main/publish_survey_detections.py → dashboard/survey-detections.json (Ansicht „Survey“, ohne Evidenzpunkte, nicht in candidates-summary.json bis zur nativen Nachprüfung).
RV-Machbarkeit (main/rv_feasibility.py): vorhergesagte Amplitude K plus Sichtbarkeit für HARPS-N (TNG, La Palma, +28,8°) und HARPS (La Silla, −29,3°) aus der Deklination: beobachtbar bei Luftmasse ≤ 2 im Meridian, gut bei ≤ 1,5. Reine Planungshilfe, keine Evidenz.
Archiv-RVs (special/harpsn/dace_rv_crossmatch.py, main/publish_dace_rv.py, Workflow harpsn-dace.yml): öffentliche HARPS-N-, HARPS- und ESPRESSO-RVs aus DACE pro Kandidat, monatlich auf GitHub. Siehe special/harpsn/README.md. Keine Evidenz ohne Bahnfit.
Der Survey durchsucht alle K-Zwerge bis 500 Lj, die nächsten zuerst. masterscript_v2.py war nur
für den Erstaufbau gedacht und kam bei der Abarbeitung nach TIC-Nummer bis etwa TIC 100 Mio.

Habitable Zone (seit 2026-12): eine Definition für alle Skripte in habitable_zone.py
(KONSERVATIVE_HZ, OPT_HZ_INNEN, OPT_HZ_AUSSEN; Kopparapu 2014). Die HZ-Perioden rechnen mit
der TIC-Sternmasse (stellar_mass.py). refresh_hz_classes.py setzt die HZ-Klassen in der
Datenbank neu (mit --dry-run nur anzeigen).
HZ-Grenzfall: Liegt die Einstrahlung innerhalb von ±15 % einer HZ-Grenze (Unsicherheit aus Teff
und Sternradius), hängt die Klasse an den Sternparametern. Solche Kandidaten tragen
earthSimilarity.hzBorderline; liegt eine HZ-Klasse im Bereich (hzPossible), bleiben sie im
HZ-Filter und violett, auch wenn die Klasse ZU_HEISS oder ZU_KALT lautet.

Empfohlene Haupt-Pipeline (Erstaufbau, historisch):

  1. masterscript_v2.py
  2. export_all_reference_combined_plots.py
  3. level2_planet_check.py
  4. external_catalog_crossmatch.py
  5. make_new_candidate_shortlist.py
  6. level4_candidate_filter.py
  7. evidence_vetting.py
  8. advanced_bayesian_vetting.py  (nur SPCs / starke Kandidaten / HZ-Ziele)
  9. ttv_analyse.py
  10. ttv_make_graphics.py

Neue TESS-Sektoren und fehlende Lichtkurven (jede Etappe, seit 2026-12-28):

  - tess_sector_lists.py
    Liest eine Liste pro Sektor (MAST, Ausweichquelle AWS-Kopie), aktualisiert tess_sector_inventory, markiert
    neue Sektoren als RECHECK_NEW_SECTOR und lädt fehlende SPOC/TESS-SPOC-Lichtkurven (zuerst von AWS).
    Siehe docs/tess_sector_lists.md.

Liste der neu bewerteten Kandidaten (jede Etappe, seit 2026-12-28):

  - evidence_changes.py
    Vergleicht die veröffentlichte Übersicht vor der Etappe (logs/summary_vor_etappe.json) mit der neuen und
    schreibt dashboard/evidence-changes.js: TIC, alte und neue Evidenz, Differenz, Farbe und Rang vorher/nachher,
    neue und entfernte Kandidaten; die letzten 20 Etappen. Anzeige oben in der Glocke („Dashboard Hinweise“).

Rückfallweg (Einzelabfrage pro Stern, von Hand):

  - check_new_tess_sectors.py
    Prueft, ob fuer bekannte Kandidaten neue TESS-Sektoren verfuegbar sind.
    Markiert solche Faelle als RECHECK_NEW_SECTOR, damit masterscript_v2.py
    sie erneut scannt.

Betriebsskripte:

  - tess_sector_lists.py
  - check_new_tess_sectors.py
  - sync_astro_to_icloud.sh

Die Dokumentation liegt getrennt von den Skripten in:

  /Users/koni/astro_projects/scripts/main/docs

Zu jedem Skript gibt es dort eine gleichnamige .md-Datei mit Zweck,
Abhaengigkeiten, Ausgaben und Verbesserungsbedarf.

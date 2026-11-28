Vollstaendige Neubewertung bestehender Kandidaten
================================================

Start aus scripts mit der wissenschaftlichen Python-Umgebung:

    python main/run_project_reassessment.py

Der Lauf sichert zuerst die Datenbank sowie Analyse- und Dashboard-Artefakte
unter astro_projects/reports/project_reassessment/<Zeitstempel>/backup.
status.json und einzelne Stufenlogs dokumentieren den Fortschritt. Der Starter
verwendet die lokale Projektdatenbank; er ist kein GitHub-Actions-Workflow.

Reihenfolge:

  1. TESS-Sektorinventar und Gaia-Release pruefen.
  2. Bestehende Kandidaten erneut mit BLS scannen und ihre Parameter anhand
     ihrer Kandidaten-ID aktualisieren. Keine neuen Kandidaten-Dubletten.
  3. Referenzplots und Level-0-Lichtkurvenbilder aktualisieren.
  4. Level 2, externe Kataloge, Shortlist und Level 4 neu berechnen.
  5. Evidenzpruefung fuer alle Kandidaten und vertiefte GP/BIC-Modellvergleiche
     fuer die von der Evidenzpruefung ausgewaehlten Kandidaten durchfuehren.
  6. Level 5 und TTV mit --overwrite aus den aktuellen Lichtkurven berechnen.
  7. TTV-Grafiken, Kandidatenmatrix, HZ- und Prioritaetsberichte neu erstellen.
  8. Das vollstaendige Dashboard mit --require-complete exportieren.

Gemeinsame Bewertung:

  - build_candidate_matrix.py verwendet merge_candidate_analyses.py, um Level 2,
    Level 4, Level 5, Evidenz, GP/BIC, FITS-Berichte, TLS/Artefaktpruefung, TTV,
    SPC-Einzelfallpruefungen und historische Spezialberichte zusammenzufuehren.
  - analysis_sources_json speichert je Quelle Ergebnis, Herkunft, Zeitpunkt,
    Messwerte, Hinweise und Status CURRENT / STALE / NOT_COMPUTED. Die Quellen
    untersuchen teilweise dieselben Daten; ihre Scores werden nicht als
    unabhaengige Wahrscheinlichkeiten gemittelt oder nach Maximum ausgewaehlt.
  - Der Matrixscore bleibt der Score der Kernpruefungen. Zusaetzliche negative
    oder widerspruechliche Befunde verhindern eine automatische gruene Freigabe.
    Sie machen aus einem Kandidaten nicht automatisch einen bestaetigten FP.
  - Eingangsperiode, Epoche, Dauer, Tiefe, Kandidaten-ID und Zeitpunkt der
    Lichtkurve werden soweit in der Quelle vorhanden auf Aktualitaet geprueft.
  - TLS-Perioden und Injektionswiedergewinnung werden getrennt dokumentiert;
    ein Prozent Periodentoleranz dient ausschliesslich als Nachpruefkriterium.
  - TTV-Messungen allein fuehren nicht zu einer False-Positive-Einstufung.
    Unvollstaendige FITS-Diagnostik und historische Berichte bleiben ergaenzend.
  - Das Dashboard zeigt die Matrixwerte unveraendert. Die Detailansicht hat
    einen aufklappbaren Bereich "Zusammengefuehrte Analysen". Violett als
    Grundfarbe bedeutet mehr Daten; die HZ-Markierung wird getrennt gefuehrt.
  - Bei Aenderungen an den Entscheidungsregeln muss VERSION im Merge-Modul
    erhoeht werden, damit vorhandene Fingerprints nicht als aktuell gelten.
  - Ein Eingabefingerprint erkennt spaeter fertig gewordene Analysen. Ohne
    --no-auto-update baut der Dashboard-Exporter eine veraltete Matrix neu;
    mit --no-auto-update stoppt er und nennt den notwendigen Matrix-Neubau.

Grenzen und Fehlerbehandlung:

  - Ein fehlender neuer Signalfund behaelt die alte Ephemeride zur Nachpruefung;
    REASSESSMENT_NO_SIGNAL verhindert eine gruene Matrix-Einstufung daraus.
  - Fehlende Lichtkurven oder Scanfehler unterbrechen die Neubewertung. Ein
    erfolgreicher Prozessabschluss darf keine unvollstaendige Suche verdecken.
  - Level-5-Diagramme zeigen hoechstens 60 beobachtete Fenster ueber die gesamte
    Zeitbasis. Alle erwarteten Epochen und Messungen bleiben in der CSV.
  - Level 5 verwendet lokale Gaia-Nachbarstern-Caches. Fehlende Daten bleiben
    entsprechend gekennzeichnet. Ein Gaia-Releasecheck importiert keinen
    vollstaendigen neuen Gaia-Katalog.
  - Die vertiefte Modellpruefung verwendet GP/BIC; sie ist kein vollstaendiger
    MCMC-Validierungslauf.
  - Kandidatenspezifische Spezialanalysen werden separat mit den aktuellen
    Parametern gestartet. Aufraeum- und Loeschskripte gehoeren nicht zum Lauf.
  - Der Starter beendet sich bei einer fehlgeschlagenen Stufe. Er besitzt kein
    automatisches Resume fuer die gesamte Pipeline. Fuer Level 5 gibt es
    --resume; fuer den Transit-Scanner wiederholbare --tic-Argumente zusammen
    mit --reevaluate-existing.

Pruefungen nach dem Lauf:

    python -m unittest discover -s main/tests -v
    cd dashboard
    npm test
    npm run build

Tests und Build nacheinander ausfuehren: Der Build ersetzt index.html temporaer
und stellt die Datei danach wieder her. GitHub Pages ergaenzt die PNG-Dateien
beim Zusammenbauen des Deploy-Artefakts; dist allein enthaelt sie nicht.

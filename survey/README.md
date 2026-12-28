# K-Zwerg-Survey: alle K-Sterne bis 500 Lichtjahre

Stand: 2026-12-03. Diese Pipeline ersetzt den Erstaufbau mit `main/masterscript_v2.py`. Das alte
Skript hatte die Ziele nach TIC-Nummer abgearbeitet und war nur bis etwa TIC 100 Mio. gekommen.
Damit war nur rund ein Viertel der Sterne durchsucht, und am Himmel blieben Lücken, zum Beispiel
bei Dec 0° bis +10°.

## Auswahl

| Kriterium | Wert |
|---|---|
| Spektraltyp | K-Zwerge, Teff 3900–5300 K |
| Hauptreihe | log g 4,2–5,2 (keine Riesen oder Unterriesen) |
| Entfernung | Parallaxe ≥ 6,523 mas, also ≤ 500 Lj |
| Helligkeit | Tmag ≤ 13,5 |
| Katalog | TIC v8.2, ohne Artefakte und Duplikate |

Das sind rund 108 700 Sterne. Die Reihenfolge geht nach Entfernung, die nächsten Sterne zuerst.

Sterne, die schon einen Kandidaten in der Matrix haben (`dashboard/candidates-summary.json`,
derzeit 2049), werden übersprungen (Status `KNOWN`). `search` gleicht die Liste vor jedem Lauf
neu ab. Wer sie doch durchsuchen will, startet `init --include-known` und danach `inventory`.

## Ablauf

1. **`targets.py`**: erzeugt den Zielkatalog `survey/data/targets.csv.gz`.
   - Der TIC wird in Teff-Blöcken × Deklinationsbändern abgefragt.
   - Jeder Block wird gegen eine COUNT-Abfrage geprüft. Wäre eine Antwort abgeschnitten, bricht
     der Aufbau ab, statt eine stille Lücke am Himmel zu hinterlassen.
2. **`run_survey.py init`**: lädt den Katalog in die Statusdatenbank (SQLite, außerhalb des Repos).
3. **`run_survey.py inventory`**: ermittelt pro Stern die beste Lichtkurve je Sektor.
   - Reihenfolge der Quellen: SPOC 2-min, dann TESS-SPOC-FFI, dann QLP.
   - Ein gescheiterter MAST-Batch bleibt „offen“ und wird beim nächsten Lauf wiederholt. Er wird
     nie als „keine Daten“ markiert.
4. **`run_survey.py search`**: durchsucht pro Stern die Lichtkurven (`search.py`). Die
   Lichtkurven werden dafür vorübergehend geladen und danach gelöscht.
   - **Periodische BLS-Suche** von 0,5 bis 400 d, mit mindestens 2 Transiten in den Daten.
     - Das Periodenraster richtet sich nach der erwarteten Transitdauer eines K-Zwergs. Der
       Phasenfehler bleibt so über die ganze Datenspanne unter ⅓ der Transitdauer.
     - Gesucht wird in 8 Periodenabschnitten, jeweils nur mit den dort plausiblen Transitdauern.
   - **Leave-one-out-Prüfung**: Ohne sein stärkstes Einzelereignis muss ein Signal weiter tragen.
     - Ein einzelnes tiefes Ereignis wird maskiert und an die Einzeltransit-Suche übergeben, dann
       sucht die BLS erneut. Ein solches Ereignis kann eine Bedeckung, ein langperiodischer Planet
       oder Systematik sein.
     - Bis zu 3 Signale pro Stern sind möglich (Mehrplanetensysteme).
   - **Vetting** jedes Signals mit `photometry_v3.assess`: Einzeltransite, Odd/Even,
     Sekundärtransit, Tiefenkonstanz, SAP/PDCSAP.
   - **Einzel- und Doppeltransit-Suche** (`main/single_transit_search.py`) für lange Perioden und
     die habitable Zone.
     - Ein periodischer Kandidat braucht mindestens 4 Transite und eine robuste SDE ≥ 5 (seit Version 1.4.0,
       Benchmark-Regel C, `special/benchmark/README.md`; vorher 3 Transite und SDE ≥ 7). Zwei Einbrüche im Abstand von Jahren
       passen bei Hunderttausenden getesteten Perioden fast immer zufällig zu irgendeiner Periode.
     - Zwei-Transit-Signale prüft deshalb die Duo-Transit-Suche mit strengeren Regeln: SNR ≥ 7 je
       Ereignis, gleiche Tiefe und Dauer, Abgleich mit den Datenlücken.
5. **`run_survey.py export`**: schreibt die Funde nach `survey/data/detections.json`.
6. **`survey/native_assessment.py`**: vergibt Evidenzpunkte mit derselben nativen Nachprüfung wie
   bei den Matrix-Kandidaten (`main/reassess_v3.py`, Kern `photometry_v3.py`).
   - Bewertet wird das stärkste periodische Signal (Kandidat vor Prüffall) jedes neuen Sterns.
     Einzel- und Duo-Transite haben keine feste Periode und bleiben ohne Punkte.
   - Grundlage sind die Original-Lichtkurven von MAST: SPOC 2-min, sonst TESS-SPOC-FFI (Hinweis
     `FFI_PRODUCTS`). QLP hat kein PDCSAP/SAP-Paar und zählt nicht; ein Stern nur mit QLP bekommt
     `NO_NATIVE_PRODUCTS`.
   - Ergebnis: `survey/data/native_assessments.json`. Ein Eintrag wird wiederverwendet, solange
     Signal, Sektoren und Photometrie-Kern gleich bleiben.
7. **`survey/context_checks.py`**: Gaia DR4 und öffentliche Archiv-RVs (DACE) für jeden Fund, mit
   denselben Abfragen wie bei den Matrix-Kandidaten (`special/run_all_gaia_dr4.py`,
   `special/harpsn/dace_rv_crossmatch.py`).
   - Abgefragt werden neue Funde und Funde, deren letzte Prüfung älter als 30 Tage ist.
   - Ein ausgefallenes Archiv wird gemeldet und im nächsten Lauf erneut versucht; es gilt nie als
     „nichts gefunden“.
   - Eine Gaia-Begleiterbahn mit der Transitperiode (auch doppelt oder halb) wird als Warnung
     „wahrscheinlich Doppelstern“ angezeigt.
   - Ergebnis: `survey/data/context_checks.json`. Keine Evidenzpunkte.
8. **`main/publish_survey_detections.py`**: schreibt die Funde nach `dashboard/survey-detections.json`.
   Diese Datei ist nur noch Datensatz: Das Dashboard zeigt keinen eigenen Survey-Bereich. Neue Signale
   erscheinen erst über die Matrix (Schritt 9) als normale Kandidaten.
   - Pro Fund: Stern, stärkstes Signal (Kandidat vor Prüffall, dann nach SNR), alle Signale,
     Einzeltransit-Ergebnis, HZ-Klasse, Katalogabgleich, Gaia DR4, Archiv-RVs, native Nachprüfung.
   - Sterne, die inzwischen einen Matrix-Kandidaten haben, werden ausgelassen.
   - Der Schritt läuft auch in `run_project_reassessment.py`; ohne Export entsteht eine leere Liste.
9. **`main/import_survey_candidates.py`** (auf dem Mac): übernimmt neue Signale in die Matrix
   (`database/planet_hunter.db`, Tabelle `candidates_v2`). Danach durchlaufen sie mit
   `run_project_reassessment.py` dieselbe Nachprüfung, Farbe und Punktvergabe wie alle Kandidaten.
   - Übernommen wird das stärkste periodische Signal (Kandidat, sonst Prüffall), wenn der Katalogabgleich
     für den Stern gelaufen ist und das Signal **neu** ist oder eine neue Periode bei einem bekannten
     System. Bekannte Planeten, TOIs, bekannte Fehlalarme, Sterne schon in der Matrix und Signale mit
     manuellem Urteil bleiben draußen. Einzeltransits haben keine feste Periode und werden noch nicht
     übernommen (die Einzeltransit-Suche der Matrix läuft nur über Matrix-Kandidaten).
   - Ohne `--apply` nur Probelauf (zeigt, was übernommen würde). Mit `--apply`: Sicherung von
     Datenbank, Manifest und Gaia-Cache unter `database/backups/before-survey-import-…/`, Download der
     SPOC- und TESS-SPOC-Lichtkurven nach `tess_fits/survey/`, dann je Stern eine Zeile in
     `candidates_v2` (Status `RECHECK`, Klasse `SURVEY_IMPORT`), im Manifest und im Gaia-Cache.
   - Spalten werden nur gefüllt, wo Tabelle und Dateien sie haben. Braucht die Tabelle eine Pflichtspalte,
     die der Survey nicht liefert, bricht das Skript ab, bevor es etwas schreibt. Ein zweiter Lauf legt
     nichts doppelt an.
   - `run_project_reassessment.py` nimmt die Sterne jetzt aus der Matrix (nicht mehr aus dem Dashboard)
     und erkennt auch TESS-SPOC-Dateinamen, damit übernommene Sterne mitlaufen.

   ```bash
   python3 main/import_survey_candidates.py           # Probelauf
   python3 main/import_survey_candidates.py --apply   # übernehmen
   python3 main/run_project_reassessment.py
   ```

## Korrekturen aus der Code-Prüfung (Version 1.1.0)

| Fehler | Folge | Korrektur |
|---|---|---|
| Ein 2-Tage-Trendfenster für alle Perioden | Transite von 6–11 h, also HZ-Transite, verloren 20–45 % ihrer Tiefe | Lange Transitdauern werden in einer 4-Tage-Trendbereinigung gesucht und geprüft (Tiefe bleibt zu 93–100 % erhalten) |
| QLP-Lichtkurven nicht um Nachbarlicht korrigiert | Tiefen und Radien zu klein, QLP- und SPOC-Sektoren widersprachen sich | Korrektur mit dem TIC-Kontaminationsverhältnis |
| Netzwerkfehler zählten als Fehlversuch | Bei einem MAST-Ausfall konnten Sterne nach 3 Versuchen dauerhaft herausfallen oder einzelne Sektoren still fehlen | Netzwerkfehler lassen den Stern in der Warteschlange; nach 25 in Folge hält der Lauf an |
| BLS-Treffer ohne Datenpunkte im Transit | Absturz, der Stern wurde als `ERROR` markiert | Abgefangen |
| `search --redo` ignorierte `--max-distance` | Neu-Rechnung aller Entfernungen | Behoben |
| `inventory --refresh` übersprang fertige Sterne | Neue TESS-Sektoren erreichten durchsuchte Sterne nie | Fertige Sterne mit neuen Sektoren kommen zurück in die Warteschlange |

## Zweite Suchwelle (Version 1.2.0)

| Punkt | Was | Wo |
|---|---|---|
| Kataloge | Jeder Fund wird mit dem NASA Exoplanet Archive (bestätigte Planeten), der TOI-Liste und dem TESS-Doppelsternkatalog (Prša et al. 2022, VizieR) abgeglichen. Gleiche Periode, doppelte oder halbe Periode zählen als dasselbe Objekt. Einzeltransite werden mit den Ephemeriden verglichen (±0,15 d). Der Abgleich entscheidet, welche Signale in die Matrix übernommen werden (nur neue). | `catalogs.py`, `context_checks.py` |
| Vollständigkeit | Künstliche Transits (0,7–4 R⊕, 0,5–200 d) in echten Lichtkurven von Sternen ohne Signal, gesucht mit der unveränderten Suche. Ergebnis in `dashboard/survey-completeness.json` und `survey/data/injection_recovery.json` (nicht im Dashboard angezeigt). Monatlich in 12 parallelen Jobs (`survey-injection.yml`). Keine Beweispunkte. | `injection_recovery.py` |
| Parallele Jobs | Die Suche läuft in 8 parallelen Jobs (Stern `tic % 8`), die native Nachprüfung in 4. Am Ende startet jeder Lauf den nächsten selbst, solange Sterne übrig sind; der 6-Stunden-Cron bleibt als Reserve. | `survey.yml`, `run_survey.py merge/queue` |
| Aktive Sterne | Rotation (Lomb-Scargle, 0,3–15 d) wird gemessen. Bei schneller Rotation (≤ 8 d, deutliche Amplitude) werden 3 Rotationsharmonische mit langsam veränderlicher Amplitude abschnittsweise herausgerechnet; kurze Transite werden in dieser Lichtkurve gesucht. | `search.py` |
| Lichtschwerpunkt | Bei SPOC-Daten wird geprüft, ob sich der Lichtschwerpunkt im Transit verschiebt (≥ 7″ und p < 10⁻⁴): dann kommt das Signal vermutlich von einem Nachbarstern („Lichtschwerpunkt wandert“). | `search.py` |
| Einzeltransit-Periode | Die Periode aus Transitdauer und Datenlücken wurde schon vorher berechnet; sie steht in den Survey-Daten (`singleTransit.period`). | `main/single_transit_search.py` |
| Suchreihenfolge | Neue Sterne zuerst, geordnet nach dem erwarteten SNR einer Erde in der habitablen Zone; danach der zweite Durchgang über Sterne mit älterer Suchversion. | `priority.py` |

## Ergebnisstatus pro Stern

| Status | Bedeutung |
|---|---|
| `KNOWN` | übersprungen, der Stern hat schon einen Kandidaten in der Matrix |
| `CANDIDATE` | periodisches Signal mit SNR ≥ 7, ≥ 3 Einzeltransiten und ohne harte Warnung |
| `SINGLE_TRANSIT_CANDIDATE` | ein bis zwei glaubwürdige Einzeltransite |
| `REVIEW` | Signal ist etabliert, hat aber eine Warnung: Odd/Even, Sekundärtransit, zu groß für einen Planeten oder gesättigter Stern (Tmag < 6) |
| `NO_SIGNAL` | nichts über der Schwelle |
| `NO_DATA` | keine TESS-Lichtkurve vorhanden |

Ein Fund ist ein Kandidat für die Nachbeobachtung, keine Bestätigung. Evidenzpunkte ordnen ihn
ein, sie bestätigen nichts.

## Benutzung auf dem Mac

```bash
cd ~/astro_projects/scripts            # Repository-Wurzel
python3 survey/targets.py              # Katalog neu aufbauen (optional, liegt im Repo)
python3 survey/run_survey.py init
python3 survey/run_survey.py inventory
python3 survey/run_survey.py search --workers 6 --max-distance 150   # nächste Sterne zuerst
python3 survey/run_survey.py search --workers 6                      # danach alle
python3 survey/run_survey.py status
python3 survey/run_survey.py export
python3 main/publish_survey_detections.py   # Survey-Datensatz schreiben
python3 main/import_survey_candidates.py     # Probelauf: was in die Matrix käme
```

- Abbrechen mit Ctrl-C ist jederzeit möglich. Fertige Sterne bleiben gespeichert, und der
  nächste Aufruf macht weiter.
- Die Statusdatenbank liegt in `../survey_state/survey.db`. Einen anderen Ort setzt man mit
  `--state`.
- Neue TESS-Sektoren holt `inventory --refresh`. Danach `search` erneut starten.
- `search --redo` durchsucht Sterne neu, die mit einer älteren Pipeline-Version gelaufen sind.
- `inventory --refresh` prüft alle Sterne auf neue TESS-Sektoren. Fertige Sterne mit neuen Daten
  kommen zurück in die Warteschlange.

## Lauf ohne Mac (GitHub Actions)

Der Workflow `.github/workflows/survey.yml` führt den Survey in Etappen auf GitHub aus. Ein Mac ist
dafür nicht nötig. Er nutzt nur numpy, scipy und astropy.

- Ein Lauf hat die Jobs `prepare` (Stand laden, Inventur), `search` (8 parallele Jobs, je 290 min),
  `merge` (Ergebnisse zusammenführen, Stand sichern, Gaia/RV/Kataloge), `native` (4 parallele Jobs)
  und `publish` (Dashboard-Datei, neu veröffentlichen, nächsten Lauf starten).
- Der nächste Lauf startet von selbst, solange Sterne übrig sind (Eingabe `continue`); der
  6-Stunden-Cron ist nur Reserve. Von Hand: **Actions → K-dwarf survey → Run workflow**.
- Ein hängender Download bricht nach 120 s ohne Daten ab (`DOWNLOAD_TIMEOUT`). Fehlt ein Such-Job,
  bleiben seine Sterne in der Warteschlange.
- `survey/ci_run.sh` macht eine Etappe in einem einzigen Job und läuft auch auf jedem anderen Linux-Rechner.
- Vor dem Sichern wird das SQLite-WAL in die Datenbank geschrieben (Checkpoint); sonst fehlten nach
  einer abgebrochenen Suche die letzten Ergebnisse.
- Der Stand (`survey.db`) liegt komprimiert auf dem Branch `survey-state`, zusammen mit einer
  `STATUS.txt`. Der Branch hat immer nur einen Commit, der bei jedem Lauf ersetzt wird.
- Funde gehen nach `survey/data/detections.json` und `dashboard/survey-detections.json` auf `main`,
  danach wird das Dashboard neu veröffentlicht. Das geschieht bei neuen Funden und einmal am Tag
  für die Fortschrittszahlen.
- Im Test mit 4 Kernen schaffte ein Job etwa 70 Sterne pro Stunde; mit 8 parallelen Jobs sind das rund 2 700 pro Lauf.
  Die nahen Sterne haben viele Sektoren und dauern am längsten. Der ganze Katalog (108 689 Sterne,
  davon 2 049 übersprungen) braucht so einige Wochen statt Monate.

Den Stand des GitHub-Laufs auf den Mac holen:

```bash
git fetch origin survey-state
mkdir -p ../survey_state && git show origin/survey-state:survey.db.gz | gunzip > ../survey_state/survey.db
```

Mac und GitHub sollten nicht gleichzeitig suchen, sonst rechnen beide dieselben Sterne.

## Laufzeit

In der Testumgebung (4 Kerne) brauchte ein Stern 10 s (ein Sektor) bis etwa 4 min (über 10
Sektoren). Am meisten Zeit kostet die BLS. Bei 6 parallelen Prozessen auf einem aktuellen Mac
ergibt das grob:
- etwa 1 Tag für die rund 3 200 Sterne bis 150 Lj,
- 2–4 Wochen für alle Sterne.

## Prüfung

- Bekannte Planeten werden wiedergefunden:
  - HAT-P-11 b: P = 4,8878 d, 4,3 R⊕.
  - TOI-2134 b: P = 9,2292 d, 2,9 R⊕. Den tiefen Einzeltransit von TOI-2134 c hat die Suche
    vorher maskiert.
- Bei 61 Cyg A (gesättigt, Tmag 4) wurden zwei Systematik-Dips aus verschiedenen Jahren
  zunächst als 158-d-Signal gemeldet. Deshalb gelten jetzt die 3-Transit-Regel und die
  Sättigungsregel; 61 Cyg A endet als `REVIEW`.
- In einer Stichprobe aus 13 zufälligen K-Zwergen gab es keinen Fehlalarm. Ein bekanntes
  SPOC-Signal wurde eigenständig gefunden (TIC 234345288, P = 23,52 d).
- Unit-Tests: `main/tests/test_candidate_survey.py`. Sie decken Auswahl, Inventar, einen
  gescheiterten Batch, das Periodenraster, einen injizierten Planeten, einen Planeten neben einem
  tiefen Einzelereignis und reines Rauschen ab.

# Native TESS reassessment and monthly quality control

The supported entry point is `main/run_project_reassessment.py`, using Python
3.13 with the existing scientific environment:

```sh
MPLCONFIGDIR=/private/tmp/astro-matplotlib OPENBLAS_NUM_THREADS=1 \
  /opt/anaconda3/bin/python3 main/run_project_reassessment.py --workers 4
```

This replaces the old orchestration that repeatedly combined historical flags
and already processed CSVs. Historical scripts/reports remain available for
provenance. They are not authoritative measurements for the new matrix.

## Processing

1. Freeze candidate identifiers and local ephemerides; back up SQLite, matrix
   exports and dashboard details. Preserve historical curves and original FITS.
2. Load cached original SPOC products with exact FITS TICID validation. Reject
   unusable data explicitly. Use one reduction/cadence per sector (closest to
   120 seconds), avoiding repeated use of the same photons.
3. Apply time-based, gap-aware detrending without deleting negative transits.
   Iterative clipping masks only trend estimation. Preserve signed depths and
   require in-transit coverage plus before/after reference data.
4. Refine each existing local hypothesis over ±0.5% in period. Compare the
   refined hypothesis with the original using repeatability; one deep transient
   cannot displace a coherent repeated signal. This is not an exhaustive blind
   period search and does not use catalogue labels to select periods or scores.
5. Measure events with local linear baselines, diagnostic correlated-noise error
   inflation, product-controlled odd/even contrasts, a 17-phase secondary scan,
   uncertainty-aware depth consistency, and available SAP/PDC comparisons.
   SAP/PDC share data and are not independent detections; dilution differences
   require review. The diagnostic uncertainty model is not calibrated completeness.
6. Store per-candidate reports and new curves under an immutable run directory.
   Original signatures, code hash, configuration, version and manifest identify
   cached results. Failures prevent completion and publication.
7. Require scientific QC for the exact core hash before a database transaction.
   Update period hypotheses, depth, conditional radius/HZ and current source
   fields. Generate fresh event-depth plots. Do not invent new morphology,
   activity, timing or blend results from a box fit.
8. Rebuild the matrix and dashboard. Integration version 9 has 16 sources;
   `native_v3` supplies the canonical local evidence. Previous photometric,
   TTV, pixel and deep-review packages are explicitly stale/excluded. Independent
   Gaia DR3 identities and astrometry remain available. Joint Gaia/TESS reports
   must be regenerated against the new parent fingerprint.
9. Repeat scientific QC and frontend tests before publishing. GitHub Pages runs
   the scientific release gate before every build/deployment as well.

Full, completed runs are marked `complete.json`; applied runs additionally have
`applied.json` and `published.json`. A failed stage records its log and stops.
The application and public site never silently substitute failed results with
older successful metrics.

## Meaning of the new score

The sum is a local diagnostic evidence/quality score, not a calibrated planet
probability: signal strength 30, repeated events 15, original data 10, available
SAP/PDC comparison 10, odd/even 15, secondary 10 and depth consistency 10.
Unknown tests receive explicitly partial points. Catalogue confirmation grants
no bonus. A high score cannot establish a planet, source localization, activity
independence, orbital mass, or a habitable planet. Known catalogue false positives
at the matching signal retain their external disposition.

All candidates remain gated from automatic green/ExoFOP release pending independent
blend/activity validation. Two measured transits are not equivalent to complete
parity coverage: TOI-2443 b therefore has 87 points, rather than a forced value
above 90. The other six original confirmed regression targets have 92–100.

## Current run and limitations

Run: `reports/reassessment_v3/20261130_native`, version 3.0.1.
All 2049 targets were processed successfully. Cached native products cover the
known sectors for 1062 targets; 987 are explicitly marked partial coverage.
This run does not promise all newly available archive sectors, FFI products,
blind searches, new TTV fits, GP/BIC, PRF or RV orbital fits. Those old dependent
results must not be presented as current after the new ephemerides/data changes.
Gaia companion mass/HARPS availability was rejoined to the new TESS context in
`reports/gaia_companion_followup/20261130_v3`.

Public run comparison: `dashboard/reassessment-v3-run.json`.
The earlier seven-target audit remains a historical before/after reference.

## Recurring quality control

`.github/workflows/monthly-quality.yml` runs on day 1 of every month at **03:27
UTC** (04:27 German winter time, 05:27 summer time), and can be dispatched manually.
GitHub may queue scheduled jobs; this is not an exact-time availability guarantee.
No Mac or private database is required for the cloud checks.

The reusable `.github/workflows/quality.yml` tests:

- the shared photometry core's executable regression tests, including deep
  isolated transients and rejection of candidate results from a different core;
- 16 injected transit scenarios, including trends, phase and depth changes;
- 8 deterministic null light curves;
- an alternating-eclipse negative control;
- 7 original SPOC regression products, fixed by archive URI and SHA-256;
- 2 additional native holdout systems selected after freezing the core parameters;
- all 2049 public summary/detail pairs, scores, versions and source identity.

The finite controls are regression tests, not a statistical claim of universal
accuracy or unbiased completeness. One-covered-event controls can verify a
signal measurement, but cannot establish a period. The exact covered-event count
is retained. The two holdouts were not used to choose parameters; after their first
evaluation they also act as regression cases for future versions.

The monthly run uploads its JSON report for 90 days and records PASS or FAIL in
the repository. Passed reports trigger the gated Pages deployment. Failed checks
stop release; they do not rewrite science results. Each deployment separately
runs the same controls and publishes its actual report in the site header.
Pinned scientific dependencies are in `requirements-quality.txt`.
QC also rejects accidental automatic green release with an unvalidated blend
check, current flags from the replaced photometry, and uncomputed TTV results
presented as new multi-planet candidates. Builds and checks use the same commit.

Local QC:

```sh
OPENBLAS_NUM_THREADS=1 /opt/anaconda3/bin/python3 main/quality_control.py \
  --native --cache /private/tmp/astro-qc-native
```

Changing thresholds merely to make controls pass is not the process. A previous
QC failure exposed single-transient selection in 3.0.0; repeatability was corrected,
a regression test was added, and all 2049 targets were rerun under 3.0.1.


Dashboard-Lichtkurven: `main/export_native_lightcurves.py --run-dir <Lauf>` rendert alle vorhandenen trendbereinigten PDCSAP-Messpunkte, die gesamte Phasenfaltung und ein Transitfenster. Es findet keine neue Messung oder Modellanpassung statt. Originaldaten und Scores bleiben unverändert. `dashboard/native-lightcurves.json` dokumentiert Messpunktzahl, CSV- und Bild-SHA256 sowie Ephemeride und Core-Version. Der Datenexport verweigert veraltete Bilder; monatliche und Freigabe-QC prüfen Identität, Ephemeriden und Bildprüfsummen. Einzelereignis-Tiefendiagramme bleiben separat in den Kandidatendetails verlinkt. Ein Klick auf die Lichtkurve öffnet das Bild in voller Größe.


Gesamtbewertung (Policy 1): Der bisherige native `evidence_score` bleibt ein lokaler Signal-Score. Für die kanonische Matrix gilt jetzt: 0,6 × Signalprüfung + belegte Validierungen (je 10 Punkte für Transitform, Quellenzuordnung, Aktivität/Systematik und Wiederholung in mindestens zwei Sektoren). Die ersten drei Validierungen sind noch NICHT durchgeführt und erhalten deshalb 0 Punkte. Sektorreplikation verlangt mindestens zwei Ereignisse mit diagnostischem SNR ≥ 3 in jedem von mindestens zwei Sektoren. Eine zusätzliche Verdunkelung mit diagnostischem SNR ≥ 3 löst einen Prüfhinweis aus; unter 7 gibt es höchstens 5 statt 10 Secondary-Punkte, ab 7 keine. Diese Schwellen sind Priorisierungsregeln, keine kalibrierten Signifikanzen; der Suchversuchseffekt und korreliertes Rauschen sind nicht als Fehlalarmwahrscheinlichkeit kalibriert. Fehlende Prüfungen widerlegen keinen Planeten. Die resultierende Gesamtbewertung ist KEINE Planetenwahrscheinlichkeit. Externe Katalogbestätigungen geben keinen Punktebonus. Gaia-Befunde bleiben zusätzliche, freigabeblockierende Prüfhinweise.

Die Policy wird in `main/candidate_assessment.py` versioniert und mit SHA256 pro Kandidat dokumentiert. Monats-/Freigabe-QC berechnen jede Gesamtbewertung neu und prüfen die Verteilung zwischen Signal und Validierungen. TTV, Blendprüfung und Aktivität dürfen ohne aktuelle Auswertung keine unterstützenden Hilfsflags erhalten. Der Lauf `dashboard/reassessment-v3-run.json` dokumentiert weiterhin die historische native Messung; seine `new_score`-Felder sind die lokalen Signal-Scores, nicht die aktuelle Gesamtbewertung.


Bestätigte Planeten (Nutzerregel): Ein exakter TIC-/Periodenabgleich mit einem bestätigten Planetensignal (`CONFIRMED_PLANET`, kein offener TOI und kein bloßer Host-Match) schließt die Untersuchung ab. Der kanonische Archivwert ist 100, Status `COMPLETED_CONFIRMED`, Farbe `DARK_GREEN`. 100 kennzeichnet hier die bekannte Bestätigung, keine neu berechnete Wahrscheinlichkeit. Der lokale Signal-Score und die lokalen Prüfungen bleiben als historische Daten erhalten. Der bisherige lokale Bewertungsstand wird beim Abschluss eingefroren.

Das Dashboard führt diese Objekte im eigenen Abschnitt „Bestätigte Planeten – abgeschlossen“, außerhalb aktiver Kandidaten-, Shortlist-, Recheck- und Follow-up-Pools. In beiden Sternkarten bleiben sie dunkelgrün sichtbar. `candidate_lifecycle.active_targets` schützt die nativen Neubewertungen, die bisherigen Level-2/4/5-, Evidenz-, Bayes-, Batch- und TTV-Loader sowie Gaia-/HZ-Follow-up-Läufe und den Cloud-MAST-Watcher. Ein anderes Periodensignal desselben Sterns bleibt untersuchbar. Die monatliche Software-QS darf feste Referenzmessungen testen, schreibt aber keine neue wissenschaftliche Bewertung für abgeschlossene Objekte.


Veröffentlichte Validierungen: `special/catalogue/published_validations.json` ergänzt manuell anhand der Primärliteratur geprüfte Validierungen, die im lokalen NASA-Katalogstand noch fehlen. Es ist kein pauschaler TOI-Override: TIC, TOI-Nummer und Periode müssen mit der vorhandenen Identität übereinstimmen. Veröffentlichung, Tabellenstelle, Methode und Prüfzeit werden mit exportiert. Widersprüchliche FP-/FA-Einträge bleiben ein Katalogkonflikt. TIC 19025965 / TOI-493 b ist in Piccinini et al. (arXiv:2611.20785v1), Tabelle 5, neu statistisch validiert. Der Abschlussstatus folgt der Archivregel, ohne eine dynamische Massenmessung oder eigene Bestätigung zu behaupten.

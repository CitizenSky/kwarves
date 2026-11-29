# Gaia DR3 astrometric review

`gaia_dr3_astrometry.py` summarizes preserved Gaia TAP query responses from
`queries_aip.json`. It requires exactly one matching source ID, preserved as a
string, and distinguishes unsuccessful NSS queries from successful empty tables.
The review covers `gaia_source`, `nss_two_body_orbit`, `nss_acceleration_astro`,
`nss_non_linear_spectro`, and `nss_vim_fl`.

RUWE and astrometric excess noise diagnose the catalogue solution. Excess noise
is not an orbital semimajor axis, and its significance is not a Gaussian-sigma
planet detection. A missing published NSS solution does not rule out a companion.
DR3 provides no individual stellar astrometric epochs for a new orbit fit here.
The optional Keplerian reflex scale is an illustrative dark-companion scenario
with explicitly assumed period, stellar mass and planet masses, not a sensitivity
limit or a measured mass.

Run with `--query-dir REPORT --tic TIC --source-id EXACT_DR3_ID`, optionally
`--period DAYS --illustrative-stellar-mass SOLAR_MASSES`.
`gaia_astrometry_review.json` under `reports/tic*_gaia_dr3/RUN/` is loaded as an
independent matrix analysis. Changing TESS epochs/lightcurves does not invalidate
DR3 astrometry; changing the Gaia source ID excludes the old association.
The dashboard reports the review without granting automatic planet confirmation.

Primary documentation: https://gaia.aip.de/metadata/gaiadr3/gaia_source/

## All-candidate screening

`python3 special/run_all_gaia_astrometry.py --publish-summary` freezes all current
dashboard TICs and their exact database Gaia identifiers. It queries the main
source and all four NSS tables in batches of 75, saving raw VOTables and request
metadata under `reports/gaia_all_candidates/RUN/`. Unique official DR2 links are
retained explicitly; ambiguous identities stay unresolved. Resume with the same
`--run-dir` and batch size. Failed queries are retried and never counted as empty
catalogues. Only runs with a `complete.json` marker enter matrix integration.

The CSV and JSON summaries include missing/incomplete results as well as positive
catalogue flags. `planet_multiplicity_status` explicitly states that the planet
count cannot be determined from this screening. NSS solution counts and periods
must not be interpreted as numbers of planets or as TESS associations.

After screening, rebuild the matrix and dashboard with
`main/build_candidate_matrix.py --no-color-index` and
`dashboard/build_dashboard_data.py --no-auto-update --require-complete`.

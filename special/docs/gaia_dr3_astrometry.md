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

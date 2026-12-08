# CitizenSky / Kwarves

Independent citizen-science dashboard for screening nearby exoplanet candidates from public TESS and Gaia data.

## Live Dashboard

- https://citizensky.github.io/kwarves/dashboard/

## Project Summary

CitizenSky/Kwarves analyzes publicly available TESS, Gaia DR3, and TIC data to organize nearby stellar targets, inspect transit-like signals, and prioritize candidates for recheck or follow-up. The dashboard focuses on K-dwarf systems, habitable-zone context, SPC/SPC_ART classifications, and follow-up priority.

The public dashboard includes candidate status, evidence scores, TESS sector/recheck information, light-curve previews, matrix statistics, and project methodology notes.

### Evidence score and validations

The overall score (0-100) combines up to 60 points for local signal screening and up to 40 points
for completed validations (10 each): transit shape, source localisation, activity/systematics and
repetition in two sectors. The [validation checks workflow](.github/workflows/validation-checks.yml)
(`main/validation_checks.py`, monthly) measures for every active candidate on the original TESS light
curves whether the centre of light moves during the transits (dimming on a neighbour star) and
whether the transit period matches the star's rotation or the TESS orbit. A passed check earns its 10
points; a failed check adds a plain-text warning and blocks a green status. The score is a
prioritisation, not a planet probability.

## Data Sources

- TESS / MAST light curves and sector products
- Gaia DR3 stellar parameters and astrometry
- TIC target identifiers and catalog metadata

## Disclaimer

CitizenSky/Kwarves is an independent citizen-science project. Results are preliminary automated screenings based on public data. Candidate classifications are not confirmed planets and require manual vetting, additional data, and professional follow-up.

## Keywords

TESS, Gaia DR3, TIC, exoplanet candidates, habitable zone, K-dwarfs, citizen science, BLS, TLS, follow-up priority.

## Deployment

The [Astro Dashboard workflow](.github/workflows/deploy.yml) checks the public
MAST and Gaia archives hourly and deploys the dashboard to GitHub Pages. It
publishes newly available TESS sectors for monitored targets and reports new
Gaia source catalogues in the run log. Transit analysis, full matrix builds,
and Gaia source cross-matching use the local science pipeline. The root
`index.html` redirects to `dashboard/index.html`.

### Generated dashboard data

`dashboard/lightcurves/` and `dashboard/candidate-details/` are not on `main`. They live on the
`dashboard-data` branch, which always holds just the current state as one commit, so the
repository does not grow with every run. Fetch them after cloning and publish them after a local
pipeline run:

```sh
python3 dashboard/data_branch.py pull                     # fill both folders
python3 dashboard/data_branch.py push -m "What changed"   # publish your changes
```

`dashboard/auto_update_and_publish.py` and the workflows do both steps themselves.

### Private favorites export

The [favorites workflow](.github/workflows/favorites-sync.yml) reads the existing manual
`FAVORIT` assignments. It writes one `favorites.json` to the default branch of a
separate private repository. Manual assignment commits trigger the sync. An hourly
run also picks up changes to the candidate data and retries failed runs. Existing
favorites are included on the first successful run. A candidate with missing
public data keeps its TIC entry and has null fields or empty link lists.

1. Create a private repository such as `CitizenSky/kwarves-favorites`, initialized
   with a README, and grant the ChatGPT GitHub connection access to it.
2. In the Kwarves repository's Actions settings, set the variable `FAVORITES_REPO`
   to the target's `owner/repository`. Set the secret `FAVORITES_TOKEN` to a
   fine-grained token scoped to the target repository with **Contents: read and
   write**.
3. Run **Sync Kwarves favorites** from Actions on `main` to populate the file.

The export includes public dashboard values, structured check statuses, and links
to public dashboard assets. GFOP notes, attachments, and internal vetting reports
are excluded. GitHub credentials stay in Actions. To generate a local snapshot
without GitHub write access, run `python3 dashboard/export_favorites.py --output /tmp/favorites.json`.

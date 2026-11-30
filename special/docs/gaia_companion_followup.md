# Gaia companion follow-up

Run with the scientific Python environment (Python 3.10 or later, NumPy,
Astropy, Matplotlib):

```sh
/opt/anaconda3/bin/python3 special/gaia_companion_followup.py \
  --source-run /Users/koni/astro_projects/reports/gaia_all_candidates/20261129_all_v2 \
  --run-dir /Users/koni/astro_projects/reports/gaia_companion_followup/20261129_nss157 \
  --publish-summary
```

The manifest freezes all NSS targets and their dashboard inputs. Exact Gaia
identifiers select `gaiadr3.binary_masses`. Multiple mass models do not count as
multiple companions. A low lower mass bound without a sufficiently low upper
bound never implies a planetary companion. The 0.08 solar-mass and 13 Jupiter-mass
cutoffs are descriptive screening scales, not physical confirmation criteria.
Reported masses remain conditional on the catalogue combination method. SB1 alone
does not establish a stellar companion mass. SB2 is classified separately as a
double-lined stellar spectrum. Known invalid DR3 orbit identifiers are excluded
from planet interpretation. Invalid ranges, catalogue flags and wholly negative
flux-ratio intervals require review.

HARPS availability is limited to ESO HARPS_RVCAT_V1 (2003–2023). Matching positions
first generate candidates; a unique exact Gaia DR3 identifier in SIMBAD and a
matching alias then validate the catalogue identity. The SIMBAD main service can
fall back to its Harvard and IDIA mirrors. No RV scatter is published for ambiguous
identities. Duplicate exposures do not increase the sample size. Differing
reductions of one exposure require review. RV ranges are descriptive; they are
neither orbital semi-amplitudes nor planet detections. Pipeline versions, masks,
instrument eras and unusually broad CCFs are retained for quality review. The
public diagnostic plot uses drift-corrected velocities and CCF-noise error bars;
it fits no orbit. No upper limit is derived from sparse or missing observations.

TESS periods and existing timing flags are cross-referenced, without a new blind
transit search or a new timing fit. Approximate same/half/double period matches
are explicitly not physical associations. A stellar companion does not exclude
additional planets. No matrix candidate is automatically promoted or rejected
by this review.

Only completed runs enter matrix source `gaia_companion` (integration version 8).
The source is supplementary. A changed Gaia identifier, ephemeris, light curve
or parent analysis excludes the old joint interpretation. Rebuild with
`main/build_candidate_matrix.py --no-color-index` followed by
`dashboard/build_dashboard_data.py --no-auto-update --offline-cache --require-complete`.

Sources:

- [Gaia binary mass table and model combinations](https://gaia.aip.de/metadata/gaiadr3/binary_masses/)
- [Gaia NSS caveats and invalid orbit corrections](https://gea.esac.esa.int/archive/documentation/GDR3/Data_analysis/chap_cu4nss/sec_cu4nss_combined/sec_cu4nss_combined_caveat.html)
- [ESO HARPS catalogue and column units](https://www.eso.org/qi/catalog/show/416)

This work has made use of data from ESA Gaia, processed by DPAC. Based on data
obtained from the ESO Science Archive Facility with DOI:
https://doi.org/10.18727/archive/33. SIMBAD is operated at CDS, Strasbourg.

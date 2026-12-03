# Catalogue identity and local analysis

`catalogue_identity.py` reads the NASA Exoplanet Archive confirmed-planet and
TOI caches produced by the external catalogue check. Identity is associated only
when the TIC matches exactly and the current signal period agrees within 1 %.
(Until 2026-12 the tolerance was 0.1 %; a BLS period from one or two sectors is
often off by a few 0.1 % at long periods. Two planets of one star never orbit
within 1 % of each other, so the wider tolerance cannot mix them up.) Periods at
2x, 3x, 1/2 or 1/3 of a catalogued planet (within 0.5 %) are noted as possible
aliases without changing the status. Linking a published validation to its TOI
entry stays at 0.1 %.
A known host alone does not identify the current signal. Repeated literature
rows are deduplicated by planet name. Missing caches are reported as NOT_CHECKED.

CP/KP or a matching confirmed-planets entry yields CONFIRMED_PLANET. PC/APC
remains TOI_CANDIDATE. Conflicting confirmed and rejected entries are exposed.
The association is not a new confirmation or an independent validation of our
measured transit. Source paths and cache modification dates remain visible.

The matrix stores catalogue_status, catalogue_names and catalogue_json alongside
its local status, class, colour and score. The dashboard shows both dimensions;
local review flags cannot overwrite the published catalogue disposition.
Catalogue cache contents participate in the integration fingerprint, so changes
require rebuilding the matrix before export. GitHub metadata watching does not
replace a new scientific analysis or external catalogue cache refresh.

Example: TIC 75878355 at 9.229291 days associates with TOI-2134 b / TOI 2134.01.
The host's other planet near 95.85 days is not attached to this signal. Our local
SPC_ART warning and score 96 are retained independently.

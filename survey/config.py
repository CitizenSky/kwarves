"""Selection and search settings of the K-dwarf survey (all K dwarfs within 500 light years)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURVEY = ROOT / 'survey'
DATA = SURVEY / 'data'
TARGETS_FILE = DATA / 'targets.csv.gz'
DEFAULT_STATE = ROOT.parent / 'survey_state' / 'survey.db'     # outside the repository (Mac)
DEFAULT_CACHE = ROOT.parent / 'survey_state' / 'lightcurves'   # temporary, emptied per star

VERSION = '1.4.0'   # 1.4: SDE >= 5 and >= 4 transits (benchmark rule C); 1.3: older QLP sectors are read; 1.2: rotation removed for active stars, centroid test

# --- target selection: K dwarfs (main sequence) within 500 ly -----------------------------------
LY_PER_PC = 3.26156
MAX_DISTANCE_LY = 500.0
MIN_PARALLAX_MAS = 1000.0 / (MAX_DISTANCE_LY / LY_PER_PC)      # 6.523 mas
TEFF_RANGE = (3900.0, 5300.0)    # K0 to K9 dwarfs
LOGG_RANGE = (4.2, 5.2)          # main sequence: no giants, no subgiants
TMAG_MAX = 13.5                  # fainter stars have no TESS light curve at useful precision
# TIC queries are split into Teff blocks x declination bands so that no query hits a row limit.
TEFF_STEP = 100.0
DEC_BANDS = [(-90, -60), (-60, -40), (-40, -25), (-25, -10), (-10, 0), (0, 10), (10, 25), (25, 40), (40, 60), (60, 90)]
TIC_COLUMNS = ['ID', 'ra', 'dec', 'plx', 'e_plx', 'd', 'Tmag', 'Teff', 'logg', 'rad', 'mass', 'rho',
               'contratio', 'GAIA', 'disposition', 'objType']

# --- light curves ------------------------------------------------------------------------------
# One product per sector, best first: SPOC 2-min (or 20 s), TESS-SPOC FFI, QLP FFI.
PROVIDERS = ('SPOC', 'TESS-SPOC', 'QLP')
INVENTORY_BATCH = 150            # TICs per MAST query
INVENTORY_RETRIES = 4
DOWNLOAD_TIMEOUT = 120          # seconds without data before a light-curve download counts as a network error
STRAGGLER_MINUTES = 15          # after the time budget: wait this long for running stars, then leave them queued

# --- periodic search (BLS) ---------------------------------------------------------------------
MIN_PERIOD = 0.5                 # days
MAX_PERIOD = 400.0               # covers the K-dwarf habitable zone; needs >= 2 transits in the data
MIN_TRANSITS = 2                 # transits inside the data for the BLS period range
MIN_PERIODIC_EVENTS = 4          # detected transits of a periodic candidate (benchmark rule C, 2026-12-28; was 3)
DURATIONS = (0.04, 0.06, 0.09, 0.13, 0.18, 0.25, 0.35, 0.45)   # days
LONG_TREND_DAYS = 4.0            # trend window for long transits (2 d keeps only 55-80 % of a 6-11 h transit)
LONG_TREND_MIN_DURATION = 0.2    # days; durations from here on are searched and vetted in the 4-d flattening
BIN_MINUTES = 10.0               # light curves are binned before the BLS (speed; 2-min and FFI alike)
MAX_FREQUENCIES = 1_500_000
PERIOD_SEGMENTS = 8              # BLS segments with their own durations and bin width
DURATION_WINDOW = (0.5, 1.5)     # searched durations relative to the expected K-dwarf duration
BLS_PHASE_OVERSAMPLE = 5         # BLS phase bins per duration
OVERSAMPLE = 3.0                 # phase error across the baseline <= duration / oversample
MAX_SIGNALS = 3                  # iterative search: mask the strongest signal, search again
MAX_MASKED_EVENTS = 4            # single deep events masked before the periodic search gives up
DETECTION_SNR = 7.0              # BLS depth SNR of a periodic candidate
DETECTION_SDE = 5.0              # robust SDE (median/MAD) of the BLS peak (benchmark rule C, 2026-12-28; was 7)
# Rule C (special/benchmark/README.md): confirmed on 175 independent stars, 37 instead of 33 of 49 planets and 8 instead
# of 10 false alarms; few sectors years apart fill the periodogram with aliases, so real planets often reach SDE 5-7.

# stellar activity (search.activity / prewhiten): a fast, strong spot modulation is divided out first
ACTIVITY_MIN_ROTATION = 0.3      # days, Lomb-Scargle range
ACTIVITY_MAX_ROTATION = 15.0
ACTIVITY_FAST_ROTATION = 8.0     # slower modulations are followed by the 2-d trend window anyway
ACTIVITY_MIN_POWER = 0.2         # Lomb-Scargle power of the rotation peak
ACTIVITY_MIN_AMPLITUDE_NOISE = 3.0   # half peak-to-peak amplitude in units of the 30-min noise
ACTIVITY_HARMONICS = 3
ACTIVITY_SEGMENT_ROTATIONS = 2.0 # fit segment length in rotation periods (tested: 2 keeps 0.8-0.9 of the depth)
ACTIVITY_SEGMENT_PER_DURATION = 10.0  # prewhitened search only for durations <= segment / 10

# centroid test (search.centroid_shift)
TESS_PIXEL_ARCSEC = 21.0
CENTROID_P_VALUE = 1e-4          # combined chi-square of all sectors
CENTROID_MIN_OFFSET_ARCSEC = 7.0 # implied source distance; below a third of a pixel it is the target itself
CENTROID_PERMUTATIONS = 1000     # phases without a transit for the empirical false-alarm level
CENTROID_PERMUTATION_P = 0.003   # the hypothesis must beat 99.7 % of them (calibrated on confirmed planets
                                 # and fake epochs: 0 of 320 fake epochs below 0.0025)
CENTROID_MIN_PERMUTATIONS = 200  # fewer usable phases (very short periods): chi-square p-value alone

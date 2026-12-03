"""Selection and search settings of the K-dwarf survey (all K dwarfs within 500 light years)."""
from __future__ import annotations

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SURVEY = ROOT / 'survey'
DATA = SURVEY / 'data'
TARGETS_FILE = DATA / 'targets.csv.gz'
DEFAULT_STATE = ROOT.parent / 'survey_state' / 'survey.db'     # outside the repository (Mac)
DEFAULT_CACHE = ROOT.parent / 'survey_state' / 'lightcurves'   # temporary, emptied per star

VERSION = '1.1.0'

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
MIN_PERIODIC_EVENTS = 3          # detected transits of a periodic candidate (2 = duo-transit search)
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
DETECTION_SDE = 7.0              # robust SDE (median/MAD) of the BLS peak; false alarms are removed by the vetting

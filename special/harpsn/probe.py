"""Explore the DACE spectroscopy database for public HARPS-N data (development probe)."""
import time
from collections import Counter
from dace_query.spectroscopy import Spectroscopy

def query(label, **kw):
    t = time.time()
    try:
        rows = Spectroscopy.query_database(output_format='dict', **kw)
        n = len(next(iter(rows.values()))) if rows else 0
        print(f'- {label}: {n} rows ({time.time()-t:.1f}s)')
        return rows
    except Exception as exc:
        print(f'- {label}: {type(exc).__name__} {str(exc)[:200]}')
        return {}
box = {'ra_deg': {'min': 348.2, 'max': 348.45}, 'dec_deg': {'min': 57.1, 'max': 57.25}}
rows = query('box HD 219134', limit=100000, filters=box)
print('  ', Counter(zip(rows.get('instrument_name', []), rows.get('target_catname', []), rows.get('has_rv', []))).most_common(8))
rows = query('box + HARPN + SCIENCE', limit=100000, filters={**box, 'instrument_name': {'equal': ['HARPN']}, 'dpr_catg': {'equal': ['SCIENCE']}})
import json
cands = json.load(open('dashboard/candidates-summary.json'))['candidates'][:15]
t0 = time.time()
for c in cands:
    d = json.load(open(f"dashboard/candidate-details/TIC_{c['tic']}.json"))
    ra, dec = d['raDeg'], d['decDeg']
    r = 30 / 3600
    f = {'ra_deg': {'min': ra - r / max(0.05, __import__('math').cos(__import__('math').radians(dec))), 'max': ra + r / max(0.05, __import__('math').cos(__import__('math').radians(dec)))},
         'dec_deg': {'min': dec - r, 'max': dec + r}, 'dpr_catg': {'equal': ['SCIENCE']}}
    rows = query(f"TIC {c['tic']} dec {dec:.1f}", limit=5000, filters=f)
    if rows:
        print('   ', Counter(zip(rows['instrument_name'], rows['target_catname'], rows['has_rv'])).most_common(5))
print(f'15 cone queries in {time.time()-t0:.1f}s')

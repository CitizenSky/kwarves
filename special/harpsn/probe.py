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
rows = query('all HARPN SCIENCE (limit 1e6)', limit=1000000, filters={'instrument_name': {'equal': ['HARPN']}, 'dpr_catg': {'equal': ['SCIENCE']}})
if rows:
    names = rows['target_catname']
    print(f'   targets {len(set(names))}, has_rv {sum(bool(x) for x in rows["has_rv"])}, with coords {sum(x == x for x in rows["ra_deg"])}')
    print('   programs', Counter(rows['program_code']).most_common(10))
    print('   mjd range', min(rows['obs_start_mjd']), max(rows['obs_start_mjd']))
rows = query('all HARPS03/HARPS15 SCIENCE', limit=1000000, filters={'instrument_name': {'equal': ['HARPS03', 'HARPS15']}, 'dpr_catg': {'equal': ['SCIENCE']}})
if rows:
    print(f'   targets {len(set(rows["target_catname"]))}')

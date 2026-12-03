"""Explore the DACE spectroscopy database for public HARPS-N data (development probe)."""
import pkgutil, time
import dace_query
from dace_query.spectroscopy import Spectroscopy

print('### modules:', [m.name for m in pkgutil.iter_modules(dace_query.__path__)])
def show(label, **kw):
    t = time.time()
    try:
        rows = Spectroscopy.query_database(output_format='dict', **kw)
        n = len(next(iter(rows.values()))) if rows else 0
        print(f'### {label}: {n} rows ({time.time()-t:.1f}s)')
        if n:
            print('```')
            for key, values in rows.items():
                print(key, repr(list(values)[:3])[:150])
            print('```')
        return rows
    except Exception as exc:
        print(f'### {label}: {type(exc).__name__} {str(exc)[:200]}')
show('no filter', limit=2)
show('instrument_name equal', limit=2, filters={'instrument_name': {'equal': ['HARPN']}})
show('ins_name equal', limit=2, filters={'ins_name': {'equal': ['HARPN']}})
show('instrument_group equal', limit=2, filters={'instrument_group': {'equal': ['HARPN']}})

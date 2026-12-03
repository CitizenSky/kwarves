"""Explore the DACE spectroscopy database for public HARPS-N data (development probe)."""
import inspect, json, time
from dace_query.spectroscopy import Spectroscopy

print('### query_database signature')
print('```')
print(inspect.signature(Spectroscopy.query_database))
print(inspect.signature(Spectroscopy.get_timeseries))
print('```')
t = time.time()
rows = Spectroscopy.query_database(limit=3, filters={'ins_name': {'contains': ['HARPN']}}, output_format='dict')
print(f'### one query ({time.time()-t:.1f}s): fields')
print('```')
for key, values in rows.items():
    print(key, repr(list(values)[:3])[:160])
print('```')
for limit in (10000,):
    t = time.time()
    rows = Spectroscopy.query_database(limit=limit, filters={'ins_name': {'contains': ['HARPN']}}, output_format='dict')
    names = rows.get('obj_id_catname') or []
    print(f'### limit {limit}: {len(names)} rows, {len(set(names))} objects in {time.time()-t:.1f}s')
ts = Spectroscopy.get_timeseries('HD 219134', sorted_by_instrument=False, output_format='dict')
print('### timeseries fields')
print('```')
for key, values in list(ts.items())[:80]:
    print(key, repr(list(values)[:2])[:120])
print('```')
for name in ('TOI-1235', 'TIC 103633434', 'GJ 9066'):
    try:
        data = Spectroscopy.get_timeseries(name, sorted_by_instrument=True, output_format='dict')
        print(f'- {name}: {sorted(data)}')
    except Exception as exc:
        print(f'- {name}: {type(exc).__name__} {str(exc)[:150]}')

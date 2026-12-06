#!/usr/bin/env python3
"""Gaia DR3, calibrated HGCA and HARPS inventory for a frozen HZ manifest.

Successful empty tables are distinct from failed queries. Legacy Gaia IDs are
resolved only through a unique official DR2 neighbourhood link. No database
identity is silently rewritten and no catalogue statistic confirms a planet.
"""
import argparse,csv,hashlib,io,json,math,re,time
from pathlib import Path
from datetime import datetime,timezone
from urllib.request import urlopen
from urllib.parse import urlencode
from xml.etree import ElementTree
import numpy as np
from astropy.io.votable import parse_single_table
from astropy.coordinates import SkyCoord
from gaia_dr3_astrometry import NSS_TABLES,summarize


import sys as _lifecycle_sys
from pathlib import Path as _LifecyclePath
_lifecycle_sys.path.insert(0, str(_LifecyclePath(__file__).resolve().parents[1] / 'main'))
from candidate_lifecycle import active_targets

def save(path,data):
    temp=path.with_suffix(path.suffix+'.tmp');temp.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False));temp.replace(path)


def parse_votable(body):
    xml=ElementTree.fromstring(body)
    for node in xml.iter():
        if node.tag.endswith('INFO') and node.attrib.get('name')=='QUERY_STATUS' and node.attrib.get('value') in {'ERROR','OVERFLOW'}:
            raise RuntimeError('TAP query not complete: '+str(node.text or node.attrib['value']))
    # The ESA archive declares 2-D char arrays (arraysize="50x*", DR4 nss tables) that astropy cannot
    # read. With TABLEDATA (votable_plain, see tap) the cell is plain text, so read it as one string.
    if b'<TABLEDATA' in body:body=re.sub(rb'arraysize="\d+x\*?"',rb'arraysize="*"',body)
    table=parse_single_table(io.BytesIO(body)).to_table(use_names_over_ids=True)
    cols=[k for k in table.colnames if table[k].ndim==1 and all(np.isscalar(v) or isinstance(v,np.ma.core.MaskedConstant) for v in table[k])]
    stream=io.StringIO();table[cols].write(stream,format='ascii.csv');stream.seek(0)
    return list(csv.DictReader(stream))


def fetch(endpoint,params,path,refresh=False):
    request_path=path.with_suffix('.request.json')
    if request_path.exists():
        prior=json.loads(request_path.read_text())
        refresh=refresh or prior.get('endpoint')!=endpoint or prior.get('params')!=params
    if refresh or not path.exists():
        with urlopen(endpoint+'?'+urlencode(params),timeout=60) as response:body=response.read()
        rows=parse_votable(body)  # Validate before retaining a cached result.
        path.write_bytes(body)
    else:rows=parse_votable(path.read_bytes())
    save(request_path,{'endpoint':endpoint,'params':params,'retrieved_at_utc':datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat()})
    return rows


def tap(endpoint,query,path,refresh=False):
    fmt='votable_plain' if 'esac.esa.int' in endpoint else 'votable'  # ESA's default is BINARY2
    return fetch(endpoint,{'REQUEST':'doQuery','LANG':'ADQL','FORMAT':fmt,'MAXREC':'100000','QUERY':query},path,refresh)


# Gaia DR3 at Gaia@AIP first; the ESA Gaia Archive serves the same gaiadr3 tables when AIP is down.
GAIA_ENDPOINTS=('https://gaia.aip.de/tap/sync','https://gea.esac.esa.int/tap-server/tap/sync')


GAIA_RETRY_WAIT_S=(5,20)  # the ESA archive rejects a random share of requests with 503 under load


def gaia_tap(query,path,refresh=False):
    """Query Gaia DR3 at the first endpoint that answers, each endpoint up to 3 times;
    returns (rows, endpoint used)."""
    errors=[]
    for wait in (*GAIA_RETRY_WAIT_S,None):
        for endpoint in GAIA_ENDPOINTS:
            try:return tap(endpoint,query,path,refresh),endpoint
            except Exception as e:errors.append(f'{endpoint}: {e}')
        if wait:time.sleep(wait)
    raise RuntimeError('; '.join(errors[-len(GAIA_ENDPOINTS):]))


def gaia_origin(endpoint):
    return 'Gaia DR3 via ESA Gaia Archive TAP' if endpoint and 'esac.esa.int' in endpoint else 'Gaia DR3 via Gaia@AIP TAP'


def gaia_queries(ids,folder,prefix='',refresh=False):
    results={}
    for name in ['gaia_source',*NSS_TABLES]:
        query=f"SELECT * FROM gaiadr3.{name} WHERE source_id IN ({','.join(sorted(ids))})"
        try:
            rows,endpoint=gaia_tap(query,folder/f'{prefix}{name}.vot',refresh)
            results[name]={'status':'SUCCESS','rows':len(rows),'data':rows,'query':query,'endpoint':endpoint}
        except Exception as e:results[name]={'status':'ERROR','error':str(e),'data':[],'query':query,'endpoint':None}
    return results


def gaia_subset(results,sid,stamp):
    tables={name:{**r,'data':[row for row in r.get('data',[]) if row.get('source_id')==sid]} for name,r in results.items()}
    for table in tables.values():table['rows']=len(table['data']) if table['status']=='SUCCESS' else None
    return {'retrieved_at_utc':stamp,'tables':tables}


def check_gaia(targets,run,refresh=False):
    folder=run/'catalogues';ids={str(t['candidate']['gaia_id']) for t in targets};results=gaia_queries(ids,folder,refresh=refresh)
    found={row['source_id'] for row in results['gaia_source'].get('data',[])};missing=ids-found
    associations={};resolved={}
    if missing and results['gaia_source']['status']=='SUCCESS':
        query="SELECT * FROM gaiadr3.dr2_neighbourhood WHERE dr2_source_id IN ("+','.join(sorted(missing))+')'
        try:
            links,_=gaia_tap(query,folder/'dr2_neighbourhood.vot',refresh)
            for old in missing:
                rows=[row for row in links if row.get('dr2_source_id')==old]
                if len(rows)==1:
                    sid=rows[0]['dr3_source_id'];associations[old]={'method':'gaiadr3.dr2_neighbourhood','original_source_id':old,'resolved_source_id':sid,'match_count':1,'ambiguous':False,'link':rows[0]}
            if associations:resolved=gaia_queries({a['resolved_source_id'] for a in associations.values()},folder,'resolved_',refresh)
        except Exception as e:save(folder/'gaia_association_error.json',{'status':'QUERY_UNAVAILABLE','error':str(e)})
    for target in targets:
        tic=target['tic'];directory=run/f'TIC_{tic}';directory.mkdir(exist_ok=True);old=str(target['candidate']['gaia_id']);association=associations.get(old)
        sid=association['resolved_source_id'] if association else old;source=resolved if association else results
        path=folder/('resolved_gaia_source.vot' if association else 'gaia_source.vot')
        stamp=datetime.fromtimestamp(path.stat().st_mtime,timezone.utc).isoformat() if path.exists() else None
        query=gaia_subset(source,sid,stamp);save(directory/'gaia_queries_final.json',query)
        try:metrics=summarize(query,sid)
        except Exception as e:
            metrics={'status':'GAIA_SOURCE_UNRESOLVED','source_id':sid,'ruwe':None,'nss_query_complete':False,'nss_rows':{name:None for name in NSS_TABLES},
                'interpretation_de':'Die Gaia-Identität oder vollständige DR3-Abfrage bleibt ungeklärt. Fehlende Werte sind kein unauffälliger Befund.',
                'data_origin':gaia_origin(results['gaia_source'].get('endpoint')),'retrieved_at_utc':stamp,'limitations_de':str(e)}
        report={'TIC':tic,'source_id':sid,'release':'DR3','summary':metrics}
        if association:report['association']=association;metrics['association']=association
        save(directory/'gaia_astrometry_review.json',report)
        print('GAIA',tic,metrics['status'],flush=True)


def check_hgca(targets,run,refresh=False):
    actual={t['tic']:json.loads((run/f"TIC_{t['tic']}/gaia_astrometry_review.json").read_text()) for t in targets}
    ids=sorted({review['source_id'] for review in actual.values() if review['summary']['status']!='GAIA_SOURCE_UNRESOLVED'})
    endpoint='https://vizier.cfa.harvard.edu/viz-bin/votable';error=None
    try:rows=fetch(endpoint,{'-source':'J/ApJS/254/42/catalog','Gaia':','.join(ids),'-out.all':'1','-out.max':'unlimited'},run/'catalogues/hgca_all.vot',refresh)
    except Exception as e:rows=[];error=str(e)
    for t in targets:
        review=actual[t['tic']];matches=[row for row in rows if row.get('Gaia')==review['source_id']];stats=[]
        for row in matches:
            try:
                chi=float(row['chi2']);stats.append({'HIP':row['HIP'],'chi_squared_constant_pm_2dof':chi,'pvalue_2dof':math.exp(-chi/2),'acceleration_review':chi>13.815510557964274})
            except (ValueError,KeyError):continue
        status='QUERY_UNAVAILABLE' if error else 'IDENTITY_UNRESOLVED' if review['summary']['status']=='GAIA_SOURCE_UNRESOLVED' else 'HGCA_ACCELERATION_REVIEW' if any(x['acceleration_review'] for x in stats) else 'HGCA_MATCH_NO_STRONG_ACCELERATION_FLAG' if stats else 'NO_MATCH_IN_HGCA_EDR3'
        save(run/f"TIC_{t['tic']}/hgca_review.json",{'status':status,'matches':stats,'matched_source_id':review['source_id'],'error':error,
            'catalogue':'J/ApJS/254/42/catalog, Brandt 2021','match_basis':'Exact current Gaia identifier, including documented unique DR2-to-DR3 links.',
            'limitations':'Published chi-square for constant proper motion with 2 degrees of freedom. This is a calibrated long-baseline flag, not a planet mass or an association with the TESS signal.'})


def check_harps(targets,run,refresh=False):
    endpoint='https://archive.eso.org/tap_cat/sync';folder=run/'catalogues'
    try:
        stars=tap(endpoint,'SELECT DISTINCT main_id_simbad,ra_simbad,dec_simbad,pmra_simbad,pmdec_simbad FROM safcat.HARPS_RVCAT_V1',folder/'harps_stars.vot',refresh)
        stars=[s for s in stars if s.get('ra_simbad') and s.get('dec_simbad')]
        positions=SkyCoord([float(s['ra_simbad']) for s in stars],[float(s['dec_simbad']) for s in stars],unit='deg');matches={}
        for t in targets:
            review=json.loads((run/f"TIC_{t['tic']}/gaia_astrometry_review.json").read_text())['summary'];ra=review.get('ra_deg');dec=review.get('dec_deg')
            if ra is None or dec is None:ra,dec=t['dashboard']['raDeg'],t['dashboard']['decDeg']
            coords=[SkyCoord(ra,dec,unit='deg')]
            if review.get('pmra_masyr') is not None and review.get('pmdec_masyr') is not None:
                dt=2000.-(review.get('reference_epoch') or 2016.)
                coords.append(SkyCoord(ra+dt*review['pmra_masyr']/3600000/math.cos(math.radians(dec)),dec+dt*review['pmdec_masyr']/3600000,unit='deg'))
            sep=np.min(np.array([coord.separation(positions).arcsec for coord in coords]),axis=0)
            matches[t['tic']]=[{**star,'match_separation_arcsec':float(s)} for star,s in zip(stars,sep) if s<=3]
        names=sorted({row['main_id_simbad'] for rows in matches.values() for row in rows});measurements=[]
        if names:
            query='SELECT * FROM safcat.HARPS_RVCAT_V1 WHERE main_id_simbad IN ('+','.join("'"+name.replace("'","''")+"'" for name in names)+')'
            measurements=tap(endpoint,query,folder/'harps_measurements.vot',refresh)
        for t in targets:
            hits=matches[t['tic']];names={row['main_id_simbad'] for row in hits};rows=[row for row in measurements if row['main_id_simbad'] in names]
            directory=run/f"TIC_{t['tic']}";save(directory/'harps_measurements.json',rows)
            save(directory/'spectra_review.json',{'status':'MATCH_REQUIRES_IDENTITY_REVIEW' if len(names)>1 else 'MEASUREMENTS_AVAILABLE' if rows else 'NO_MATCH_IN_HARPS_RVCAT_V1',
                'matched_stars':hits,'measurement_count':len(rows),'data_origin':'ESO HARPS_RVCAT_V1, 2003-2023 catalogue','endpoint':endpoint,
                'match_basis':'Minimum separation <=3 arcsec at Gaia reference and PM-propagated J2000 positions; manual identity/epoch validation before orbital fitting.',
                'limitations':'Availability check only; no RV orbit fit. No match in this catalogue is not a statement about all spectroscopic archives.'})
    except Exception as e:
        for t in targets:save(run/f"TIC_{t['tic']}/spectra_review.json",{'status':'QUERY_UNAVAILABLE','measurement_count':None,'error':str(e),'endpoint':endpoint})


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--run-dir',type=Path,required=True);p.add_argument('--refresh',action='store_true');args=p.parse_args()
    run=args.run_dir;targets=active_targets(json.loads((run/'targets.json').read_text()));(run/'catalogues').mkdir(exist_ok=True)
    fingerprint=hashlib.sha256((run/'targets.json').read_bytes()).hexdigest();stamp=run/'catalogue_input_fingerprint.json'
    if stamp.exists() and json.loads(stamp.read_text())['sha256']!=fingerprint:raise RuntimeError('Frozen target manifest changed; start a new run')
    save(stamp,{'sha256':fingerprint,'targets':len(targets)})
    check_gaia(targets,run,args.refresh);check_hgca(targets,run,args.refresh);check_harps(targets,run,args.refresh)
    save(run/'catalogue_checks_complete.json',{'targets':len(targets),'completed_at_utc':datetime.now(timezone.utc).isoformat()})

if __name__=='__main__':main()

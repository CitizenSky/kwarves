#!/usr/bin/env python3
"""Summarize preserved Gaia DR3 TAP responses; never fit a fictitious orbit.

Queries must have completed successfully, including empty NSS tables. RUWE and
excess noise are quality diagnostics, not a planetary orbital amplitude.
"""
import argparse
import json
import math
from pathlib import Path

NSS_TABLES=('nss_two_body_orbit','nss_acceleration_astro','nss_non_linear_spectro','nss_vim_fl')


def number(row,key):
    try:
        value=float(row.get(key,''))
        return value if math.isfinite(value) else None
    except (ValueError,TypeError):return None


def summarize(query_result, source_id):
    tables=query_result['tables']
    main=tables.get('gaia_source',{})
    esa='esac.esa.int' in str(main.get('endpoint') or '')  # which Gaia archive answered
    if main.get('status')!='SUCCESS' or len(main.get('data',[]))!=1:
        raise ValueError('Exactly one successful Gaia DR3 main-source row is required')
    row=main['data'][0]
    if str(row.get('source_id'))!=str(source_id):raise ValueError('Gaia source identity mismatch')
    counts={name:(tables[name]['rows'] if tables.get(name,{}).get('status')=='SUCCESS' else None) for name in NSS_TABLES}
    complete=all(value is not None for value in counts.values())
    count=sum(value or 0 for value in counts.values())
    ruwe=number(row,'ruwe');noise=number(row,'astrometric_excess_noise');sig=number(row,'astrometric_excess_noise_sig')
    if not complete:
        status='INCOMPLETE_NSS_CHECK';interpretation='Begleitertabellen nicht vollständig geprüft; kein Negativnachweis möglich.'
    elif count:
        status='NSS_SOLUTION_REPORTED';interpretation='Gaia DR3 enthält eine NSS-Lösung; Lösungstyp und Begleitermasse sind separat zu prüfen. Keine automatische Planetenbestätigung.'
    elif ruwe is not None and ruwe>1.4:
        status='ASTROMETRY_NEEDS_REVIEW';interpretation='RUWE erhöht, aber keine veröffentlichte NSS-Lösung. Ursache ungeklärt; kein Planetenbeleg.'
    elif noise is not None and noise>0 and sig is not None and sig>2:
        status='EXCESS_NOISE_WITHOUT_NSS_SOLUTION';interpretation='Formal signifikante astrometrische Zusatzstreuung, keine veröffentlichte Bahn- oder Beschleunigungslösung. Kein belastbarer Nachweis eines planetaren Sternwackelns.'
    else:
        status='NO_STRONG_CATALOGUE_INDICATOR';interpretation='Keine starke Auffälligkeit in den geprüften DR3-Katalogindikatoren. Kleine Planeten sind dadurch nicht ausgeschlossen.'
    result=dict(status=status,interpretation_de=interpretation,source_id=str(source_id),ruwe=ruwe,
        planet_multiplicity_status='NOT_DETERMINABLE_FROM_DR3_CATALOGUE',
        astrometric_excess_noise_mas=noise,astrometric_excess_noise_significance=sig,
        nss_query_complete=complete,nss_rows=counts,non_single_star=number(row,'non_single_star'),
        duplicated_source=str(row.get('duplicated_source')).lower() in {'true','1'},
        astrometric_params_solved=number(row,'astrometric_params_solved'),
        visibility_periods_used=number(row,'visibility_periods_used'),
        ipd_frac_multi_peak=number(row,'ipd_frac_multi_peak'),
        parallax_mas=number(row,'parallax'),parallax_error_mas=number(row,'parallax_error'),
        ra_deg=number(row,'ra'),dec_deg=number(row,'dec'),reference_epoch=number(row,'ref_epoch'),
        pmra_masyr=number(row,'pmra'),pmdec_masyr=number(row,'pmdec'),
        radial_velocity_kms=number(row,'radial_velocity'),radial_velocity_error_kms=number(row,'radial_velocity_error'),
        rv_nb_transits=number(row,'rv_nb_transits'),rv_chisq_pvalue=number(row,'rv_chisq_pvalue'),
        rv_amplitude_robust_kms=number(row,'rv_amplitude_robust'),
        data_origin=('Gaia DR3 via ESA Gaia Archive TAP' if esa else 'Gaia DR3 via Gaia@AIP TAP'),retrieved_at_utc=query_result.get('retrieved_at_utc'),
        source_url=('https://gea.esac.esa.int/archive/documentation/GDR3/Gaia_archive/chap_datamodel/sec_dm_main_source_catalogue/ssec_dm_gaia_source.html'
                    if esa else 'https://gaia.aip.de/metadata/gaiadr3/gaia_source/'),
        limitations_de='DR3 liefert hier keine astrometrischen Einzelmessungen zum eigenen Bahnfit. Excess noise ist keine Bahnamplitude; seine Signifikanz ist kein Gauß-Sigma-Planetennachweis. Unauffällige Katalogindikatoren schließen kleine Planeten nicht aus.')
    result['nss_solutions'] = [dict(table=name, solution_type=r.get('nss_solution_type'),
        period_days=number(r,'period'), period_error_days=number(r,'period_error'),
        eccentricity=number(r,'eccentricity'), significance=number(r,'significance'),
        goodness_of_fit=number(r,'goodness_of_fit'))
        for name in NSS_TABLES for r in tables.get(name,{}).get('data',[])]
    return result


def reflex_scale(parallax_mas,period_days,mstar_solar,planet_earth):
    """Dark companion, illustrative Keplerian reflex semimajor axis, not a fit."""
    if min(parallax_mas,period_days,mstar_solar,planet_earth)<=0:raise ValueError('Positive scenario parameters required')
    mp=planet_earth*3.0034896e-6
    a=((mstar_solar+mp)*(period_days/365.25)**2)**(1/3)
    return a*mp/(mstar_solar+mp)*parallax_mas*1000  # microarcseconds


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--query-dir',type=Path,required=True);p.add_argument('--tic',type=int,required=True)
    p.add_argument('--source-id',required=True);p.add_argument('--period',type=float)
    p.add_argument('--illustrative-stellar-mass',type=float,default=.6)
    args=p.parse_args();query=json.loads((args.query_dir/'queries_aip.json').read_text())
    metrics=summarize(query,args.source_id)
    if args.period and metrics['parallax_mas']:
        metrics['illustrative_scale']={'assumed_period_days':args.period,'assumed_stellar_mass_solar':args.illustrative_stellar_mass,
            'not_measured_masses':True,'not_a_detection_limit':True,
            'reflex_microarcsec':{str(m):reflex_scale(metrics['parallax_mas'],args.period,args.illustrative_stellar_mass,m) for m in [1,5,10]}}
    output={'TIC':args.tic,'source_id':args.source_id,'release':'DR3','summary':metrics,
            'queries_file':'queries_aip.json','raw_source_file':'gaia_source.vot'}
    (args.query_dir/'gaia_astrometry_review.json').write_text(json.dumps(output,ensure_ascii=False,indent=2,allow_nan=False))
    print(json.dumps(metrics,ensure_ascii=False,indent=2))

if __name__=='__main__':main()

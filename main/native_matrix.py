"""Canonical matrix row from current native V3 measurements, without legacy flags."""
import json,math,statistics

def build_native_row(candidate,record,updated_at):
    m=record['data']['summary'];search=m['search'];score=m['evidence_score']
    established=m['diagnostic_snr']>=7 and m['detected_events']>=2
    severe='ODD_EVEN_REVIEW' in m['review_flags'] and 'SECONDARY_REVIEW' in m['review_flags']
    status='SPC_ART' if established else 'NEEDS_MORE_DATA';color='YELLOW' if established else 'PURPLE'
    if severe:status,color='SPC_ART','YELLOW'
    # Local depth/secondary tests alone never confirm or irrevocably reject a planet.
    events=[r for r in m['events'] if r['status']=='MEASURED']
    visible=[r for r in events if r['snr']>=3]
    depths=[r['depth']*1000 for r in visible]
    stats={'source':'NATIVE_V3','csv_available':True,'individual_transit_count':len(m['events']),
           'csv_path':record['data'].get('event_csv',''),
           'visible_transit_count':len(visible),'robust_transit_count':sum(r['snr']>=5 for r in events),
           'median_depth_ppt':statistics.median(depths) if depths else None,
           'median_single_transit_snr':statistics.median([r['snr'] for r in visible]) if visible else None,
           'depth_scatter_ppt':statistics.pstdev(depths) if len(depths)>1 else 0 if depths else None,
           'depth_stability':m['depth_status'],'plot_available':True,'plot_status':'PLOT_AVAILABLE',
           'individual_transit_plot_path':record['data'].get('plot_path','')}
    exported=[{'epoch':r['epoch'],'expected_time':r['center'],'depth_ppt':r.get('depth',0)*1000 if 'depth' in r else None,
               'local_snr':r.get('snr'),'visible':r.get('snr',0)>=3,'n_in':r['n_in'],'n_out':r.get('n_before',0)+r.get('n_after',0)} for r in m['events']]
    return {'tic_id':candidate['TIC'],'candidate_id':candidate['id'],'period_days':search['period'],
            'planet_radius_re':candidate.get('planet_radius_earth'),'snr':m['diagnostic_snr'],
            'n_transits':m['covered_events'],'n_sectors':len(m['products']),'depth_ppt':(m['depth'] or 0)*1000,
            'duration_hours':search['duration']*24,'sap_pdcsap_match':'AVAILABLE_UNVALIDATED' if m['sap_pdc'] else 'UNKNOWN',
            'odd_even_result':'OK' if m['odd_even_status']=='NO_SIGNIFICANT_DIFFERENCE' else 'REVIEW' if m['odd_even_status']=='SIGNIFICANT_DIFFERENCE_REVIEW' else 'UNKNOWN',
            'secondary_eclipse':'REVIEW' if m['secondary_status']=='SIGNIFICANT_DIP_REVIEW' else 'NO' if m['secondary_status']=='NO_SIGNIFICANT_DIP' else 'UNKNOWN',
            'depth_stability':'STABLE' if m['depth_status']=='CONSISTENT_WITH_ERRORS' else 'REVIEW' if m['depth_status']=='DEPTH_VARIATION_REVIEW' else 'UNKNOWN',
            'transit_shape':'SHAPE_UNCLEAR','transit_shape_source':'NATIVE_V3_BOX_FIT_NOT_MORPHOLOGY','transit_shape_score':.5,
            'shape_status':'MORPHOLOGY_NOT_VALIDATED','shape_snr':m['diagnostic_snr'],'measured_depth_ppt':(m['depth'] or 0)*1000,
            'folded_lc_quality':'NATIVE_REASSESSED','shape_blocking_issues':'MORPHOLOGY_AND_BLEND_REVIEW',
            'rotation_risk':'UNKNOWN','data_gap_risk':'LOW' if m['covered_events']>=3 else 'UNKNOWN','sector_edge_risk':'UNKNOWN',
            'visible_transits':len(visible),'clean_sector_count':len(m['products']),
            'hz_status':candidate.get('hz_status'),'distance_ly':candidate.get('distance_ly'),
            'status':status,'status_color':color,'extended_class':'NATIVE_SIGNAL_REVIEW' if established else 'NATIVE_INSUFFICIENT_SIGNAL',
            'evidence_score':score,'score_interpretation':'LOCAL_EVIDENCE_STRONG' if score>=90 else 'LOCAL_EVIDENCE_REVIEW',
            'decision_reason':'Originale TESS-Photometrie neu ausgewertet. Lokale Evidenz ist keine Planetenbestätigung. '+', '.join(m['review_flags']),
            'next_step':'Quellenzuordnung, Aktivität und Transithypothese unabhängig validieren; keine automatische Freigabe.',
            'individual_transit_statistics_json':json.dumps(stats,ensure_ascii=False),'individual_transit_events_json':json.dumps(exported),
            'individual_transit_plot_path':record['data'].get('plot_path',''),'source_status':candidate.get('status',''),
            'updated_at':updated_at}

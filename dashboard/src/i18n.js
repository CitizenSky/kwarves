import { state, SUPPORTED_LANGS, LANGUAGE_KEY, LANGUAGE_LOCALES, tessMission, SPECIAL_SECTOR_LABELS } from './state.js';

export const I18N = {
  de: {
    app_title: "CitizenSky \u2013 Exoplanet Candidate Dashboard",
    nav_kandidaten: "Kandidaten",
    nav_analyse: "Analyse",
    nav_tess: "TESS",
    nav_projekt: "Projekt",
    about_project_title: "Über CitizenSky / Methodik",
    lang_switch_label: "Sprache",
    nav_tree: "Baumstruktur",
    nav_map: "Sternkarte",
    nav_tess: "TESS",
    nav_curves: "Lichtkurven",
    nav_table: "Kandidaten",
    nav_docs: "Projektlogik",
    nav_impressum: "Impressum",
    nav_admin: "ExoFOP Review",
    sidebar_rule_title: "Leseregel",
    sidebar_rule_text: "Der HZ-Filter zeigt KONSERVATIVE_HZ, OPT_HZ_INNEN und OPT_HZ_AUSSEN sowie HZ-Grenzfälle, deren Einstrahlung höchstens 15 % neben der HZ liegt.",
    refresh_data: "Daten neu bauen",
    search_placeholder: "Suche: TIC, Farbe, HZ, Status",
    hint_button_title: "Hinweise",
    notifications_title: "Dashboard Hinweise",
    notifications_empty: "Keine neuen Neubewertungen im letzten automatischen Lauf.",
    notifications_summary: "{total} Hinweise aus dem letzten automatischen Lauf. LIVE_NOW: {live}, UPCOMING: {upcoming}, WAITING_DATA: {waiting}.",
    notifications_updated: "Aktualisiert: {date}",
    notification_change_count: "{count} Bewertungsfelder geändert",
    notification_new_sectors: "Neue Sektoren: {sectors}",
    notification_recheck_line: "Recheck: {status} \u00b7 aktueller Sektor: {current} \u00b7 nächster Plan: {next} \u00b7 Daten ca.: {date}",
    toast_notifications: "{count} Dashboard-Hinweise geöffnet.",
    hz_focus: "HZ Fokus",
    lede: "Analyse echter TESS-Daten mit Farbklassifikation, Lichtkurven-Vetting und interaktiver Sternkarte.",
    kpi_total: "Alle Kandidaten",
    kpi_total_sub: "aus Manifest",
    kpi_green: "Grün",
    kpi_green_sub: "Grün: lokal ohne Prüfwarnung",
    kpi_archive_sub: "Bestätigt (Archiv)",
    kpi_green_none: "Noch kein Kandidat hat alle Prüfungen bestanden.",
    kpi_archive_note: "Bekannte Planeten, abgeschlossen; keine eigenen Funde. Klick zeigt die Liste.",
    kpi_yellow: "Orange",
    kpi_yellow_sub: "Orange: Recheck",
    kpi_spc_prep: "SPC Prep",
    kpi_spc_prep_sub: "SPC-Vorbereitung",
    kpi_red: "Rot",
    kpi_red_sub: "Rot: FP/Systematik",
    kpi_violet: "HZ",
    kpi_violet_sub: "in der HZ (Periode oft unsicher)",
    filter_all: "Alle",
    filter_green: "Grün",
    filter_yellow: "Orange",
    filter_spc_prep: "SPC Prep",
    filter_vvt: "VVT Shortlist",
    filter_ttv: "TTV / Mehrplaneten-Prüfung",
    vvt_queue_title: "VVT Shortlist",
    vvt_queue_sub: "ExoFOP-nahe Kandidaten mit echten Lichtkurven- und Vetting-Daten.",
    vvt_candidates_empty: "Keine VVT-Shortlist-Kandidaten.",
    filter_red: "Rot",
    filter_violet: "HZ",
    curves_filter_all: "Alle",
    curves_filter_green: "Grün",
    curves_filter_spc_prep: "Gelb",
    curves_filter_orange: "Orange",
    curves_filter_red: "Rot",
    curves_filter_violet: "HZ",
    map_legend_confirmed: "Hellgrün mit Ring = bestätigter Planet (TOI)",
    map_legend_green: "Grün = Kandidat",
    map_legend_yellow: "Orange = in Prüfung",
    map_legend_spc_prep: "Gelb = SPC Prep",
    map_legend_red: "Rot = FP/Rejected",
    color_needs_data: "Mehr Daten nötig",
    map_legend_violet: "Violett = mehr Daten nötig",
    map_legend_hz: "Türkiser Ring = HZ",
    map_legend_selected: "Weisser Ring = ausgewählt",
    map_legend_sun: "Sonne/Erde (Standpunkt)",
    map_notice_symbolic: "Vereinfachte Sternkarten-Planungsansicht. Positionen, Winkel und Abstände sind symbolisch und nicht astronomisch masstabsgetreu.",
    map_notice_gaia_full: "Astrometrische Himmelskarte auf Gaia-Basis (RA/Dec) für alle {total} Kandidaten. Winkel/Anordnung sind astronomisch, die Radialtiefe ist für die Visualisierung skaliert.",
    map_notice_gaia_mixed: "Gemischte Karte: {gaia} Kandidaten mit Gaia-RA/Dec ({pct}%), {fallback} noch als Heuristik. Winkel sind nur für Gaia-Punkte astronomisch korrekt.",
    tess_notice_symbolic: "Vereinfachte TESS-Planungsansicht. Positionen, Winkel und Abstände sind symbolisch und nicht astronomisch masstabsgetreu.",
    timeline_title: "TESS Coverage Timeline",
    timeline_observed: "Bisher beobachtet",
    timeline_planned: "Geplant",
    timeline_next: "Nächste Beobachtung",
    timeline_status: "Status",
    selected_title: "Ausgewählter Kandidat",
    selected_subtitle: "Hier steht die Begründung in Klartext.",
    chip_violet_hz: "HZ",
    chip_matrix_prefix: "Matrix {value}",
    chip_evidence_prefix: "Gesamt {value}/100",
    chip_curve_available: "Lichtkurve vorhanden",
    detail_matrix_status: "Matrix Status",
    detail_matrix_class: "Matrix Klasse",
    detail_evidence_score: "Gesamtbewertung /100",
    detail_distance: "Distanz",
    detail_period: "Periode",
    detail_snr: "SNR",
    detail_transits_visible: "Transits sichtbar",
    detail_matrix_transits: "Matrix Transits/Sektoren",
    detail_radius: "Radius",
    detail_status: "Status",
    detail_shape: "Transitform",
    detail_sap_pdcsap: "SAP vs PDCSAP",
    detail_oddeven: "Odd/Even",
    detail_secondary: "Secondary Eclipse",
    detail_depth: "Tiefe",
    detail_duration: "Dauer",
    detail_depth_stable: "Tiefe stabil?",
    detail_data_gap: "Datenlücken-Risiko",
    detail_sector_edge: "Sektorrand-Risiko",
    detail_alias: "Period-Alias-Risiko",
    detail_rotation: "Aktivitäts-Risiko",
    detail_ra: "RA",
    detail_dec: "Dec",
    detail_map_source: "Koordinatenquelle",
    map_source_gaia: "Gaia DR3/DR2 (astrometrisch)",
    map_source_fallback: "Heuristik (ohne RA/Dec)",
    matrix_reason_label: "Matrix Begründung",
    matrix_next_label: "Nächster Schritt",
    path_prefix: "Pfad",
    footer_alert: "\u26a0\ufe0f Vorläufige Forschungsergebnisse. Kandidatenbewertungen können sich durch neue TESS-Daten, Follow-up-Beobachtungen oder externe Analysen ändern.",
    footer_about: "About",
    footer_impressum: "Impressum",
    footer_privacy: "Privacy",
    footer_github: "GitHub",
    toggle_expand: "Bereich aufklappen",
    toggle_collapse: "Bereich zuklappen",
    tess_compare_expand: "3D TESS-Sektorenkarte aufklappen",
    tess_compare_collapse: "3D TESS-Sektorenkarte einklappen",
    phase_completed: "Abgeschlossen",
    phase_planned: "Geplant",
    phase_running: "Laufend",
    unknown: "unbekannt",
    not_available: "nicht verfügbar",
    not_set: "nicht gesetzt",
    no_entries: "Noch keine Einträge.",
    table_empty_search: "Keine Kandidaten für diese Suche.",
    table_count_label: "Kandidaten",
    table_empty_filter: "Keine Kandidaten im aktuellen Filter.",
    top_candidates_empty: "Aktuell keine öffentlich freigegebenen ExoFOP-/SPC-Kandidaten. Interne Prep-Faelle liegen im Admin-Bereich.",
    followup_candidates_empty: "Keine Follow-up-Kandidaten.",
    followup_expand: "Follow-up ausklappen",
    followup_collapse: "Follow-up einklappen",
    no_yellow_reason_tags: "Keine gelben Reason Tags.",
    no_next_check: "Kein nächster Check gesetzt.",
    yellow_summary_default: "Orange: wissenschaftlich interessant, aber nicht sauber genug für automatisches Grün",
    yellow_summary_not_yellow: "Dieser Kandidat ist aktuell nicht orange markiert.",
    why_label: "Warum?",
    followup_label: "Follow-up",
    reason_tags_label: "Reason Tags",
    next_check_label: "Next Check",
    observed_label: "Beobachtet",
    current_label: "aktuell",
    next_plan_label: "nächster Plan",
    data_approx_label: "Daten ca.",
    db_recheck_label: "DB-Recheck",
    map_status_blue: "Blau: kommende Beobachtung geplant.",
    exofop_criteria_label: "ExoFOP-Kriterien erfüllt?",
    yes_label: "Ja",
    no_review_open: "Nein - Review offen",
    admin_exofop_empty: "Keine internen ExoFOP-Prep-Kandidaten.",
    no_candidate_selected: "Kein Kandidat ausgewählt.",
    status_add_sector_data: "Erst Sektordaten aus MAST/TESS ergänzen.",
    status_recheck_possible: "Recheck möglich, sobald neue TESS-Daten verfügbar sind.",
    status_waiting_data: "Warten auf neue Daten: aktuell keine passende neue Beobachtung.",
    status_no_recheck: "Kein Recheck geplant: keine zukünftigen TESS-Sektoren bekannt.",
    next_no_sector: "Kein passender Year-8-Sektor geplant.",
    next_running: "S{sector} läuft jetzt ({range}).",
    next_in_days: "S{sector} in {days} Tagen ({date}).",
    not_computable_missing_history: "nicht berechenbar - Sektorhistorie fehlt",
    map_status_green: "Grün: Recheck möglich - Kandidat liegt im relevanten geplanten Bereich.",
    map_status_yellow: "Gelb: Warten auf neue Daten - aktuell keine neue passende Beobachtung.",
    map_status_red: "Rot: Kein Recheck geplant - keine zukünftigen TESS-Sektoren bekannt.",
    map_status_missing: "Weiss: Daten fehlen - bitte Sektorhistorie aus MAST/TESS ergänzen.",
    map_status_hint: "Auswahl zeigt, ob der Kandidat im geplanten TESS-Bereich liegt.",
    match_year8_none: "0 Sektoren",
    match_year8_count: "{count} Sektoren ({list})",
    match_current_running: "S{sector} (laufend)",
    match_current_next: "S{sector} (nächster)",
    observed_unknown_chip: "Sektorhistorie unbekannt",
    planned_unknown_chip: "keine zukünftigen Sektoren bekannt",
    status_chip_green: "Recheck möglich",
    status_chip_yellow: "Warten auf neue Daten",
    status_chip_red: "Kein Recheck geplant",
    status_chip_missing: "Daten fehlen",
    tess_label_candidate_sector: "Grün = Kandidatensektor",
    tess_label_observed: "Blau = beobachtet",
    tess_label_planned: "Gelb = aktuell/geplant",
    tess_label_background: "Grau = Hintergrund",
    chart_legend_map: "Mitte = Sonne/Erde \u00b7 innen = näher \u00b7 grosse 2D-Kugeln = bessere SNR",
    chart_legend_tess: "Grün = Kandidatensektor \u00b7 Blau = beobachtet \u00b7 Gelb = aktuell/geplant",
    tess_status_none: "Kein laufender Sektor im Year-8-Ausschnitt.",
    tess_status_running: "S{sector} läuft aktuell. Restdauer ca. {days} Tage bis {date}.",
    tess_status_next: "Nächster Sektor ist S{sector} und startet in ca. {days} Tagen ({date}).",
    tess_sector_next: "S{sector} (nächster)",
    tess_updated_at: "Quellenstand: {date} (tess-point, TESS Year 8/9).",
    color_plus_violet: "{base} + HZ",
    color_green_violet: "Grün + HZ",
    not_hz: "nicht HZ",
    showing_limited_results: "Zeige 260 von {count} Treffern. Suche nach TIC, um enger zu filtern.",
    no_curve_found: "Keine Lichtkurve gefunden",
    no_curve_selected: "Keine Lichtkurve ausgewählt",
    no_curve_for_filter: "Keine passende Lichtkurve im aktuellen Filter.",
    loading_curve: "Lade kombinierte Lichtkurve ...",
    curve_load_failed: "PNG konnte nicht geladen werden. Bitte Pfad/Deploy prüfen.",
    folder_missing: "kein Kandidatenordner",
    selected_path_missing: "kein Level-0-Pfad gefunden",
    status_inactive: "Inaktiv",
    status_active: "Aktiv",
    status_loading: "Startet...",
    status_paused_filter: "Pausiert (Eigenfilter)",
    status_paused_localhost: "Pausiert (localhost)",
    status_error: "Fehler",
    status_unknown_error: "Unbekannter Fehler.",
    analytics_endpoint_missing: "Kein externer Tracking-Endpunkt konfiguriert.",
    analytics_loading: "Tracking-Skript wird geladen.",
    analytics_self_filter_active: "Eigenfilter ist aktiv: eigene Aufrufe werden nicht getrackt.",
    analytics_local_disabled: "Globales Tracking ist lokal deaktiviert (allowLocalhost=false).",
    analytics_tracking_to: "GoatCounter Tracking an {endpoint}",
    admin_login_hint: "Benutzername: Koni",
    admin_self_filter_on: "Aktiv",
    admin_self_filter_off: "Aus",
    admin_self_filter_disable: "Eigene Besuche NICHT zählen",
    admin_self_filter_enable: "Eigene Besuche zählen",
    admin_goat_title: "GoatCounter",
    admin_goat_text: "Quelle der Wahrheit für öffentliche Besucherzahlen. Die Werte können niedriger sein, wenn uBlock, Browser-Schutz oder Consent-Blocking das externe Tracking blockieren.",
    admin_goat_button: "GoatCounter öffnen",
    admin_local_title: "Lokaler Browser-Fallback",
    admin_local_text: "Zählt nur dieses Gerät und diesen Browser via localStorage. Diese Werte sind nicht mit GoatCounter synchronisiert und dienen nur als schnelle lokale Kontrolle.",
    table_country_unknown: "Unknown",
    toast_no_curve_for_candidate: "Für diesen Kandidaten ist keine Lichtkurve im Dashboard-Set.",
    toast_filter_hz: "HZ gefiltert.",
    toast_refresh_data: "Datenbundle: dashboard/build_dashboard_data.py erneut ausführen.",
    toast_tree_updated: "Entscheidungsbaum aktualisiert.",
    toast_docs_updated: "Projektlogik aktualisiert.",
    toast_tess_updated: "TESS-Sektorstatus aktualisiert.",
    toast_admin_login_ok: "Admin-Login erfolgreich.",
    toast_admin_login_fail: "Falscher Benutzer oder falsches Passwort.",
    login_failed: "Login fehlgeschlagen.",
    toast_admin_logout: "Admin ausgeloggt.",
    toast_filter_self_on: "Eigenfilter aktiv: eigene Besuche werden nicht gezählt.",
    toast_filter_self_off: "Eigenfilter aus: eigene Besuche werden gezählt.",
    confirm_reset_stats: "Statistik wirklich zurücksetzen?",
    toast_stats_reset: "Statistik zurückgesetzt.",
    toast_admin_refresh: "Admin-Bereich aktualisiert.",
    toast_hints: "Tipps: Links nav nutzen, Karte klicken, TESS-Panel für Sektorplanung, Impressum für Hinweise, Admin für Statistik. UI {version}",
    admin_country_source_unknown: "nicht aufgelöst",
    admin_country_source_unavailable: "nicht verfügbar",
    year8_description: "Year 8 umfasst S97–S107, Year 9 S108–S121 (vorläufig). Sondersektor 1751 = 3I/ATLAS-Pointing im Januar 2026.",
    geometry_description: "Sektor-Footprint ca. 24x96 Grad; 4 Kameras in Streifenanordnung, Sektorlänge typischerweise 27 Tage."
  },
  en: {
    app_title: "CitizenSky \u2013 Exoplanet Candidate Dashboard",
    nav_kandidaten: "Candidates",
    nav_analyse: "Analysis",
    nav_tess: "TESS",
    nav_projekt: "Project",
    about_project_title: "About CitizenSky / Methodology",
    lang_switch_label: "Language",
    nav_tree: "Decision Tree",
    nav_map: "Star Map",
    nav_tess: "TESS",
    nav_curves: "Light Curves",
    nav_table: "Candidates",
    nav_docs: "Project Logic",
    nav_impressum: "Legal",
    nav_admin: "ExoFOP Review",
    sidebar_rule_title: "Reading Rule",
    sidebar_rule_text: "The HZ filter shows KONSERVATIVE_HZ, OPT_HZ_INNEN and OPT_HZ_AUSSEN plus HZ borderline cases whose insolation lies at most 15 % outside the HZ.",
    refresh_data: "Rebuild Data",
    search_placeholder: "Search: TIC, color, HZ, status",
    hint_button_title: "Hints",
    notifications_title: "Dashboard alerts",
    notifications_empty: "No new revaluations in the latest automatic run.",
    notifications_summary: "{total} alerts from the latest automatic run. LIVE_NOW: {live}, UPCOMING: {upcoming}, WAITING_DATA: {waiting}.",
    notifications_updated: "Updated: {date}",
    notification_change_count: "{count} rating fields changed",
    notification_new_sectors: "New sectors: {sectors}",
    notification_recheck_line: "Recheck: {status} \u00b7 current sector: {current} \u00b7 next planned: {next} \u00b7 data approx.: {date}",
    toast_notifications: "{count} dashboard alerts opened.",
    hz_focus: "HZ Focus",
    lede: "Analysis of real TESS data with color classification, light-curve vetting, and an interactive star map.",
    kpi_total: "All Candidates",
    kpi_total_sub: "from manifest",
    kpi_green: "Green",
    kpi_green_sub: "Green: locally clear checks",
    kpi_archive_sub: "Confirmed (archive)",
    kpi_green_none: "No candidate has passed all checks yet.",
    kpi_archive_note: "Known planets, closed; not our own finds. Click to show the list.",
    kpi_yellow: "Orange",
    kpi_yellow_sub: "Orange: recheck",
    kpi_spc_prep: "SPC Prep",
    kpi_spc_prep_sub: "SPC preparation",
    kpi_red: "Red",
    kpi_red_sub: "Red: FP/systematics",
    kpi_violet: "HZ",
    kpi_violet_sub: "in the HZ (period often uncertain)",
    filter_all: "All",
    filter_green: "Green",
    filter_yellow: "Orange",
    filter_spc_prep: "SPC Prep",
    filter_vvt: "VVT Shortlist",
    filter_ttv: "TTV / Multi-Planet Review",
    vvt_queue_title: "VVT Shortlist",
    vvt_queue_sub: "ExoFOP-near candidates with real light-curve and vetting data.",
    vvt_candidates_empty: "No VVT shortlist candidates.",
    filter_red: "Red",
    filter_violet: "HZ",
    curves_filter_all: "All",
    curves_filter_green: "Green",
    curves_filter_spc_prep: "Yellow",
    curves_filter_orange: "Orange",
    curves_filter_red: "Red",
    curves_filter_violet: "HZ",
    map_legend_confirmed: "Bright green with ring = confirmed planet (TOI)",
    map_legend_green: "Green = candidate",
    map_legend_yellow: "Orange = under review",
    map_legend_spc_prep: "Yellow = SPC Prep",
    map_legend_red: "Red = FP/rejected",
    color_needs_data: "More data needed",
    map_legend_violet: "Violet = more data needed",
    map_legend_hz: "Turquoise ring = HZ",
    map_legend_selected: "White ring = selected",
    map_legend_sun: "Sun/Earth reference",
    map_notice_symbolic: "Simplified star-map planning view. Positions, angles, and distances are symbolic and not astronomically to scale.",
    map_notice_gaia_full: "Astrometric sky map based on Gaia (RA/Dec) for all {total} candidates. Angles/layout are astronomical; radial depth is scaled for visualization.",
    map_notice_gaia_mixed: "Mixed map: {gaia} candidates with Gaia RA/Dec ({pct}%), {fallback} still heuristic. Angles are astronomical only for Gaia points.",
    tess_notice_symbolic: "Simplified TESS planning view. Positions, angles, and distances are symbolic and not astronomically to scale.",
    timeline_title: "TESS Coverage Timeline",
    timeline_observed: "Observed so far",
    timeline_planned: "Planned",
    timeline_next: "Next observation",
    timeline_status: "Status",
    selected_title: "Selected Candidate",
    selected_subtitle: "The plain-language rationale is shown here.",
    chip_violet_hz: "HZ",
    chip_matrix_prefix: "Matrix {value}",
    chip_evidence_prefix: "Overall {value}/100",
    chip_curve_available: "Light curve available",
    detail_matrix_status: "Matrix Status",
    detail_matrix_class: "Matrix Class",
    detail_evidence_score: "Overall score /100",
    detail_distance: "Distance",
    detail_period: "Period",
    detail_snr: "SNR",
    detail_transits_visible: "Visible transits",
    detail_matrix_transits: "Matrix transits/sectors",
    detail_radius: "Radius",
    detail_status: "Status",
    detail_shape: "Transit shape",
    detail_sap_pdcsap: "SAP vs PDCSAP",
    detail_oddeven: "Odd/Even",
    detail_secondary: "Secondary eclipse",
    detail_depth: "Depth",
    detail_duration: "Duration",
    detail_depth_stable: "Stable depth?",
    detail_data_gap: "Data-gap risk",
    detail_sector_edge: "Sector-edge risk",
    detail_alias: "Period alias risk",
    detail_rotation: "Activity risk",
    detail_ra: "RA",
    detail_dec: "Dec",
    detail_map_source: "Coordinate source",
    map_source_gaia: "Gaia DR3/DR2 (astrometric)",
    map_source_fallback: "Heuristic (no RA/Dec)",
    matrix_reason_label: "Matrix rationale",
    matrix_next_label: "Next step",
    path_prefix: "Path",
    footer_alert: "\u26a0\ufe0f Preliminary research results. Candidate ratings may change with new TESS data, follow-up observations, or external analyses.",
    footer_about: "About",
    footer_impressum: "Legal",
    footer_privacy: "Privacy",
    footer_github: "GitHub",
    toggle_expand: "Expand section",
    toggle_collapse: "Collapse section",
    tess_compare_expand: "Expand 3D TESS sector map",
    tess_compare_collapse: "Collapse 3D TESS sector map",
    phase_completed: "Completed",
    phase_planned: "Planned",
    phase_running: "Running",
    unknown: "unknown",
    not_available: "not available",
    not_set: "not set",
    no_entries: "No entries yet.",
    table_empty_search: "No candidates for this search.",
    table_count_label: "Candidates",
    table_empty_filter: "No candidates in the current filter.",
    top_candidates_empty: "No publicly released ExoFOP/SPC candidates right now. Internal prep cases are kept in the admin area.",
    followup_candidates_empty: "No follow-up candidates.",
    followup_expand: "Expand follow-up",
    followup_collapse: "Collapse follow-up",
    no_yellow_reason_tags: "No yellow reason tags.",
    no_next_check: "No next check set.",
    yellow_summary_default: "Orange: scientifically interesting, but not clean enough for automatic green",
    yellow_summary_not_yellow: "This candidate is currently not marked orange.",
    why_label: "Why?",
    followup_label: "Follow-up",
    reason_tags_label: "Reason tags",
    next_check_label: "Next check",
    observed_label: "Observed",
    current_label: "current",
    next_plan_label: "next plan",
    data_approx_label: "data approx.",
    db_recheck_label: "DB recheck",
    map_status_blue: "Blue: upcoming observation planned.",
    exofop_criteria_label: "ExoFOP criteria met?",
    yes_label: "Yes",
    no_review_open: "No - review open",
    admin_exofop_empty: "No internal ExoFOP prep candidates.",
    no_candidate_selected: "No candidate selected.",
    status_add_sector_data: "Add sector history from MAST/TESS first.",
    status_recheck_possible: "Recheck possible as soon as new TESS data is available.",
    status_waiting_data: "Waiting for new data: no matching new observation yet.",
    status_no_recheck: "No recheck planned: no future TESS sectors known.",
    next_no_sector: "No matching Year-8 sector planned.",
    next_running: "S{sector} is running now ({range}).",
    next_in_days: "S{sector} in {days} days ({date}).",
    not_computable_missing_history: "not computable - sector history missing",
    map_status_green: "Green: recheck possible - candidate lies in the relevant planned area.",
    map_status_yellow: "Yellow: waiting for new data - no suitable new observation right now.",
    map_status_red: "Red: no recheck planned - no future TESS sectors known.",
    map_status_missing: "White: data missing - add sector history from MAST/TESS.",
    map_status_hint: "Selection shows whether the candidate lies in the planned TESS area.",
    match_year8_none: "0 sectors",
    match_year8_count: "{count} sectors ({list})",
    match_current_running: "S{sector} (running)",
    match_current_next: "S{sector} (next)",
    observed_unknown_chip: "sector history unknown",
    planned_unknown_chip: "no future sectors known",
    status_chip_green: "Recheck possible",
    status_chip_yellow: "Waiting for new data",
    status_chip_red: "No recheck planned",
    status_chip_missing: "Data missing",
    tess_label_candidate_sector: "Green = candidate sector",
    tess_label_observed: "Blue = observed",
    tess_label_planned: "Yellow = current/planned",
    tess_label_background: "Gray = background",
    chart_legend_map: "Center = Sun/Earth \u00b7 inner = closer \u00b7 larger 2D markers = better SNR",
    chart_legend_tess: "Green = candidate sector \u00b7 Blue = observed \u00b7 Yellow = current/planned",
    tess_status_none: "No running sector in the Year-8 subset.",
    tess_status_running: "S{sector} is currently running. About {days} days left until {date}.",
    tess_status_next: "Next sector is S{sector} and starts in about {days} days ({date}).",
    tess_sector_next: "S{sector} (next)",
    tess_updated_at: "Data source check: {date} (tess-point, TESS Year 8/9).",
    color_plus_violet: "{base} + HZ",
    color_green_violet: "Green + HZ",
    not_hz: "not HZ",
    showing_limited_results: "Showing 260 of {count} matches. Search by TIC to narrow results.",
    no_curve_found: "No light curve found",
    no_curve_selected: "No light curve selected",
    no_curve_for_filter: "No matching light curve for the current filter.",
    loading_curve: "Loading combined light curve ...",
    curve_load_failed: "PNG could not be loaded. Please check path/deploy.",
    folder_missing: "no candidate folder",
    selected_path_missing: "no Level-0 path found",
    status_inactive: "Inactive",
    status_active: "Active",
    status_loading: "Starting...",
    status_paused_filter: "Paused (self filter)",
    status_paused_localhost: "Paused (localhost)",
    status_error: "Error",
    status_unknown_error: "Unknown error.",
    analytics_endpoint_missing: "No external tracking endpoint configured.",
    analytics_loading: "Tracking script is loading.",
    analytics_self_filter_active: "Self filter is active: own visits are not tracked.",
    analytics_local_disabled: "Global tracking is disabled locally (allowLocalhost=false).",
    analytics_tracking_to: "GoatCounter tracking to {endpoint}",
    admin_login_hint: "Username: Koni",
    admin_self_filter_on: "On",
    admin_self_filter_off: "Off",
    admin_self_filter_disable: "Do NOT count own visits",
    admin_self_filter_enable: "Count own visits",
    admin_goat_title: "GoatCounter",
    admin_goat_text: "Source of truth for public visitor analytics. Counts may be lower when uBlock, browser protection, or consent blocking prevents external tracking.",
    admin_goat_button: "Open GoatCounter",
    admin_local_title: "Local browser fallback",
    admin_local_text: "Counts only this device and this browser via localStorage. These values are not synchronized with GoatCounter and are only a quick local check.",
    table_country_unknown: "Unknown",
    toast_no_curve_for_candidate: "No light curve is available for this candidate in the dashboard set.",
    toast_filter_hz: "Filtered to HZ.",
    toast_refresh_data: "Data bundle: re-run dashboard/build_dashboard_data.py.",
    toast_tree_updated: "Decision tree updated.",
    toast_docs_updated: "Project logic updated.",
    toast_tess_updated: "TESS sector status updated.",
    toast_admin_login_ok: "Admin login successful.",
    toast_admin_login_fail: "Wrong username or password.",
    login_failed: "Login failed.",
    toast_admin_logout: "Admin logged out.",
    toast_filter_self_on: "Self filter active: your own visits are not counted.",
    toast_filter_self_off: "Self filter off: your own visits are counted.",
    confirm_reset_stats: "Reset statistics now?",
    toast_stats_reset: "Statistics reset.",
    toast_admin_refresh: "Admin section refreshed.",
    toast_hints: "Tips: use left nav, click map points, use TESS panel for sector planning, Legal panel for notes, Admin for stats. UI {version}",
    admin_country_source_unknown: "not resolved",
    admin_country_source_unavailable: "not available",
    year8_description: "Year 8 covers S97–S107, Year 9 S108–S121 (provisional). Special sector 1751 = 3I/ATLAS pointing in January 2026.",
    geometry_description: "Sector footprint about 24x96 deg; 4 cameras in strip layout, typical sector duration about 27 days."
  },
  fr: {
    app_title: "CitizenSky \u2013 Exoplanet Candidate Dashboard",
    nav_kandidaten: "Candidats",
    nav_analyse: "Analyse",
    nav_tess: "TESS",
    nav_projekt: "Projet",
    about_project_title: "\u00c0 propos de CitizenSky / M\u00e9thodologie",
    lang_switch_label: "Langue",
    nav_tree: "Arbre de Décision",
    nav_map: "Carte Stellaire",
    nav_tess: "TESS",
    nav_curves: "Courbes de Lumière",
    nav_table: "Candidats",
    nav_docs: "Logique Projet",
    nav_impressum: "Mentions Légales",
    nav_admin: "ExoFOP Review",
    sidebar_rule_title: "Règle de Lecture",
    sidebar_rule_text: "Le filtre HZ affiche KONSERVATIVE_HZ, OPT_HZ_INNEN et OPT_HZ_AUSSEN ainsi que les cas limites dont l’insolation est au plus à 15 % hors de la ZH.",
    refresh_data: "Reconstruire les Données",
    search_placeholder: "Recherche: TIC, couleur, HZ, statut",
    hint_button_title: "Astuces",
    notifications_title: "Alertes dashboard",
    notifications_empty: "Aucune nouvelle réévaluation lors du dernier lancement automatique.",
    notifications_summary: "{total} alertes du dernier lancement automatique. LIVE_NOW: {live}, UPCOMING: {upcoming}, WAITING_DATA: {waiting}.",
    notifications_updated: "Mis à jour: {date}",
    notification_change_count: "{count} champs d'évaluation modifiés",
    notification_new_sectors: "Nouveaux secteurs: {sectors}",
    notification_recheck_line: "Recheck: {status} \u00b7 secteur actuel: {current} \u00b7 prochain planifié: {next} \u00b7 données env.: {date}",
    toast_notifications: "{count} alertes dashboard ouvertes.",
    hz_focus: "Focus HZ",
    lede: "Analyse de vraies données TESS avec classification couleur, vetting des courbes de lumière et carte stellaire interactive.",
    kpi_total: "Tous les Candidats",
    kpi_total_sub: "du manifeste",
    kpi_green: "Vert",
    kpi_green_sub: "Vert : vérifications locales sans alerte",
    kpi_archive_sub: "Confirmées (archive)",
    kpi_green_none: "Aucun candidat n’a encore passé toutes les vérifications.",
    kpi_archive_note: "Planètes connues, clôturées ; pas nos propres découvertes. Cliquer pour afficher la liste.",
    kpi_yellow: "Orange",
    kpi_yellow_sub: "Orange : revérification",
    kpi_spc_prep: "SPC Prep",
    kpi_spc_prep_sub: "préparation SPC",
    kpi_red: "Rouge",
    kpi_red_sub: "Rouge : FP/systématiques",
    kpi_violet: "HZ",
    kpi_violet_sub: "dans la ZH (période souvent incertaine)",
    filter_all: "Tous",
    filter_green: "Vert",
    filter_yellow: "Orange",
    filter_spc_prep: "SPC Prep",
    filter_vvt: "VVT Shortlist",
    filter_ttv: "TTV / examen multi-planètes",
    vvt_queue_title: "VVT Shortlist",
    vvt_queue_sub: "Candidats proches d'ExoFOP avec courbes de lumière et données de vetting réelles.",
    vvt_candidates_empty: "Aucun candidat dans la VVT Shortlist.",
    filter_red: "Rouge",
    filter_violet: "HZ",
    curves_filter_all: "Tous",
    curves_filter_green: "Vert",
    curves_filter_spc_prep: "Jaune",
    curves_filter_orange: "Orange",
    curves_filter_red: "Rouge",
    curves_filter_violet: "HZ",
    map_legend_confirmed: "Vert clair cerclé = planète confirmée (TOI)",
    map_legend_green: "Vert = candidat",
    map_legend_yellow: "Orange = en vérification",
    map_legend_spc_prep: "Jaune = SPC Prep",
    map_legend_red: "Rouge = FP/rejete",
    color_needs_data: "Données supplémentaires nécessaires",
    map_legend_violet: "Violet = données insuffisantes",
    map_legend_hz: "Anneau turquoise = HZ",
    map_legend_selected: "Anneau blanc = sélectionné",
    map_legend_sun: "Référence Soleil/Terre",
    map_notice_symbolic: "Vue de planification simplifiée de la carte stellaire. Les positions, angles et distances sont symboliques et non à l'échelle astronomique.",
    map_notice_gaia_full: "Carte du ciel astrométrique basée sur Gaia (RA/Dec) pour les {total} candidats. Les angles/dispositions sont astronomiques; la profondeur radiale est mise à l'échelle pour la visualisation.",
    map_notice_gaia_mixed: "Carte mixte: {gaia} candidats avec RA/Dec Gaia ({pct}%), {fallback} encore heuristiques. Les angles ne sont astronomiques que pour les points Gaia.",
    tess_notice_symbolic: "Vue de planification TESS simplifiée. Les positions, angles et distances sont symboliques et non à l'échelle astronomique.",
    timeline_title: "Chronologie de Couverture TESS",
    timeline_observed: "Déjà observé",
    timeline_planned: "Planifié",
    timeline_next: "Prochaine observation",
    timeline_status: "Statut",
    selected_title: "Candidat Sélectionné",
    selected_subtitle: "La justification en langage clair apparaît ici.",
    chip_violet_hz: "HZ",
    chip_matrix_prefix: "Matrice {value}",
    chip_evidence_prefix: "Global {value}/100",
    chip_curve_available: "Courbe disponible",
    detail_matrix_status: "Statut matrice",
    detail_matrix_class: "Classe matrice",
    detail_evidence_score: "Score global /100",
    detail_distance: "Distance",
    detail_period: "Période",
    detail_snr: "SNR",
    detail_transits_visible: "Transits visibles",
    detail_matrix_transits: "Transits/secteurs matrice",
    detail_radius: "Rayon",
    detail_status: "Statut",
    detail_shape: "Forme du transit",
    detail_sap_pdcsap: "SAP vs PDCSAP",
    detail_oddeven: "Odd/Even",
    detail_secondary: "Éclipse secondaire",
    detail_depth: "Profondeur",
    detail_duration: "Durée",
    detail_depth_stable: "Profondeur stable?",
    detail_data_gap: "Risque lacunes",
    detail_sector_edge: "Risque bord secteur",
    detail_alias: "Risque alias période",
    detail_rotation: "Risque activité",
    detail_ra: "RA",
    detail_dec: "Dec",
    detail_map_source: "Source coordonnées",
    map_source_gaia: "Gaia DR3/DR2 (astrométrique)",
    map_source_fallback: "Heuristique (sans RA/Dec)",
    matrix_reason_label: "Justification matrice",
    matrix_next_label: "Étape suivante",
    path_prefix: "Chemin",
    footer_alert: "\u26a0\ufe0f Résultats de recherche préliminaires. Les évaluations des candidats peuvent changer avec de nouvelles données TESS, des suivis ou des analyses externes.",
    footer_about: "A propos",
    footer_impressum: "Mentions Légales",
    footer_privacy: "Confidentialité",
    footer_github: "GitHub",
    toggle_expand: "Ouvrir la section",
    toggle_collapse: "Replier la section",
    tess_compare_expand: "Ouvrir la carte 3D des secteurs TESS",
    tess_compare_collapse: "Replier la carte 3D des secteurs TESS",
    phase_completed: "Terminé",
    phase_planned: "Planifié",
    phase_running: "En cours",
    unknown: "inconnu",
    not_available: "indisponible",
    not_set: "non défini",
    no_entries: "Aucune entrée pour le moment.",
    table_empty_search: "Aucun candidat pour cette recherche.",
    table_count_label: "Candidats",
    table_empty_filter: "Aucun candidat dans le filtre actuel.",
    top_candidates_empty: "Aucun candidat ExoFOP/SPC publié actuellement. Les cas internes de préparation restent dans la zone admin.",
    followup_candidates_empty: "Aucun candidat de suivi.",
    followup_expand: "Ouvrir le suivi",
    followup_collapse: "Replier le suivi",
    no_yellow_reason_tags: "Aucun tag jaune.",
    no_next_check: "Aucun prochain contrôle défini.",
    yellow_summary_default: "Orange : scientifiquement intéressant, mais pas assez propre pour le vert automatique",
    yellow_summary_not_yellow: "Ce candidat n'est actuellement pas marqué orange.",
    why_label: "Pourquoi?",
    followup_label: "Suivi",
    reason_tags_label: "Tags de raison",
    next_check_label: "Prochain contrôle",
    observed_label: "Observe",
    current_label: "actuel",
    next_plan_label: "prochain plan",
    data_approx_label: "données env.",
    db_recheck_label: "DB recheck",
    map_status_blue: "Bleu: prochaine observation planifiée.",
    exofop_criteria_label: "Critères ExoFOP remplis?",
    yes_label: "Oui",
    no_review_open: "Non - revue ouverte",
    admin_exofop_empty: "Aucun candidat interne ExoFOP prep.",
    no_candidate_selected: "Aucun candidat sélectionné.",
    status_add_sector_data: "Ajouter d'abord l'historique des secteurs depuis MAST/TESS.",
    status_recheck_possible: "Revérification possible des que de nouvelles données TESS sont disponibles.",
    status_waiting_data: "En attente de nouvelles données: aucune nouvelle observation correspondante pour l'instant.",
    status_no_recheck: "Aucune revérification planifiée: aucun futur secteur TESS connu.",
    next_no_sector: "Aucun secteur Year-8 correspondant planifié.",
    next_running: "S{sector} est en cours ({range}).",
    next_in_days: "S{sector} dans {days} jours ({date}).",
    not_computable_missing_history: "non calculable - historique de secteurs manquant",
    map_status_green: "Vert: revérification possible - le candidat se trouve dans la zone planifiée pertinente.",
    map_status_yellow: "Jaune: attente de nouvelles données - aucune nouvelle observation adaptée actuellement.",
    map_status_red: "Rouge: aucune revérification planifiée - aucun futur secteur TESS connu.",
    map_status_missing: "Blanc: données manquantes - ajouter l'historique des secteurs depuis MAST/TESS.",
    map_status_hint: "La sélection montre si le candidat se situé dans la zone TESS planifiée.",
    match_year8_none: "0 secteur",
    match_year8_count: "{count} secteurs ({list})",
    match_current_running: "S{sector} (en cours)",
    match_current_next: "S{sector} (prochain)",
    observed_unknown_chip: "historique de secteurs inconnu",
    planned_unknown_chip: "aucun futur secteur connu",
    status_chip_green: "Revérification possible",
    status_chip_yellow: "Attente de nouvelles données",
    status_chip_red: "Aucune revérification planifiée",
    status_chip_missing: "Données manquantes",
    tess_label_candidate_sector: "Vert = secteur candidat",
    tess_label_observed: "Bleu = observe",
    tess_label_planned: "Jaune = actuel/planifie",
    tess_label_background: "Gris = arrière-plan",
    chart_legend_map: "Centre = Soleil/Terre \u00b7 intérieur = plus proche \u00b7 grands points 2D = meilleur SNR",
    chart_legend_tess: "Vert = secteur candidat \u00b7 Bleu = observe \u00b7 Jaune = actuel/planifie",
    tess_status_none: "Aucun secteur en cours dans l'extrait Year-8.",
    tess_status_running: "S{sector} est en cours. Environ {days} jours restants jusqu'au {date}.",
    tess_status_next: "Le prochain secteur est S{sector} et commence dans environ {days} jours ({date}).",
    tess_sector_next: "S{sector} (prochain)",
    tess_updated_at: "Date des sources: {date} (tess-point, TESS année 8/9).",
    color_plus_violet: "{base} + HZ",
    color_green_violet: "Vert + HZ",
    not_hz: "pas HZ",
    showing_limited_results: "Affichage de 260 résultats sur {count}. Recherchez par TIC pour filtrer davantage.",
    no_curve_found: "Aucune courbe de lumière trouvée",
    no_curve_selected: "Aucune courbe de lumière sélectionnée",
    no_curve_for_filter: "Aucune courbe correspondant au filtre actuel.",
    loading_curve: "Chargement de la courbe de lumière combinée ...",
    curve_load_failed: "Le PNG n'a pas pu être charge. Vérifiez le chemin/deploiement.",
    folder_missing: "aucun dossier candidat",
    selected_path_missing: "aucun chemin Level-0 trouve",
    status_inactive: "Inactif",
    status_active: "Actif",
    status_loading: "Démarrage...",
    status_paused_filter: "Pause (filtre propre)",
    status_paused_localhost: "Pause (localhost)",
    status_error: "Erreur",
    status_unknown_error: "Erreur inconnue.",
    analytics_endpoint_missing: "Aucun endpoint de suivi externe configure.",
    analytics_loading: "Le script de suivi est en cours de chargement.",
    analytics_self_filter_active: "Le filtre propre est actif: vos propres visites ne sont pas tracées.",
    analytics_local_disabled: "Le suivi global est désactivé en local (allowLocalhost=false).",
    analytics_tracking_to: "Suivi GoatCounter vers {endpoint}",
    admin_login_hint: "Nom d'utilisateur: Koni",
    admin_self_filter_on: "Actif",
    admin_self_filter_off: "Off",
    admin_self_filter_disable: "NE PAS compter mes visites",
    admin_self_filter_enable: "Compter mes visites",
    admin_goat_title: "GoatCounter",
    admin_goat_text: "Source de référence pour les statistiques publiques. Les valeurs peuvent être plus basses si uBlock, la protection du navigateur ou le blocage du consentement empêche le tracking externe.",
    admin_goat_button: "Ouvrir GoatCounter",
    admin_local_title: "Fallback navigateur local",
    admin_local_text: "Compte seulement cet appareil et ce navigateur via localStorage. Ces valeurs ne sont pas synchronisées avec GoatCounter et servent uniquement de contrôle local rapide.",
    table_country_unknown: "Unknown",
    toast_no_curve_for_candidate: "Aucune courbe disponible pour ce candidat dans le set dashboard.",
    toast_filter_hz: "Filtre HZ actif.",
    toast_refresh_data: "Bundle de données: relancer dashboard/build_dashboard_data.py.",
    toast_tree_updated: "Arbre de décision mis à jour.",
    toast_docs_updated: "Logique projet mise à jour.",
    toast_tess_updated: "Statut des secteurs TESS mis à jour.",
    toast_admin_login_ok: "Connexion admin réussie.",
    toast_admin_login_fail: "Nom d'utilisateur ou mot de passe incorrect.",
    login_failed: "Échec de connexion.",
    toast_admin_logout: "Admin déconnecté.",
    toast_filter_self_on: "Filtre propre actif: vos visites ne sont pas comptées.",
    toast_filter_self_off: "Filtre propre désactivé: vos visites sont comptées.",
    confirm_reset_stats: "Réinitialiser les statistiques maintenant?",
    toast_stats_reset: "Statistiques réinitialisées.",
    toast_admin_refresh: "Section admin actualisée.",
    toast_hints: "Astuces: utilisez la navigation à gauche, cliquez la carte, utilisez le panneau TESS pour la planification, Mentions Légales pour les notes, Admin pour les stats. UI {version}",
    admin_country_source_unknown: "non résolu",
    admin_country_source_unavailable: "indisponible",
    year8_description: "L'année 8 couvre S97–S107, l'année 9 S108–S121 (provisoire). Secteur spécial 1751 = pointage 3I/ATLAS en janvier 2026.",
    geometry_description: "Empreinte secteur env. 24x96 deg; 4 caméras en bande, durée typique d'un secteur env. 27 jours."
  }
};

export const projectFlowSteps = [
  "1) Level 0: Gaia/TIC-Grunddaten + Farbbaum",
  "2) Level 1: TESS-Lichtkurven + Rohkandidaten",
  "3) Level 2: planetare Plausibilität",
  "4) Level 3: externe Katalogprüfung",
  "5) Level 4: Timing, TTV und Alias-Kontrolle",
  "6) Level 5: Detailvalidierung und FP-Tests",
  "7) Level 6: Kandidaten-Dossier und Follow-up",
  "8) Dashboard + Candidate Matrix + Monitoring"
];

export const projectLevels = [
  {
    name: "Level 0 - Farbb\u00e4ume und Distanzfilter",
    text: "Aus Gaia- und TIC-Grunddaten entsteht die erste kontrollierte Zielmenge: nahe Sterne werden nach Entfernung, Sternklasse und Datenqualität vorsortiert, bevor Transit-Signale überhaupt bewertet werden.",
    details: [
      "Gaia/TIC-Grunddaten sammeln und Distanzklassen nach Lichtjahren bilden.",
      "Sternfilter nach Temperatur, Radius, Helligkeit und RUWE anwenden.",
      "K-, G- und M-Sterne getrennt strukturieren.",
      "Ordnerstruktur und Farblogik für grün, gelb, rot und HZ/violett erzeugen."
    ]
  },
  {
    name: "Level 1 - Rohkandidaten",
    text: "TESS-Lichtkurven werden nicht nur nach einzelnen Dips durchsucht, sondern mit systematischen Transit-Suchlaeufen und ersten Qualitätsplots in messbare Rohkandidaten übersetzt.",
    details: [
      "TESS-Lichtkurven laden und SAP sowie PDCSAP gegenüberstellen.",
      "BLS/TLS-Transit-Suche auf periodische Signale anwenden.",
      "Periode, Tiefe, Dauer und SNR berechnen.",
      "Erste Foldplots und Referenzplots für Sichtprüfung erzeugen."
    ]
  },
  {
    name: "Level 2 - Planetare Plausibilität",
    text: "Die Rohsignale werden gegen einfache planetare Erwartungswerte und Transitgeometrie geprüft. Ziel ist eine frühe Trennung zwischen plausiblen Transits, Artefakten und unzureichender Datenlage.",
    details: [
      "Transitform prüfen, insbesondere U-Shape vs. V-Shape.",
      "Mindestanzahl sichtbarer Transits verlangen.",
      "Radiusabschätzung aus Tiefe und Sternradius ableiten.",
      "Habitable-Zone-Check berechnen und SPC / SPC_ART / Unsicher vergeben."
    ]
  },
  {
    name: "Level 3 - Externe Prüfung",
    text: "Kandidaten werden gegen externe astronomische Kataloge und Nachbarquellen geprüft. So werden bekannte Objekte, Eclipsing Binaries und mögliche Kontaminationen sichtbar.",
    details: [
      "ExoFOP-, TOI- und SIMBAD-Abgleich durchführen.",
      "Bekannte Planeten oder Eclipsing Binaries erkennen.",
      "Gaia-Nachbarsterne und mögliche Blend-Quellen prüfen.",
      "Unbekannte Kandidaten von bereits katalogisierten Fällen trennen."
    ]
  },
  {
    name: "Level 4 - TTV / Timing",
    text: "Das Timing prüft, ob ein Signal periodisch stabil ist oder durch Datenfenster, Alias-Loesungen oder Transit-Timing-Variationen erklärt werden könnte.",
    details: [
      "O-C Analyse und Transit-Timing-Variationen prüfen.",
      "Segmentanalyse für einzelne Sektoren und Zeitfenster anwenden.",
      "Periodenstabilität und Alias-Risiken bewerten.",
      "Datenfensterqualität, Randlagen und Lücken dokumentieren."
    ]
  },
  {
    name: "Level 5 - Detailvalidierung",
    text: "In der Detailvalidierung werden klassische False-Positive-Szenarien aktiv gesucht. Ein Kandidat soll mehrere unabhängige Plausibilitätstests überstehen.",
    details: [
      "Odd/Even-Test und Secondary-Eclipse-Suche durchführen.",
      "SAP vs. PDCSAP vergleichen und Aperture-/Nachbarstern-Checks nutzen.",
      "Rotationsanalyse und Aktivitätsprüfung einbeziehen.",
      "BY-Dra-Risiko und andere stellare Variabilität markieren."
    ]
  },
  {
    name: "Level 6 - Kandidaten-Dossier",
    text: "Am Ende wird kein endgültiger Planet behauptet, sondern ein nachvollziehbares Kandidaten-Dossier erzeugt: Status, Evidenz, Unsicherheiten und nächste Beobachtungsschritte.",
    details: [
      "Evidence Score, SPC-Status, HZ-Klasse und Recheck-Status zusammenfassen.",
      "RV Needed / Follow-up Ready und nächste TESS-Beobachtung ausweisen.",
      "Export für spätere Nachprüfung und erneutes Vetting erzeugen.",
      "Entscheidung offen halten, wenn Datenlage oder externe Evidenz unvollständig ist."
    ]
  },
  {
    name: "Dashboard + Candidate Matrix",
    text: "Dashboard und Matrix machen den Zwischenstand sichtbar, nicht die finale Wahrheit. Sie zeigen, warum ein Kandidat weiter verfolgt, beobachtet, zurückgestellt oder depriorisiert wird.",
    details: [
      "Kandidatenstatus, Evidence Score, Transitanzahl, SNR, Radius und HZ-Status anzeigen.",
      "Recheck-Ampel, nächste Aktion und Datenfenster-Risiken sichtbar machen.",
      "Vorläufigkeit klar markieren: Ergebnisse sind nicht vollständig und können sich mit neuen Daten ändern.",
      "Pipeline-Entscheidungen transparent machen, statt nur Lichtkurven-Dips zu sammeln."
    ]
  }
];

// Script overview for the project docs; does/why/level are given as [de, en, fr].
export const projectScripts = [
  { script: "main/run_batch_vetting_pipeline.py", does: ["Verarbeitet Vetting, Level 5 und O-C/TTV sicher für alle Kandidaten in fortsetzbaren Batches.", "Runs vetting, level 5 and O-C/TTV safely for all candidates in resumable batches.", "Exécute le vetting, le niveau 5 et O-C/TTV en toute sécurité pour tous les candidats, par lots reprenables."], why: ["Skaliert die vollständige Analyse mit Resume, Offline-Cache und persistenten Zwischenständen.", "Scales the full analysis with resume, offline cache and persistent intermediate results.", "Fait passer l’analyse complète à l’échelle avec reprise, cache hors ligne et états intermédiaires persistants."], level: ["Pipeline / Batch / alle Kandidaten", "Pipeline / batch / all candidates", "Pipeline / lots / tous les candidats"] },
  { script: "dashboard/build_dashboard_data.py", does: ["Baut das Datenbundle für die Live-UI (Kandidaten, Matrix-Felder, Kurvenpfade, Kennzahlen).", "Builds the data bundle for the live UI (candidates, matrix fields, curve paths, key figures).", "Construit le paquet de données de l’interface en ligne (candidats, champs de matrice, chemins des courbes, indicateurs)."], why: ["Zentrale Quelle für Dashboard-Transparenz und konsistente Filter.", "Single source for dashboard transparency and consistent filters.", "Source centrale pour la transparence du tableau de bord et des filtres cohérents."], level: ["Dashboard / alle Level", "Dashboard / all levels", "Tableau de bord / tous les niveaux"] },
  { script: "build_dashboard_data.py", does: ["Älterer Builder im Repo-Root für statische Dashboard-Daten.", "Older builder in the repository root for static dashboard data.", "Ancien générateur à la racine du dépôt pour les données statiques du tableau de bord."], why: ["Rückwärtskompatibel für frühere Abläufe.", "Backwards compatible with earlier workflows.", "Rétrocompatible avec les anciens processus."], level: ["Dashboard (Legacy)", "Dashboard (legacy)", "Tableau de bord (ancien)"] },
  { script: "main/masterscript_v2.py", does: ["Orchestriert größere Pipeline-Läufe über mehrere Verarbeitungsschritte.", "Orchestrates larger pipeline runs across several processing steps.", "Orchestre les traitements plus importants du pipeline sur plusieurs étapes."], why: ["Weniger manuelle Einzelstarts, reproduzierbare Läufe.", "Fewer manual one-off starts, reproducible runs.", "Moins de lancements manuels isolés, exécutions reproductibles."], level: ["Pipeline-Steuerung", "Pipeline control", "Pilotage du pipeline"] },
  { script: "main/build_level0_level_tree.py", does: ["Erzeugt die Level-0-Baumstruktur und Auswertungsgrundlage.", "Creates the level 0 tree structure and analysis basis.", "Crée l’arborescence du niveau 0 et la base d’analyse."], why: ["Saubere Navigations- und Entscheidungsstruktur für alle späteren Schritte.", "Clean navigation and decision structure for all later steps.", "Structure de navigation et de décision claire pour toutes les étapes suivantes."], level: ["Level 0", "Level 0", "Niveau 0"] },
  { script: "main/apply_ly_folder_color_tags.py", does: ["Setzt Farb-/Status-Tags in Distanzordnern.", "Sets colour/status tags in distance folders.", "Applique des étiquettes de couleur/statut dans les dossiers par distance."], why: ["Schneller visueller Zugriff auf Priorität und Risiko.", "Quick visual access to priority and risk.", "Accès visuel rapide à la priorité et au risque."], level: ["Level 0", "Level 0", "Niveau 0"] },
  { script: "main/organize_review_by_distance.py", does: ["Ordnet Kandidaten review-freundlich nach Distanzblöcken.", "Groups candidates into distance blocks for easier review.", "Classe les candidats par tranches de distance pour faciliter l’examen."], why: ["Ergonomische Sichtung statt ungeordneter Massenliste.", "Ergonomic review instead of an unordered bulk list.", "Examen ergonomique plutôt qu’une longue liste non triée."], level: ["Level 0/1", "Level 0/1", "Niveau 0/1"] },
  { script: "main/create_distance_range_archive.py", does: ["Bildet Archivstrukturen pro Distanzbereich.", "Builds archive structures per distance range.", "Crée des structures d’archive par plage de distance."], why: ["Nachvollziehbarkeit historischer Stufen und Snapshots.", "Traceability of historical stages and snapshots.", "Traçabilité des étapes historiques et des instantanés."], level: ["Level-0-Archiv", "Level 0 archive", "Archive du niveau 0"] },
  { script: "main/remove_red_level0_folders.py", does: ["Bereinigt bzw. depriorisiert rot markierte Level-0-Ordner.", "Cleans up or deprioritises level 0 folders marked red.", "Nettoie ou dépriorise les dossiers du niveau 0 marqués en rouge."], why: ["Fokus auf hochwertige Kandidaten, weniger Rauschen.", "Focus on high-value candidates, less noise.", "Concentration sur les candidats intéressants, moins de bruit."], level: ["Level-0-Bereinigung", "Level 0 hygiene", "Nettoyage du niveau 0"] },
  { script: "main/level2_planet_check.py", does: ["Führt den planetaren Plausibilitätscheck für Level 2 aus.", "Runs the planetary plausibility check for level 2.", "Effectue le contrôle de plausibilité planétaire du niveau 2."], why: ["Schnelle Trennung planetenartig vs. problematisch.", "Quick separation of planet-like and problematic signals.", "Séparation rapide entre signaux de type planétaire et problématiques."], level: ["Level 2", "Level 2", "Niveau 2"] },
  { script: "main/assess_spc_candidate.py", does: ["Bewertet die SPC-Reife pro Kandidat.", "Assesses SPC readiness per candidate.", "Évalue la maturité SPC de chaque candidat."], why: ["Objektiviert Grün-/SPC-Entscheidungen.", "Makes green/SPC decisions more objective.", "Objective les décisions vert/SPC."], level: ["Level 2/3", "Level 2/3", "Niveau 2/3"] },
  { script: "main/build_candidate_matrix.py", does: ["Baut die Kandidaten-Matrix mit Status, Scores und nächsten Schritten.", "Builds the candidate matrix with status, scores and next steps.", "Construit la matrice des candidats avec statut, scores et prochaines étapes."], why: ["Nachvollziehbare, automatisierte Entscheidungsschicht.", "Traceable, automated decision layer.", "Couche de décision automatisée et traçable."], level: ["Matrix / alle Level", "Matrix / all levels", "Matrice / tous les niveaux"] },
  { script: "main/evidence_vetting.py", does: ["Sammelt Vetting-Evidenz (Signalqualität, Konsistenz, Risiken).", "Collects vetting evidence (signal quality, consistency, risks).", "Rassemble les preuves de vetting (qualité du signal, cohérence, risques)."], why: ["Fundierte Entscheidungen statt Bauchgefühl.", "Evidence-based decisions instead of gut feeling.", "Des décisions fondées plutôt qu’intuitives."], level: ["Level 3–5", "Level 3–5", "Niveau 3–5"] },
  { script: "main/external_catalog_crossmatch.py", does: ["Abgleich mit externen Katalogen und TOI-Informationen.", "Cross-match against external catalogues and TOI information.", "Recoupement avec des catalogues externes et les informations TOI."], why: ["Bekannte Funde, False Positives und neue Kandidaten sauber trennen.", "Cleanly separate known detections, false positives and new candidates.", "Séparer proprement détections connues, faux positifs et nouveaux candidats."], level: ["Level 3", "Level 3", "Niveau 3"] },
  { script: "main/build_green_purple_hz_review.py", does: ["Baut das Review-Set für grüne, violette und HZ-Kandidaten.", "Builds the review set for green, violet and HZ candidates.", "Construit le lot d’examen des candidats verts, violets et HZ."], why: ["Fokus auf wissenschaftlich interessante Ziele.", "Focus on scientifically interesting targets.", "Concentration sur les cibles scientifiquement intéressantes."], level: ["Level 3/4", "Level 3/4", "Niveau 3/4"] },
  { script: "main/make_new_candidate_shortlist.py", does: ["Erstellt eine priorisierte Shortlist neuer Kandidaten.", "Creates a prioritised shortlist of new candidates.", "Établit une liste restreinte et priorisée de nouveaux candidats."], why: ["Zeit in die besten Folgeziele investieren.", "Invest time in the best follow-up targets.", "Investir le temps dans les meilleures cibles de suivi."], level: ["Level 3", "Level 3", "Niveau 3"] },
  { script: "main/level4_candidate_filter.py", does: ["Filtert Kandidaten für den tieferen Level-4-Check.", "Filters candidates for the deeper level 4 check.", "Filtre les candidats pour le contrôle approfondi du niveau 4."], why: ["Entlastet die TTV-Analyse von unpassenden Fällen.", "Keeps unsuitable cases out of the TTV analysis.", "Évite à l’analyse TTV les cas inadaptés."], level: ["Level 4", "Level 4", "Niveau 4"] },
  { script: "main/ttv_analyse.py", does: ["Berechnet Metriken zu Transitzeitvariationen (TTV).", "Computes transit timing variation (TTV) metrics.", "Calcule les métriques de variation du temps de transit (TTV)."], why: ["Dynamische Systeme und Alias-Probleme erkennen.", "Detect dynamical systems and aliasing problems.", "Détecter les systèmes dynamiques et les problèmes d’alias."], level: ["Level 4", "Level 4", "Niveau 4"] },
  { script: "main/ttv_make_graphics.py", does: ["Erstellt O-C/TTV-Grafiken für die Sichtung.", "Creates O-C/TTV plots for review.", "Produit des graphiques O-C/TTV pour l’examen."], why: ["Komplexe Timingmuster visuell auf Plausibilität prüfen.", "Visually check complex timing patterns for plausibility.", "Vérifier visuellement la plausibilité de motifs de timing complexes."], level: ["Level 4", "Level 4", "Niveau 4"] },
  { script: "main/vet_green_candidate_plots.py", does: ["Vetting der Plots grüner Kandidaten.", "Vetting of the green candidates' plots.", "Vetting des graphiques des candidats verts."], why: ["Grüne Kandidaten vor dem finalen SPC-Label absichern.", "Double-check green candidates before the final SPC label.", "Sécuriser les candidats verts avant l’étiquette SPC finale."], level: ["Level 4/5", "Level 4/5", "Niveau 4/5"] },
  { script: "main/run_level5_green_purple_batch.py", does: ["Batch-Detailvalidierung für grüne und violette Gruppen.", "Batch detail validation for green and violet groups.", "Validation détaillée par lots des groupes verts et violets."], why: ["Skaliert Tiefentests über viele Kandidaten.", "Scales in-depth tests across many candidates.", "Fait passer les tests approfondis à l’échelle de nombreux candidats."], level: ["Level 5", "Level 5", "Niveau 5"] },
  { script: "main/advanced_bayesian_vetting.py", does: ["Bayessches Vetting für Kandidatenwahrscheinlichkeiten.", "Bayesian vetting for candidate probabilities.", "Vetting bayésien des probabilités des candidats."], why: ["Robustere Priorisierung bei unsicheren Fällen.", "More robust prioritisation for uncertain cases.", "Priorisation plus robuste des cas incertains."], level: ["Level 5+", "Level 5+", "Niveau 5+"] },
  { script: "main/check_new_tess_sectors.py", does: ["Prüft neue TESS-Sektoren für bestehende Kandidaten.", "Checks new TESS sectors for existing candidates.", "Vérifie les nouveaux secteurs TESS pour les candidats existants."], why: ["NEEDS_MORE_DATA-Fälle automatisch reaktivieren.", "Automatically reactivate NEEDS_MORE_DATA cases.", "Réactiver automatiquement les cas NEEDS_MORE_DATA."], level: ["Monitoring", "Monitoring", "Surveillance"] },
  { script: "main/monitor_insufficient_data.py", does: ["Überwacht Kandidaten mit unzureichender Datenlage.", "Monitors candidates with insufficient data.", "Surveille les candidats aux données insuffisantes."], why: ["Kein relevanter Kandidat geht im Wartestatus verloren.", "No relevant candidate gets lost while waiting.", "Aucun candidat pertinent ne se perd en attente."], level: ["Monitoring", "Monitoring", "Surveillance"] },
  { script: "main/fill_level0_combined_pngs.py", does: ["Ergänzt fehlende kombinierte Lichtkurven-PNGs in Level 0.", "Adds missing combined light-curve PNGs in level 0.", "Complète les PNG de courbes de lumière combinées manquants au niveau 0."], why: ["Vollständige visuelle Basis für Dashboard und Vetting.", "Complete visual basis for the dashboard and vetting.", "Base visuelle complète pour le tableau de bord et le vetting."], level: ["Assets / Level 0", "Assets / level 0", "Ressources / niveau 0"] },
  { script: "main/link_level0_lightcurve_pngs.py", does: ["Verknüpft bzw. synchronisiert Lichtkurvenpfade.", "Links and synchronises light-curve paths.", "Relie et synchronise les chemins des courbes de lumière."], why: ["Verhindert fehlende Kurven durch abweichende Pfade.", "Prevents missing curves caused by drifting paths.", "Évite les courbes manquantes dues à des chemins divergents."], level: ["Assets / Dashboard", "Assets / dashboard", "Ressources / tableau de bord"] },
  { script: "main/export_all_reference_combined_plots.py", does: ["Exportiert Referenzplots für Sammelreviews.", "Exports reference plots for batch reviews.", "Exporte des graphiques de référence pour les examens groupés."], why: ["Vergleichbarer Plotstandard über alle Kandidaten.", "Comparable plot standard across all candidates.", "Standard de graphique comparable pour tous les candidats."], level: ["Reporting", "Reporting", "Rapports"] },
  { script: "main/single_transit_search.py", does: ["Sucht Einzel- und Doppeltransits in den TESS-Originaldaten und leitet daraus erlaubte Perioden und die HZ-Wahrscheinlichkeit ab.", "Searches native TESS data for single and duo transits and derives allowed periods and the HZ probability.", "Recherche des transits uniques et doubles dans les données TESS natives et en déduit les périodes permises et la probabilité ZH."], why: ["Erdanaloge haben Perioden von 80–300 Tagen und zeigen in TESS oft nur einen Transit, den die periodische Suche verpasst.", "Earth analogues have periods of 80–300 days and often show only one transit in TESS, which the periodic search misses.", "Les analogues terrestres ont des périodes de 80 à 300 jours et ne montrent souvent qu’un transit dans TESS, que la recherche périodique manque."], level: ["Lange Perioden / HZ", "Long periods / HZ", "Longues périodes / ZH"] },
  { script: "special/run_all_gaia_dr4.py", does: ["Prüft alle Kandidaten parallel zu DR3 gegen Gaia DR4: Zuordnung DR3→DR4, Begleiter-Lösungen, Gaia-Exoplanetenkandidaten, bedeckende Doppelsterne, Gaia-Transits und optional die Epochen-Astrometrie.", "Screens all candidates against Gaia DR4 alongside DR3: DR3→DR4 matching, companion solutions, Gaia exoplanet candidates, eclipsing binaries, Gaia transits and optionally epoch astrometry.", "Contrôle tous les candidats avec Gaia DR4 en parallèle de DR3 : appariement DR3→DR4, solutions de compagnon, candidats exoplanètes Gaia, binaires à éclipses, transits Gaia et, en option, l’astrométrie par époque."], why: ["Fünfeinhalb Jahre Gaia-Daten entlarven Doppelsterne und Braune Zwerge, die DR3 noch nicht zeigte; DR3 bleibt als Referenz erhalten.", "Five and a half years of Gaia data expose binaries and brown dwarfs that DR3 did not yet show; DR3 stays as the reference.", "Cinq ans et demi de données Gaia révèlent des binaires et des naines brunes que DR3 ne montrait pas ; DR3 reste la référence."], level: ["Gaia DR3/DR4", "Gaia DR3/DR4", "Gaia DR3/DR4"] },
  { script: "main/publish_earth_similarity.py", does: ["Berechnet Einstrahlung, Gleichgewichtstemperatur, HZ-Zone und ESI pro Kandidat.", "Computes insolation, equilibrium temperature, HZ zone and ESI per candidate.", "Calcule l’insolation, la température d’équilibre, la zone ZH et l’ESI par candidat."], why: ["Sortiert nach Erdähnlichkeit statt nur nach Signalstärke; keine Evidenzpunkte.", "Ranks by Earth similarity rather than signal strength alone; no evidence points.", "Classe par similarité terrestre et pas seulement par force du signal ; pas de points de preuve."], level: ["HZ / Dashboard", "HZ / dashboard", "ZH / tableau de bord"] },
  { script: "special/compute_hz.py", does: ["Berechnet HZ-Klassen (konservativ/optimistisch).", "Computes HZ classes (conservative/optimistic).", "Calcule les classes HZ (conservatrice/optimiste)."], why: ["Violett-/HZ-Markierung wissenschaftlich begründen.", "Gives the violet/HZ marker a scientific basis.", "Justifier scientifiquement le marquage violet/HZ."], level: ["HZ-Spezialanalyse", "HZ special analysis", "Analyse spéciale HZ"] },
  { script: "special/spc_art_vetter.py", does: ["Spezialvetting für SPC_ART- und Artefaktfälle.", "Special vetting for SPC_ART and artifact cases.", "Vetting spécial des cas SPC_ART et artefacts."], why: ["Grenzfälle systematisch statt ad hoc bewerten.", "Assess borderline cases systematically instead of ad hoc.", "Évaluer les cas limites de façon systématique plutôt qu’au cas par cas."], level: ["Spezial / Vetting", "Special / vetting", "Spécial / vetting"] },
  { script: "special/tic13096842_analysis.py", does: ["Einzelfall-Analyse für TIC 13096842.", "In-depth case study of TIC 13096842.", "Étude de cas approfondie de TIC 13096842."], why: ["Dokumentiert schwierige Referenzfälle für die Methodik.", "Documents difficult reference cases for the methodology.", "Documente des cas de référence difficiles pour la méthodologie."], level: ["Fallstudie", "Case study", "Étude de cas"] },
  { script: "special/tic13096842_sector98.py", does: ["Sektorspezifische Analyse zu TIC 13096842.", "Sector-specific analysis of TIC 13096842.", "Analyse spécifique au secteur de TIC 13096842."], why: ["Zeigt, wie sektorale Inkonsistenz untersucht wird.", "Shows how inconsistencies between sectors are investigated.", "Montre comment les incohérences entre secteurs sont étudiées."], level: ["Fallstudie", "Case study", "Étude de cas"] }
];

export const projectFlowStepsI18n = {
  de: projectFlowSteps,
  en: [
    "1) Level 0: Gaia/TIC base data + color tree",
    "2) Level 1: TESS light curves + raw candidates",
    "3) Level 2: planetary plausibility",
    "4) Level 3: external catalog checks",
    "5) Level 4: timing, TTV and alias control",
    "6) Level 5: detailed validation and FP tests",
    "7) Level 6: candidate dossier and follow-up",
    "8) Dashboard + Candidate Matrix + monitoring"
  ],
  fr: [
    "1) Niveau 0: données Gaia/TIC + arbre couleur",
    "2) Niveau 1: courbes TESS + candidats bruts",
    "3) Niveau 2: plausibilité planétaire",
    "4) Niveau 3: vérification de catalogues externes",
    "5) Niveau 4: timing, TTV et contrôle d'alias",
    "6) Niveau 5: validation détaillée et tests FP",
    "7) Niveau 6: dossier candidat et suivi",
    "8) Dashboard + matrice candidats + monitoring"
  ]
};

export const projectLevelsI18n = {
  de: projectLevels,
  en: [
    { name: "Level 0 - Color Trees and Distance Filters", text: "Gaia and TIC base data define the first controlled target set before any transit signal is interpreted.", details: ["Collect Gaia/TIC base data and group distances in light-years.", "Filter stars by temperature, radius, brightness, and RUWE.", "Structure K, G, and M stars separately.", "Create the folder tree and color logic for green, yellow, red, and HZ/purple."] },
    { name: "Level 1 - Raw Candidates", text: "TESS light curves are converted into measurable raw candidates with systematic transit searches and first quality plots.", details: ["Load TESS light curves and compare SAP with PDCSAP.", "Run BLS/TLS transit searches.", "Calculate period, depth, duration, and SNR.", "Generate first folded plots and reference plots."] },
    { name: "Level 2 - Planetary Plausibility", text: "Raw signals are checked against basic planetary expectations and transit geometry before they move deeper into the pipeline.", details: ["Check transit shape, especially U-shape versus V-shape.", "Require a minimum number of visible transits.", "Estimate radius from depth and stellar radius.", "Run the habitable-zone check and assign SPC / SPC_ART / uncertain."] },
    { name: "Level 3 - External Check", text: "Candidates are crossmatched against external catalogs and neighboring sources to identify known objects and contamination risks.", details: ["Crossmatch ExoFOP, TOI, and SIMBAD.", "Recognize known planets or eclipsing binaries.", "Inspect Gaia neighboring stars and possible blend sources.", "Separate unknown candidates from cataloged cases."] },
    { name: "Level 4 - Timing / TTV", text: "Timing tests evaluate whether a signal is stable, affected by data windows, or consistent with alias solutions or TTVs.", details: ["Run O-C analysis and check transit-timing variations.", "Analyze segments by sector and time window.", "Assess period stability and alias risks.", "Document data-window quality, sector edges, and gaps."] },
    { name: "Level 5 - Detailed Validation", text: "Classic false-positive scenarios are actively searched for; strong candidates should survive several independent checks.", details: ["Run odd/even tests and secondary-eclipse searches.", "Compare SAP with PDCSAP and inspect aperture/neighboring-star risks.", "Include rotation and stellar-activity analysis.", "Flag BY Dra risk and related stellar variability."] },
    { name: "Level 6 - Candidate Dossier", text: "The final product is a traceable candidate dossier, not a planet confirmation: status, evidence, uncertainty, and follow-up route.", details: ["Summarize evidence score, SPC status, HZ class, and recheck status.", "Show RV Needed / Follow-up Ready and the next TESS observation.", "Export records for later rechecking and renewed vetting.", "Keep decisions provisional when evidence remains incomplete."] },
    { name: "Dashboard + Candidate Matrix", text: "The dashboard exposes the provisional state and explains why a candidate is followed, rechecked, paused, or deprioritized.", details: ["Show candidate status, evidence score, transit count, SNR, radius, and HZ status.", "Expose recheck signal, next action, and data-window risks.", "Mark results as provisional and incomplete.", "Make pipeline decisions transparent instead of listing light-curve dips."] }
  ],
  fr: [
    { name: "Niveau 0 - Arbres couleur et filtres de distance", text: "Les données Gaia et TIC définissent un premier ensemble cible contrôle avant toute interprétation de transit.", details: ["Collecter les données Gaia/TIC et classer les distances en années-lumière.", "Filtrer par température, rayon, luminosité et RUWE.", "Structurer séparément les étoiles K, G et M.", "Créer l'arborescence et la logique couleur vert, jaune, rouge et HZ/violet."] },
    { name: "Niveau 1 - Candidats bruts", text: "Les courbes TESS sont transformées en candidats mesurables par recherches de transit et premiers graphiques de qualité.", details: ["Charger les courbes TESS et comparer SAP avec PDCSAP.", "Lancer les recherches BLS/TLS.", "Calculer période, profondeur, durée et SNR.", "Produire les premiers graphiques plies et de référence."] },
    { name: "Niveau 2 - Plausibilité planétaire", text: "Les signaux bruts sont confrontés aux attentes planétaires simples et à la géométrie de transit.", details: ["Vérifier la forme du transit, surtout U-shape vs V-shape.", "Exiger un nombre minimal de transits visibles.", "Estimer le rayon avec profondeur et rayon stellaire.", "Vérifier la zone habitable et assigner SPC / SPC_ART / incertain."] },
    { name: "Niveau 3 - Vérification externe", text: "Les candidats sont croisés avec des catalogues externes et les sources voisines pour identifier objets connus et contaminations.", details: ["Croiser ExoFOP, TOI et SIMBAD.", "Reconnaître planètes connues ou binaires à éclipses.", "Vérifier les étoiles voisines Gaia et les sources de blend.", "Séparer les candidats inconnus des cas catalogues."] },
    { name: "Niveau 4 - Timing / TTV", text: "Le timing vérifié la stabilité du signal et les risques liés aux fenêtres de données, alias ou TTV.", details: ["Faire l'analyse O-C et vérifier les TTV.", "Analyser les segments par secteur et fenêtre temporelle.", "Évaluer stabilité de période et risques d'alias.", "Documenter qualité des fenêtres, bords de secteur et lacunes."] },
    { name: "Niveau 5 - Validation détaillée", text: "Les scénarios classiques de faux positifs sont recherches activement par plusieurs contrôles indépendants.", details: ["Faire les tests odd/even et la recherche d'éclipse secondaire.", "Comparer SAP et PDCSAP et vérifier aperture/voisins.", "Inclure rotation et activité stellaire.", "Marquer le risque BY Dra et la variabilité stellaire."] },
    { name: "Niveau 6 - Dossier candidat", text: "Le résultat est un dossier traçable, pas une confirmation: statut, evidence, incertitudes et suite de suivi.", details: ["Résumer evidence score, statut SPC, classe HZ et statut recheck.", "Indiquer RV Needed / Follow-up Ready et la prochaine observation TESS.", "Exporter pour vérification ultérieure et nouveau vetting.", "Garder les décisions provisoires si l'evidence est incomplete."] },
    { name: "Dashboard + Matrice des candidats", text: "Le dashboard montre l'état provisoire et explique pourquoi un candidat avance, attend, est recontrôlé ou dépriorisé.", details: ["Afficher statut, evidence score, nombre de transits, SNR, rayon et HZ.", "Montrer l'alerte recheck, la prochaine action et les risques de fenêtre.", "Signaler que les résultats sont provisoires et incomplets.", "Rendre les décisions du pipeline transparentes, pas seulement lister des dips."] }
  ]
};

export const labelLegend = [
  ["SPC", "Strong Planet Candidate"],
  ["SPC_ART", "Strong Planet Candidate with artifact/systematics concern"],
  ["SPC_FOLLOWUP_READY", "Yellow SPC-prep candidate, separated from ordinary orange (recheck)"],
  ["HZ_RECHECK", "Candidate in/near HZ, needs recheck"],
  ["SPC_RV_NEEDED", "Strong candidate, radial velocity follow-up needed"],
  ["EB_RISK", "Possible eclipsing binary risk"],
  ["FP_BYDRA", "Likely false positive due to BY Dra / stellar activity"],
  ["REJECTED", "Rejected candidate"],
  ["NEEDS_MORE_TESS_DATA", "Not enough TESS coverage yet"]
];

export const labelLegendLocalized = {
  de: {
    SPC: "Starker Planetenkandidat",
    SPC_ART: "Starker Planetenkandidat mit Artefakt- oder Systematikverdacht",
    SPC_FOLLOWUP_READY: "Gelber SPC-Prep-Kandidat, getrennt vom normalen Orange (Recheck)",
    HZ_RECHECK: "Kandidat in/nahe der HZ, Nachprüfung nötig",
    SPC_RV_NEEDED: "Starker Kandidat, Radialgeschwindigkeits-Follow-up nötig",
    EB_RISK: "Mögliches Risiko einer bedeckungsveränderlichen Doppelsternquelle",
    FP_BYDRA: "Wahrscheinlicher False Positive durch BY-Dra-/Sternaktivitaet",
    REJECTED: "Abgelehnter Kandidat",
    NEEDS_MORE_TESS_DATA: "Noch nicht genug TESS-Abdeckung"
  },
  en: Object.fromEntries(labelLegend),
  fr: {
    SPC: "Candidat planétaire fort",
    SPC_ART: "Candidat fort avec suspicion d'artefact ou de systématique",
    SPC_FOLLOWUP_READY: "Candidat SPC-prep jaune, séparé de l’orange ordinaire (revérification)",
    HZ_RECHECK: "Candidat dans/pres de la HZ, revérification nécessaire",
    SPC_RV_NEEDED: "Candidat fort, suivi en vitesse radiale nécessaire",
    EB_RISK: "Risque possible de binaire à éclipses",
    FP_BYDRA: "Faux positif probable du à BY Dra / activité stellaire",
    REJECTED: "Candidat rejeté",
    NEEDS_MORE_TESS_DATA: "Couverture TESS encore insuffisante"
  }
};

export function normalizeLanguage(lang) {
  const safe = String(lang || "").trim().toLowerCase();
  if (SUPPORTED_LANGS.includes(safe)) return safe;
  if (safe.startsWith("de")) return "de";
  if (safe.startsWith("en")) return "en";
  if (safe.startsWith("fr")) return "fr";
  return "de";
}

export function detectInitialLanguage() {
  try {
    const persisted = localStorage.getItem(LANGUAGE_KEY);
    if (persisted) return normalizeLanguage(persisted);
  } catch (_) {}
  return normalizeLanguage((navigator.languages && navigator.languages[0]) || navigator.language || "de");
}

export function currentLocale() {
  return LANGUAGE_LOCALES[state.lang] || LANGUAGE_LOCALES.de;
}

export function t(key, vars = {}) {
  const table = I18N[state.lang] || I18N.de;
  const fallback = I18N.de || {};
  const template = table[key] !== undefined ? table[key] : fallback[key];
  if (template === undefined) return key;
  return String(template).replace(/\{(\w+)\}/g, (_, token) => {
    const value = vars[token];
    return value === undefined || value === null ? "" : String(value);
  });
}

// Inline translation for text that is rendered by components: tr("Deutsch", "English", "Français").
// Falls back to English when no French text is given.
export function tr(de, en, fr = en) {
  if (state.lang === "en") return en;
  if (state.lang === "fr") return fr;
  return de;
}

export function setLanguage(lang, persist = true) {
  state.lang = normalizeLanguage(lang);
  if (persist) {
    try {
      localStorage.setItem(LANGUAGE_KEY, state.lang);
    } catch (_) {}
  }
}

state.lang = detectInitialLanguage();

export function formatNumber(value) {
  return new Intl.NumberFormat(currentLocale()).format(value || 0);
}

export function formatMaybe(value, fallback = "-") {
  if (value === null || value === undefined) return fallback;
  const text = String(value).trim();
  return text ? text : fallback;
}

export function formatFloat(value, digits = 2, fallback = "-") {
  const number = Number(value);
  if (!Number.isFinite(number)) return fallback;
  return number.toLocaleString(currentLocale(), {
    minimumFractionDigits: digits,
    maximumFractionDigits: digits
  });
}

export function parseIsoDate(value, endOfDay = false) {
  if (!value) return null;
  const stamp = endOfDay ? "23:59:59Z" : "00:00:00Z";
  return new Date(value + "T" + stamp);
}

export function formatDate(value) {
  const date = parseIsoDate(value);
  if (!date || Number.isNaN(date.getTime())) return "-";
  return new Intl.DateTimeFormat(currentLocale(), {
    day: "2-digit",
    month: "2-digit",
    year: "numeric"
  }).format(date);
}

export function formatDateRange(start, end) {
  return formatDate(start) + " - " + formatDate(end);
}

export function daysDiff(fromDate, toDate) {
  const diff = toDate.getTime() - fromDate.getTime();
  return Math.ceil(diff / (1000 * 60 * 60 * 24));
}

export function normalizeSectorList(values) {
  if (!Array.isArray(values)) return [];
  const seen = new Set();
  const normalized = [];
  values.forEach((value) => {
    const number = Number(value);
    if (!Number.isFinite(number)) return;
    const sector = Math.round(number);
    // numbered sectors, plus special pointings such as 1751 (3I/ATLAS)
    if (sector < 1 || (sector > tessMission.totalNumberedSectorsPlanned && !SPECIAL_SECTOR_LABELS[sector])) return;
    if (seen.has(sector)) return;
    seen.add(sector);
    normalized.push(sector);
  });
  normalized.sort((a, b) => a - b);
  return normalized;
}

export function buildTessScheduleState() {
  const now = new Date();
  const schedule = tessMission.year8Sectors.map((item) => {
    const startDate = parseIsoDate(item.start);
    const endDate = parseIsoDate(item.end, true);
    let phase = "completed";
    if (now < startDate) phase = "planned";
    else if (now <= endDate) phase = "running";
    return { ...item, startDate, endDate, phase };
  });
  const current = schedule.find((item) => item.phase === "running") || null;
  const upcoming = schedule.filter((item) => item.phase === "planned");
  const completed = schedule.filter((item) => item.phase === "completed");
  return { now, schedule, current, upcoming, completed, next: upcoming[0] || null };
}

export function formatSectorList(sectors, maxItems = 9) {
  const list = normalizeSectorList(sectors);
  if (!list.length) return "-";
  const shown = list.slice(0, maxItems).map((sector) => (SPECIAL_SECTOR_LABELS[sector] ? `S${sector} (${SPECIAL_SECTOR_LABELS[sector]})` : "S" + sector));
  const suffix = list.length > maxItems ? " +" + (list.length - maxItems) : "";
  return shown.join(", ") + suffix;
}

export function sectorPhase(sector) {
  const safe = Math.max(1, Math.round(Number(sector) || 1));
  return ((safe - 1) % 13) + 1;
}

export function formatMonthYear(value) {
  const date = parseIsoDate(value);
  if (!date || Number.isNaN(date.getTime())) return "-";
  return new Intl.DateTimeFormat(currentLocale(), {
    month: "short",
    year: "numeric"
  }).format(date);
}

export function formatDuration(seconds) {
  const safe = Math.max(0, Math.round(Number(seconds) || 0));
  if (safe < 60) return safe + "s";
  const mins = Math.floor(safe / 60);
  const secs = safe % 60;
  if (mins < 60) return mins + "m " + secs + "s";
  const hours = Math.floor(mins / 60);
  const restMins = mins % 60;
  return hours + "h " + restMins + "m";
}

export function formatDateTime(isoValue) {
  if (!isoValue) return "-";
  const date = new Date(isoValue);
  if (Number.isNaN(date.getTime())) return "-";
  return new Intl.DateTimeFormat(currentLocale(), {
    day: "2-digit",
    month: "2-digit",
    year: "numeric",
    hour: "2-digit",
    minute: "2-digit"
  }).format(date);
}

export function formatNotificationValue(value, fallback = "-") {
  if (value === undefined || value === null || value === "") return fallback;
  return value;
}

// Picks the active language from a [de, en, fr] entry (plain strings are returned unchanged).
export function localizeScriptText(value) {
  if (!Array.isArray(value)) return String(value || "");
  return tr(value[0], value[1], value[2]);
}
export const localizeScriptLevel = localizeScriptText;

export function setText(selector, value) {
  const node = document.querySelector(selector);
  if (node) node.textContent = value;
}

export function setTitle(selector, value) {
  const node = document.querySelector(selector);
  if (node) node.title = value;
}

export function setLegendText(selector, value) {
  const node = document.querySelector(selector);
  if (!node) return;
  const dot = node.querySelector(".dot");
  if (!dot) {
    node.textContent = value;
    return;
  }
  const dotHtml = dot.outerHTML;
  node.innerHTML = dotHtml + " " + value;
}

import { tr } from './i18n.js';

// Static texts in index.html, addressed by data attributes:
//   data-i18n="key"        → textContent
//   data-i18n-title="key"  → title
//   data-i18n-aria="key"   → aria-label
// Each entry is [de, en, fr]. The German text also stays in the HTML as the initial content.
const STATIC_TEXT = {
  filter_rv: ["RV machbar", "RV feasible", "VR faisable"],
  filter_rv_title: ["Vorhergesagtes Sternwackeln ≥ 3 m/s und Stern hell genug (Vmag ≤ 12). Hilfe für die Nachbeobachtung, keine Evidenz.", "Predicted stellar wobble ≥ 3 m/s and star bright enough (Vmag ≤ 12). Follow-up aid, not evidence.", "Oscillation stellaire prédite ≥ 3 m/s et étoile assez brillante (Vmag ≤ 12). Aide au suivi, pas une preuve."],
  filter_top: ["Top 20", "Top 20", "Top 20"],
  filter_top_title: ["Arbeitsliste: die 20 Kandidaten, die sich jetzt am meisten lohnen (Signal, Erdähnlichkeit, neue TESS-Daten, Nachbeobachtung). Rangfolge, keine Evidenz.", "Worklist: the 20 candidates most worth working on now (signal, Earth similarity, new TESS data, follow-up). Ranking, not evidence.", "Liste de travail : les 20 candidats qui valent le plus la peine maintenant (signal, similarité terrestre, nouvelles données TESS, suivi). Classement, pas une preuve."],
  filter_more: ["Weitere Filter", "More filters", "Autres filtres"],
  filter_earth: ["Erdähnlich", "Earth-like", "Analogues terrestres"],
  filter_earth_title: ["Gesteinsgröße (0,8–1,6 R⊕) in der habitablen Zone, berechnet aus Einstrahlung. Annahme: das Signal ist ein Planet; keine Evidenz.", "Rocky size (0.8–1.6 R⊕) in the habitable zone, computed from insolation. Assumes the signal is a planet; not evidence.", "Taille rocheuse (0,8–1,6 R⊕) dans la zone habitable, calculée à partir de l’insolation. Suppose que le signal est une planète ; pas une preuve."],
  filter_single: ["Einzeltransits", "Single transits", "Transits uniques"],
  filter_single_title: ["Einzel- oder Doppeltransits aus der Suche nach langen Perioden. Folgeziel, keine Evidenz.", "Single or duo transits from the long-period search. Follow-up target, not evidence.", "Transits uniques ou doubles issus de la recherche de longues périodes. Cible de suivi, pas une preuve."],
  filter_gaia: ["Gaia DR3/DR4", "Gaia DR3/DR4", "Gaia DR3/DR4"],
  filter_gaia_title: ["Gaia DR3 und DR4 im Vergleich: Begleiter-Lösung, astrometrische Auffälligkeit oder Gaia-Klassifikation als bedeckender Doppelstern. Keine Evidenzpunkte.", "Gaia DR3 and DR4 compared: companion solution, astrometric anomaly or Gaia eclipsing-binary classification. No evidence points.", "Gaia DR3 et DR4 comparés : solution de compagnon, anomalie astrométrique ou classification Gaia en binaire à éclipses. Aucun point de preuve."],
  filter_plato: ["PLATO-Feld", "PLATO field", "Champ PLATO"],
  filter_live_sector: ["TESS beobachtet gerade", "TESS observing now", "TESS observe en ce moment"],
  filter_live_sector_title: ["Sterne, die TESS im laufenden Sektor gerade beobachtet (tess-point). Vorübergehend, bis der Sektor endet.", "Stars TESS is observing in the running sector (tess-point). Temporary, until the sector ends.", "Étoiles que TESS observe dans le secteur en cours (tess-point). Temporaire, jusqu’à la fin du secteur."],
  filter_plato_title: ["Sterne im ersten PLATO-Beobachtungsfeld LOPS2 laut PLATO Input Catalogue. Katalogdaten, noch keine PLATO-Messung (Start 2027).", "Stars in PLATO's first observing field LOPS2 according to the PLATO Input Catalogue. Catalogue data, not yet a PLATO measurement (launch 2027).", "Étoiles du premier champ d’observation PLATO LOPS2 selon le PLATO Input Catalogue. Données de catalogue, pas encore de mesure PLATO (lancement 2027)."],
  sort_label: ["Sortieren", "Sort", "Trier"],
  sort_evidence: ["Evidenz", "Evidence", "Évidence"],
  sort_distance: ["Distanz", "Distance", "Distance"],
  sort_snr: ["SNR", "SNR", "SNR"],
  sort_hz: ["HZ-Nähe", "HZ proximity", "Proximité HZ"],
  sort_esi: ["Erdähnlichkeit", "Earth similarity", "Similarité terrestre"],
  sort_order_title: ["Reihenfolge umkehren", "Reverse order", "Inverser l’ordre"],
  sort_esi_title: ["Erdähnlichkeitsindex aus Radius und Einstrahlung (Erde = 1). Rangfolge, keine Evidenz.", "Earth Similarity Index from radius and insolation (Earth = 1). Ranking, not evidence.", "Indice de similarité terrestre à partir du rayon et de l’insolation (Terre = 1). Classement, pas une preuve."],
  tier_group_pipeline: ["Prüfstand (Pipeline)", "Check status (pipeline)", "État de vérification (pipeline)"],
  tier_group_own: ["Eigene Markierung", "Own marking", "Marquage propre"],
  intro_wip: ["Diese Seite ist im Aufbau – mit Änderungen ist zu rechnen.", "This page is under construction – changes are to be expected.", "Cette page est en construction – des modifications sont à prévoir."],
  intro_title: ["Worum es geht", "What this is about", "De quoi il s’agit"],
  intro_what_head: ["Das Projekt", "The project", "Le projet"],
  intro_what: ["Unabhängiges Privatprojekt: Suche nach Planeten um nahe Sterne, vor allem K-Zwerge, in öffentlichen Daten.", "Independent private project: a search for planets around nearby stars, mainly K dwarfs, in public data.", "Projet privé indépendant : recherche de planètes autour d’étoiles proches, surtout des naines K, dans des données publiques."],
  intro_how_head: ["Methoden", "Methods", "Méthodes"],
  intro_how: ["Transits in TESS-Lichtkurven (auch Einzeltransits), Sternwackeln aus Gaia- und Hipparcos-Astrometrie, Radialgeschwindigkeiten aus öffentlichen Archiven (HARPS, ESPRESSO). Jedes Signal wird geprüft und erhält eine Evidenz von 0 bis 100.", "Transits in TESS light curves (including single transits), stellar wobble from Gaia and Hipparcos astrometry, radial velocities from public archives (HARPS, ESPRESSO). Every signal is checked and gets an evidence score from 0 to 100.", "Transits dans les courbes de lumière TESS (y compris transits uniques), oscillation stellaire d’après l’astrométrie Gaia et Hipparcos, vitesses radiales d’archives publiques (HARPS, ESPRESSO). Chaque signal est vérifié et reçoit une preuve de 0 à 100."],
  intro_goal_head: ["Das Ziel", "The goal", "L’objectif"],
  intro_goal: ["Kleine Planeten in der habitablen Zone finden und gute Kandidaten für die Nachbeobachtung vorbereiten, voll automatisiert von neuen Daten bis zur Bewertung. Kandidaten sind keine bestätigten Planeten.", "Find small planets in the habitable zone and prepare good candidates for follow-up, fully automated from new data to assessment. Candidates are not confirmed planets.", "Trouver de petites planètes dans la zone habitable et préparer de bons candidats pour le suivi, de façon entièrement automatisée, des nouvelles données jusqu’à l’évaluation. Les candidats ne sont pas des planètes confirmées."],
  header_title: ["Kwarves Kandidaten-Vetting", "Kwarves Candidate Vetting", "Vetting des candidats Kwarves"],
  header_subtitle: ["TESS/Gaia-Dashboard zur Sichtung von Exoplaneten-Kandidaten", "TESS/Gaia Exoplanet Candidate Screening Dashboard", "Tableau de bord de tri des candidats exoplanètes TESS/Gaia"],

  reference_title: ["Referenz – bekannte TOIs (Planeten und Kandidaten)", "Reference – known TOIs (planets and candidates)", "Référence – TOI connus (planètes et candidats)"],
  reference_note: ["Sterne, deren Signal ein bekanntes TESS-Objekt (TOI) ist: bestätigte Planeten und Kandidaten. Bei jedem steht, was unsere eigene Suche gefunden hat: die Periode selbst oder nur ein Transit (dann stammt die Periode von ExoFOP). Die Einstufung als Planet oder Kandidat stammt vom TESS-Team. Sie dienen als Vergleich und stehen nicht in der Tier-Liste, die nur neue Signale zeigt. Kandidaten sind keine bestätigten Planeten.", "Stars whose signal is a known TESS object (TOI): confirmed planets and candidates. Each shows what our own search found: the period itself, or only a transit (then the period comes from ExoFOP). The classification as planet or candidate comes from the TESS team. They serve as a comparison and are left out of the tier list, which shows new signals only. Candidates are not confirmed planets.", "Étoiles dont le signal est un objet TESS connu (TOI) : planètes confirmées et candidats. Chacun indique ce que notre propre recherche a trouvé : la période elle-même, ou seulement un transit (la période vient alors d’ExoFOP). La classification comme planète ou candidat vient de l’équipe TESS. Ils servent de comparaison et ne figurent pas dans la liste par tiers, qui ne montre que les nouveaux signaux. Les candidats ne sont pas des planètes confirmées."],
  completed_title: ["Bestätigte Planeten – abgeschlossen", "Confirmed planets – closed", "Planètes confirmées – clôturées"],
  completed_note: ["Planeten, die laut NASA-Exoplanetenarchiv bestätigt sind und deren Signal unsere Suche wiedergefunden hat. Die Bestätigung stammt aus der Fachliteratur, nicht aus unserer Evidenz. Dunkelgrün · keine weiteren Kandidaten-Prüfläufe; in der Sternkarte bleiben sie sichtbar.", "Planets confirmed per the NASA Exoplanet Archive whose signal our search recovered. The confirmation comes from the literature, not from our evidence. Dark green · no further candidate checks; they remain visible on the star map.", "Planètes confirmées selon le NASA Exoplanet Archive dont notre recherche a retrouvé le signal. La confirmation vient de la littérature, pas de nos preuves. Vert foncé · plus aucun contrôle de candidat ; elles restent visibles sur la carte stellaire."],
  completed_th_planet: ["Planet", "Planet", "Planète"],
  fp_archive_title: ["Fehlalarme – archiviert", "False positives – archived", "Faux positifs – archivés"],
  fp_archive_note: ["0 Evidenz · kein Planet nach dokumentierter Prüfung · keine weiteren Kandidaten-Prüfläufe. Die Messwerte bleiben erhalten.", "0 evidence · not a planet after a documented check · no further candidate checks. The measurements are kept.", "0 de preuve · pas une planète après une vérification documentée · plus d’analyses de candidat. Les mesures sont conservées."],
  fp_archive_th_reason: ["Begründung", "Reason", "Motif"],
  completed_th_status: ["Status", "Status", "Statut"],
  completed_th_period: ["Periode", "Period", "Période"],

  map_zoom_reset: ["Zoom zurücksetzen", "Reset zoom", "Réinitialiser le zoom"],
  map_legend_completed: ["Bestätigte Planeten abgeschlossen", "Confirmed planets, closed", "Planètes confirmées, clôturées"],

  docs_table_label: ["Skriptübersicht", "Script overview", "Vue d’ensemble des scripts"],
  vvt_queue_label: ["VVT-Prüfliste", "VVT review queue", "File d’examen VVT"],
  matrix_stats_subtitle: ["Statistik, Visualisierung und Ranking aus den vorhandenen Matrix-Feldern.", "Statistics, visualisation and ranking from the available matrix fields.", "Statistiques, visualisation et classement à partir des champs de la matrice."],

  admin_country_table_label: ["Länderstatistik", "Country statistics", "Statistiques par pays"],
  admin_local_hint: ["Diese Tabelle ist der lokale Fallback im Browser. Für globale Zahlen bitte das GoatCounter-Dashboard nutzen.", "This table is the local fallback in the browser. Use the GoatCounter dashboard for global figures.", "Ce tableau est la solution de repli locale du navigateur. Pour les chiffres globaux, utilisez le tableau de bord GoatCounter."],
  admin_exofop_notice_title: ["ExoFOP-Upload-Kandidaten:", "ExoFOP upload candidates:", "Candidats au dépôt ExoFOP :"],
  admin_exofop_notice_text: ["Eingeschränkte Vorbereitungsliste. Diese Kandidaten sind starke Review-Fälle, aber noch keine bestätigten Planeten und nicht Teil der öffentlichen Bestliste.", "Restricted preparation list. These candidates are strong review cases, but not confirmed planets and not part of the public top list.", "Liste de préparation restreinte. Ces candidats sont des cas d’examen solides, mais pas des planètes confirmées, et ne font pas partie de la liste publique."],
  admin_why_listed_title: ["Warum gelistet?", "Why listed?", "Pourquoi listé ?"],
  admin_why_listed_text: ["Aufgenommen werden nur Kandidaten, die nach strengem Vetting grün und ExoFOP-ready sind. Orange High-Value-Fälle bleiben intern priorisierte Recheck-Ziele.", "Only candidates that are green and ExoFOP-ready after strict vetting are included. Orange high-value cases remain internally prioritised recheck targets.", "Seuls les candidats verts et prêts pour ExoFOP après un vetting strict sont inclus. Les cas orange à forte valeur restent des cibles de revérification prioritaires en interne."],
  admin_missing_title: ["Was fehlt noch?", "What is still missing?", "Que manque-t-il encore ?"],
  admin_missing_text: ["Vor einer externen Meldung müssen SAP/PDCSAP, Odd/Even, Secondary Eclipse, Aktivität/Systematik und Einzeltransits manuell geprüft werden.", "Before any external report, SAP/PDCSAP, odd/even, secondary eclipse, activity/systematics and individual transits must be reviewed manually.", "Avant tout signalement externe, SAP/PDCSAP, pair/impair, éclipse secondaire, activité/systématique et transits individuels doivent être examinés manuellement."],
  admin_ready_title: ["Wann ExoFOP-ready?", "When ExoFOP-ready?", "Quand prêt pour ExoFOP ?"],
  admin_ready_text: ["Als ExoFOP-ready markieren wir Kandidaten erst, wenn die Matrix grün ist: genug sichtbare Transits, SAP/PDCSAP konsistent, Odd/Even unauffällig, kein Secondary-Eclipse-Hinweis, keine starke V-Shape/EB-Warnung, stabile Tiefe und saubere Datenfenster.", "We only mark candidates as ExoFOP-ready once the matrix is green: enough visible transits, consistent SAP/PDCSAP, unremarkable odd/even, no secondary-eclipse hint, no strong V-shape/EB warning, stable depth and clean data windows.", "Nous ne marquons un candidat prêt pour ExoFOP que lorsque la matrice est verte : assez de transits visibles, SAP/PDCSAP cohérents, pair/impair sans anomalie, aucun indice d’éclipse secondaire, aucune alerte forte en V/binaire à éclipses, profondeur stable et fenêtres de données propres."],
  admin_prep_title: ["Wann nur Prep?", "When only prep?", "Quand seulement en préparation ?"],
  admin_prep_text: ["Orange Kandidaten mit starkem Signal bleiben intern priorisierte Recheck-/Follow-up-Ziele. Sie sind keine Upload-Empfehlung und werden erst mit grünem Vetting ExoFOP-ready.", "Orange candidates with a strong signal remain internally prioritised recheck/follow-up targets. They are not an upload recommendation and only become ExoFOP-ready with green vetting.", "Les candidats orange au signal fort restent des cibles de revérification/suivi prioritaires en interne. Ce ne sont pas des recommandations de dépôt ; ils ne deviennent prêts pour ExoFOP qu’avec un vetting vert."],
  admin_exofop_table_label: ["ExoFOP-Upload-Kandidaten", "ExoFOP upload candidates", "Candidats au dépôt ExoFOP"],
  admin_exofop_th_criteria: ["ExoFOP-Kriterien erfüllt?", "ExoFOP criteria met?", "Critères ExoFOP remplis ?"],

  yellow_axis_data: ["Datenlage", "Data", "Données"],
  yellow_axis_shape: ["Signalform", "Signal shape", "Forme du signal"],
  yellow_axis_activity: ["Aktivität", "Activity", "Activité"],
  yellow_axis_systematics: ["Systematik", "Systematics", "Systématique"],
  yellow_axis_followup: ["Follow-up offen", "Follow-up open", "Suivi en attente"],
  yellow_axis_high: ["hoch", "high", "élevée"],
  yellow_axis_medium: ["mittel", "medium", "moyenne"],
  yellow_axis_low: ["niedrig", "low", "faible"],
  yellow_cell_hz_strong: ["Hoher Wert, aber Datenlage unsicher.", "High value, but uncertain data.", "Valeur élevée, mais données incertaines."],
  yellow_cell_spc_art_shape: ["Starkes Signal, Form noch nicht final.", "Strong signal, shape not yet final.", "Signal fort, forme pas encore définitive."],
  yellow_cell_hz_activity: ["Aktivitäts-/BY-Dra-Risiko prüfen.", "Check activity/BY Dra risk.", "Vérifier le risque d’activité/BY Dra."],
  yellow_cell_spc_art_systematics: ["Systematik oder Pipeline-Artefakt offen.", "Systematics or pipeline artifact unresolved.", "Systématique ou artefact du pipeline non résolu."],
  yellow_cell_followup_strong: ["Kann trotz Orange hoch priorisiert sein.", "Can be high priority despite orange.", "Peut être prioritaire malgré l’orange."],
  yellow_cell_hz_recheck: ["Wenig Transits oder lange Periode.", "Few transits or long period.", "Peu de transits ou période longue."],
  yellow_label_manual: ["Manuelle Prüfung", "Manual review", "Examen manuel"],
  yellow_cell_manual: ["Foldplot und Einzelevents prüfen.", "Check the folded plot and individual events.", "Vérifier la courbe repliée et les événements individuels."],
  yellow_label_activity: ["Aktivitätsprüfung", "Activity check", "Contrôle d’activité"],
  yellow_cell_activity: ["Rotation und Sternaktivität testen.", "Test rotation and stellar activity.", "Tester la rotation et l’activité stellaire."],
  yellow_label_systematics: ["Systematikprüfung", "Systematics check", "Contrôle de systématique"],
  yellow_cell_systematics: ["SAP/PDCSAP, Apertur und Nachbarn.", "SAP/PDCSAP, aperture and neighbours.", "SAP/PDCSAP, ouverture et voisins."],
  yellow_label_more_tess: ["Mehr TESS-Daten", "More TESS", "Plus de TESS"],
  yellow_cell_more_tess: ["Weitere Abdeckung abwarten.", "Wait for more coverage.", "Attendre une couverture supplémentaire."],
  yellow_cell_low_risks: ["Mehrere Risiken, schwache Datenlage.", "Several risks, weak data.", "Plusieurs risques, données faibles."],
  yellow_cell_low_shape: ["Signalform nicht planetar genug.", "Signal shape not planet-like enough.", "Forme du signal pas assez planétaire."],
  yellow_cell_fp_bydra: ["Aktivität dominiert wahrscheinlich.", "Activity probably dominates.", "L’activité domine probablement."],
  yellow_cell_rejected: ["Artefakt/FP dokumentiert.", "Artifact/FP documented.", "Artefact/FP documenté."],
  yellow_label_archive: ["Nur Archiv", "Archive only", "Archive uniquement"],
  yellow_cell_archive: ["Kein direkter Follow-up-Schritt.", "No direct follow-up step.", "Aucune étape de suivi directe."]
};

export function staticText(key) {
  const entry = STATIC_TEXT[key];
  return entry ? tr(entry[0], entry[1], entry[2]) : undefined;
}

export function applyStaticTexts(root = document) {
  root.querySelectorAll("[data-i18n]").forEach((node) => {
    const text = staticText(node.dataset.i18n);
    if (text !== undefined) node.textContent = text;
  });
  root.querySelectorAll("[data-i18n-title]").forEach((node) => {
    const text = staticText(node.dataset.i18nTitle);
    if (text !== undefined) node.title = text;
  });
  root.querySelectorAll("[data-i18n-aria]").forEach((node) => {
    const text = staticText(node.dataset.i18nAria);
    if (text !== undefined) node.setAttribute("aria-label", text);
  });
}

export const STATIC_TEXT_KEYS = Object.keys(STATIC_TEXT);

// Admin test view "Concept": the plan for combining weak evidence from several missions (work in progress).
// Text only, no data and no influence on scores. Admin only.
import { tr } from '../i18n.js';

export const CONCEPT_UPDATED = "2026-12-21";

// Each text is [Deutsch, English, Français].
export const CONCEPT_STEPS = [
  { title: ["Wunschfilter", "Interest filter", "Filtre d’intérêt"],
    text: ["Wäre es ein Juwel, wenn es echt ist? K-Zwerg, habitable Zone, Entfernung, Erdähnlichkeit.",
      "Would it be a gem if it were real? K dwarf, habitable zone, distance, similarity to Earth.",
      "Serait-ce un joyau s’il était réel ? Naine K, zone habitable, distance, similarité avec la Terre."] },
  { title: ["Müllfilter", "Artefact filter", "Filtre des artefacts"],
    text: ["Sieht es nach einem bekannten Fehler aus? Odd/Even, Nebenminimum, Zentroid, Sternaktivität.",
      "Does it look like a known error? Odd/even, secondary eclipse, centroid, stellar activity.",
      "Ressemble-t-il à une erreur connue ? Pair/impair, éclipse secondaire, centroïde, activité stellaire."] },
  { title: ["Evidenz aus mehreren Missionen", "Evidence from several missions", "Indices de plusieurs missions"],
    text: ["Ist es wirklich da? Unabhängige Messungen zu demselben Planeten werden zusammengerechnet.",
      "Is it really there? Independent measurements of the same planet are combined.",
      "Existe-t-il vraiment ? Des mesures indépendantes de la même planète sont combinées."] },
  { title: ["Juwel", "Gem", "Joyau"],
    text: ["Ein Kandidat, den keine Mission allein sicher sehen konnte.",
      "A candidate that no single mission could see with certainty.",
      "Un candidat qu’aucune mission ne pouvait voir seule avec certitude."] },
];

export const CONCEPT_RULES = [
  ["TESS schlägt vor. Was andere Missionen sehen müssten, wird festgelegt, bevor wir nachsehen.",
    "TESS proposes. What other missions should see is fixed before we look.",
    "TESS propose. Ce que les autres missions devraient voir est fixé avant de regarder."],
  ["Nur unabhängige Messungen desselben Planeten zählen zusammen. Dieselben TESS-Daten anders ausgewertet zählen nicht doppelt.",
    "Only independent measurements of the same planet add up. The same TESS data analysed differently do not count twice.",
    "Seules des mesures indépendantes de la même planète s’additionnent. Les mêmes données TESS analysées autrement ne comptent pas deux fois."],
  ["Auch Nicht-Treffer zählen, wenn der Planet dort sichtbar sein müsste. Fehlende Daten zählen weder dafür noch dagegen.",
    "Non-detections count too, if the planet should be visible there. Missing data count neither for nor against.",
    "Les non-détections comptent aussi si la planète devait y être visible. L’absence de données ne compte ni pour ni contre."],
  ["Wahrscheinlichkeit statt Punkte, geeicht an bekannten Planeten und bekannten Fehlalarmen.",
    "Probability instead of points, calibrated on known planets and known false alarms.",
    "Une probabilité au lieu de points, étalonnée sur des planètes et des fausses alertes connues."],
  ["„Interessant“ und „echt“ werden getrennt bewertet.",
    "“Interesting” and “real” are rated separately.",
    "« Intéressant » et « réel » sont évalués séparément."],
];

export const CONCEPT_OPEN = [
  ["Landkarte: Welcher Stern wurde von welcher Mission wie gut beobachtet?",
    "Map: which star was observed by which mission, and how well?",
    "Carte : quelle étoile a été observée par quelle mission, et avec quelle qualité ?"],
  ["Wie oft schlägt die Suche falsch an, besonders über 10 Tagen Periode?",
    "How often does the search raise a false alarm, especially beyond 10 days?",
    "Combien de fausses alertes la recherche produit-elle, surtout au-delà de 10 jours ?"],
  ["Ab welcher Wahrscheinlichkeit ist es ein Juwel?",
    "From which probability on is it a gem?",
    "À partir de quelle probabilité est-ce un joyau ?"],
];

export function conceptHtml() {
  const list = (items) => items.map((item) => `<li>${tr(...item)}</li>`).join("");
  return `<h3>${tr("Konzept: Das Juwel im Datenmüll", "Concept: the gem in the discarded data", "Concept : le joyau dans les données écartées")}</h3>
    <p class="mini">${tr("Entwurf, Stand", "Draft, as of", "Brouillon, état")} ${CONCEPT_UPDATED}. ${tr("Ohne Einfluss auf Evidenz und Einstufung.", "No influence on evidence or classification.", "Sans influence sur l’évidence ni le classement.")}</p>
    <p>${tr("Ziel: In aussortierten Daten mehrerer Missionen einen Planeten finden, den keine Mission allein sicher sehen konnte.",
      "Goal: find a planet in the discarded data of several missions that no single mission could see with certainty.",
      "But : trouver, dans les données écartées de plusieurs missions, une planète qu’aucune ne pouvait voir seule avec certitude.")}</p>
    <strong>${tr("Weg", "Path", "Démarche")}</strong>
    <ol class="concept-list">${CONCEPT_STEPS.map((step) => `<li><strong>${tr(...step.title)}:</strong> ${tr(...step.text)}</li>`).join("")}</ol>
    <strong>${tr("Spielregeln", "Rules", "Règles")}</strong>
    <ol class="concept-list">${list(CONCEPT_RULES)}</ol>
    <strong>${tr("Offen", "Open questions", "Questions ouvertes")}</strong>
    <ul class="concept-list">${list(CONCEPT_OPEN)}</ul>`;
}

export function renderAdminConcept() {
  const mount = document.getElementById("adminConcept");
  if (!mount) return;
  const html = conceptHtml();
  if (mount.dataset.html !== html) { mount.innerHTML = html; mount.dataset.html = html; }
}

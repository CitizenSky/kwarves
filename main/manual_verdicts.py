#!/usr/bin/env python3
"""Manual verdicts on single signals (main/data/manual_verdicts.json).

A verdict marks one signal (TIC + period, also at twice/half the period) after a documented check of
the data, e.g. a transit candidate that is a contact binary on a neighbour star. It sets the decision
to FP / RED / MANUAL_FALSE_POSITIVE, adds the reason in plain text and archives the signal at 0 evidence
points (investigationStatus COMPLETED_FALSE_POSITIVE); the local measurements stay in the archived assessment.

  - merge_candidate_analyses.integrate() applies it on every matrix run (Mac),
  - `python3 main/manual_verdicts.py` applies it to the published dashboard files right away
    (summary, candidate details, colour counts). Running it twice changes nothing.
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Manuelle Entscheidungen zu einzelnen Signalen (Datei main/data/manual_verdicts.json), z. B. ‚TIC 73010588
# ist ein Kontaktdoppelstern‘ oder die 43 Doppelsterne aus der Kurzperioden-Prüfung. Eine Entscheidung gilt
# für Stern + Periode (auch halbe und doppelte Periode). Sie setzt das Signal auf Fehlalarm (FP, rot), Evidenz
# 0, archiviert, mit Begründung in drei Sprachen; die Messwerte bleiben erhalten. Wirkt automatisch bei jedem
# Matrixlauf; dieses Skript wendet sie zusätzlich sofort auf die veröffentlichten Dashboard-Dateien an.
# --------------------------------------------------------------------------------------
from __future__ import annotations

import json
import sys
from functools import lru_cache
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
VERDICTS = ROOT / 'main' / 'data' / 'manual_verdicts.json'
DASHBOARD = ROOT / 'dashboard'
CLASS = {'FALSE_POSITIVE': 'MANUAL_FALSE_POSITIVE'}
PERIOD_TOLERANCE = 0.01


# [de] Liest die Entscheidungen einmal ein und merkt sie sich.
@lru_cache(maxsize=4)
def load(path: Path = VERDICTS) -> tuple[dict, ...]:
    if not path.is_file():
        return ()
    return tuple(json.loads(path.read_text(encoding='utf-8')).get('verdicts') or [])


# [de] Gibt die Entscheidung für Stern + Periode zurück (Toleranz 1 %, auch halbe oder doppelte Periode) oder
# None.
def find(tic: Any, period: Any, path: Path = VERDICTS) -> dict | None:
    """The verdict for this TIC and signal period, or None."""
    try:
        tic, period = int(tic), float(period)
    except (TypeError, ValueError):
        return None
    for verdict in load(path):
        if int(verdict['tic']) != tic or verdict.get('verdict') not in CLASS:
            continue
        own = float(verdict['periodDays'])
        if any(abs(period - f * own) <= PERIOD_TOLERANCE * f * own for f in (1.0, 2.0, 0.5)):
            return verdict
    return None


# [de] Die Felder einer Entscheidung, die im Dashboard angezeigt werden.
def record(verdict: dict) -> dict:
    return {k: verdict.get(k) for k in ('verdict', 'cause', 'periodDays', 'decidedAt', 'decidedBy', 'textDe', 'textEn', 'textFr', 'evidence')}


# [de] Status, Farbe und Klasse, die eine Entscheidung setzt: FP, rot, MANUAL_FALSE_POSITIVE.
def decision(verdict: dict) -> tuple[str, str, str]:
    return 'FP', 'RED', CLASS[verdict['verdict']]


# ----------------------------------------------------------------------------- published files

COLOR = {'RED': 'red'}
LABEL = {'RED': 'Rot'}


# [de] Bereinigt die Anzeige-Etiketten: alte Bewertungsetiketten raus, FP und die neue Klasse rein.
def _labels(labels: list, klass: str) -> list:
    rest = [x for x in labels or [] if x not in ('SPC', 'SPC_ART', 'NEEDS_MORE_DATA', 'FP', 'IGNORE')
            and not str(x).startswith(('NATIVE_', 'CATALOGUE_', 'MANUAL_'))]
    return sorted({klass, 'FP', *rest})


# [de] Wendet eine Entscheidung auf die Detaildatei eines Kandidaten an: Status, Farbe, Begründung, nächster
# Schritt, Evidenz 0, archiviert, Endentscheidung neu.
def apply_detail(detail: dict, verdict: dict) -> dict:
    from merge_candidate_analyses import canonical_final_decision
    status, color, klass = decision(verdict)
    text = verdict['textDe']
    reason = detail.get('decisionReason') or ''
    if text not in reason:
        reason = (text + ' ' + reason).strip()
    next_step = 'Abgeschlossen: kein Planet. Signal mit 0 Evidenzpunkten archiviert; Messungen bleiben erhalten. Andere Signale des Sterns bleiben offen.'
    labels = _labels(detail.get('displayLabels'), klass)
    from candidate_lifecycle import COMPLETED_FALSE_POSITIVE, false_positive_assessment
    local = detail.get('candidateAssessment') or {'score': detail.get('evidenceScore'), 'localSignalScore': detail.get('localSignalScore')}
    assessment = false_positive_assessment(local, 'MANUAL_FALSE_POSITIVE', detail.get('tic'))
    analysis = detail.get('analysisIntegration') or {}
    analysis = {**analysis, 'manualVerdict': record(verdict), 'investigationStatus': COMPLETED_FALSE_POSITIVE,
                'researchEligible': False, 'candidateAssessment': assessment,
                'decision': {**(analysis.get('decision') or {}), 'status': status, 'color': color, 'class': klass, 'score': 0}}
    old = detail.get('finalDecision') or {}
    diagnostic = {**old, 'status': old.get('diagnosticStatus', old.get('status')),
                  'reason': old.get('diagnosticReason', old.get('reason'))}
    return {**detail, 'status': status, 'matrixStatus': status, 'matrixColor': color, 'matrixClass': klass,
            'color': COLOR[color],
            'markierung': color, 'markierungsKlasse': klass, 'displayLabels': labels, 'candidateFlags': labels,
            'candidate_flags': labels, 'decisionReason': reason, 'reason': reason, 'nextStep': next_step,
            'evidenceScore': 0, 'investigationStatus': COMPLETED_FALSE_POSITIVE, 'researchEligible': False,
            'candidateAssessment': assessment, 'colorLabel': 'Rot · Fehlalarm, archiviert',
            'baseColorLabel': 'Rot · Fehlalarm, archiviert', 'vvtStatus': 'COMPLETED', 'nextChecks': [],
            'analysisReviewRequired': False,
            'manualVerdict': record(verdict), 'analysisIntegration': analysis,
            'finalDecision': canonical_final_decision(diagnostic, analysis, reason, next_step)}


SUMMARY_FIELDS = ('status', 'matrixStatus', 'matrixColor', 'matrixClass', 'color', 'colorLabel', 'baseColorLabel',
                  'displayLabels', 'candidateFlags', 'decisionReason', 'nextStep', 'manualVerdict', 'evidenceScore',
                  'investigationStatus', 'researchEligible', 'candidateAssessment', 'vvtStatus', 'nextChecks',
                  'analysisReviewRequired')


# [de] Zählt die Farben (grün, gelb, rot) in der Übersicht neu, damit Kacheln und Baumansicht stimmen.
def recount(summary: dict) -> None:
    candidates = summary.get('candidates') or []
    counts = {c: sum(1 for x in candidates if x.get('color') == c) for c in ('green', 'yellow', 'red')}
    summary.setdefault('summary', {}).update(counts)
    names = {'Gruen': 'green', 'Gelb': 'yellow', 'Rot': 'red'}
    for node in summary.get('tree') or []:
        if node.get('id') == 'level0':
            for child in node.get('children') or []:
                if child.get('label') in names:
                    child['count'] = counts[names[child['label']]]


# [de] Archivierte Fehlalarme brauchen keine Gaia-Begleiterprüfung: Sie fallen aus der Liste (JSON und CSV), die Summen
# werden aus den übrigen Zeilen neu gezählt. So sieht es nach einem regulären Pipeline-Lauf ebenfalls aus.
def drop_archived_from_companion_review(dashboard: Path, archived: set[int]) -> int:
    """Remove archived false positives from the published Gaia companion review; returns the number removed."""
    import collections
    path = dashboard / 'gaia-companion-run.json'
    if not path.is_file():
        return 0
    run = json.loads(path.read_text(encoding='utf-8'))
    rows = run.get('candidates') or []
    keep = [r for r in rows if int(r['tic']) not in archived]
    if len(keep) == len(rows):
        return 0
    run['candidates'] = keep
    run['targets'] = len(keep)
    run['categories'] = dict(collections.Counter(r['category'] for r in keep))
    run['priorities'] = dict(collections.Counter(r['priority'] for r in keep))
    run['harps_matched_targets'] = sum(1 for r in keep if (r.get('harps_measurements') or 0) > 0)
    run['harps_measurements'] = sum(r.get('harps_measurements') or 0 for r in keep)
    run['mass_models_available'] = sum(1 for r in keep if (r.get('mass_model_count') or 0) > 0)
    path.write_text(json.dumps(run, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    table = dashboard / 'gaia-companion-summary.csv'
    if table.is_file():  # rows may carry more fields than the header: filter whole lines by the leading TIC
        lines = table.read_text(encoding='utf-8').splitlines(keepends=True)
        kept = lines[:1] + [line for line in lines[1:] if not line.split(',', 1)[0].isdigit() or int(line.split(',', 1)[0]) not in archived]
        table.write_text(''.join(kept), encoding='utf-8')
    return len(rows) - len(keep)


# [de] Wendet alle Entscheidungen auf die veröffentlichten Dateien an (Übersicht und Details). Zweimal
# ausführen ändert nichts.
def publish(dashboard: Path = DASHBOARD, path: Path = VERDICTS) -> int:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from summary_fields import summary_row
    summary_path = dashboard / 'candidates-summary.json'
    summary = json.loads(summary_path.read_text(encoding='utf-8'))
    changed = 0
    for i, row in enumerate(summary['candidates']):
        verdict = find(row.get('tic'), row.get('signalPeriodDays', row.get('period')), path)
        if not verdict:
            continue
        detail_path = dashboard / row['detailsPath']
        detail = apply_detail(json.loads(detail_path.read_text(encoding='utf-8')), verdict)
        detail_path.write_text(json.dumps(detail, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
        summary['candidates'][i] = summary_row({**row, **{k: detail[k] for k in SUMMARY_FIELDS}})
        changed += 1
    recount(summary)
    summary_path.write_text(json.dumps(summary, ensure_ascii=False, separators=(',', ':')) + '\n', encoding='utf-8')
    drop_archived_from_companion_review(dashboard, {int(c['tic']) for c in summary['candidates']
                                                    if c.get('investigationStatus') == 'COMPLETED_FALSE_POSITIVE'})
    print(f'manual verdicts applied to {changed} published candidates')
    return 0


if __name__ == '__main__':
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    raise SystemExit(publish())

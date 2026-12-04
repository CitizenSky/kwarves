#!/usr/bin/env bash
# One survey batch on one Linux machine, by hand (GitHub runs the same steps in parallel jobs: survey.yml).
# Settings: SURVEY_STATE (SQLite file), SURVEY_MINUTES (time budget of the whole batch: inventory,
# search and native reassessment; the search gets what the inventory left, minus SURVEY_NATIVE_MINUTES),
# SURVEY_WORKERS, SURVEY_MAX_DISTANCE (light years, empty = all), SURVEY_INVENTORY_LIMIT (stars
# inventoried per run, nearest first; keeps the first run from spending its time on 100 000 stars).
# Phases: "search" (inventory and search), "publish" (export, native reassessment, dashboard file) or
# "all" (default). The workflow runs the phases as separate steps so that what the search found is
# published even when the search step is stopped.
set -euo pipefail
PHASE=${1:-all}
cd "$(dirname "$0")/.."
STATE=${SURVEY_STATE:-survey_state/survey.db}
CACHE=${SURVEY_CACHE:-survey_state/lightcurves}
MINUTES=${SURVEY_MINUTES:-300}
WORKERS=${SURVEY_WORKERS:-4}
INVENTORY_LIMIT=${SURVEY_INVENTORY_LIMIT:-3000}
NATIVE_MINUTES=${SURVEY_NATIVE_MINUTES:-25}
START=$(date +%s)
DIST=()
[ -n "${SURVEY_MAX_DISTANCE:-}" ] && DIST=(--max-distance "$SURVEY_MAX_DISTANCE")
run() { python3 survey/run_survey.py --state "$STATE" "$@"; }

if [ "$PHASE" = search ] || [ "$PHASE" = all ]; then
mkdir -p "$(dirname "$STATE")"
[ -f "$STATE" ] || run init
run inventory --limit "$INVENTORY_LIMIT" "${DIST[@]}"
ELAPSED=$(( ($(date +%s) - START) / 60 ))
SEARCH_MINUTES=$(( MINUTES - ELAPSED - NATIVE_MINUTES ))
[ "$SEARCH_MINUTES" -lt 10 ] && SEARCH_MINUTES=10
echo "inventory took ${ELAPSED} min; search budget ${SEARCH_MINUTES} min"
run search --workers "$WORKERS" --cache "$CACHE" --minutes "$SEARCH_MINUTES" --redo "${DIST[@]}"
fi
if [ "$PHASE" = publish ] || [ "$PHASE" = all ]; then
run status
run export
# Gaia DR4, archive RVs (DACE) and catalogues (known planets, TOIs, EBs); never stops the publish
python3 survey/context_checks.py || echo "context checks failed - retried next run"
# same native reassessment and evidence points as the matrix candidates (main/reassess_v3.py); new finds first
python3 survey/native_assessment.py --work "$(dirname "$STATE")/native" --minutes "$NATIVE_MINUTES"
python3 main/publish_survey_detections.py
fi

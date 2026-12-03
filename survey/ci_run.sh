#!/usr/bin/env bash
# One survey batch on any Linux machine (GitHub Actions workflow survey.yml, or by hand).
# Settings: SURVEY_STATE (SQLite file), SURVEY_MINUTES (time budget for the search),
# SURVEY_WORKERS, SURVEY_MAX_DISTANCE (light years, empty = all), SURVEY_INVENTORY_LIMIT (stars
# inventoried per run, nearest first; keeps the first run from spending its time on 100 000 stars).
set -euo pipefail
cd "$(dirname "$0")/.."
STATE=${SURVEY_STATE:-survey_state/survey.db}
CACHE=${SURVEY_CACHE:-survey_state/lightcurves}
MINUTES=${SURVEY_MINUTES:-300}
WORKERS=${SURVEY_WORKERS:-4}
INVENTORY_LIMIT=${SURVEY_INVENTORY_LIMIT:-3000}
DIST=()
[ -n "${SURVEY_MAX_DISTANCE:-}" ] && DIST=(--max-distance "$SURVEY_MAX_DISTANCE")
run() { python3 survey/run_survey.py --state "$STATE" "$@"; }

mkdir -p "$(dirname "$STATE")"
[ -f "$STATE" ] || run init
run inventory --limit "$INVENTORY_LIMIT" "${DIST[@]}"
run search --workers "$WORKERS" --cache "$CACHE" --minutes "$MINUTES" "${DIST[@]}"
run status
run export
python3 main/publish_survey_detections.py

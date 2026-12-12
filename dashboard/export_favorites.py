#!/usr/bin/env python3
"""Synchronize the public dashboard's manual favorites to a private GitHub repository."""

import argparse
import base64
from concurrent.futures import ThreadPoolExecutor
import json
import math
import os
from pathlib import Path
import re
from urllib.error import HTTPError
from urllib.parse import quote
from urllib.request import Request, urlopen

SOURCE = "CitizenSky/kwarves"
API = "https://api.github.com"
RAW = f"https://raw.githubusercontent.com/{SOURCE}"
PAGES = "https://citizensky.github.io/kwarves/dashboard/"
ROOT = Path(__file__).resolve().parent
VALIDATIONS = ("morphology", "source_localization", "activity_systematics", "sector_repeatability")
CHECKS = (
    "oddEvenResult", "sapPdcsapMatch", "shapeStatus", "individualTransitStatus",
    "transitEvidenceStatus", "variabilityStatus", "blendStatus", "ttvStatus",
    "gaiaAstrometryStatus", "hzFollowupStatus", "hzDeepStatus",
)
# These names are produced by the public dashboard's curve and diagnostic generators.
CURVE = re.compile(
    r"dashboard/lightcurves/(?:v3_)?TIC_([1-9][0-9]*)"
    r"(?:_lightcurve|_events|_hz_pixel_[0-9]+|_focus_event_[0-9]+|_deep_(?:prf|controls))?"
    r"\.(?:png|svg)"
)
DETAIL = re.compile(r"dashboard/candidate-details/TIC_([1-9][0-9]*)\.json")


def request(url, *, token=None, body=None):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "kwarves-favorites"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = Request(url, data=json.dumps(body).encode() if body is not None else None,
                  headers=headers, method="PUT" if body is not None else "GET")
    with urlopen(req, timeout=40) as response:
        return json.load(response)


def numeric(value):
    return value if type(value) in (float, int) and math.isfinite(value) else None


def status(value):
    # Export machine-readable codes only. No notes, report bodies or external vetting fields.
    if isinstance(value, str) and re.fullmatch(r"[A-Z][A-Z0-9_]{0,79}", value):
        if "GFOP" not in value and "EXOFOP" not in value:
            return value
    return None


def export(tiles, summary, paths, load_details):
    assignments = tiles["assignments"]
    if not isinstance(assignments, dict):
        raise ValueError("Invalid manual tile assignments")
    favorites = sorted({int(tic) for tic, tile in assignments.items()
                        if tile == "FAVORIT" and re.fullmatch(r"[1-9][0-9]*", tic)})
    candidates = {row["tic"]: row for row in summary["candidates"]}
    data_paths = {tic: {"detail": None, "curves": []} for tic in favorites}
    for path in paths:
        detail = DETAIL.fullmatch(path)
        curve = CURVE.fullmatch(path)
        match = detail or curve
        if not match or int(match[1]) not in data_paths:
            continue
        entry = data_paths[int(match[1])]
        if detail:
            entry["detail"] = path
        else:
            entry["curves"].append(path)

    def build(tic):
        files = data_paths[tic]
        detail_path = files["detail"]
        detail = load_details(detail_path) if detail_path else {}
        if detail and detail.get("tic") != tic:
            raise ValueError("Candidate detail TIC does not match the filename")
        candidate = {**detail, **candidates.get(tic, {})}
        assessment = candidate.get("candidateAssessment") or {}
        checks = {}
        for key in VALIDATIONS:
            result = (assessment.get("validations") or {}).get(key) or {}
            code = status(result.get("status"))
            if code:
                checks[key] = {"status": code, "points": numeric(result.get("points")),
                               "maximum": numeric(result.get("maximum"))}
        for key in CHECKS:
            code = status(candidate.get(key))
            if code:
                checks[key] = {"status": code}
        return {
            "tic": tic,
            "score": numeric(candidate.get("evidenceScore")),
            "hzStatus": status(candidate.get("hz")),
            "distanceLightYears": numeric(candidate.get("distance")),
            "periodDays": numeric(candidate.get("period")),
            "planetRadiusEarth": numeric(detail.get("radius", candidate.get("radius"))),
            "checks": checks,
            "dashboardUrl": f"{PAGES}?tic={tic}",
            "candidateDetailsUrl": PAGES + detail_path.removeprefix("dashboard/") if detail_path else None,
            "lightcurveUrls": [PAGES + path.removeprefix("dashboard/") for path in sorted(files["curves"])],
        }

    with ThreadPoolExecutor(max_workers=6) as pool:
        return {"schema": 1, "favorites": list(pool.map(build, favorites))}


def from_dashboard():
    ref = request(f"{API}/repos/{SOURCE}/git/ref/heads/dashboard-data")["object"]["sha"]
    tree = request(f"{API}/repos/{SOURCE}/git/trees/{ref}?recursive=1")
    if tree["truncated"]:
        raise RuntimeError("The dashboard data tree is incomplete")
    paths = (item["path"] for item in tree["tree"] if item["type"] == "blob")
    tiles = json.loads((ROOT / "data/manual-tiles.json").read_text(encoding="utf-8"))
    summary = json.loads((ROOT / "candidates-summary.json").read_text(encoding="utf-8"))
    return export(tiles, summary, paths, lambda path: request(f"{RAW}/{ref}/{path}"))


def publish(content, repo, token):
    if not re.fullmatch(r"[A-Za-z0-9-]+/[A-Za-z0-9_.-]+", repo) or repo.lower() == SOURCE.lower():
        raise ValueError("Configure a separate private favorites repository")
    url = f"{API}/repos/{repo}"
    metadata = request(url, token=token)
    if metadata.get("private") is not True or metadata.get("visibility") != "private":
        raise RuntimeError("The favorites destination must be private")
    branch = metadata["default_branch"]
    file_url = f"{url}/contents/favorites.json"
    try:
        current = request(f"{file_url}?ref={quote(branch, safe='')}", token=token)
    except HTTPError as error:
        if error.code != 404:
            raise
        current = None
    if current and base64.b64decode(current["content"]) == content:
        print("Favorites are up to date.")
        return
    body = {"message": "Synchronize Kwarves favorites", "branch": branch,
            "content": base64.b64encode(content).decode("ascii")}
    if current:
        body["sha"] = current["sha"]
    request(file_url, token=token, body=body)
    print("Favorites synchronized.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, help="Write a local snapshot without publishing")
    args = parser.parse_args()
    if args.output is None:
        repo = os.environ.get("FAVORITES_REPO", "")
        token = os.environ.get("FAVORITES_TOKEN", "")
        if not repo or not token:
            parser.error("Configure FAVORITES_REPO and FAVORITES_TOKEN first.")
    content = (json.dumps(from_dashboard(), indent=2, allow_nan=False) + "\n").encode()
    if args.output is not None:
        args.output.write_bytes(content)
    else:
        publish(content, repo, token)


if __name__ == "__main__":
    main()

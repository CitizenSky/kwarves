#!/usr/bin/env python3
"""Match every survey star that hosts a TESS Object of Interest (ExoFOP TOI list) with our own signal (read only).

  python toi_crossmatch.py TOI_CSV [--apply]

Our catalogue match (NASA Exoplanet Archive) names a TOI only when our period agrees with it, so most TOI hosts were
shown as "known system, local signal not assigned" (2026-12-21: 11 of 102 named). Per star:
  SAME        our period equals the TOI period or a simple multiple / fraction (k = 1..5, 1 %) and our reference time
              lies within 6 h of a TOI transit;
  SAME_SINGLE the TOI is a single transit without period and our reference time is a whole number of our periods
              (within 6 h) away from it;
  ANCHORED    our reference time lies within 3 h of a transit of a TOI with another period: our event is the TOI's
              transit and our period is wrong (TOI-2083, TOI-4503);
  OTHER       our signal is not the TOI.
Action: our signal is the TOI (SAME, SAME_SINGLE, ANCHORED) and the TOI is confirmed (CP/KP) -> reference "known
planet"; a TOI candidate (PC/APC) -> reference "TOI candidate"; rejected by the TESS team (FP/FA) -> false-positive
archive; OTHER -> stays a new signal with a TOI note. Stars already archived keep their place.
Writes special/catalogue/toi_crossmatch.json and dashboard/data/toi-crossmatch.json; --apply adds the reference
entries (dashboard/data/reference-candidates.json) and the false-positive verdicts (main/data/manual_verdicts.json).
"""
import argparse, csv, json, os, sys
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SUMMARY = os.path.join(REPO, "dashboard/candidates-summary.json")
DETAILS = os.path.join(REPO, "dashboard/candidate-details")
OUT = os.path.join(REPO, "special/catalogue/toi_crossmatch.json")
PUBLISH = os.path.join(REPO, "dashboard/data/toi-crossmatch.json")
REFS = os.path.join(REPO, "dashboard/data/reference-candidates.json")
VERDICTS = os.path.join(REPO, "main/data/manual_verdicts.json")
CONFIRMED, CANDIDATE, REJECTED = {"CP", "KP"}, {"PC", "APC"}, {"FP", "FA"}


def num(v):
    try:
        return float(v)
    except (TypeError, ValueError):
        return 0.0


def phase_offset_h(t, epoch, period):
    n = round((t - epoch) / period)
    return abs(t - (epoch + n * period)) * 24


def relation(our_p, our_t0, toi):
    """Relation of our signal to one TOI: (kind, detail)."""
    pt, et = toi["period"], toi["epoch"]
    if not our_t0 or et <= 0:
        return "OTHER", None
    if pt > 0 and our_p > 0:
        for k in range(1, 6):
            if abs(our_p / (pt * k) - 1) < 0.01 or abs(our_p * k / pt - 1) < 0.01:
                off = phase_offset_h(our_t0, et, pt)
                if off < 6:
                    return "SAME", ("gleiche Periode" if k == 1 else f"Faktor {k}" if our_p > pt else f"1/{k}") + f", {off:.1f} h"
    if pt <= 0 and our_p > 0:
        off = phase_offset_h(et, our_t0, our_p)
        if off < 6:
            return "SAME_SINGLE", f"Einzeltransit des TOI auf unserer Ephemeride, {off:.1f} h"
    if pt > 0:
        off = phase_offset_h(our_t0, et, pt)
        if off < 3:
            return "ANCHORED", f"unser Referenztransit ist ein TOI-Transit ({off:.1f} h), unsere Periode stimmt nicht"
    return "OTHER", None


DEEP = os.path.join(REPO, "special/deep_validation")


def own_transits(tic):
    """Transits our own deep check measured (special/deep_validation/TIC_<tic>/report.json from deep_check.py):
    (dips, epochs with data but no dip); (None, None) without a deep check. The pipeline's transit count counts
    predicted transit times with data, not measured dips, so it cannot show whether our period is established."""
    try:
        rep = json.load(open(os.path.join(DEEP, f"TIC_{tic}", "report.json")))
    except (FileNotFoundError, ValueError):
        return None, None
    n = lambda x: len(x) if isinstance(x, (list, dict)) else int(x or 0)
    return n(rep.get("epochs_with_dip")), n(rep.get("epochs_without_dip"))


def add_own_transits(rows):
    for r in rows:
        r["ownDips"], r["epochsWithoutDip"] = own_transits(r["tic"]) if r["relation"] == "SAME_SINGLE" else (None, None)


PUBLISH_KEYS = ("toi", "disposition", "toiPeriod", "relation", "detail", "action", "allTois", "ownDips", "epochsWithoutDip")


def refresh_own_transits():
    """Fill ownDips / epochsWithoutDip into the existing outputs without a new ExoFOP list."""
    out = json.load(open(OUT))
    add_own_transits(out["stars"])
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    json.dump({str(r["tic"]): {k: r.get(k) for k in PUBLISH_KEYS} for r in out["stars"]}, open(PUBLISH, "w"), indent=1, ensure_ascii=False)
    print("own transits refreshed")


def main():
    if sys.argv[1:] == ["--refresh-own-transits"]:
        return refresh_own_transits()
    ap = argparse.ArgumentParser(); ap.add_argument("toi_csv"); ap.add_argument("--apply", action="store_true"); a = ap.parse_args()
    tois = {}
    for r in csv.DictReader(open(a.toi_csv)):
        disp = r.get("TFOPWG Disposition") or r.get("TESS Disposition") or "?"
        tois.setdefault(int(r["TIC ID"]), []).append(dict(toi=r["TOI"], disposition=disp, period=num(r.get("Period (days)")),
            epoch=num(r.get("Epoch (BJD)")) - 2457000 if num(r.get("Epoch (BJD)")) else 0.0, depth_ppm=num(r.get("Depth (ppm)")),
            radius_earth=num(r.get("Planet Radius (R_Earth)")), comments=(r.get("Comments") or "")[:200]))
    summary = {c["tic"]: c for c in json.load(open(SUMMARY))["candidates"]}
    rows = []
    for tic, c in summary.items():
        if tic not in tois:
            continue
        try:
            d = json.load(open(os.path.join(DETAILS, f"TIC_{tic}.json")))
        except FileNotFoundError:
            d = {}
        t0 = (((d.get("analysisIntegration") or {}).get("sources") or {}).get("native_v3") or {}).get("metrics", {}).get("search", {}).get("epoch")
        our_p = num(c.get("signalPeriodDays") or c.get("period"))
        order = {"SAME": 0, "SAME_SINGLE": 1, "ANCHORED": 2, "OTHER": 3}
        best = None
        for t in tois[tic]:
            kind, detail = relation(our_p, t0, t)
            if best is None or order[kind] < order[best[0]]:
                best = (kind, detail, t)
        kind, detail, t = best
        status = c.get("investigationStatus")
        disp = t["disposition"]
        if status == "COMPLETED_CONFIRMED": action = "BEREITS_BESTAETIGT"
        elif status == "COMPLETED_FALSE_POSITIVE": action = "BEREITS_ARCHIVIERT"
        elif kind == "OTHER": action = "NEUES_SIGNAL"
        elif disp in CONFIRMED: action = "REFERENZ_PLANET"
        elif disp in REJECTED: action = "FP_ARCHIV"
        else: action = "REFERENZ_KANDIDAT"
        rows.append(dict(tic=tic, toi=t["toi"], disposition=disp, toiPeriod=round(t["period"], 5), relation=kind, detail=detail,
                         action=action, ourPeriod=round(our_p, 5), ourT0=t0, hz=c.get("hz"), status=status,
                         allTois=[f"TOI-{x['toi']} ({x['disposition']})" for x in tois[tic]]))
    add_own_transits(rows)
    counts = {}
    for r in rows: counts[r["action"]] = counts.get(r["action"], 0) + 1
    out = dict(generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"), source="ExoFOP TOI list; special/catalogue/toi_crossmatch.py",
               note="Zuordnung unseres Signals zum TOI desselben Sterns nach Periode und Transitzeit. Kein eigener Nachweis; TOI-Einstufung laut TESS-Team (TFOPWG).",
               counts=counts, stars=sorted(rows, key=lambda r: (r["action"], r["tic"])))
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    json.dump({str(r["tic"]): {k: r.get(k) for k in PUBLISH_KEYS} for r in rows},
              open(PUBLISH, "w"), indent=1, ensure_ascii=False)
    print("counts", counts)
    if a.apply:
        apply(rows)


def apply(rows):
    refs = json.load(open(REFS))
    have = {c["tic"] for c in refs["candidates"]}
    added = 0
    for r in rows:
        if r["action"] not in ("REFERENZ_PLANET", "REFERENZ_KANDIDAT") or r["tic"] in have:
            continue
        planet = r["action"] == "REFERENZ_PLANET"
        why = {"SAME": "gleiches Signal", "SAME_SINGLE": "gleiches Signal (Einzeltransit des TOI)", "ANCHORED": "unser Ereignis ist ein Transit dieses TOI, unsere Periode stimmt nicht"}[r["relation"]]
        why_en = {"SAME": "same signal", "SAME_SINGLE": "same signal (single transit of the TOI)", "ANCHORED": "our event is a transit of this TOI, our period is wrong"}[r["relation"]]
        why_fr = {"SAME": "même signal", "SAME_SINGLE": "même signal (transit unique du TOI)", "ANCHORED": "notre événement est un transit de ce TOI, notre période est fausse"}[r["relation"]]
        refs["candidates"].append(dict(
            tic=r["tic"], name=f"TOI-{r['toi']}", disposition=r["disposition"],
            periodDays=r["toiPeriod"] if r["toiPeriod"] > 0 else r["ourPeriod"],
            status=(["Bekannter Planet (TESS: " + r["disposition"] + ")", "Known planet (TESS: " + r["disposition"] + ")", "Planète connue (TESS : " + r["disposition"] + ")"] if planet
                    else ["TOI-Kandidat, nicht bestätigt", "TOI candidate, not confirmed", "Candidat TOI, non confirmé"]),
            reason=[f"Automatisch zugeordnet: {why} ({r['detail']}). Kein neues Signal.",
                    f"Assigned automatically: {why_en} ({r['detail']}). Not a new signal.",
                    f"Attribué automatiquement : {why_fr} ({r['detail']}). Pas un nouveau signal."],
            link=f"https://exofop.ipac.caltech.edu/tess/target.php?id={r['tic']}", report="special/catalogue/toi_crossmatch.json",
            addedAt=datetime.now(timezone.utc).date().isoformat(), source="toi_crossmatch"))
        added += 1
    refs["updatedAt"] = datetime.now(timezone.utc).date().isoformat()
    json.dump(refs, open(REFS, "w"), indent=1, ensure_ascii=False); open(REFS, "a").write("\n")
    raw = open(VERDICTS).read(); v = json.loads(raw)
    known = {(x["tic"], round(x["periodDays"], 3)) for x in v["verdicts"]}
    fp = 0
    for r in rows:
        if r["action"] != "FP_ARCHIV" or (r["tic"], round(r["ourPeriod"], 3)) in known:
            continue
        v["verdicts"].append(dict(tic=r["tic"], periodDays=r["ourPeriod"], verdict="FALSE_POSITIVE", cause="TOI_FALSE_POSITIVE",
            decidedAt=datetime.now(timezone.utc).date().isoformat(), decidedBy="TESS-Team (TOI-Einstufung)",
            textDe=f"Einstufung übernommen, nicht selbst geprüft: kein Planet. Unser Signal ist TOI-{r['toi']}, den das TESS-Team als Fehlalarm einstuft ({r['disposition']}).",
            textEn=f"Classification taken over, not checked by us: not a planet. Our signal is TOI-{r['toi']}, which the TESS team classifies as a false alarm ({r['disposition']}).",
            textFr=f"Classification reprise, non vérifiée par nous : pas une planète. Notre signal est TOI-{r['toi']}, que l’équipe TESS classe comme fausse alerte ({r['disposition']}).",
            evidence=dict(source="special/catalogue/toi_crossmatch.json", toi=r["toi"], disposition=r["disposition"], relation=r["relation"], detail=r["detail"])))
        fp += 1
    open(VERDICTS, "w").write(json.dumps(v, indent=1, ensure_ascii=False) + ("\n" if raw.endswith("\n") else ""))
    print(f"applied: {added} reference entries, {fp} false-positive verdicts")


if __name__ == "__main__":
    main()

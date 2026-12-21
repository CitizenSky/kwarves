#!/usr/bin/env python3
"""Automatic pre-vetting of all active HZ candidates with deep_check.py (read only, experimental).

  python batch_vet.py OUTROOT [--workers N] [--tics TIC,TIC,...] [--limit N] [--publish]

For every active HZ candidate of dashboard/candidates-summary.json (KONSERVATIVE_HZ / OPT_HZ_INNEN, not archived)
deep_check.py runs into OUTROOT/TIC_<tic>/ (skipped when a report.json already exists, so the run can resume).
The rules below turn each report into warning flags. They were derived from the manual deep checks of
2026-12-18..20 (special/deep_validation/TIC_*/BERICHT.md). A flag is a reason to look, not a verdict: missing or
unmeasurable data never raise a flag. OUTROOT/summary.json holds the result; --publish copies a compact version to
dashboard/data/hz-deep-search/batch-vetting.json for the admin view. Database, matrix, score and
dashboard/candidates-summary.json are not changed.
"""
import argparse, glob, json, math, os, subprocess, sys, time, urllib.parse, urllib.request
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DEEP_CHECK = os.path.join(REPO, "special/deep_validation/deep_check.py")
SUMMARY = os.path.join(REPO, "dashboard/candidates-summary.json")
DETAILS = os.path.join(REPO, "dashboard/candidate-details")
PUBLISH = os.path.join(REPO, "dashboard/data/hz-deep-search/batch-vetting.json")
LC_ROOT = "/Users/koni/astro_projects/tess_fits"
LC_CACHE = "/Volumes/Astro/lightkurve/cache/mastDownload"
HZ = {"KONSERVATIVE_HZ", "OPT_HZ_INNEN"}
R_EARTH_PER_SUN = 109.1

# Flag thresholds (documented in the admin view and in ARBEITSPROTOKOLL.md)
HARD = {
    "SAP_DEFICIT": "SAP-Tiefe ≥ 3σ und unter der Hälfte des Werts, der nach Fremdlicht (CROWDSAP) zu erwarten ist",
    "CONTAMINATION": "TIC-Kontamination > 1 oder unverdünnte Tiefe ergibt Rp > 2 Jupiterradien",
    "MISSING_DIP": "Epoche mit Daten, nicht an einer Lücke, ≥ 5σ flacher als die mittlere Tiefe",
    "TIMING": "O−C > 4σ bei mindestens einem Ereignis",
    "COMMON_MODE": "> 30 % der anderen Sterne auf demselben CCD mit Einbruch (SNR ≥ 3, mindestens 10 Sterne)",
    "CENTROID": "Centroid > 10σ bei mindestens zwei Ereignissen",
    "TOI_TRANSIT": "Ein Ereignis fällt auf einen Transit eines bekannten TOI desselben Sterns mit anderer Periode (ExoFOP)",
}
SOFT = {
    "GAPS": "mindestens zwei Ereignisse und die Hälfte aller Ereignisse an Lücken oder Momentum-Dumps",
    "DURATION": "T14 > 1,5 × der maximalen Dauer bei zentralem Transit",
    "DEPTH": "Tiefen uneinheitlich (χ²/Freiheitsgrad > 6)",
    "ODD_EVEN": "gerade/ungerade > 3σ",
    "ROTATION": "starke Rotation (Lomb-Scargle-Leistung ≥ 0,3)",
    "FEW_EVENTS": "weniger als zwei Ereignisse mit Einbruch",
    "FEW_RELIABLE": "weniger als zwei zuverlässige Ereignisse (nicht näher als 1 d am Sektorrand, nicht an Lücken oder Momentum-Dumps)",
    "SAP_EVENT": "ein einzelnes Ereignis im SAP ≥ 3σ und unter der Hälfte der erwarteten Tiefe",
    "DURATION_SPREAD": "die Dauern der zuverlässigen Ereignisse unterscheiden sich um mehr als den Faktor 1,8",
}


def active_hz(summary):
    for c in summary["candidates"]:
        st = c.get("investigationStatus")
        if st == "COMPLETED_FALSE_POSITIVE": continue
        if st == "COMPLETED_CONFIRMED" and c.get("catalogueStatus") == "CONFIRMED_PLANET": continue
        if str(c.get("hz", "")).upper() in HZ: yield c


def params(c):
    """Period, T0, duration (d), stellar radius and mass from the candidate and its detail file; None if missing."""
    path = os.path.join(DETAILS, f"TIC_{c['tic']}.json")
    if not os.path.exists(path): return None, "NO_DETAILS"
    d = json.load(open(path))
    search = (((d.get("analysisIntegration") or {}).get("sources") or {}).get("native_v3") or {}).get("metrics", {}).get("search") or {}
    P = c.get("signalPeriodDays") or c.get("period"); T0 = search.get("epoch"); dur = search.get("duration")
    R = d.get("starRadius"); M = (d.get("hzAssessment") or {}).get("massSun") or (c.get("rvFeasibility") or {}).get("stellarMassSun")
    if not all(isinstance(v, (int, float)) and v > 0 for v in (P, T0, dur, R)): return None, "MISSING_EPHEMERIS_OR_RADIUS"
    if not (isinstance(M, (int, float)) and M > 0): M = R        # main-sequence K dwarf fallback, M ≈ R in solar units
    return dict(P=float(P), T0=float(T0), dur=float(dur), R=float(R), M=float(M)), None


def tic_contamination(tics, cache):
    """TIC contratio from MAST in batches (cached in OUTROOT)."""
    have = json.load(open(cache)) if os.path.exists(cache) else {}
    todo = [t for t in tics if str(t) not in have]
    for i in range(0, len(todo), 400):
        chunk = todo[i:i + 400]
        req = {"service": "Mast.Catalogs.Filtered.Tic", "format": "json", "params": {
            "columns": "ID,contratio", "filters": [{"paramName": "ID", "values": [str(t) for t in chunk]}]}}
        data = urllib.parse.urlencode({"request": json.dumps(req)}).encode()
        for attempt in range(4):
            try:
                with urllib.request.urlopen("https://mast.stsci.edu/api/v0/invoke", data, timeout=300) as r:
                    rows = json.load(r).get("data", [])
                break
            except Exception as e:
                if attempt == 3: print("MAST contratio failed:", e, file=sys.stderr); rows = []
                time.sleep(5 * (attempt + 1))
        for row in rows: have[str(row["ID"])] = row.get("contratio")
        for t in chunk: have.setdefault(str(t), None)
        json.dump(have, open(cache, "w"))
    return have


def known_tois(cache):
    """ExoFOP TOI list (cached): TIC -> [(TOI, period d, epoch BTJD, duration h)]; transits of a known TOI with another
    period explain an event without a new planet (TOI-2083.01 and TOI-4503.01, 2026-12-20)."""
    import csv
    if not os.path.exists(cache):
        url = "https://exofop.ipac.caltech.edu/tess/download_toi.php?sort=toi&output=csv"
        with urllib.request.urlopen(url, timeout=300) as r:
            open(cache, "wb").write(r.read())
    out = {}
    for row in csv.DictReader(open(cache)):
        try:
            per, ep = float(row.get("Period (days)") or 0), float(row.get("Epoch (BJD)") or 0) - 2457000.0
            dur = float(row.get("Duration (hours)") or 0)
            out.setdefault(int(row["TIC ID"]), []).append((row["TOI"], per, ep, dur))
        except (ValueError, KeyError):
            continue
    return out


def toi_transit(events, our_period, tois):
    """First dip event that lies on a transit of a known TOI whose period is not a simple multiple or fraction of ours."""
    for toi, per, ep, dur in tois or []:
        if per <= 0 or ep <= 0:
            continue
        related = any(abs(our_period / (per * k) - 1) < 0.02 or abs(our_period * k / per - 1) < 0.02 for k in range(1, 6))
        if related:
            continue
        for e in events:
            n = round((e["tc"] - ep) / per)
            off_h = abs(e["tc"] - (ep + n * per)) * 24
            if off_h < max(1.5, 0.5 * dur):
                return dict(toi=toi, period=round(per, 4), offset_h=round(off_h, 2), sector=e["sector"])
    return None


CROWD_CACHE = {}


def crowdsap(tic):
    """CROWDSAP per sector from the light-curve headers; cached in OUTROOT/crowdsap.json (reading thousands of
    headers took most of a rerun)."""
    if str(tic) in CROWD_CACHE:
        return {int(k): v for k, v in CROWD_CACHE[str(tic)].items()}
    out = {}
    from astropy.io import fits
    paths = glob.glob(f"{LC_ROOT}/**/*{int(tic):016d}*.fits", recursive=True) + glob.glob(f"{LC_CACHE}/*/*{int(tic):016d}*/*{int(tic):016d}*_lc.fits")
    for f in paths:
        if "_tp.fits" in f: continue
        try:
            with fits.open(f, memmap=False) as h:
                out[int(h[0].header.get("SECTOR"))] = h[1].header.get("CROWDSAP")
        except Exception:
            pass
    CROWD_CACHE[str(tic)] = out
    return out


def run_one(tic, p, outroot):
    out = os.path.join(outroot, f"TIC_{tic}")
    rep = os.path.join(out, "report.json")
    if os.path.exists(rep): return tic, "cached"
    os.makedirs(out, exist_ok=True)
    cmd = [sys.executable, DEEP_CHECK, str(tic), str(p["P"]), str(p["T0"]), str(p["dur"]), str(p["R"]), str(p["M"]), out]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
        if r.returncode != 0 or not os.path.exists(rep):
            open(os.path.join(out, "error.txt"), "w").write((r.stderr or "")[-4000:])
            return tic, "error"
    except subprocess.TimeoutExpired:
        open(os.path.join(out, "error.txt"), "w").write("timeout after 1800 s")
        return tic, "timeout"
    return tic, "ok"


def wmean(vals):
    vals = [(v, e) for v, e in vals if v is not None and e and math.isfinite(v) and math.isfinite(e) and e > 0]
    if not vals: return None, None
    w = [1 / e ** 2 for _, e in vals]
    return sum(v * wi for (v, _), wi in zip(vals, w)) / sum(w), 1 / math.sqrt(sum(w))


def flags_for(rep, crowd, contratio, tois=None, period=None):
    fl, notes = [], {}
    ev = {e["epoch"]: e for e in rep.get("events", [])}
    dip = [ev[k] for k in rep.get("epochs_with_dip", []) if k in ev]
    if len(dip) < 2: fl.append("FEW_EVENTS")
    pdc = "PDCSAP_FLUX" in (rep.get("flux") or [])
    # SAP deficit: expected SAP depth = corrected depth x CROWDSAP for PDCSAP, = depth for QLP-type fluxes
    exp, sap = [], []
    for e in dip:
        c = crowd.get(e["sector"]) if pdc else 1.0
        if c is None or e.get("sap_depth_ppm") is None: continue
        exp.append((e["box_depth_ppm"] * c, e["box_err_ppm"] * c)); sap.append((e["sap_depth_ppm"], e.get("sap_err_ppm")))
    E, eE = wmean(exp); S, eS = wmean(sap)
    # a single artefact event hides in the mean: check every event on its own (TIC 610481, 233055406)
    worst = None
    for (ex, eex), (sp, esp) in zip(exp, sap):
        if esp and eex and ex > 0:
            z = (ex - sp) / math.hypot(eex, esp)
            if z >= 3 and sp < 0.5 * ex and (worst is None or z > worst): worst = z
    if worst is not None:
        fl.append("SAP_EVENT"); notes["sap_event_sigma"] = round(worst, 1)
    if E is not None and S is not None:
        z = (E - S) / math.hypot(eE, eS); notes["sap_expected_ppm"] = round(E); notes["sap_measured_ppm"] = round(S); notes["sap_deficit_sigma"] = round(z, 1)
        if z >= 3 and S < 0.5 * E: fl.append("SAP_DEFICIT")
    # contamination / undiluted size
    fold = rep.get("fold") or {}
    rp = fold.get("rp_earth")
    if contratio is not None:
        notes["tic_contratio"] = round(contratio, 3)
        undil = rp * math.sqrt(1 + contratio) if (rp and not pdc) else rp
        if undil: notes["rp_undiluted_earth"] = round(undil, 1)
        if contratio > 1 or (undil and undil > 22.4): fl.append("CONTAMINATION")
    # missing dips at epochs with data that are not at a gap
    comb = rep.get("all_epochs_combined") or {}
    D = (fold.get("depth") or comb.get("depth") or 0) * 1e6
    miss = []
    for m in rep.get("epochs_without_dip", []):
        e = ev.get(m["epoch"])
        if e is None or e.get("near_gap") or not m.get("err_ppm"): continue
        if (D - m["depth_ppm"]) / m["err_ppm"] >= 5: miss.append(m["epoch"])
    if miss: fl.append("MISSING_DIP"); notes["missing_dip_epochs"] = miss
    oc = [abs(o.get("sigma") or 0) for o in rep.get("oc", [])]
    if oc and max(oc) > 4: fl.append("TIMING"); notes["oc_sigma_max"] = round(max(oc), 1)
    cm = [c for c in rep.get("common_mode", []) if (c.get("n_other") or 0) >= 10 and c.get("frac_other_snr_ge3") is not None]
    if any(c["frac_other_snr_ge3"] > 0.3 for c in cm):
        fl.append("COMMON_MODE"); notes["common_mode_max"] = max(c["frac_other_snr_ge3"] for c in cm)
    cen = [max(abs(e.get("x_sigma") or 0), abs(e.get("y_sigma") or 0)) for e in dip]
    if sum(c > 10 for c in cen) >= 2: fl.append("CENTROID")
    if cen: notes["centroid_sigma_max"] = round(max(cen), 1)
    # events at a sector edge, a gap or a momentum dump are unreliable (TIC 610481, 233055406); counting them once here
    # instead of as edge, gap and duration problems keeps a real signal with one edge event clean (TOI-2298.01)
    reliable = [e for e in dip if not (e.get("near_gap") or (e.get("dumps_within_0p5d") or 0) > 0
                                       or (e.get("sector_edge_d") is not None and e["sector_edge_d"] < 1.0))]
    if len(dip) >= 2 and len(reliable) < 2:
        fl.append("FEW_RELIABLE"); notes["reliable_events"] = f"{len(reliable)}/{len(dip)}"
    t14s = [e["t14"] for e in reliable if e.get("t14") and (e.get("box_snr") or 0) >= 3]
    if len(t14s) >= 2 and max(t14s) / min(t14s) > 1.8:
        fl.append("DURATION_SPREAD"); notes["t14_event_h"] = [round(x * 24, 1) for x in t14s]
    gaps = sum(bool(e.get("near_gap")) or (e.get("dumps_within_0p5d") or 0) > 0 for e in dip)
    if dip and gaps >= 2 and gaps >= len(dip) / 2: fl.append("GAPS")
    notes["gap_events"] = f"{gaps}/{len(dip)}"
    t14, tmax = fold.get("t14"), fold.get("t14_max_central_h")
    if t14 and tmax:
        notes["t14_h"] = round(t14 * 24, 1); notes["t14_max_h"] = round(tmax, 1)
        if t14 * 24 > 1.5 * tmax: fl.append("DURATION")
    if fold.get("per_event_chi2") is not None and fold.get("dof"):
        r = fold["per_event_chi2"] / fold["dof"]; notes["depth_chi2_dof"] = round(r, 1)
        if r > 6: fl.append("DEPTH")
    oe = (rep.get("odd_even") or {}).get("sigma")
    if oe is not None and oe > 3: fl.append("ODD_EVEN")
    rot = rep.get("rotation_sap_masked") or []
    if rot and rot[0].get("power", 0) >= 0.3: fl.append("ROTATION"); notes["rotation_period_d"] = round(rot[0]["period"], 2)
    hit = toi_transit(dip, period or 0, tois) if period else None
    if hit:
        fl.append("TOI_TRANSIT"); notes["toi_transit"] = hit
    hard = [f for f in fl if f in HARD]; soft = [f for f in fl if f in SOFT]
    status = "SAUBER" if not fl else "PRUEFEN" if (not hard and len(soft) == 1) else "AUFFAELLIG"
    return dict(flags=fl, hard=len(hard), soft=len(soft), status=status, depth_ppm=round(D) if D else None,
                rp_earth=round(rp, 2) if rp else None, n_dip=len(dip), notes=notes)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("outroot"); ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--tics", default=""); ap.add_argument("--limit", type=int, default=0); ap.add_argument("--publish", action="store_true")
    a = ap.parse_args(); os.makedirs(a.outroot, exist_ok=True)
    summary = json.load(open(SUMMARY))
    by_tic = {str(c["tic"]): c for c in summary["candidates"]}
    if a.tics:
        cands = [by_tic[t] for t in a.tics.split(",") if t in by_tic]
    else:
        cands = sorted(active_hz(summary), key=lambda c: -(c.get("evidenceScore") or 0))
    if a.limit: cands = cands[:a.limit]
    # the hand-checked cases (training and test data) are always evaluated, also once archived
    cases = os.path.join(REPO, "special/deep_validation/validation_cases.json")
    if not a.tics and os.path.exists(cases):
        have = {str(c["tic"]) for c in cands}
        cands += [by_tic[str(c["tic"])] for c in json.load(open(cases))["cases"] if str(c["tic"]) not in have and str(c["tic"]) in by_tic]
    jobs, rows = {}, {}
    for c in cands:
        p, why = params(c)
        base = dict(tic=c["tic"], evidence=c.get("evidenceScore"), hz=c.get("hz"), period=c.get("period"))
        if p is None: rows[c["tic"]] = dict(base, status="NICHT_PRUEFBAR", reason=why)
        else: jobs[c["tic"]] = p
    print(f"{len(cands)} candidates, {len(jobs)} runnable, workers {a.workers}", flush=True)
    done = 0
    with ProcessPoolExecutor(max_workers=a.workers) as ex:
        futs = [ex.submit(run_one, t, p, a.outroot) for t, p in jobs.items()]
        for f in as_completed(futs):
            tic, st = f.result(); done += 1
            if st != "cached" or done % 50 == 0: print(f"[{done}/{len(jobs)}] TIC {tic}: {st}", flush=True)
    contr = tic_contamination(list(jobs), os.path.join(a.outroot, "tic_contratio.json"))
    tois = known_tois(os.path.join(a.outroot, "exofop_toi.csv"))
    crowd_path = os.path.join(a.outroot, "crowdsap.json")
    if os.path.exists(crowd_path): CROWD_CACHE.update(json.load(open(crowd_path)))
    for c in cands:
        t = c["tic"]
        if t in rows: continue
        rep_path = os.path.join(a.outroot, f"TIC_{t}", "report.json")
        base = dict(tic=t, evidence=c.get("evidenceScore"), hz=c.get("hz"), period=c.get("period"))
        if not os.path.exists(rep_path):
            err = os.path.join(a.outroot, f"TIC_{t}", "error.txt")
            rows[t] = dict(base, status="NICHT_PRUEFBAR", reason=(open(err).read().strip().splitlines() or ["deep_check failed"])[-1][:200] if os.path.exists(err) else "no report")
            continue
        rep = json.load(open(rep_path))
        rows[t] = dict(base, **flags_for(rep, crowdsap(t), contr.get(str(t)), tois.get(int(t)), jobs[t]["P"]))
    out = dict(generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"), source="special/deep_validation/batch_vet.py",
               note="Experimentell. Warnzeichen sind Prüfhinweise, keine Urteile; fehlende Daten erzeugen kein Warnzeichen.",
               rules=dict(hard=HARD, soft=SOFT), candidates=sorted(rows.values(), key=lambda r: -(r.get("evidence") or 0)))
    json.dump(out, open(os.path.join(a.outroot, "summary.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(CROWD_CACHE, open(crowd_path, "w"))
    counts = {}
    for r in rows.values(): counts[r["status"]] = counts.get(r["status"], 0) + 1
    print("status counts:", counts)
    if a.publish:
        os.makedirs(os.path.dirname(PUBLISH), exist_ok=True)
        json.dump(out, open(PUBLISH, "w"), indent=1, ensure_ascii=False); print("published", PUBLISH)


if __name__ == "__main__":
    main()

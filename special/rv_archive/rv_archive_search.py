#!/usr/bin/env python3
"""Search public archive radial velocities (DACE: HARPS, HARPS-N, ESPRESSO, CORALIE, ...) of the brighter
survey K dwarfs for signals and companions, and derive what the RVs exclude in the habitable zone. Read only.

  python rv_archive_search.py OUTROOT [--tmag-max 10] [--tics TIC,...] [--publish]

Needs dace-query (public mode, no account). Per star: cone search (special/harpsn/dace_rv_crossmatch.py), the
public RV time series (cached in OUTROOT/series/), then
  - per-series zero points (instrument, HARPS fibre upgrade, published data sets are never mixed),
    5-sigma clipping, a stellar jitter term from the excess scatter;
  - a linear and quadratic trend (long-period companion);
  - a generalised Lomb-Scargle periodogram of the residuals, best peak and best peak inside the star's
    optimistic HZ (period range from hzAssessment), false-alarm probability (Baluev);
  - HZ detection limit: the semi-amplitude K that would be found at 1 % FAP for at least half of the phases,
    by injection at ten periods across the HZ, converted to a minimum mass M sin i.
An RV peak is a hint, not a planet: stellar activity and rotation produce peaks too, and the archive data were
taken for other programmes. Missing RVs are no evidence against a planet. Database, matrix and score unchanged.
"""
import argparse, json, math, os, sys, time
from datetime import datetime, timezone

import numpy as np
from astropy.timeseries import LombScargle

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(REPO, "special", "harpsn"))
from dace_rv_crossmatch import cone_filters, nearby_targets, series_key, _finite, IDENTITY_ARCSEC  # noqa: E402

SUMMARY = os.path.join(REPO, "dashboard/candidates-summary.json")
DETAILS = os.path.join(REPO, "dashboard/candidate-details")
PUBLISH = os.path.join(REPO, "dashboard/data/hz-deep-search/rv-archive.json")
MIN_RV = 10
MAX_ERR_MS = 30.0
# precision spectrographs only; old km/s surveys (e.g. CORAVEL) would dominate a weighted fit with wrong units
PRECISE = ("HARPS", "HARPN", "ESPRESSO", "CORALIE", "HIRES", "APF", "PFS", "SOPHIE", "CARMENES", "EXPRES", "NEID")
ACTIVITY = ("ccf_fwhm", "ccf_bispan", "spectro_rhk")
NASA_TAP = "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"


def known_planets(cache_dir):
    """TIC id -> list of known planets (name, period) from the NASA Exoplanet Archive (cached)."""
    import csv, io, urllib.parse, urllib.request
    path = os.path.join(cache_dir, "nasa_pscomppars.csv")
    if not os.path.exists(path):
        q = "select pl_name,tic_id,pl_orbper,pl_bmassj,discoverymethod from pscomppars where tic_id is not null"
        url = NASA_TAP + "?" + urllib.parse.urlencode({"query": q, "format": "csv"})
        open(path, "w").write(urllib.request.urlopen(url, timeout=300).read().decode())
    out = {}
    for r in csv.DictReader(open(path)):
        try:
            tic = int(str(r["tic_id"]).replace("TIC", "").strip())
        except ValueError:
            continue
        out.setdefault(tic, []).append(dict(name=r["pl_name"], period=_finite(r["pl_orbper"]), method=r["discoverymethod"]))
    return out
FAP = 0.01
K_EARTH_1YR_SUN = 0.0895       # m/s for 1 Earth mass at 1 yr around 1 solar mass (edge-on, circular)


def fetch(tic, ra, dec, cache_dir, client):
    """Nearest DACE target within 10" and its public time series (dict of lists); cached."""
    path = os.path.join(cache_dir, f"TIC_{tic}.json")
    if os.path.exists(path):
        return json.load(open(path))
    rows = {}
    for filters in cone_filters(ra, dec):
        part = client.query_database(limit=20000, filters=filters, output_format="dict") or {}
        for key, values in part.items():
            rows.setdefault(key, []).extend(list(values))
    targets = nearby_targets(rows, ra, dec)
    close = [t for t in targets if t["separationArcsec"] <= IDENTITY_ARCSEC]
    rec = {"tic": tic, "targets": targets[:5], "target": None, "identity": None, "series": None, "error": None}
    if close:
        rec["target"] = close[0]["name"]
        rec["identity"] = "MATCHED" if len(close) == 1 else "MULTIPLE_TARGETS"
        try:
            s = client.get_timeseries(rec["target"], sorted_by_instrument=False, output_format="dict") or {}
            keep = ("rjd", "rv", "rv_err", "instrument_name", "program_code", "pub_bibcode", "drs_qc") + ACTIVITY
            rec["series"] = {k: [None if (isinstance(v, float) and not math.isfinite(v)) else (v.item() if hasattr(v, "item") else v)
                                 for v in s[k]] for k in keep if k in s}
        except Exception as e:
            rec["error"] = f"{type(e).__name__}: {str(e)[:160]}"
    json.dump(rec, open(path, "w"))
    return rec


def points(series):
    n = len(series.get("rv") or [])
    out = []
    for i in range(n):
        if series.get("drs_qc") is not None and series["drs_qc"][i] is False:
            continue
        if not str(series["instrument_name"][i]).upper().startswith(PRECISE):
            continue
        t, rv, e = _finite(series["rjd"][i]), _finite(series["rv"][i]), _finite((series.get("rv_err") or [None] * n)[i])
        if t is None or rv is None or e is None or e <= 0 or e > MAX_ERR_MS:
            continue
        act = tuple(_finite((series.get(k) or [None] * n)[i]) for k in ACTIVITY)
        out.append((t, rv, e, series_key(series, i), act))
    return dedupe(out)


def dedupe(pts, tol_days=0.002):
    """The same spectra are sometimes published twice (e.g. Keck/HIRES in Butler et al. 2017 and Rosenthal et al.
    2021) with different zero points. Keep each epoch of an instrument family once, from the larger series."""
    family = lambda key: key.split("|")[0].split("-")[0].rstrip("0123456789")
    sizes = {}
    for p in pts: sizes[p[3]] = sizes.get(p[3], 0) + 1
    kept, seen = [], {}
    for p in sorted(pts, key=lambda p: (-sizes[p[3]], p[3], p[0])):
        times = seen.setdefault(family(p[3]), [])
        if any(abs(p[0] - t) < tol_days for t in times) and not any(q[3] == p[3] and abs(q[0] - p[0]) < tol_days for q in kept[-3:]):
            continue
        times.append(p[0]); kept.append(p)
    return sorted(kept, key=lambda p: p[0])


def activity_at(t, acts, keys, periods):
    """Per activity indicator: GLS power at the given periods against its own 1 % FAP level (zero point per series)."""
    res = {}
    for j, name in enumerate(ACTIVITY):
        v = np.array([a[j] if a[j] is not None else np.nan for a in acts], float)
        ok = np.isfinite(v)
        if ok.sum() < MIN_RV:
            continue
        vv = v.copy()
        for k in set(np.array(keys)[ok]):
            m = ok & (np.array(keys) == k); vv[m] -= np.median(v[m])
        ls = LombScargle(t[ok], vv[ok])
        level = float(ls.false_alarm_level(FAP, minimum_frequency=1 / 5000, maximum_frequency=1 / 1.1))
        res[name] = {str(round(P, 1)): bool(ls.power(1 / P) > level) for P in periods}
    return res


def analyse(pts, hz, mass):
    if len(pts) < MIN_RV:
        return dict(status="ZU_WENIGE_RV", n=len(pts))
    t = np.array([p[0] for p in pts]); y = np.array([p[1] for p in pts]); e = np.array([p[2] for p in pts]); keys = [p[3] for p in pts]; acts = [p[4] for p in pts]
    groups = sorted(set(keys), key=lambda k: -keys.count(k))
    groups = [g for g in groups if keys.count(g) >= 3]
    m = np.array([k in groups for k in keys], bool); t, y, e = t[m], y[m], e[m]; keys = [k for k, ok in zip(keys, m) if ok]; acts = [a for a, ok in zip(acts, m) if ok]
    if len(t) < MIN_RV:
        return dict(status="ZU_WENIGE_RV", n=int(len(t)))
    G = np.array([[1.0 if k == g else 0.0 for g in groups] for k in keys])
    peak_to_peak = float(np.ptp(y - G @ np.linalg.lstsq(G, y, rcond=None)[0]))

    def fit(extra):
        A = np.hstack([G] + extra) if extra else G
        w = 1 / np.sqrt(e ** 2 + jit ** 2)
        c, *_ = np.linalg.lstsq(A * w[:, None], y * w, rcond=None)
        r = y - A @ c
        return r, float(np.sum((r * w) ** 2)), c

    jit = 0.0
    for _ in range(3):                              # clip and estimate jitter iteratively
        r, _, _ = fit([])
        mad = 1.4826 * np.median(np.abs(r - np.median(r)))
        keep = np.abs(r - np.median(r)) < 5 * max(mad, 1e-3)
        t, y, e, G = t[keep], y[keep], e[keep], G[keep]; keys = [k for k, ok in zip(keys, keep) if ok]; acts = [a for a, ok in zip(acts, keep) if ok]
        G = G[:, G.sum(axis=0) >= 3] if G.shape[1] > 1 else G
        r, _, _ = fit([])
        jit = float(math.sqrt(max(0.0, np.var(r) - np.mean(e ** 2))))
    n = len(t)
    if n < MIN_RV:
        return dict(status="ZU_WENIGE_RV", n=int(n))
    span = float(t.max() - t.min())
    tc = (t - t.mean()) / 365.25
    r0, c0, _ = fit([])
    r1, c1, cl = fit([tc[:, None]])
    r2, c2, cq = fit([tc[:, None], (tc ** 2)[:, None]])
    slope = float(cl[-1]); curv = float(cq[-1])
    trend = (c0 - c2) > 25 and abs(slope) * span / 365.25 > 10       # significant and > 10 m/s over the baseline
    resid = r2 if trend else r0
    dy = np.sqrt(e ** 2 + jit ** 2)
    fmin, fmax = 1 / max(2 * span, 50), 1 / 1.1
    ls = LombScargle(t, resid, dy)
    freq, power = ls.autopower(minimum_frequency=fmin, maximum_frequency=fmax, samples_per_peak=10)
    best = int(np.argmax(power)); best_p = 1 / freq[best]; best_fap = float(ls.false_alarm_probability(power[best], minimum_frequency=fmin, maximum_frequency=fmax))
    level = float(ls.false_alarm_level(FAP, minimum_frequency=fmin, maximum_frequency=fmax))
    lo, hi = hz
    inhz = (1 / freq >= lo) & (1 / freq <= hi)
    hz_best = None
    if inhz.any():
        j = np.where(inhz)[0][np.argmax(power[inhz])]
        hz_best = dict(period=round(float(1 / freq[j]), 2), power=round(float(power[j]), 3),
                       fap=float(ls.false_alarm_probability(power[j], minimum_frequency=fmin, maximum_frequency=fmax)))
    # detection limit in the HZ: smallest K found at 1 % FAP for at least half of 8 phases, at 10 periods
    rng = np.random.default_rng(1)
    limits = []
    if span >= 0.5 * lo and peak_to_peak <= 1000:
        for P in np.geomspace(lo, hi, 10):
            # a period that already stands out without injection gives no limit (any injection would "count")
            if LombScargle(t, resid, dy).power(1 / P) > 0.5 * level:
                continue
            ks = np.geomspace(0.3, 300, 40); found = None
            for K in ks:
                hits = 0
                for ph in np.linspace(0, 2 * np.pi, 8, endpoint=False):
                    yy = resid + K * np.sin(2 * np.pi * t / P + ph) + rng.normal(0, 0, len(t))
                    pw = LombScargle(t, yy, dy).power(1 / P)
                    hits += pw > level
                if hits >= 4:
                    found = K; break
            if found is not None:
                msini = found * (P / 365.25) ** (1 / 3) * mass ** (2 / 3) / K_EARTH_1YR_SUN
                limits.append((float(P), float(found), float(msini)))
    lim = dict(periods=[round(p, 1) for p, _, _ in limits], k_ms=[round(k, 2) for _, k, _ in limits],
               msini_earth=[round(m, 1) for _, _, m in limits]) if limits else None
    flags = []
    if peak_to_peak > 1000: flags.append("GROSSE_RV_VARIATION")
    if trend: flags.append("TREND")
    if best_fap < FAP: flags.append("SIGNAL")
    if hz_best and hz_best["fap"] < FAP:
        # yearly sampling aliases of the strongest peak (f ± k/yr), the year itself, or the strongest peak outside the HZ
        f_hz, f_b, yr = 1 / hz_best["period"], 1 / best_p, 1 / 365.25
        alias = (abs(hz_best["period"] - best_p) / best_p > 0.05
                 and any(abs(f_hz - abs(f_b + k * yr)) < 1 / span for k in (-2, -1, 1, 2)))
        alias = alias or abs(hz_best["period"] - 365.25) / 365.25 < 0.05 or abs(hz_best["period"] - 365.25 / 2) / 182.6 < 0.05
        if alias: flags.append("JAHRES_ALIAS")
        elif n < 30: flags.append("WENIGE_RV")
        else: flags.append("SIGNAL_IN_HZ")
    if abs(best_p - 1.0) < 0.05 or (best_p > 0.8 * span and best_fap < FAP): flags.append("ALIAS_ODER_BASISLINIE")
    act = None
    if "SIGNAL" in flags:
        periods = [best_p] + ([hz_best["period"]] if hz_best and hz_best["fap"] < FAP else [])
        act = activity_at(t, acts, keys, periods)
        hz_p = str(round(hz_best["period"], 1)) if hz_best else None
        if hz_p and "SIGNAL_IN_HZ" in flags and any(v.get(hz_p) for v in act.values()):
            flags.remove("SIGNAL_IN_HZ"); flags.append("AKTIVITAET")
        if any(v.get(str(round(best_p, 1))) for v in act.values()):
            flags.append("AKTIVITAET_BESTE_PERIODE")
    status = ("BEGLEITER_HINWEIS" if "GROSSE_RV_VARIATION" in flags else "SIGNAL_IN_HZ" if "SIGNAL_IN_HZ" in flags
              else "SIGNAL" if "SIGNAL" in flags else "TREND" if trend else "RUHIG")
    return dict(status=status, flags=flags, n=int(n), series=int(G.shape[1]), baseline_d=round(span, 1),
                rms_ms=round(float(np.std(resid)), 2), jitter_ms=round(jit, 2), median_err_ms=round(float(np.median(e)), 2),
                peak_to_peak_ms=round(peak_to_peak, 1), slope_ms_per_yr=round(slope, 2), curvature=round(curv, 3),
                best_period_d=round(float(best_p), 3), best_fap=best_fap, hz_best=hz_best, hz_range_d=[lo, hi],
                activity=act, hz_limit=lim, hz_msini_limit_median=round(float(np.median([m for _, _, m in limits])), 1) if limits else None)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("outroot"); ap.add_argument("--tmag-max", type=float, default=10.0)
    ap.add_argument("--tics", default=""); ap.add_argument("--publish", action="store_true")
    a = ap.parse_args()
    cache = os.path.join(a.outroot, "series_v2"); os.makedirs(cache, exist_ok=True)   # v2: with activity indicators
    from dace_query.spectroscopy import Spectroscopy
    cands = json.load(open(SUMMARY))["candidates"]
    if a.tics:
        want = {int(x) for x in a.tics.split(",")}; cands = [c for c in cands if int(c["tic"]) in want]
    else:
        cands = [c for c in cands if (c.get("tmag") or 99) < a.tmag_max]
    cands.sort(key=lambda c: c.get("tmag") or 99)
    known = known_planets(a.outroot)
    rows, failed, t0 = [], [], time.time()
    for i, c in enumerate(cands, 1):
        tic = int(c["tic"])
        d = json.load(open(os.path.join(DETAILS, f"TIC_{tic}.json")))
        h = d.get("hzAssessment") or {}
        ra, dec = _finite(d.get("raDeg") or c.get("raDeg")), _finite(d.get("decDeg") or c.get("decDeg"))
        hz = (h.get("optInnerDays"), h.get("optOuterDays")); mass = h.get("massSun") or 0.7
        base = dict(tic=tic, tmag=c.get("tmag"), distance_ly=c.get("distance"), teff=d.get("teff"),
                    hz_class=c.get("hz"), status_candidate=c.get("investigationStatus"), evidence=c.get("evidenceScore"))
        rec = None
        for attempt in range(3):
            try:
                rec = fetch(tic, ra, dec, cache, Spectroscopy); break
            except Exception as e:
                if attempt == 2: failed.append(dict(tic=tic, error=f"{type(e).__name__}: {str(e)[:120]}"))
                time.sleep(5 * (attempt + 1))
        if rec is None:
            continue
        if not rec.get("series"):
            rows.append(dict(base, status="KEINE_RV" if not rec.get("error") else "FEHLER", target=rec.get("target"), error=rec.get("error")))
        else:
            pts = points(rec["series"])
            try:
                res = analyse(pts, hz, mass) if all(isinstance(v, (int, float)) for v in hz) else dict(status="KEINE_HZ_PERIODEN")
            except Exception as e:
                res = dict(status="FEHLER", error=f"{type(e).__name__}: {str(e)[:160]}")
            planets = known.get(tic, [])
            if planets:
                res["known_planets"] = planets
                periods = [k["period"] for k in planets if k["period"]]
                for key in ("hz_best", None):
                    per = (res.get("hz_best") or {}).get("period") if key else res.get("best_period_d")
                    if per and any(abs(per - kp) / kp < 0.05 for kp in periods):
                        res.setdefault("flags", []).append("BEKANNTER_PLANET")
                if "BEKANNTER_PLANET" in res.get("flags", []) and res.get("status") in ("SIGNAL", "SIGNAL_IN_HZ"):
                    res["status"] = "BEKANNTER_PLANET"
            rows.append(dict(base, target=rec["target"], identity=rec["identity"], **res))
        if i % 50 == 0 or (rows and rows[-1]["status"] not in ("KEINE_RV", "ZU_WENIGE_RV")):
            r = rows[-1]
            print(f"[{i}/{len(cands)}] TIC {tic} {r.get('target')}: {r['status']} n={r.get('n')} rms={r.get('rms_ms')} "
                  f"best={r.get('best_period_d')} fap={r.get('best_fap')} HZ-Grenze={r.get('hz_msini_limit_median')} ({time.time() - t0:.0f}s)", flush=True)
    counts = {}
    for r in rows: counts[r["status"]] = counts.get(r["status"], 0) + 1
    out = dict(generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"), source="DACE public spectroscopy (dace.unige.ch); special/rv_archive/rv_archive_search.py",
               note="Experimentell. Ein RV-Signal ist ein Hinweis, kein Planet (Aktivität und Rotation erzeugen ebenfalls Signale). Fehlende RVs sind kein Beleg gegen einen Planeten.",
               selection=f"Tmag < {a.tmag_max}" if not a.tics else "TIC list", checked=len(cands), failed=failed, counts=counts,
               stars=sorted(rows, key=lambda r: (r.get("status") in ("KEINE_RV", "ZU_WENIGE_RV", "FEHLER"), r.get("tmag") or 99)))
    json.dump(out, open(os.path.join(a.outroot, "rv_archive_search.json"), "w"), indent=1, ensure_ascii=False)
    print("counts", counts, "failed", len(failed))
    if a.publish:
        json.dump(out, open(PUBLISH, "w"), indent=1, ensure_ascii=False); print("published", PUBLISH)


if __name__ == "__main__":
    main()

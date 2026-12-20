#!/usr/bin/env python3
"""PLATO target list for small habitable-zone planets around our K dwarfs (read only, catalogue context).

  python plato_hz_targets.py [--publish]

For every survey star that the PLATO Input Catalogue (LOPS2PIC2.2.0.1, special/plato/plato_pic_results.json) places in
the first long-duration field LOPS2:
  - HZ coverage: share of the conservative HZ period range that gives at least 2 / 3 transits in the nominal
    two-year LOPS2 observation;
  - detectability: the smallest planet radius PLATO would find at SNR 7.1 in the star's conservative HZ, from the
    PIC noise (ppm per sqrt hour, all observing cameras), the stellar radius and a mean transit duration
    (impact parameter averaged) at the inner and middle conservative HZ;
  - cleanliness: Gaia RUWE and orbit solutions, PIC binary / blend / variability flags, companions or activity in the
    public archive RVs (dashboard/data/hz-deep-search/rv-archive.json), known planets;
  - rank: clean stars first, then by the smallest detectable HZ radius.
A forecast from catalogue data, not an observation: PLATO launches in 2027. Database, matrix and score unchanged.
"""
import argparse, json, math, os
from datetime import datetime, timezone

REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PIC = os.path.join(REPO, "special/plato/plato_pic_results.json")
SUMMARY = os.path.join(REPO, "dashboard/candidates-summary.json")
DETAILS = os.path.join(REPO, "dashboard/candidate-details")
RV = os.path.join(REPO, "dashboard/data/hz-deep-search/rv-archive.json")
OUT = os.path.join(REPO, "special/plato/plato_hz_targets.json")
PUBLISH = os.path.join(REPO, "dashboard/data/hz-deep-search/plato-targets.json")
BASELINE_D = 730.0          # nominal LOPS2 long-duration observation (two years)
SNR_MIN = 7.1
R_EARTH_PER_SUN = 109.1
RUWE_LIMIT = 1.4


def duration_h(period_d, radius_sun, mass_sun):
    """Mean transit duration (impact parameter averaged, factor pi/4) for a circular orbit."""
    rho = mass_sun / radius_sun ** 3
    return 13.0 * (period_d / 365.25) ** (1 / 3) * rho ** (-1 / 3) * math.pi / 4


def min_radius_earth(period_d, radius_sun, mass_sun, nsr_ppm_sqrt_h):
    n_tr = math.floor(BASELINE_D / period_d)
    if n_tr < 2:
        return None
    depth_ppm = SNR_MIN * nsr_ppm_sqrt_h / math.sqrt(n_tr * duration_h(period_d, radius_sun, mass_sun))
    return round(math.sqrt(depth_ppm * 1e-6) * radius_sun * R_EARTH_PER_SUN, 2)


def coverage(lo, hi, max_period):
    """Share of the period range [lo, hi] (log scale) below max_period."""
    if not lo or not hi or hi <= lo:
        return 0.0
    top = min(hi, max_period)
    return round(max(0.0, math.log(top / lo) / math.log(hi / lo)) if top > lo else 0.0, 2)


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--publish", action="store_true"); a = ap.parse_args()
    pic = json.load(open(PIC))["stars"]
    summary = {str(c["tic"]): c for c in json.load(open(SUMMARY))["candidates"]}
    rv = {str(s["tic"]): s for s in json.load(open(RV))["stars"]} if os.path.exists(RV) else {}
    rows = []
    for tic, p in pic.items():
        if p.get("status") != "OBSERVED_IN_LOPS2":
            continue
        c = summary.get(tic, {})
        try:
            d = json.load(open(os.path.join(DETAILS, f"TIC_{tic}.json")))
        except FileNotFoundError:
            d = {}
        h = d.get("hzAssessment") or {}
        gaia = (((d.get("analysisIntegration") or {}).get("sources") or {}).get("gaia_dr3") or {}).get("metrics") or {}
        radius = p.get("radiusSun") or d.get("starRadius"); mass = p.get("massSun") or h.get("massSun")
        nsr = p.get("nsrPpmSqrtHour")
        lo, hi = h.get("consInnerDays"), h.get("consOuterDays")
        flags, notes = [], []
        ruwe = gaia.get("ruwe")
        nss = any(int(v or 0) > 0 for v in (gaia.get("nss_rows") or {}).values()) or int(gaia.get("non_single_star") or 0) > 0
        if nss: flags.append("GAIA_BAHNLOESUNG")
        if isinstance(ruwe, (int, float)) and ruwe >= RUWE_LIMIT: flags.append("RUWE_ERHOEHT")
        if p.get("binaryFlag"): flags.append("PIC_DOPPELSTERN")
        if p.get("variable"): flags.append("PIC_VARIABEL")
        if any(q not in ("NO_GAIA_ISSUES",) for q in (p.get("gaiaQuality") or [])): flags.append("PIC_GAIA_QUALITAET")
        r = rv.get(tic)
        if r:
            if r.get("status") == "BEGLEITER_HINWEIS": flags.append("RV_BEGLEITER")
            if (r.get("jitter_ms") or 0) > 10: flags.append("RV_AKTIV")
        known = p.get("knownPlanets") or []
        if not all(isinstance(v, (int, float)) and v > 0 for v in (radius, mass, nsr, lo, hi)):
            rows.append(dict(tic=int(tic), status="UNVOLLSTAENDIG", flags=flags)); continue
        mid = math.sqrt(lo * hi)
        r_in, r_mid = min_radius_earth(lo, radius, mass, nsr), min_radius_earth(mid, radius, mass, nsr)
        hard = [f for f in flags if f in ("GAIA_BAHNLOESUNG", "RV_BEGLEITER")]
        status = "AUSGESCHLOSSEN" if hard else "EINGESCHRAENKT" if flags else "SAUBER"
        rows.append(dict(
            tic=int(tic), status=status, flags=flags, tmag=c.get("tmag"), distance_ly=c.get("distance"),
            teff=round(p.get("teff") or d.get("teff") or 0), radius_sun=round(radius, 3), mass_sun=round(mass, 3),
            plato_mag=round(p["platoMag"], 2) if p.get("platoMag") else None, cameras=p.get("cameras"),
            nsr_ppm_sqrt_h=round(nsr, 1), prime_sample="PRIME_SAMPLE" in (p.get("samples") or []),
            hz_cons_days=[round(lo, 1), round(hi, 1)], hz_2_transits=coverage(lo, hi, BASELINE_D / 2),
            hz_3_transits=coverage(lo, hi, BASELINE_D / 3),
            min_radius_hz_inner=r_in, min_radius_hz_mid=r_mid,
            earth_in_hz=bool(r_in is not None and r_in <= 1.0), known_planets=known,
            candidate_hz_class=c.get("hz"), candidate_status=c.get("investigationStatus"), evidence=c.get("evidenceScore"),
            rv_status=(r or {}).get("status"), rv_n=(r or {}).get("n"), rv_hz_limit_msini=(r or {}).get("hz_msini_limit_median"),
            ruwe=round(ruwe, 2) if isinstance(ruwe, (int, float)) else None))
    order = {"SAUBER": 0, "EINGESCHRAENKT": 1, "AUSGESCHLOSSEN": 2, "UNVOLLSTAENDIG": 3}
    rows.sort(key=lambda r: (order[r["status"]], r.get("min_radius_hz_inner") or 99, r.get("min_radius_hz_mid") or 99))
    for i, r in enumerate(rows, 1): r["rank"] = i
    counts = {}
    for r in rows: counts[r["status"]] = counts.get(r["status"], 0) + 1
    pic_meta = json.load(open(PIC))
    out = dict(generatedAt=datetime.now(timezone.utc).isoformat(timespec="seconds"), source="special/plato/plato_hz_targets.py",
               picRelease=pic_meta.get("release"), picGenerated=pic_meta.get("generated"), picCounts=pic_meta.get("counts"),
               baselineDays=BASELINE_D, snrMin=SNR_MIN,
               note="Prognose aus Katalogdaten (PIC-Rauschen, Sternparameter), keine PLATO-Messung; Start 2027. Annahmen: zwei Jahre LOPS2, mittlere Transitdauer, SNR 7,1.",
               counts=counts, earthInHz=sum(1 for r in rows if r.get("earth_in_hz") and r["status"] == "SAUBER"), targets=rows)
    json.dump(out, open(OUT, "w"), indent=1, ensure_ascii=False)
    if a.publish:
        json.dump(out, open(PUBLISH, "w"), indent=1, ensure_ascii=False)
    print("counts", counts, "clean with Earth detectable in the HZ:", out["earthInHz"])
    for r in rows[:15]:
        print(r["rank"], r["tic"], r["status"], r["flags"], "Tmag", r.get("tmag"), "cams", r.get("cameras"), "HZ", r.get("hz_cons_days"),
              "2tr", r.get("hz_2_transits"), "Rmin in/mid", r.get("min_radius_hz_inner"), r.get("min_radius_hz_mid"), "RV", r.get("rv_status"))


if __name__ == "__main__":
    main()

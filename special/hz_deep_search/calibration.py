#!/usr/bin/env python3
"""HZ Deep Search calibration: completeness and false-alarm rate of a detection method on real TESS data.

Completeness: transits of 0.5-2 Earth radii on HZ periods of the star itself (Kopparapu 2014, optimistic
inner edge to conservative outer edge) are injected into the star's own native light curve; a trial is
recovered when the method reports a clean event within one transit duration of an injected mid-time.
False alarms: the same light curve without injection as a null set, in two controls that keep the real
noise but contain no transits: flux mirrored about 1 (dips become bumps, bumps become dips) and every data
segment circularly shifted in time. Every clean event in a control is a false alarm.
The candidate's own periodic signal is masked first. All events are stored with their SNR so rates can be
read off at any threshold (default 5-8) without rerunning.

Reads production data read-only. Writes reports/hz_deep_search/calibration/<run>/ (trials) and
dashboard/data/hz-deep-search/calibration.json (summary only).

  python3 special/hz_deep_search/calibration.py --tic 243277719 --trials 20 [--method SINGLE_TRANSIT_SEARCH]
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Kalibrierung: Wie gut findet eine Suchmethode Planeten bei einem bestimmten Stern, und wie oft schlägt sie
# falsch an?
# Vollständigkeit: Künstliche Transits (0,5 bis 2 Erdradien, Perioden aus der HZ dieses Sterns) werden in
# seine echte TESS-Lichtkurve eingesetzt; gezählt wird, wie viele die Methode wiederfindet.
# Fehlalarme: Dieselbe Lichtkurve ohne Transits als Kontrolle, einmal gespiegelt (Einbrüche werden zu Buckeln
# und umgekehrt) und einmal zeitlich verschoben. Jeder Treffer dort ist ein Fehlalarm.
# Die Produktion wird nur gelesen; Ergebnisse gehen nach reports/hz_deep_search und dashboard/data/hz-deep-
# search.
# --------------------------------------------------------------------------------------
from __future__ import annotations

import argparse
import contextlib
import json
import math
import sqlite3
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

SCRIPTS = Path(__file__).resolve().parents[2]
ROOT = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS / "main"))
sys.path.insert(0, str(SCRIPTS / "special"))
import single_transit_search as sts  # noqa: E402
from habitable_zone import hz_periods  # noqa: E402
from hz_deep_search import MODE  # noqa: E402

DB = ROOT / "database" / "planet_hunter.db"
REPORTS = ROOT / "reports" / "hz_deep_search" / "calibration"
SUMMARY = SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "calibration.json"
R_EARTH_RSUN = 0.0091577
AU_RSUN = 215.032
SEGMENT_GAP_DAYS = 2.0
THRESHOLDS = (5.0, 6.0, 7.0, 8.0)
RADIUS_BINS = ((0.5, 1.0), (1.0, 1.5), (1.5, 2.0))
SEARCH_SNR = 5.0  # lowest threshold searched; rates for higher thresholds are read off the stored events


# ---------------------------------------------------------------- data (read-only)

# [de] Lädt einen Stern aus der Datenbank (nur lesen): Lichtkurve, Teff, Radius, Masse, HZ-Periodenbereich und
# das bekannte Signal, das vor der Suche ausgeblendet wird.
def star(tic: int) -> dict:
    with sqlite3.connect(f"file:{DB}?mode=ro", uri=True) as db:
        db.row_factory = sqlite3.Row
        row = db.execute("SELECT TIC, teff, stellar_radius, best_period, transit_time, duration, lightcurve_dir "
                         "FROM candidates_v2 WHERE TIC=?", (tic,)).fetchone()
    if row is None:
        raise SystemExit(f"TIC {tic} not in candidates_v2")
    data = np.genfromtxt(row["lightcurve_dir"], delimiter=",", names=True)
    ok = np.isfinite(data["time"]) & np.isfinite(data["flux"])
    edges = hz_periods(row["teff"], row["stellar_radius"], tic=tic)
    return {"tic": tic, "teff": row["teff"], "rstar": row["stellar_radius"], "mstar": edges["mass"],
            "hzPeriods": (edges["opt_inner_d"], edges["cons_outer_d"]), "time": data["time"][ok],
            "flux": data["flux"][ok] / np.nanmedian(data["flux"][ok]),
            "mask": [{"period": row["best_period"], "epoch": row["transit_time"], "duration": row["duration"]}]}


# [de] Teilt die Zeitachse an Lücken von mehr als 2 Tagen in Abschnitte.
def segments(t: np.ndarray) -> list[slice]:
    cuts = np.where(np.diff(t) > SEGMENT_GAP_DAYS)[0] + 1
    bounds = [0, *cuts.tolist(), len(t)]
    return [slice(a, b) for a, b in zip(bounds[:-1], bounds[1:])]


# ---------------------------------------------------------------- injection and controls

# [de] Form eines eingesetzten Transits: Trapez (gerader Abstieg, flacher Boden, gerader Anstieg), ohne
# Randverdunklung.
def transit_shape(t: np.ndarray, mid: float, duration: float, depth: float, ingress_fraction: float) -> np.ndarray:
    """Trapezoid (no limb darkening): full depth inside, linear ingress/egress."""
    x = np.abs(t - mid)
    half, ramp = duration / 2, max(duration * ingress_fraction, 1e-4)
    model = np.where(x <= half - ramp, depth, np.where(x < half, depth * (half - x) / ramp, 0.0))
    return 1.0 - model


# [de] Zieht einen zufälligen Testplaneten: Periode in der HZ des Sterns, Radius 0,5 bis 2 Erdradien,
# Stoßparameter 0 bis 0,9; daraus Tiefe und Dauer.
def draw_planet(s: dict, rng: np.random.Generator) -> dict:
    lo, hi = s["hzPeriods"]
    period = float(math.exp(rng.uniform(math.log(lo), math.log(hi))))
    radius = float(rng.uniform(0.5, 2.0))
    b = float(rng.uniform(0.0, 0.9))
    a_rstar = (s["mstar"] * (period / 365.25) ** 2) ** (1 / 3) * AU_RSUN / s["rstar"]
    k = radius * R_EARTH_RSUN / s["rstar"]
    duration = period / math.pi * math.asin(min(1.0, math.sqrt(max((1 + k) ** 2 - b ** 2, 1e-6)) / a_rstar))
    epoch = float(s["time"].min() + rng.uniform(0, period))
    return {"period": period, "radiusEarth": radius, "impact": b, "durationDays": duration, "depth": k ** 2,
            "epoch": epoch, "ingressFraction": min(0.5, k / max(1 - b, k) / 2)}


# [de] Setzt den Testplaneten in die Lichtkurve ein und gibt die Transitzeiten zurück, die tatsächlich in
# Daten fallen.
def inject(s: dict, planet: dict) -> tuple[np.ndarray, list[float]]:
    t, flux = s["time"], s["flux"].copy()
    n = np.arange(math.floor((t.min() - planet["epoch"]) / planet["period"]), math.ceil((t.max() - planet["epoch"]) / planet["period"]) + 1)
    mids = [planet["epoch"] + i * planet["period"] for i in n]
    covered = []
    for mid in mids:
        near = np.abs(t - mid) < planet["durationDays"]
        if near.sum() >= 10:
            flux[near] *= transit_shape(t[near], mid, planet["durationDays"], planet["depth"], planet["ingressFraction"])
            covered.append(mid)
    return flux, covered


# [de] Kontrolle 1: Lichtkurve um 1 gespiegelt. Echte Einbrüche verschwinden, das Rauschen bleibt gleich.
def mirrored(s: dict) -> np.ndarray:
    return 2.0 - s["flux"]


JUNCTION_GAP_DAYS = 0.5  # data removed around each shift junction so it behaves like a real data gap


# [de] Lichtkurve je Abschnitt zeitlich im Kreis verschoben (ältere Variante ohne Lücke an der Nahtstelle).
def shifted(s: dict, rng: np.random.Generator) -> np.ndarray:
    """Flux of every segment circularly shifted (junction left in place; see shifted_star)."""
    flux = s["flux"].copy()
    for seg in segments(s["time"]):
        flux[seg] = np.roll(flux[seg], int(rng.integers(1, max(2, seg.stop - seg.start))))
    return flux


# [de] Kontrolle 2: jeder Abschnitt zeitlich verschoben, und an der Nahtstelle wird ein halber Tag entfernt,
# damit der künstliche Sprung wie eine echte Datenlücke behandelt wird.
def shifted_star(s: dict, rng: np.random.Generator) -> dict:
    """Control without transits: every segment circularly shifted, and the points within JUNCTION_GAP_DAYS of
    the junction removed, so the artificial flux step becomes a data gap like the real ones."""
    t, flux, keep = s["time"], s["flux"].copy(), np.ones(len(s["time"]), bool)
    for seg in segments(t):
        n = seg.stop - seg.start
        shift = int(rng.integers(1, max(2, n)))
        flux[seg] = np.roll(flux[seg], shift)
        junction = t[seg.start + shift] if shift < n else t[seg.stop - 1]
        keep[seg] &= np.abs(t[seg] - junction) > JUNCTION_GAP_DAYS / 2
    return {**s, "time": t[keep], "flux": flux[keep]}


# ---------------------------------------------------------------- methods (pluggable)

# [de] Setzt die Schwelle der produktiven Einzeltransit-Suche nur während der Kalibrierung herab (SNR 5 statt
# 7) und stellt sie danach sicher wieder her.
@contextlib.contextmanager
def search_threshold(snr: float):
    """The production search reports only events above SNR 7; for calibration it searches from SEARCH_SNR."""
    saved = dict(sts.CONFIG)
    sts.CONFIG.update(filter_snr=snr, event_snr=snr)
    try:
        yield
    finally:
        sts.CONFIG.clear()
        sts.CONFIG.update(saved)


# [de] Methode: die produktive Einzeltransit-Suche auf einer (veränderten) Lichtkurve; gibt alle Ereignisse
# mit SNR und Kennzeichen zurück.
def single_transit_search(s: dict, flux: np.ndarray) -> list[dict]:
    products = [sts.products_from_arrays(s["time"][seg], flux[seg], sector=i) for i, seg in enumerate(segments(s["time"]))]
    with search_threshold(SEARCH_SNR):
        events = sts.find_events(products, s["mask"])
    return [{"time": e["time"], "snr": e["snr"], "durationDays": e["durationDays"], "clean": not e["flags"],
             "flags": e["flags"]} for e in events]


METHODS = {"SINGLE_TRANSIT_SEARCH": single_transit_search}


# ---------------------------------------------------------------- trials and rates

# [de] Gilt ein Testplanet als gefunden? Ja, wenn ein sauberes Ereignis über der Schwelle nahe an einer
# eingesetzten Transitzeit liegt.
def recovered(events: list[dict], mids: list[float], planet: dict, threshold: float) -> bool:
    window = max(planet["durationDays"], 0.3)
    return any(e["clean"] and e["snr"] >= threshold and any(abs(e["time"] - m) < window for m in mids) for e in events)


# [de] Zahl der sauberen Ereignisse über der Schwelle in einer Kontrolle (alles Fehlalarme).
def false_alarms(events: list[dict], threshold: float) -> int:
    return sum(1 for e in events if e["clean"] and e["snr"] >= threshold)


# [de] Kompletter Kalibrierlauf für einen Stern: Testplaneten einsetzen und suchen, Kontrollen durchsuchen,
# Raten je Schwelle und je Planetengröße berechnen.
def run(tic: int, trials: int, method: str, seed: int) -> dict:
    s, find = star(tic), METHODS[method]
    rng = np.random.default_rng(seed)
    started = time.perf_counter()
    injections = []
    for _ in range(trials):
        planet = draw_planet(s, rng)
        flux, mids = inject(s, planet)
        injections.append({"planet": planet, "coveredTransits": len(mids), "mids": mids, "events": find(s, flux)})
    shifted_s = shifted_star(s, rng)
    controls = {"MIRRORED": find(s, mirrored(s)), "SHIFTED": find(shifted_s, shifted_s["flux"])}
    seconds = time.perf_counter() - started
    observable = [r for r in injections if r["coveredTransits"] > 0]
    rates = {}
    for thr in THRESHOLDS:
        rates[f"snr{thr:g}"] = {
            "completeness": round(sum(recovered(r["events"], r["mids"], r["planet"], thr) for r in observable) / len(observable), 3) if observable else None,
            "falseAlarmsMirrored": false_alarms(controls["MIRRORED"], thr),
            "falseAlarmsShifted": false_alarms(controls["SHIFTED"], thr)}
    by_radius = {}
    for lo, hi in RADIUS_BINS:
        subset = [r for r in observable if lo <= r["planet"]["radiusEarth"] < hi]
        by_radius[f"{lo:g}-{hi:g}"] = {f"snr{thr:g}": (round(sum(recovered(r["events"], r["mids"], r["planet"], thr) for r in subset) / len(subset), 3)
                                                     if subset else None) for thr in THRESHOLDS} | {"trials": len(subset)}
    return {"tic": tic, "method": method, "seed": seed, "trials": trials, "observableTrials": len(observable),
            "completenessByRadius": by_radius,
            "hzPeriodRangeDays": [round(v, 1) for v in s["hzPeriods"]], "radiusRangeEarth": [0.5, 2.0],
            "secondsTotal": round(seconds, 1), "secondsPerSearch": round(seconds / (trials + 2), 2),
            "rates": rates, "injections": injections, "controls": controls}


# [de] Kommandozeile: Kalibrierung für einen oder mehrere Sterne, Ergebnisse speichern und die Zusammenfassung
# für die Unterseite ergänzen.
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tic", type=int, action="append", required=True)
    parser.add_argument("--trials", type=int, default=20)
    parser.add_argument("--method", choices=sorted(METHODS), default="SINGLE_TRANSIT_SEARCH")
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = args.out or REPORTS / stamp
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for tic in args.tic:
        result = run(tic, args.trials, args.method, args.seed)
        (out / f"{args.method}_TIC_{tic}.json").write_text(json.dumps(result, indent=1, default=float) + "\n")
        results.append({k: v for k, v in result.items() if k not in ("injections", "controls")})
        print(f"TIC {tic}: {json.dumps(result['rates']['snr7'])} ({result['secondsTotal']} s)", flush=True)
    if args.out is None:
        summary = json.loads(SUMMARY.read_text()) if SUMMARY.is_file() else {"mode": MODE, "experimental": True, "runs": []}
        summary["runs"].append({"run": stamp, "method": args.method, "thresholds": list(THRESHOLDS),
                                "controls": ["MIRRORED", "SHIFTED"], "results": results})
        SUMMARY.write_text(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

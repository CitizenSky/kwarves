#!/usr/bin/env python3
"""HZ Deep Search: compare detection methods at the same false-alarm rate.

Each method gives one detection statistic per light curve (single-transit search: highest SNR of a clean
event, at an injected transit for injections; BLS: SDE of the HZ period search, counted for injections only
when the best period matches the injected period or its 1/2 or 2x alias). The null distribution comes from
many control light curves of the same star without transits (time-shifted segments with different seeds and
the shift junction cut out as a data gap, plus the mirrored light curve). The method's threshold is set at a false-alarm probability (FAP) of 5 % and
1 % of that null distribution; completeness is the share of injected planets above that threshold.
This is the fair comparison: detection rate at equal false-alarm rate, not number of candidates.

Reads production data read-only; writes reports/hz_deep_search/compare/<run>/ and the summary
dashboard/data/hz-deep-search/compare.json.

  python3 special/hz_deep_search/compare.py --tic 243277719 --trials 100 --controls 40
"""

# ---- Überblick (deutsch) ------------------------------------------------------------
# Methodenvergleich bei gleicher Fehlalarmrate, der faire Maßstab: Jede Methode liefert pro Lichtkurve eine
# Kennzahl. Aus vielen Kontrollen ohne Transit wird für jede Methode die Schwelle bestimmt, über der nur 5 %
# bzw. 1 % der Kontrollen liegen. Dann zählt, wie viele eingesetzte Planeten über dieser Schwelle liegen. Mehr
# Kandidaten allein sind kein Erfolg.
# --------------------------------------------------------------------------------------
from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from astropy.timeseries import BoxLeastSquares

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hz_deep_search import MODE, calibration as cal, kpcd  # noqa: E402

SCRIPTS = Path(__file__).resolve().parents[2]
REPORTS = SCRIPTS.parent / "reports" / "hz_deep_search" / "compare"
SUMMARY = SCRIPTS / "dashboard" / "data" / "hz-deep-search" / "compare.json"
FAPS = (0.05, 0.01)
BIN_DAYS = 1 / 24
BLS_PERIODS = 3000
BLS_DURATIONS = (0.1, 0.15, 0.2, 0.3, 0.4)
PERIOD_MATCH = 0.01  # relative tolerance for the BLS period (or its 1/2, 2x alias)


# [de] Mittelt die Lichtkurve auf 1-Stunden-Werte, damit BLS schnell genug ist.
def binned(t: np.ndarray, f: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    index = np.floor((t - t.min()) / BIN_DAYS).astype(int)
    _, inv, count = np.unique(index, return_inverse=True, return_counts=True)
    return np.bincount(inv, t) / count, np.bincount(inv, f) / count


# [de] Blendet das schon bekannte Signal des Kandidaten aus, damit es die Messung nicht verfälscht.
def masked(s: dict, flux: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    keep = np.ones(len(s["time"]), bool)
    for known in s["mask"]:
        phase = (s["time"] - known["epoch"] + known["period"] / 2) % known["period"] - known["period"] / 2
        keep &= np.abs(phase) > known["duration"]
    return s["time"][keep], flux[keep]


# ---------------------------------------------------------------- methods: (statistic, best period or None)

# [de] Kennzahl der Einzeltransit-Suche: höchstes SNR eines sauberen Ereignisses; bei Testplaneten nur
# Ereignisse an einer eingesetzten Transitzeit.
def single_transit_statistic(s: dict, flux: np.ndarray, mids: list[float] | None, planet: dict | None) -> tuple[float, None]:
    events = [e for e in cal.single_transit_search(s, flux) if e["clean"]]
    if mids is not None:
        window = max(planet["durationDays"], 0.3)
        events = [e for e in events if any(abs(e["time"] - m) < window for m in mids)]
    return max((e["snr"] for e in events), default=0.0), None


# [de] Kennzahl von BLS auf den HZ-Perioden: SDE (wie stark der beste Peak aus dem Spektrum herausragt); bei
# Testplaneten nur, wenn die gefundene Periode zur eingesetzten passt (oder halb/doppelt so groß).
def bls_statistic(s: dict, flux: np.ndarray, mids: list[float] | None, planet: dict | None) -> tuple[float, float]:
    t, f = binned(*masked(s, flux))
    lo, hi = s["hzPeriods"]
    periods = np.exp(np.linspace(np.log(lo), np.log(hi), BLS_PERIODS))
    power = BoxLeastSquares(t, f).power(periods, BLS_DURATIONS, objective="snr").power
    sde = float((power.max() - power.mean()) / power.std())
    best = float(periods[np.argmax(power)])
    if planet is not None and not any(abs(best / (planet["period"] * k) - 1) < PERIOD_MATCH for k in (0.5, 1, 2)):
        return 0.0, best
    return sde, best


# [de] Kennzahl von KPCD: bestes S; bei Testplaneten die beste Hypothese mit passender Periode und einem
# Transit an einer eingesetzten Zeit.
def kpcd_statistic(s: dict, flux: np.ndarray, mids: list[float] | None, planet: dict | None) -> tuple[float, float | None]:
    """KPCD stage 1 over the HZ periods; for injections the best hypothesis at the injected period (or its
    1/2, 2x alias) with a transit at an injected mid-time."""
    t, f = masked(s, flux)
    result = kpcd.search(t, f, s["rstar"], s["mstar"], s["hzPeriods"], top=200)
    if planet is None:
        return result["statistic"], (result["best"][0]["period"] if result["best"] else None)
    window = max(planet["durationDays"], 0.3)
    for h in result["best"]:
        if any(abs(h["period"] / (planet["period"] * k) - 1) < PERIOD_MATCH for k in (0.5, 1, 2)) and \
                any(abs(x["time"] - m) < window for x in h["transits"] for m in mids):
            return h["statistic"], h["period"]
    return 0.0, None


METHODS = {"SINGLE_TRANSIT_SEARCH": single_transit_statistic, "BLS_HZ": bls_statistic, "KPCD": kpcd_statistic}


# [de] Ein Vergleich für einen Stern: Testplaneten und Kontrollen erzeugen, jede Methode auf alle anwenden,
# Schwellen aus den Kontrollen und Vollständigkeit je Planetengröße berechnen.
def run(tic: int, trials: int, controls: int, seed: int, methods: list[str]) -> dict:
    s = cal.star(tic)
    rng = np.random.default_rng(seed)
    planets = []
    for _ in range(trials):
        planet = cal.draw_planet(s, rng)
        flux, mids = cal.inject(s, planet)
        if mids:
            planets.append((planet, flux, mids))
    null_stars = [{**s, "flux": cal.mirrored(s)}] + [cal.shifted_star(s, np.random.default_rng(seed * 1000 + i)) for i in range(controls)]
    out = {"tic": tic, "seed": seed, "trials": len(planets), "controls": len(null_stars), "methods": {}}
    for name in methods:
        stat = METHODS[name]
        started = time.perf_counter()
        null = sorted(stat(n, n["flux"], None, None)[0] for n in null_stars)
        injected = [{"radiusEarth": p["radiusEarth"], "period": p["period"], "statistic": stat(s, f, m, p)[0]} for p, f, m in planets]
        seconds = time.perf_counter() - started
        result = {"secondsPerSearch": round(seconds / (len(null_stars) + len(planets)), 2), "null": null, "fap": {},
                  "nullShareAtSnr7": round(sum(x >= 7 for x in null) / len(null), 3)}
        for fap in FAPS:
            threshold = float(np.quantile(null, 1 - fap))
            by_radius = {}
            for lo, hi in cal.RADIUS_BINS:
                subset = [x for x in injected if lo <= x["radiusEarth"] < hi]
                by_radius[f"{lo:g}-{hi:g}"] = round(sum(x["statistic"] > threshold for x in subset) / len(subset), 3) if subset else None
            result["fap"][f"{fap:g}"] = {"threshold": round(threshold, 2),
                                          "completeness": round(sum(x["statistic"] > threshold for x in injected) / len(injected), 3),
                                          "byRadius": by_radius}
        result["injected"] = injected
        out["methods"][name] = result
        print(f"TIC {tic} {name}: FAP 1 % -> {result['fap']['0.01']} ({result['secondsPerSearch']} s/search)", flush=True)
    return out


# [de] Kommandozeile: Vergleich für einen oder mehrere Sterne, Ergebnisse speichern und die Zusammenfassung
# für die Unterseite ergänzen.
def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--tic", type=int, action="append", required=True)
    parser.add_argument("--trials", type=int, default=100)
    parser.add_argument("--controls", type=int, default=40)
    parser.add_argument("--method", action="append", choices=sorted(METHODS))
    parser.add_argument("--seed", type=int, default=1)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args(argv)
    methods = args.method or sorted(METHODS)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    out = args.out or REPORTS / stamp
    out.mkdir(parents=True, exist_ok=True)
    results = []
    for tic in args.tic:
        result = run(tic, args.trials, args.controls, args.seed, methods)
        (out / f"TIC_{tic}.json").write_text(json.dumps(result, indent=1) + "\n")
        results.append({**result, "methods": {k: {kk: vv for kk, vv in v.items() if kk not in ("null", "injected")}
                                               for k, v in result["methods"].items()}})
    if args.out is None:
        summary = json.loads(SUMMARY.read_text()) if SUMMARY.is_file() else {"mode": MODE, "experimental": True, "runs": []}
        summary["runs"].append({"run": stamp, "faps": list(FAPS), "results": results})
        SUMMARY.write_text(json.dumps(summary, indent=1) + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

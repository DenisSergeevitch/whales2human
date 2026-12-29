#!/usr/bin/env python3
"""Controls added after scoring. Not in the plan, and they do not change the verdict.

Reads all five sources, covers all 13 cohorts and writes controls.json. The slope
for equal gaps also follows from results.json alone: the planned slope minus the slope of raw E, because both use the same codas and dates.
"""
import argparse
import json
import math
import pathlib
import random
import statistics
import sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.dont_write_bytecode = True
import check  # noqa: E402

BASE = 20261226
JITTER_REPEATS = 20


def iid(pool, gaps, seed, draws=2000):
    rng = random.Random(seed)
    return sum(check.shannon_evenness([rng.choice(pool) for _ in range(gaps)]) for _ in range(draws)) / draws


def slope(points):
    """Equal-date mean slope with the date rule of the plan. points: (date, x, y)."""
    dates = {}
    for d, x, y in points:
        dates.setdefault(d, []).append((x, y))
    fits = [check.fit_slope(*zip(*p)) for p in dates.values() if len(p) >= 5 and len({x for x, _ in p}) > 1]
    return sum(fits) / len(fits)


def variant(rows, cut, seed, cidx, draws=2000):
    """Real codas without the last `cut` gaps, their own pool of gaps, planned method."""
    pool = [g for r in rows for g in r[2][: len(r[2]) - cut]]
    null = {n: iid(pool, n - 1 - cut, seed + cidx * 100 + n, draws) for n in sorted({r[1] for r in rows})}
    return null, [(d, math.log(n - 1 - cut), check.shannon_evenness(g[: len(g) - cut]) - null[n])
                  for d, n, g, _ in rows]


def even(rows, null, cut, spread, seed):
    """Slope when every coda has equal gaps, times normal noise of the given spread."""
    rng = random.Random(seed)
    out = []
    for _ in range(JITTER_REPEATS if spread else 1):
        out.append(slope([(d, math.log(n - 1 - cut),
                           check.shannon_evenness([max(0.05, rng.gauss(1, spread)) if spread else 1.0
                                                   for _ in range(n - 1 - cut)]) - null[n])
                          for d, n, _, _ in rows]))
    return sum(out) / len(out)


def with_ci(points, seed):
    dates = {}
    for d, x, y in points:
        dates.setdefault(d, []).append((x, y))
    r = check.run_reg_check(dates, seed, seed + 1000)
    return {"slope": r["equal_date_slope"], "ci": [r["boot_ci_low"], r["boot_ci_high"]],
            "p": r["p_sign_flip"], "dates": r["n_qualifying_dates"], "codas": r["n_qualifying_codas"]}


def rounded(v):
    if isinstance(v, float):
        return round(v, 5)
    if isinstance(v, dict):
        return {k: rounded(x) for k, x in v.items()}
    return [rounded(x) for x in v] if isinstance(v, list) else v


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--inputs-dir", type=pathlib.Path, required=True)
    args = ap.parse_args()
    names = {"S02": "pacific_coda_data.csv", "S782M": "data_MedSpermWhales_AnalysedCodas.csv",
             "S01": "DominicaCodas.csv", "S03": "codasp.galapagos.20260423.csv",
             "S19A": "dswp-2014-2016-retagged-maor-2025.csv"}
    recorded = json.loads((HERE / "results.json").read_text(encoding="utf-8"))
    files = {s: args.inputs_dir / s / names[s] for s in names}
    for s, path in files.items():
        assert check.file_sha256(path) == recorded["inputs_sha256"][s], f"{s} is another version"
    data = check.load_cohorts(files)
    out = {}
    for c, name in enumerate(check.COHORTS):
        rows = sorted(data[name], key=lambda r: (r[0], r[1], r[3]))
        long = [r for r in rows if r[1] >= 5]
        four = [r[2] for r in rows if r[1] == 4]
        rec = recorded["cohorts"][name]
        full = {int(n): v["E_iid"] for n, v in rec["by_n"].items()}
        guard = {int(n): v["E_iid_no_last"] for n, v in rec["by_n_no_last"].items()}
        null5, pts5 = variant(long, 0, BASE + 60000, c)
        null4, pts4 = variant(rows, 1, BASE + 70000, c)
        res = {
            "planned": {"full": rec["primary_Delta_E"]["equal_date_slope"],
                        "no_last_n5": rec["guard_Delta_E_no_last"]["equal_date_slope"]},
            "equal_gaps": {"full": even(rows, full, 0, 0, 0), "no_last_n5": even(long, guard, 1, 0, 0),
                           "full_n5": even(long, null5, 0, 0, 0), "no_last_n4": even(rows, null4, 1, 0, 0)},
            "jitter_15_percent": {"full": even(rows, full, 0, 0.15, BASE + 80000 + c),
                                  "no_last_n5": even(long, guard, 1, 0.15, BASE + 81000 + c)},
            "full_n5": with_ci(pts5, BASE + 90000 + c),
            "full_n5_planned_pool": slope([(d, math.log(n - 1), check.shannon_evenness(g) - full[n])
                                           for d, n, g, _ in long]),
            "no_last_n4": with_ci(pts4, BASE + 92000 + c),
            "four_click": {"codas": len(four), "last_gap_over_mean_of_others_median":
                           statistics.median(g[2] / ((g[0] + g[1]) / 2) for g in four)},
        }
        count = 200 if name == "S782M_BAL" else 30
        seeds = [slope(variant(rows, 0, BASE + 100000 * s, c)[1]) for s in range(1, count + 1)]
        res["other_seeds_full"] = {"seeds": count, "negative": sum(s < 0 for s in seeds), "min": min(seeds),
                                   "max": max(seeds), "sd": statistics.stdev(seeds)}
        if name == "S782M_BAL":
            res["full_200000_draws"] = [slope(variant(rows, 0, seed, c, 200000)[1]) for seed in (BASE, BASE + 50000000)]
        if name.startswith("S02"):
            fine = [r for r in rows if not "1992-06" <= r[0][:7] <= "1993-04"]
            res["without_1992_06_to_1993_04"] = {
                "codas_left_out": len(rows) - len(fine),
                "full": slope(variant(fine, 0, BASE, c)[1]),
                "no_last_n5": slope(variant([r for r in fine if r[1] >= 5], 1, BASE + 10000, c)[1])}
        if name == "S782M_HEL":  # 5 clicks or more with the baseline of the plan, with interval
            hel = rounded(with_ci([(d, math.log(n - 1), check.shannon_evenness(g) - full[n])
                                   for d, n, g, _ in long], BASE + 90000 + c))
        out[name] = rounded(res)
        print(name, json.dumps(out[name]), flush=True)
    # S19A codas that match a kept S01 coda on date, click count and all gaps to 1 ms
    def key(r):
        return r[0], r[1], tuple(round(g, 3) for g in r[2])
    s01 = {key(r) for c in ("S01_EC1", "S01_EC2") for r in data[c]}
    overlap = {"codas": len(data["S19A_FOCAL"]), "also_in_S01": sum(key(r) in s01 for r in data["S19A_FOCAL"])}
    print("overlap", overlap)
    (HERE / "controls.json").write_text(json.dumps({
        "status": "added after scoring, not in the plan",
        "S19A_FOCAL_overlap": overlap,
        "S782M_HEL_full_n5_planned_pool": hel,
        "equal_gaps_from_results_json": {n: rounded({
            "full": r["primary_Delta_E"]["equal_date_slope"] - r["primary_raw_E"]["equal_date_slope"],
            "no_last_n5": r["guard_Delta_E_no_last"]["equal_date_slope"] - r["guard_raw_E_no_last"]["equal_date_slope"]})
            for n, r in recorded["cohorts"].items()},
        "cohorts": out}, indent=1) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

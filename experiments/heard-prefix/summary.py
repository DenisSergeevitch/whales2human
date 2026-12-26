"""Read the saved paired simulations with the standard library only."""
import csv
from collections import Counter
from math import comb, isclose, isfinite, sqrt
from pathlib import Path
from statistics import mean, median, stdev

HERE = Path(__file__).resolve().parent
SEEDS = range(351400, 351464)
ARMS = (("none", 0.), ("completed", 2.2), ("past", 2.2),
        ("completed", 1.25), ("past", 1.25), ("divisor", 2.2))


def read():
    records = {}
    for path in ("worlds.csv", "divisor.csv"):
        with (HERE / path).open(newline="") as f:
            for r in csv.DictReader(f):
                key = int(r["seed"]), r["clock"], float(r["ms"])
                if key in records:
                    raise ValueError(f"Duplicate draw {key}")
                records[key] = r
    if set(records) != {(s, *arm) for s in SEEDS for arm in ARMS}:
        raise ValueError("Unexpected simulation roster")
    return records


def limits(rows, size, prefix):
    below, values = [], []
    for r in rows:
        e, sd = (float(r[prefix + k]) for k in ("estimate", "sd"))
        reported = r[prefix + "limit"]
        if not isfinite(e) or not isfinite(sd) or e < -2 * sd:
            if reported:
                raise ValueError("Unexpected upper bound")
            below.append(None)
            continue
        u = sqrt(max(0., 2 * (e + 1.645 * sd)))
        if not isclose(u, float(reported), rel_tol=1e-12):
            raise ValueError("Upper bound mismatch")
        below.append(u < size)
        values.append(u)
    return below, values


def upper_tail(misses):
    return sum(comb(64, i) * .05**i * .95**(64-i) for i in range(misses, 65))


def summarize(records, prefix):
    print("Omit heaviest" if prefix else "Full")
    estimates, misses = {}, {}
    for model, size in ARMS:
        key = model, size
        rs = [records[s, *key] for s in SEEDS]
        es = estimates[key] = [float(r[prefix + "estimate"]) for r in rs]
        ps = [float(r[prefix + "p"]) for r in rs]
        mins = [int(r[prefix + "minutes"]) for r in rs]
        miss, u = limits(rs, size, prefix)
        misses[key] = miss
        failed = sum(not isfinite(a) or not isfinite(float(r[prefix + "sd"])) for a, r in zip(es, rs))
        n, unknown = miss.count(True), miss.count(None)
        print(f"{model:10} {size:4.2f} N={len(rs)} median minutes={median(mins):.1f} "
              f"mean E={mean(es):+.5f} p<=.05={sum(p <= .05 for p in ps)} "
              f"U median={median(u):.4f} range={min(u):.4f}..{max(u):.4f} "
              f"misses={n} failed={failed} no-limit={unknown-failed} worst={n+unknown}")
        if not prefix:
            print("  E <= 0.343:", sum(e <= .343 for e in es), "heaviest:", dict(Counter(r["heaviest"] for r in rs)))
        if key == ("past", 2.2) and not prefix:
            print(f"  Primary binomial upper tail={upper_tail(n):.8g}, worst={upper_tail(n+unknown):.8g}")
    for a, b, size in (("past", "completed", 2.2), ("past", "completed", 1.25),
                       ("divisor", "completed", 2.2), ("divisor", "past", 2.2)):
        diffs = [x-y for x, y in zip(estimates[a, size], estimates[b, size]) if isfinite(x-y)]
        m, half = mean(diffs), 1.96 * stdev(diffs) / sqrt(len(diffs))
        codes = Counter(zip(misses[a, size], misses[b, size]))
        print(f"{a} minus {b} {size}: E difference {m:+.5f} ± {half:.5f}, "
              f"only first misses {codes[True,False]}, only second {codes[False,True]}")


def main():
    records = read()
    for prefix in ("", "omit_"):
        summarize(records, prefix)
    fields = "queries completed past both cosine".split()
    for seed in SEEDS:
        values = {tuple(records[seed, *key][k] for k in fields) for key in ARMS[:-1]}
        if len(values) != 1:
            raise ValueError("Paired availability diagnostics disagree")
    rs = [records[s, "none", 0.] for s in SEEDS]
    q, c, p, both = (sum(int(r[k]) for r in rs) for k in fields[:4])
    alignment = sum(float(r["cosine"]) * int(r["both"]) for r in rs) / both
    print(f"Nominal queries={q}, completed={c} ({c/q:.3%}), past={p} ({p/q:.3%}), "
          f"both={both} ({both/q:.3%}), cosine when both={alignment:.5f}")


if __name__ == "__main__":
    main()

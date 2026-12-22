"""W04. Do sharp sevens on other recordings follow the late rhythm seen in
Dominica 2014-2015?

The library is gaps 4-6 of the 30 sharp sevens in the S01 development dates.
Each new sharp seven is scored by its nearest library call. References are calls
of two voices merged into one row, also taken from S01.

--calibrate reads S01 dialogues only and touches no new recording.
Run with python3 -I.
"""
import argparse
import csv
import hashlib
import math
import random
import sys
from collections import defaultdict
from itertools import accumulate
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w04_transfer as published  # our repository's S28V and older S01 readers

HASH = {"dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "birth": "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"}
DATES = {"sw106": "2014-04-16", "sw114": "2014-04-24", "sw119": "2014-04-29", "sw061": "2015-03-02",
         "sw078": "2015-03-19", "sw085": "2015-03-26", "sw090": "2015-03-31"}
SETS = ("natural", "shuffled", "other", "smooth")


def sharp(g):
    """Gaps in ms."""
    return len(g) >= 3 and g[0] >= 220 and g[1] >= 220 and 15 <= g[2] < 160 and 6 * g[2] < g[0] + g[1]


def gated(g):
    return len(g) >= 3 and g[0] >= 220 and g[1] >= 220 and 15 <= g[2] < 160


def verify(name, path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != HASH[name]:
        raise SystemExit(f"{path.name} is not the pinned file")


def dialogues(path):
    verify("dialogues", path)
    rows = []
    with path.open(newline="", encoding="utf-8") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            if r["REC"][:5] not in DATES:
                continue
            g = [round(float(r[f"ICI{i}"]) * 1000, 4) for i in range(1, int(r["nClicks"]))]
            if g and min(g) > 0:
                rows.append(dict(id=str(line), rec=r["REC"], tag=r["REC"][:6], role=r["Whale"],
                                 date=DATES[r["REC"][:5]], start=float(r["TsTo"]) * 1000, gaps=g))
    return rows


def library(rows):
    seen, out = defaultdict(list), []
    for r in rows:
        if len(r["gaps"]) < 3:
            continue
        same = seen[r["date"], len(r["gaps"])]
        if any(k["tag"] != r["tag"] and all(abs(a - b) < 2 for a, b in zip(k["gaps"], r["gaps"]))
               for k in same):
            continue
        same.append(r)
        if sharp(r["gaps"]) and len(r["gaps"]) >= 6:
            out.append(r)
    return out


def join(a, b, offset):
    t = sorted(list(accumulate(a, initial=0)) + list(accumulate(b, initial=offset)))
    return [y - x for x, y in zip(t, t[1:])]


def usable(g):
    return len(g) >= 6 and min(g[:6]) >= 15 and sharp(g)


def smooth(g):
    """Late gaps never shorten and stay within a factor of two."""
    return g[3] <= g[4] <= g[5] <= 2 * g[3]


def references(rows, rng):
    parts = [r for r in rows if not (gated(r["gaps"]) and len(r["gaps"]) >= 6)]
    by, offsets, natural = defaultdict(list), [], []
    for r in parts:
        by[r["rec"]].append(r)
    for group in by.values():
        group.sort(key=lambda r: r["start"])
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                offset = b["start"] - a["start"]
                if offset - sum(a["gaps"]) >= 300:
                    break
                if a["role"] == b["role"]:
                    continue
                offsets.append(offset)
                g = join(a["gaps"], b["gaps"], offset)
                if usable(g) and not any(d == a["date"] and all(abs(x - y) < 2 for x, y in zip(g, h))
                                         for d, h in natural):
                    natural.append((a["date"], g))
    # Intact calls of 7-8 clicks that open differently: a different rhythm, not a merge.
    other = []
    for r in rows:
        g = r["gaps"]
        if len(g) in (6, 7) and not gated(g) and not any(
                d == r["date"] and t != r["tag"] and len(g) == len(h) and all(abs(x - y) < 2 for x, y in zip(g, h))
                for d, t, h in other):
            other.append((r["date"], r["tag"], g))
    shuffled, even = [], []
    while len(even) < 300:
        g = join(rng.choice(parts)["gaps"], rng.choice(parts)["gaps"], rng.choice(offsets))
        if usable(g):
            if len(shuffled) < 2000:
                shuffled.append(g)
            if smooth(g):
                even.append(g)
    return dict(natural=[g for _, g in natural], other=[g for *_, g in other], shuffled=shuffled, smooth=even)


def near(g, lib):
    return min(max(abs(math.log(x / y)) for x, y in zip(g[3:6], k["gaps"][3:6])) for k in lib)


def quantile(v, p):
    return sorted(v)[int(p * len(v))]


def limits(ref, lib, n, rng, reps):
    out = {}
    for name in SETS:
        d = [near(g, lib) for g in ref[name]]
        v = [median(rng.sample(d, n)) for _ in range(reps)]
        out[name] = {"one": quantile(v, .01), "five": quantile(v, .05), "mid": quantile(v, .5), "sets": v}
    return out


def verdict(value, without, lim, lim_without):
    """TRANSFERS, FAILS or UNRESOLVED. The smooth merges never enter: calibration
    showed that intact calls would clear them only about one time in twenty."""
    ordinary = ("natural", "shuffled", "other")
    if value < min(lim[k]["one"] for k in ordinary) and without < min(lim_without[k]["five"] for k in ordinary):
        return "TRANSFERS"
    elif value >= min(lim[k]["five"] for k in ordinary):
        return "FAILS"
    return "UNRESOLVED"


def birth(path):
    verify("birth", path)
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            g = [round(float(r[f"ICI{i}"]) * 1000, 6) for i in range(1, 40)]
            while g and g[-1] == 0:
                g.pop()
            if gated(g):
                rows.append(dict(id=str(line), date="2023-07-08", gaps=g))
    return rows


def convert(groups):
    return [dict(id=str(c["id"]), date=key[0] if isinstance(key, tuple) else key,
                 gaps=[1000 * x for x in c["gaps"]]) for key, codas in groups.items() for c in codas]


def counts(rows):
    s = [r for r in rows if sharp(r["gaps"])]
    m = [r for r in rows if not sharp(r["gaps"])]
    seven = lambda v: sum(len(r["gaps"]) >= 6 for r in v)
    return seven(s), len(s), seven(m), len(m)


def score(label, cases, lib, ref, rng, reps):
    print(f"\n{label}: {len(cases)} sharp sevens on {len({c['date'] for c in cases})} dates")
    d = {c["id"]: near(c["gaps"], lib) for c in cases}
    for c in cases:
        print(f"  {c['date']} {c['id']} n={len(c['gaps']) + 1} gaps4-6",
              *(f"{x:.0f}" for x in c["gaps"][3:6]), f"nearest {d[c['id']]:.3f}")
    value = median(d.values())
    # leave out the date whose removal hurts most
    without, dropped = value, "none, single date"
    dates = sorted({c["date"] for c in cases})
    if len(dates) > 1:
        without, dropped = max((median(d[c["id"]] for c in cases if c["date"] != x), x) for x in dates)
    left = sum(c["date"] != dropped for c in cases)
    lim, lim2 = limits(ref, lib, len(cases), rng, reps), limits(ref, lib, left, rng, reps)
    print(f"  T = {value:.4f}; worst date left out ({dropped}) {without:.4f}")
    for k in SETS:
        print(f"  {k:9s} 1/5/50%: {lim[k]['one']:.3f} {lim[k]['five']:.3f} {lim[k]['mid']:.3f};"
              f" sets at or below T {sum(x <= value for x in lim[k]['sets'])}/{reps}")
    print("  verdict:", verdict(value, without, lim, lim2))


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--dialogues", type=Path, required=True)
    p.add_argument("--calibrate", action="store_true")
    p.add_argument("--vachon", type=Path)
    p.add_argument("--older", type=Path)
    p.add_argument("--birth", type=Path)
    p.add_argument("--reps", type=int, default=2000)
    a = p.parse_args()
    rng = random.Random(20261222)
    rows = dialogues(a.dialogues)
    lib = library(rows)
    ref = references(rows, rng)
    print("library", len(lib), "calls;", {k: len(v) for k, v in ref.items()}, "merges")
    if len(lib) != 30:
        raise SystemExit("Library differs from W04's 30 sharp sevens")
    if a.calibrate:
        # Known development calls scored against the other dates' library.
        own = [near(r["gaps"], [k for k in lib if k["date"] != r["date"]]) for r in lib]
        print("development calls against other dates, median", round(median(own), 3))
        every = {k: [near(g, lib) for g in ref[k]] for k in SETS}
        for n in (12, 10):
            lim = limits(ref, lib, n, rng, a.reps)
            for k in SETS:
                print(f"n={n} {k:9s} 1/5/50%: {lim[k]['one']:.3f} {lim[k]['five']:.3f} {lim[k]['mid']:.3f}")
            low = min(lim[k]["one"] for k in SETS[:3])
            five = min(lim[k]["five"] for k in SETS[:3])
            for share in (0, .25, .5, 1):
                k = round(share * n)
                v = [median(rng.sample(own, n - k) + rng.sample(every["natural"], k)) for _ in range(a.reps)]
                print(f"  {k}/{n} natural merges: below 1% {sum(x < low for x in v) / a.reps:.3f},"
                      f" at or above 5% {sum(x >= five for x in v) / a.reps:.3f},"
                      f" below smooth 5% {sum(x < lim['smooth']['five'] for x in v) / a.reps:.3f}")
        return
    if not (a.vachon and a.older and a.birth):
        p.error("Scoring needs --vachon, --older and --birth")
    published.check("vachon", a.vachon)
    published.check("dominica", a.older)
    data = {"S28V": convert(published.vachon(a.vachon)[0]),
            "older": convert(published.dominica_older(a.older)[0]), "birth": birth(a.birth)}
    want = {"S28V": (8, 24, 11, 712), "older": (4, 11, 6, 271), "birth": (10, 22, 7, 607)}
    for k in data:
        print(k, "sharp {}/{} mild {}/{}".format(*counts(data[k])))
        if counts(data[k]) != want[k]:
            raise SystemExit("Counts differ from the published ones. Stop.")
    pick = {k: [r for r in v if sharp(r["gaps"]) and len(r["gaps"]) >= 6] for k, v in data.items()}
    score("PRIMARY S28V and older Dominica", pick["S28V"] + pick["older"], lib, ref, rng, a.reps)
    score("SECONDARY birth, one encounter", pick["birth"], lib, ref, rng, a.reps)


if __name__ == "__main__":
    main()

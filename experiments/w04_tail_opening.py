"""W04. Is the late rhythm of W04's sevens special to its slow opening?

Library: gaps 4-6 of the 30 Dominica 2014-2015 sharp sevens. Distance: largest
absolute log ratio over gaps 4-6, nearest library call. T: median over the calls
that have W04's opening (gaps 1 and 2 >= 220 ms, 15 <= gap 3 < 160 ms) and reach
seven clicks. Controls: intact calls of 7-8 clicks from the same source with
another opening. "short" controls share the quick third gap, "any" do not need to.
Controls are drawn by date so that calls recorded together stay together.

--calibrate prints no distance for the Pacific cases or the Caribbean controls.
Run with python3 -I. Standard library only.
"""
import argparse
import csv
import hashlib
import math
import random
import re
import sys
from bisect import bisect_left, bisect_right
from collections import defaultdict
from itertools import accumulate
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from w04_transfer import xlsx_rows  # workbook reader already in the repository

HASH = {"dialogues": "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2",
        "pacific": "96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
        "vachon": "0fbb7f496d866284b99a27c052cfd535a8c3b37e035f9a6851c63679c4ff63c8",
        "older": "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"}
TAGS = ("sw106", "sw114", "sw119", "sw061", "sw078", "sw085", "sw090")


def gated(g):
    return len(g) >= 3 and g[0] >= 220 and g[1] >= 220 and 15 <= g[2] < 160


def sharp(g):
    return gated(g) and 6 * g[2] < g[0] + g[1]


def pinned(name, path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != HASH[name]:
        raise SystemExit(f"{path.name} is not the pinned file")
    return data


def table(name, path):
    data = pinned(name, path)
    return csv.DictReader(data.decode("utf-8-sig").splitlines())


def library(path):
    """Views as in W04: a later equal call on another recorder is dropped."""
    seen, out = defaultdict(list), []
    for r in table("dialogues", path):
        if r["REC"][:5] not in TAGS:
            continue
        g = [round(float(r[f"ICI{i}"]) * 1000, 4) for i in range(1, int(r["nClicks"]))]
        if len(g) < 3 or min(g) <= 0:
            continue
        same = seen[r["REC"][:5], len(g)]
        if any(t != r["REC"][:6] and all(abs(a - b) < 2 for a, b in zip(h, g)) for t, h in same):
            continue
        same.append((r["REC"][:6], g))
        if sharp(g) and len(g) >= 6:
            out.append((r["REC"][:5], g))
    return out


def pacific(path):
    rows = []
    for line, r in enumerate(table("pacific", path), 2):
        g = [round(float(v or 0) * 1000, 4) for k, v in r.items() if k.startswith("ICI")]
        while g and g[-1] == 0:
            g.pop()
        if len(g) >= 3 and min(g) > 0:
            rows.append(dict(row=line, clan=r["clan_name"], loc=r["loc"], date=r["date"], gaps=g))
    return rows


def caribbean(book, older):
    """S28V outside W04's launch set, as T-28 selects it, and DominicaCodas 2005-2012."""
    pinned("vachon", book)
    rows = []
    for r in xlsx_rows(book, "FULL"):
        y, m, d = (int(float(r[k])) for k in ("Year", "Month", "Day"))
        if 2005 <= y <= 2016 or y == 2023 or (y, m, d) in ((2018, 5, 20), (2018, 5, 23)):
            continue
        n = int(float(r["NumClicks"]))
        g = [round(float(r.get(f"ICI{i}") or 0) * 1000, 4) for i in range(1, 41)]
        if n < 4 or min(g[:n - 1]) <= 0 or any(g[n - 1:]):
            continue
        rows.append(dict(row=r["coda#"], clan="S28V", loc=(r.get("LocName") or "").strip(), rec=r["REC"],
                         date=f"{y}-{m:02}-{d:02}", gaps=g[:n - 1]))
    seen, kept = defaultdict(list), []
    for r in rows:  # a later equal view on another recorder is dropped
        same = seen[r["date"], r["loc"], len(r["gaps"])]
        if any(k["rec"] != r["rec"] and all(abs(a - b) < 2 for a, b in zip(k["gaps"], r["gaps"])) for k in same):
            continue
        same.append(r)
        kept.append(r)
    for r in table("older", older):
        d, m, y = map(int, re.split("[/-]", r["Date"]))
        g = [round(float(r[f"ICI{i}"]) * 1000, 4) for i in range(1, int(r["nClicks"]))]
        if 2005 <= y <= 2012 and len(g) >= 3 and min(g) > 0:
            kept.append(dict(row=r["codaNUM2018"], clan="older", loc="DOM", date=f"{y}-{m:02}-{d:02}", gaps=g))
    return kept


def merges(path):
    """Neighbouring S01 calls of different roles joined at their real offset that pass as sharp sevens."""
    by, out = defaultdict(list), []
    for r in table("dialogues", path):
        g = [round(float(r[f"ICI{i}"]) * 1000, 4) for i in range(1, int(r["nClicks"]))]
        if r["REC"][:5] in TAGS and g and min(g) > 0 and not (gated(g) and len(g) >= 6):
            by[r["REC"]].append((float(r["TsTo"]) * 1000, r["Whale"], g))
    for rec, calls in by.items():
        calls.sort(key=lambda c: c[0])
        for i, (t, who, a) in enumerate(calls):
            for u, other, b in calls[i + 1:]:
                if u - t - sum(a) >= 300:
                    break
                if who == other:
                    continue
                x = sorted(list(accumulate(a, initial=0)) + list(accumulate(b, initial=u - t)))
                g = [q - p for p, q in zip(x, x[1:])]
                if len(g) >= 6 and min(g[:6]) >= 15 and sharp(g) and not any(
                        d == rec[:5] and all(abs(p - q) < 2 for p, q in zip(g, h)) for d, h in out):
                    out.append((rec[:5], g))
    return [g for _, g in out]


def near(g, lib):
    return min(max(abs(math.log(x / y)) for x, y in zip(g[3:6], h[3:6])) for _, h in lib)


def groups(rows, lib, keep):
    """Distances of controls by (clan, date)."""
    out = defaultdict(list)
    for r in rows:
        if len(r["gaps"]) in (6, 7) and not gated(r["gaps"]) and keep(r["gaps"]):
            out[r["clan"], r["date"]].append(near(r["gaps"], lib))
    return out


def sets(shape, pools, rng, reps):
    """shape: [(clan, number of calls)] for each date with eligible calls.
    A set takes one control date per eligible date, same clan where possible."""
    options = []
    for clan, m in shape:
        own = [k for k in pools if k[0] == clan and len(pools[k]) >= m]
        options.append((own if len(own) >= 5 else [k for k in pools if len(pools[k]) >= m], m))
    return [median(x for own, m in options for x in rng.sample(pools[rng.choice(own)], m)) for _ in range(reps)]


def limit(v, p):
    return sorted(v)[int(p * len(v))]


def shape_of(cases):
    count = defaultdict(int)
    for c in cases:
        count[c["clan"], c["date"]] += 1
    return [(clan, m) for (clan, _), m in sorted(count.items())]


# "any" opens differently. "short" also has a third gap in W04's range, so its
# later clicks come after an equally quick step.
KINDS = {"any": lambda g: True, "short": lambda g: 15 <= g[2] < 160}


def auc(cases, pool, rng, reps):
    """Chance that a case lies nearer than a control, with a 95% interval from resampled dates."""
    a = defaultdict(list)
    for c in cases:
        a[c["date"]].append(c["d"])
    a, b = list(a.values()), list(pool.values())

    def one(x, y):
        y = sorted(v for g in y for v in g)
        x = [v for g in x for v in g]
        return sum((len(y) - bisect_right(y, v) + len(y) - bisect_left(y, v)) / 2 for v in x) / len(x) / len(y)

    v = sorted(one(rng.choices(a, k=len(a)), rng.choices(b, k=len(b))) for _ in range(reps))
    return one(a, b), v[int(.025 * reps)], v[int(.975 * reps)]


def score(name, cases, pools, rng, reps):
    t = median(c["d"] for c in cases)
    dates = sorted({c["date"] for c in cases})
    without, gone = max((median(c["d"] for c in cases if c["date"] != x), x) for x in dates)
    rest = [c for c in cases if c["date"] != gone]
    print(f"\n{name}: {len(cases)} calls, {len(dates)} dates; T = {t:.4f}; without {gone} {without:.4f}")
    for k in KINDS:
        lim = sets(shape_of(cases), pools[k], rng, reps)
        one, five, mid = (limit(lim, p) for p in (.01, .05, .5))
        five2 = limit(sets(shape_of(rest), pools[k], rng, reps), .05)
        v = "SPECIAL" if t < one and without < five2 else "NOT SPECIAL" if t >= five else "UNRESOLVED"
        area = auc(cases, pools[k], rng, 1000)
        print(f"  against {k:5s} 1/5/50% {one:.3f} {five:.3f} {mid:.3f}; sets at or below T"
              f" {sum(x <= t for x in lim)}/{reps}; nearer than a control {area[0]:.3f}"
              f" [{area[1]:.3f}, {area[2]:.3f}]; {v}")
    return t, without


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    for name in ("dialogues", "pacific", "vachon", "older"):
        p.add_argument("--" + name, type=Path, required=True)
    p.add_argument("--calibrate", action="store_true")
    p.add_argument("--reps", type=int, default=5000)
    a = p.parse_args()
    rng = random.Random(20261222)
    lib = library(a.dialogues)
    joined = [near(g, lib) for g in merges(a.dialogues)]
    data = {"Pacific": pacific(a.pacific), "Caribbean": caribbean(a.vachon, a.older)}
    want = {"Pacific": (9, 24, 9, 87), "Caribbean": (12, 35, 17, 983)}
    print("library", len(lib), "merges", len(joined))
    if len(lib) != 30:
        raise SystemExit("Library differs from W04's 30 sharp sevens")
    case, pools = {}, {}
    for k, rows in data.items():
        gate = [r for r in rows if gated(r["gaps"])]
        seven = [r for r in gate if len(r["gaps"]) >= 6]
        n = sum(sharp(r["gaps"]) for r in seven)
        m = sum(sharp(r["gaps"]) for r in gate)
        got = (n, m, len(seven) - n, len(gate) - m)
        pools[k] = {x: groups(rows, lib, f) for x, f in KINDS.items()}
        print(k, "sharp {}/{} mild {}/{}".format(*got), "; controls",
              {x: f"{sum(map(len, v.values()))} on {len(v)} dates" for x, v in pools[k].items()})
        if got != want[k]:
            raise SystemExit("Counts differ from the published ones. Stop.")
        case[k] = seven
    if a.calibrate:
        own = [near(g, [k for k in lib if k[0] != t]) for t, g in lib]
        print("library calls against other dates, median", round(median(own), 3))
        shape = shape_of(case["Pacific"])
        print("Pacific calls per date", [m for _, m in shape])
        lim = {k: sets(shape, pools["Pacific"][k], rng, a.reps) for k in KINDS}
        ends = {k: (limit(v, .01), limit(v, .05), limit(v, .5)) for k, v in lim.items()}
        j = [median(rng.sample(joined, 18)) for _ in range(a.reps)]
        ends["merged"] = (limit(j, .01), limit(j, .05), limit(j, .5))
        for k, v in ends.items():
            print(f"  Pacific {k:6s} 1/5/50%: {v[0]:.3f} {v[1]:.3f} {v[2]:.3f}")
        for label, make in (("like the library", lambda: median(rng.choices(own, k=18))),
                            ("half merged", lambda: median(rng.choices(own, k=9) + rng.sample(joined, 9))),
                            ("all merged", lambda: median(rng.sample(joined, 18)))):
            v = [make() for _ in range(a.reps)]
            print(f"  18 calls {label}:", *(f"{k} below 1% {sum(x < ends[k][0] for x in v) / a.reps:.3f},"
                                            f" at or above 5% {sum(x >= ends[k][1] for x in v) / a.reps:.3f};"
                                            for k in ends))
        return
    for k, seven in case.items():
        for r in seven:
            r["d"] = near(r["gaps"], lib)
        t, without = score(k + " sevens, W04 opening", seven, pools[k], rng, a.reps)
        n = len(seven)
        most = max(sum(r["date"] == x for r in seven) for x in {r["date"] for r in seven})
        j = [median(rng.sample(joined, n)) for _ in range(a.reps)]
        j2 = [median(rng.sample(joined, n - most)) for _ in range(a.reps)]
        v = "NOT MERGES" if t < limit(j, .01) and without < limit(j2, .05) else \
            "LIKE MERGES" if t >= limit(j, .05) else "UNRESOLVED"
        print(f"  against merged neighbours 1/5/50% {limit(j, .01):.3f} {limit(j, .05):.3f} {limit(j, .5):.3f}; {v}")
        for x, f in (("sharp", sharp), ("mild", lambda g: not sharp(g))):
            d = [r["d"] for r in seven if f(r["gaps"])]
            print(f"  {x}: {len(d)} calls, median {median(d):.4f}, within a factor of 1.25"
                  f" {sum(y <= math.log(1.25) for y in d)}")
        for x, pool in pools[k].items():
            d = [y for g in pool.values() for y in g]
            print(f"  controls {x}: median {median(d):.4f}, within a factor of 1.25 {sum(y <= math.log(1.25) for y in d) / len(d):.3f}")
        for r in seven:
            print(f"    {r['row']} {r['clan']} {r['loc']} {r['date']} {'sharp' if sharp(r['gaps']) else 'mild'}"
                  f" clicks {len(r['gaps']) + 1} nearest {r['d']:.3f}")


if __name__ == "__main__":
    main()

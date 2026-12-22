"""Independent S19A recount from CSV. Requires outputs of quietjoin_transfer.py."""
import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from decimal import Decimal
from itertools import product
from pathlib import Path
from statistics import mean, median

# Independently rebuild ticks using decimal text, in units of 100 ns.
def ticks(s):
    return int((Decimal(s or "0") * 10**7).to_integral_value())


def read(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest() == (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    with path.open(encoding="utf-8-sig", newline="") as f:
        data = dict(enumerate(csv.DictReader(f), 2))
    for i, c in data.items():
        n = int(c["nClicks"])
        c["row"] = i
        c["g"] = [ticks(c["ICI"+str(j)]) for j in range(1, n)] if 3 <= n <= 41 else []
        if any(v <= 0 for v in c["g"]):
            c["g"] = []
        c["a"] = ticks(c["TsTo"])
        c["t"] = [c["a"] + sum(c["g"][:k]) for k in range(len(c["g"])+1)]
        c["b"] = c["t"][-1] if c["g"] else c["a"] + ticks(c["Duration"])
        c["wearer"] = c["Focal"] == "1.0" and c["Whale"] == "1" and int(c["IDN"]) > 0
        c["other"] = c["Focal"] == "0.0" and c["Whale"] == "2" and c["IDN"] == "0"
        ps = [Decimal(c["IPI"+str(j)] or "0") for j in range(1, min(n, 40)+1)]
        valid = [p for p in ps if 1 <= p <= 10]
        c["ipi"] = median(valid) if len(valid) >= 3 else None
    return data


def match(a, b, tol):
    g, h = a["g"], b["g"]
    return len(g) == len(h) and bool(g) and all(abs(x-y) < tol for x, y in zip(g, h))


def prepare(rows):
    # Explicit tag inventory, independently check the focal-count criterion.
    keep = "106a 114b 119a 061b 078a 085a 090a 091a 097a 100b 103a 115b 133a 134a"
    groups = defaultdict(list)
    mirrors = defaultdict(list)
    for tag in keep.split():
        all_day = [v for v in rows if v["Tag"][2:5] == tag[:3]]
        counts = Counter(v["Tag"][2:] for v in all_day
                         if v["g"] and v["wearer"] and "_" in v["REC"])
        assert tag == min(counts, key=lambda x: (-counts[x], x))
        chosen = [v for v in all_day if v["Tag"][2:] == tag]
        others = [v for v in all_day if v["Tag"][2:] != tag]
        repeat = Counter((v["REC"], v["a"]) for v in chosen)
        for a in chosen:
            if "_" not in a["REC"]:
                continue
            repeated = repeat[(a["REC"], a["a"])] > 1
            collision = a["wearer"] and any(b["wearer"] and match(a, b, 20000) for b in others)
            a["exclude"] = repeated or collision or not a["g"]
            groups[a["REC"]].append(a)
        for second in sorted({v["Tag"] for v in others}):
            duos = [(a, b) for b in others if b["Tag"] == second for a in chosen
                    if len(a["g"]) >= 3 and match(a, b, 10000)]
            clocks = Counter(round((b["a"]-a["a"])/10**7) for a, b in duos)
            if not clocks or max(clocks.values()) < 5:
                continue
            clock = max(clocks, key=clocks.get) * 10**7
            links = [(a, b) for a, b in duos if abs(b["a"]-a["a"]-clock) <= 15_000_000]
            for a, b in links:
                if sum(x == a or y == b for x, y in links) != 1:
                    continue
                if (a["wearer"] and b["other"]) or (a["other"] and b["wearer"]):
                    mirrors[a["row"]].append(b)
    return groups, mirrors


def alternatives(x):
    # Cut the sequence at each mark, translate its origin to x[0] and append
    # the preceding marks translated by its full duration.
    cycle = x[:-1] + [v + x[-1] - x[0] for v in x]
    return [[u - t + x[0] for u in cycle[i:i+len(x)]] for i, t in enumerate(x[:-1])]


def score(x, y):
    z = sorted(set(x).union(y))
    return max(v-u for u, v in zip(z, z[1:]))


def check(groups, mirrors, values):
    total = nrot = 0
    primary = defaultdict(list)
    for rec, calls in groups.items():
        points = [t for c in calls if c["g"] for t in c["t"]]
        if not points:
            continue
        for s in range(8):
            offset, step = s*2_500_000, 20_000_000
            t = offset + ((min(points)-offset) // step)*step
            while t + step <= max(points):
                lo, hi = t, t + step
                t = hi
                if lo < min(points) or any(v["exclude"] and v["a"] < hi and v["b"] >= lo
                                           for v in calls):
                    continue
                use = [(v, [p for p in v["t"] if lo <= p < hi]) for v in calls
                       if v["a"] < hi and v["b"] >= lo]
                use = [(v, track) for v, track in use if track]
                use.sort(key=lambda item: not item[0]["wearer"])
                if len(use) != 2:
                    continue
                (a, x), (b, y) = use
                if not a["wearer"] or not b["other"] or len(x) < 3 or len(y) < 3:
                    continue
                v = values.pop((rec, lo))
                assert (a["row"], b["row"], len(x), len(y)) == tuple(
                    int(v[k]) for k in ("focal", "other", "n", "m"))
                assert int(v["overlap"]) == (x[0] < y[-1] and x[-1] > y[0])
                assert int(v["ipi"]) == (None not in (a["ipi"], b["ipi"])
                    and abs(a["ipi"]-b["ipi"]) >= Decimal("0.1"))
                links = [f"{u['row']}/{w['row']}" for u in mirrors[a["row"]] for w in mirrors[b["row"]]
                         if u["REC"] == w["REC"] and w["IDN"] != a["IDN"]]
                assert ",".join(links) == v["paired"]
                rots = [score(p, q) for p in alternatives(x) for q in alternatives(y)]
                left = [x, [x[0]+x[-1]-p for p in x]]
                right = [y, [y[0]+y[-1]-q for q in y]]
                rev = mean(score(p, q) for p, q in product(left, right))
                assert len(rots) == int(v["rotations"])
                for k, value in zip(("obs_ms", "exp_ms", "rev_ms"), (score(x, y), mean(rots), rev)):
                    assert abs(float(v[k]) - value/10000) < 1e-9
                total += 1
                nrot += len(rots)
                if s == 0:
                    primary[rec[:6]].append((score(x, y), mean(rots), rev))
    assert not values
    obs, exp, rev = [mean(mean(r[k] for r in g) for g in primary.values())/10000 for k in range(3)]
    print("all grids, windows and rotations", total, nrot)
    print("primary dates and windows", len(primary), sum(map(len, primary.values())))
    print("observed, rotations, reversal ms", obs, exp, rev, "reduction %", 100*(1-obs/exp))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("csv", type=Path)
    p.add_argument("details", type=Path)
    args = p.parse_args()
    data = read(args.csv)
    with args.details.open(newline="") as f:
        table = list(csv.DictReader(f, delimiter="\t"))
    keyed = {(r["rec"], ticks(r["left"])): r for r in table}
    assert len(keyed) == len(table)
    check(*prepare(data.values()), keyed)


if __name__ == "__main__":
    main()

"""Does local rank identify a track across two finders? See plan.md before reuse."""
import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from statistics import median

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
AMARS = ("AMAR384", "AMAR705")


def read(name):
    with (ROOT / name).open(encoding="utf8", newline="") as f:
        yield from csv.DictReader(f)


def key(r):
    return r["recording"].removesuffix(".flac"), int(r["whale"])


def date(name):
    return name.split(".")[1][:8]


def unique(*names):
    table = {}
    for name in names:
        for r in read(name):
            k = key(r)
            if k[0].split(".")[0] not in AMARS:
                continue
            if k in table:
                raise ValueError(f"Duplicate {k} in {name}")
            table[k] = r
    return table


def load():
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        if hashlib.sha256((ROOT / name).read_bytes()).hexdigest() != digest:
            raise ValueError(f"Wrong release: {name}")
    far = unique("adeon/pace-development.csv")
    scan = unique("moves-together/range-fix/development-whales.csv", "moves-together/range-fix/test-whales.csv")
    ranged = unique("adeon/pace-ranged-2018-2020.csv")
    lengths = unique("adeon/length-development.csv")
    clear = {k: float(r["spacing"]) for k, r in lengths.items() if r["clear"] == "1" and usable(r["spacing"])}
    depth = {k: float(r["depth"]) for k, r in ranged.items() if valid(r["depth"])}
    if any(date(k[0]) != r["station_day"][-8:] for t in (far, scan, ranged) for k, r in t.items()):
        raise ValueError("Inconsistent day")
    minutes = defaultdict(set)
    for part in ("first", "vertical"):
        for r in read(f"adeon/corrected/{part}-minutes.csv"):
            old = minutes[key(r)]
            if int(r["minute"]) in old:
                raise ValueError("Duplicate minute")
            old.add(int(r["minute"]))
    return far, scan, ranged, clear, depth, {k for k in minutes if len(minutes[k]) >= 2}


def angles(source):
    """Integer hundredths of a degree, split by recording."""
    out = defaultdict(dict)
    for k, r in sorted(source.items()):
        if not valid(r["bearing"]):
            continue
        a = Decimal(r["bearing"])*100
        if a != int(a):
            raise ValueError(f"Unexpected bearing precision: {k}")
        out[k[0]][k] = int(a)
    return out


def wrap(x):
    return (x + 18000) % 36000 - 18000


def calibrate(f, s, files):
    """One source recorder. Exclude the entire date when scoring it."""
    # Look for scan = sign * far + turn. An integer weight proportional
    # to 1/(far_count * scan_count) per pair gives each file one vote.
    # Use Python integers for exact ties even if the LCM grows large.
    sizes = {n: len(f[n])*len(s[n]) for n in files}
    scale = math.lcm(*set(sizes.values()))
    votes = defaultdict(lambda: np.zeros((2, 360), dtype=object))
    turns = np.arange(-180, 180)*100
    for n in files:
        a, b = np.array(list(f[n].values())), np.array(list(s[n].values()))
        for i, sign in enumerate((1, -1)):
            delta = (b[:, None] - sign*a).ravel()
            counts = (np.abs(wrap(delta[:, None] - turns)) <= 500).sum(0)
            votes[date(n)][i] += counts.astype(object) * (scale // sizes[n])
    total = sum(votes.values())
    if len(votes) < 2:
        raise ValueError("Cannot leave out a day")
    out = {}
    for d in votes:
        best = int((total - votes[d]).argmax())
        out[d] = (1 if best < 360 else -1, (best % 360) - 180)
    return out


def costs(far, scan):
    f, s = angles(far), angles(scan)
    turns, table = {}, {}
    for recorder in AMARS:
        files = sorted(n for n in f.keys() & s.keys() if n.startswith(recorder + "."))
        fit = calibrate(f, s, files)
        turns[recorder] = Counter(fit.values())
        for n in files:
            sign, turn = fit[date(n)]
            for j, a in f[n].items():
                table[j] = {k: wrap(b-sign*a-100*turn) for k, b in s[n].items()}
    return turns, table


def match(cost, width=6, rotation=0):
    """One edge on each side before looking at depth, spacing or pace."""
    candidates = {j: [k for k, e in block.items() if abs(wrap(e-rotation*100)) <= width*100]
                  for j, block in cost.items()}
    used = Counter(k for choices in candidates.values() for k in choices)
    return {j: v[0] for j, v in candidates.items() if len(v) == 1 and used[v[0]] == 1}


def ratio(far, ranged, j, k):
    p, q = Decimal(far[j]["pace"]), Decimal(ranged[k]["pace"])
    return max(p, q)/min(p, q)


def conflicts(literal, partner, cost, rotation):
    return {j for j in literal if j in partner and j != partner[j] and abs(wrap(cost[j][j]-100*rotation)) > 4500}


def pace_check(name, eligible, conflict, partner, far, ranged):
    changes, days = [], defaultdict(list)
    for j in sorted(conflict):
        old, new = [ratio(far, ranged, j, k) for k in (j, partner[j])]
        changes.append((math.log(old), math.log(new)))
        days[date(j[0])].append(int(new < old))
    wins = sum(map(sum, days.values()))
    ties = sum(x == y for x, y in changes)
    print(f"{name}: {len(conflict)} of {len(eligible)} in {len({k[0] for k in conflict})} files, "
          f"{len(days)} dates, partner wins/ties/losses {wins}/{ties}/{len(conflict)-wins-ties}")
    if changes:
        a, b = map(median, zip(*changes))
        print(f"  median absolute log ratio, number/link {a:.5f}/{b:.5f}")
    if len(days) >= 2:
        weakest = min((wins - sum(v))/(len(changes)-len(v)) for v in days.values())
        print(f"  weakest win share omitting one date {weakest:.4f}")
    return wins


def export(literal, links, cost, bad, far, ranged, minutes):
    w = csv.writer(sys.stdout, lineterminator="\n")
    w.writerow(["recording", "far", "scan_candidate", "same_deg", "other_deg", "flag",
                "same_pace_ratio", "other_pace_ratio", "two_minutes_at_number"])
    for j in sorted(literal):
        k = links.get(j)
        w.writerow([*j, k[1] if k else "", abs(cost[j][j])/100, abs(cost[j][k])/100 if k else "",
                    int(j in bad), f"{ratio(far, ranged, j, j):.5f}",
                    f"{ratio(far, ranged, j, k):.5f}" if k else "", int(j in minutes)])


def correlations(rows, within=False, limits=False):
    """Each row: file, log spacing, depth(s). One or two depth assignments."""
    files = defaultdict(list)
    for n, x, *ys in rows:
        files[n].append([x, *ys])
    by_day, count = defaultdict(list), 0
    for n, values in sorted(files.items()):
        if within and len(values) == 1:
            continue
        m = np.array(values)
        if within:
            m -= m.mean(0)
        if limits:
            # With fixed margins only the cross-product can move. Either
            # sorting is attainable independently inside every recording.
            order = np.argsort(m[:, 0])
            m = m[order]
            z = np.sort(m[:, 1])
            m = np.column_stack([m, z[::-1], z])
        by_day[date(n)].extend(m)
        count += 1
    if not by_day:
        print("  no rows")
        return
    n = len(by_day)
    rng = np.random.default_rng(0)
    draws = rng.integers(0, n, size=(2000, n))
    weights = np.vstack([np.ones(n)] + [np.bincount(d, minlength=n) for d in draws])
    stats = []
    for d in sorted(by_day):
        q = np.array(by_day[d])
        # All rows from one date always travel together.
        x, y = q[:, :1], q[:, 1:]
        stats.append(np.array([np.full(y.shape[1], len(q)), np.full(y.shape[1], x.sum()),
                               y.sum(0), np.full(y.shape[1], (x*x).sum()), (y*y).sum(0), (x*y).sum(0)]))
    z = np.array(stats)
    N, X, Y, XX, YY, XY = (weights @ z[:, i, :] for i in range(6))
    vx, vy = XX-X*X/N, YY-Y*Y/N
    ok = (vx > 0) & (vy > 0)
    R = np.divide(XY-X*Y/N, np.sqrt(np.maximum(0., vx*vy)),
                  out=np.full(N.shape, np.nan), where=ok)
    mode = "within" if within else "pooled"
    print(f"  {mode}, {int(N[0, 0])} rows, {count} files, {n} dates")
    if limits:
        print(f"    fixed roster extrema [{R[0,1]:+.6f}, {R[0,2]:+.6f}]")
    pairs = [("r", R[:, 0])]
    if not limits and R.shape[1] == 2:
        pairs = [("by number", R[:, 0]), ("by bearing", R[:, 1]), ("change", R[:, 1]-R[:, 0])]
    for label, draw in pairs:
        good = draw[1:][np.isfinite(draw[1:])]
        lo, hi = np.percentile(good, [2.5, 97.5], method="linear") if len(good) else (np.nan, np.nan)
        print(f"    {label} {draw[0]:+.6f} ({lo:+.6f}, {hi:+.6f}), undefined {2000-len(good)}")


def report(label, rows, limits=False):
    print(label)
    for within in (False, True):
        correlations(rows, within, limits)


def same_track(literal):
    files = {n for n, i in literal}
    data = []
    for r in read("depth-elsewhere/size-escarpment.csv"):
        n = f"AMAR{r['deployment'][-3:]}.{r['file']}Z"
        if not n.startswith(("AMAR384.", "AMAR705.")):
            raise ValueError("Expected a Blake recording")
        if usable(r["spacing"]) and valid(r["depth"]):
            data.append((n, math.log(float(r["spacing"])), float(r["depth"])))
    report("T-2559, same scan track", data)
    report("T-2559, same scan track, files also used by T-1978", [r for r in data if r[0] in files])


def valid(x):
    return bool(x) and math.isfinite(float(x))


def usable(x):
    return valid(x) and float(x) > 0


def run(export_only=False):
    far, scan, ranged, clear, depth, minutes = load()
    turns, cost = costs(far, scan)
    literal = set(clear) & set(depth)
    covered = {j for j in literal if j in cost and j in cost[j]}
    intervals = {k for k in depth if usable(ranged[k]["pace"])}
    eligible = {j for j in covered & intervals if usable(far[j]["pace"])}
    if not export_only:
        print("Literal, both bearings, both intervals:", len(literal), len(covered), len(eligible))
        print("T-2991 two minutes with spacing:", len(literal & minutes))
        for rec, t in turns.items():
            print(rec, "omitted dates by (sign, turn):", sorted(t.items()))
    for width, rotation in [(6, 0), (3, 0), (10, 0), (6, 90)]:
        graph = match(cost, width, rotation)
        with_pace = {j: k for j, k in graph.items() if k in intervals}
        bad = conflicts(eligible, with_pace, cost, rotation)
        if export_only:
            export(eligible, with_pace, cost, bad, far, ranged, minutes)
            return
        sample = set(graph) & literal
        print(f"{width} deg, rotation {rotation}: {len(sample)} candidates among literal rows, "
              f"{len(sample & with_pace.keys())} with depth/pace, "
              f"{sum(j != graph[j] and j in with_pace for j in sample)} different")
        pace_check("All", literal, bad, with_pace, far, ranged)
        passed = len(bad) >= 10 and len({date(j[0]) for j in bad}) >= 5
        for rec in AMARS:
            rows = {j for j in literal if j[0].startswith(rec + ".")}
            wins = pace_check(rec, rows, rows & bad, with_pace, far, ranged)
            if rows & bad and 2*wins <= len(rows & bad):
                passed = False
        print(f"  T-2991 conflicts with two minutes by number: {len(bad & minutes)}")
        if (width, rotation) == (6, 0):
            print("  systematic by plan:", passed)
            links = {j: k for j, k in graph.items() if k in depth and j in clear}
            print("  examples (file, far, scan, literal/partner deg, far/literal/partner pace)")
            for j in sorted(bad)[:3]:
                k = links[j]
                print("   ", *j, k[1], abs(cost[j][j])/100, abs(cost[j][k])/100,
                      far[j]["pace"], ranged[j]["pace"], ranged[k]["pace"])
    report("T-1978 by number", [(j[0], math.log(clear[j]), depth[j]) for j in sorted(literal)], True)
    report("Bearing, all links", [(j[0], math.log(clear[j]), depth[k]) for j, k in sorted(links.items())])
    report("Bearing and pace ratio at most 1.02", [(j[0], math.log(clear[j]), depth[k])
           for j, k in sorted(links.items()) if k in intervals and usable(far[j]["pace"])
           and ratio(far, ranged, j, k) <= Decimal("1.02")])
    report("Same far tracks", [(j[0], math.log(clear[j]), depth[j], depth[links[j]])
           for j in sorted(literal & links.keys())])
    same_track(literal)


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--links"]):
        raise SystemExit("usage: audit.py [--links]")
    run(bool(sys.argv[1:]))

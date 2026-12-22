"""T-399. Shape at re-entry on the three transfer dates."""
import sys
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, median

sys.path.insert(0, str(Path(__file__).resolve().parent))
from gap_transfer import DEV, TEST, MS, load


def select(data, tag):
    rivals = [c.gaps[:2] for key in data if key != tag and key[:3] == tag[:3]
              for c in data[key] if c.focal and len(c.t) >= 3]

    def disputed(c):
        x, y = c.gaps[:2]
        return any(max(abs(x-u), abs(y-v)) <= 2*MS for u, v in rivals)

    groups = defaultdict(list)
    counts = Counter()
    for c in data[tag]:
        groups[c.rec].append(c)
    for rec, calls in groups.items():
        marks = [(c.row, t) for c in calls for t in c.t]
        starts = Counter(c.t[0] for c in calls)
        seq = sorted(calls, key=lambda c: c.t[0])

        def clash(c, clicks, end):
            return any(i != c.row and t <= end and abs(t-u) <= 2*MS
                       for u in clicks for i, t in marks)

        for p, a, b in zip(seq, seq[1:], seq[2:]):
            counts["windows"] += 1
            if not (p.focal and not a.focal and b.focal):
                continue
            counts["roles"] += 1
            if any(starts[c.t[0]] > 1 for c in (p, a, b)):
                counts["ties"] += 1
            elif not all(50*MS <= y.t[0]-x.t[0] <= 6000*MS for x, y in ((p, a), (a, b))):
                counts["lag"] += 1
            elif min(len(p.t), len(a.t)) < 4:
                counts["short"] += 1
            elif p.t[3]+20*MS > a.t[0]:
                counts["late P"] += 1
            elif a.t[3]+20*MS > b.t[0]:
                counts["late A"] += 1
            elif any(clash(c, c.t[:4], b.t[0]) for c in (p, a, b)):
                counts["collision"] += 1
            elif disputed(p):
                counts["dispute"] += 1
            elif len(b.t) < 4:
                counts["missing"] += 1
            else:
                counts["scored"] += 1
                yield p, a, b, disputed(b), clash(b, b.t[1:4], b.t[3]+2*MS)
    print("screen", tag, len(data[tag]), dict(counts))


def score(data, tag, typical):
    tests = list(select(data, tag))
    for p, a, b, dispute, collision in tests:
        other = [v.ratio for _, v, w, *_ in tests if b != w and w.rec == b.rec]
        x, y, z = p.ratio, a.ratio, b.ratio

        def loss(q):
            return abs((3*x+q)/4-z)

        def floor(q):
            return abs(median([x, q, z])-z)

        errors = (abs(x-z), loss(y), loss(typical), mean(map(loss, other or [y])),
                  floor(y), mean(map(floor, other or [y])))
        print("case", tag, b.rec, p.row, a.row, b.row, len(other), int(dispute),
              int(collision), *map(float, (x, y, z, *errors)))
        keys = tuple((b.rec, c.row) for c in (p, a, b))
        yield errors, x-z, y-x, not (dispute or collision), keys, bool(other)


def influence(view, groups):
    for unit in ("none", "row", "recording"):
        def keys(r):
            return r[4] if unit == "row" else (r[4][0][0],)

        drops = {k for g in groups for r in g for k in keys(r)} if unit != "none" else {None}
        stats = []
        for k in drops:
            by_date = []
            for g in groups:
                keep = [r for r in g if k not in keys(r)]
                if keep:
                    excess = mean(r[0][1]-r[0][0] for r in keep)
                    slope = mean(v if u > 0 else -v if u < 0 else abs(v)
                                 for _, u, v, *_ in keep)
                    by_date.append((excess, slope))
            stats.append((*map(mean, zip(*by_date)), len(by_date)))
        costs, slopes, dates = zip(*stats)
        print("influence", view, unit, len(drops), sum(n < 3 for n in dates),
              *map(float, (min(costs), max(costs), min(slopes), max(slopes))))


def report(label, groups):
    days = [g for g in groups if g]
    if not days:
        print(label, 0)
        return
    sizes = [sum(r[-1] for r in g) for g in days]
    daily = [tuple(map(mean, zip(*(r[0] for r in g)))) for g in days]
    e = tuple(map(mean, zip(*daily)))
    knots = {F(0), F(1)}
    for g in days:
        knots.update(-u/v for _, u, v, *_ in g if v and 0 < -u/v < 1)
    best, weight = min((mean(mean(abs(u+w*v) for _, u, v, *_ in g) for g in days), w)
                       for w in knots)
    print(label, sum(map(len, days)), len(days), sum(sizes), sum(bool(n) for n in sizes),
          sum(d[1] < d[0] for d in daily), *map(float, e),
          *map(float, (e[0]-e[4], e[0]-e[5], e[0]-best, weight)))


if __name__ == "__main__":
    data = load(Path(sys.argv[1]), Path(sys.argv[2]))
    typical = median(c.ratio for t in DEV for c in data[t] if c.focal and len(c.t) >= 4)
    print("typical", float(typical))
    results = {t: list(score(data, t, typical)) for t in TEST+["140a"]}
    for t, g in results.items():
        report(t, [g])
    main = [results[t] for t in TEST]
    report("primary", main)
    report("clean", [[r for r in g if r[3]] for g in main])
    report("alternate", [results[t] for t in ("103a", "140a", "143a")])
    for t in TEST:
        report("omit-"+t, [results[k] for k in TEST if k != t])
    influence("primary", main)
    influence("alternate", [results[t] for t in ("103a", "140a", "143a")])

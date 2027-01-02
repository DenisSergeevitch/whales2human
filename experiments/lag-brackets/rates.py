"""Reused S19A links. Exact rational arithmetic until display."""
import argparse
import csv
import hashlib
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
# Each pair string is XY. All coordinates in seconds unless noted.
PAIRS = {("sw119a", "sw119b"): "2014-04-29", ("sw078a", "sw078c"): "2015-03-19",
         ("sw090a", "sw090b"): "2015-03-31", ("sw091a", "sw091b"): "2015-04-01"}
GROUP = dict(zip(PAIRS.values(), (1, 2, 3, 3)))


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def verify(folder):
    for base, manifest in ((folder, "input.sha256"), (ROOT, "repo.sha256")):
        for line in (HERE/manifest).read_text().splitlines():
            digest, name = line.split()
            if hashlib.sha256((base/name).read_bytes()).hexdigest() != digest:
                raise ValueError(name)


def mean(values):
    seq = list(values)
    return sum(seq, Q(0))/len(seq)


@dataclass(frozen=True)
class Call:
    day: str
    side: bool
    sign: int
    ids: tuple
    X: tuple
    Y: tuple
    axis: str = "credited"

    @property
    def d(self):
        return 1000*median(b-a for a, b in zip(self.X[:5], self.Y[:5]))

    @property
    def time(self):
        if self.axis == "original":
            return mean(self.X[:5])
        if self.axis == "median-x" or self.sign == 1:
            return median(self.X[:5])
        return median(self.Y[:5])

    @property
    def spans(self):
        return self.X[4]-self.X[0], self.Y[4]-self.Y[0]

    @property
    def stretch(self):
        sx, sy = self.spans
        return 1000*self.sign*(sy-sx)/(sx if self.sign == 1 else sy)


@dataclass(frozen=True)
class Triple:
    left: Call
    mid: Call
    right: Call

    @property
    def x(self):
        return self.mid.stretch

    @property
    def y(self):
        return self.left.sign*(self.right.d-self.left.d)/(self.right.time-self.left.time)

    @property
    def ids(self):
        return {r.ids for r in (self.left, self.mid, self.right)}

    def certified(self, e):
        a, b = self.mid.spans
        return (min(a, b, self.right.time-self.left.time)*1000 > 2*e
                and abs(a-b)*1000 > 4*e and abs(self.right.d-self.left.d) > 4*e)


def select(folder, axis="credited"):
    verify(folder)
    bad = {int(r["line"]) for r in read(ROOT/"experiments/s19a-rows/rows.csv")}
    source = {i: r for i, r in enumerate(read(folder/"retag.csv"), 2)}
    links = [r for r in read(ROOT/"tools/coda-pairs.csv") if r["table"] == "S19A"]
    print("S19A", len(source), "links", len(links), "listed faults", len(bad))
    counts = defaultdict(Counter)
    calls = []
    for r in links:
        tags = r["tag"], r["other_tag"]
        if tags not in PAIRS:
            continue
        day = PAIRS[tags]
        c = counts[day]
        c["links"] += 1
        ids = int(r["line"]), int(r["other_line"])
        rows = [source[i] for i in ids]
        assert tuple(u["Tag"] for u in rows) == tags
        if int(r["part"]) or r["click_twice"] or bad.intersection(ids):
            c["fault"] += 1
            continue
        if r["usual_rule"] != "1":
            c["gaps"] += 1
            continue
        marks = [tuple(itertools.accumulate([Q(u["TsTo"])]+[Q(u[f"ICI{k}"])
                 for k in range(1, int(u["nClicks"]))])) for u in rows]
        a, b = marks
        assert len(a) == len(b)
        if any(len(t) < 5 or t[4]-t[0] > 2 or min(j-i for i, j in zip(t, t[1:])) < Q(".015")
               for t in marks):
            c["clicks"] += 1
            continue
        f = tuple(u["Focal"] for u in rows)
        if f not in (("1.0", "0.0"), ("0.0", "1.0")):
            c["credit"] += 1
            continue
        if (tags[1] == "sw078c" and b[-1] > 16346) or (tags[0] == "sw091a" and a[0] < 6432 <= a[-1]):
            c["skip"] += 1
            continue
        c["kept"] += 1
        c["marks"] += len(a)
        calls.append(Call(day, tags[0] == "sw091a" and a[0] >= 6432, 1 if f[0] == "1.0" else -1, ids, a, b, axis))
    for day in sorted(counts):
        print(day, dict(counts[day]))
    assert len(set(i for m in calls for i in m.ids)) == 2*len(calls)
    return sorted(calls, key=lambda m: (m.day, m.X[0], m.ids))


def bracket(calls, radius=10, opposite=False):
    def precedes(l, r):
        return min(r.X[0]-l.X[-1], r.Y[0]-l.Y[-1]) >= Q(".2")
    out = []
    for m in calls:
        pool = [u for u in calls if (u.day, u.side) == (m.day, m.side)
                and (u.sign != m.sign) == opposite and abs(u.X[0]-m.X[0]) <= radius]
        left = [u for u in pool if precedes(u, m)]
        right = [u for u in pool if precedes(m, u)]
        if left and right:
            out.append(Triple(min(left, key=lambda u: (-u.X[0], u.ids[0])), m,
                              min(right, key=lambda u: (u.X[0], u.ids[0]))))
    return out


def disjoint(triples):
    used = set()
    out = []
    for z in sorted(triples, key=lambda v: (v.mid.day, v.right.X[0], v.mid.ids[0], v.left.ids[0])):
        if used.isdisjoint(z.ids):
            out.append(z)
            used.update(z.ids)
    return out


def agree(x, y):
    return int(x*y > 0) if x*y else Q(1, 2)


def stats(seq):
    def avg(f):
        return mean(f(q) for q in seq)
    return (avg(lambda z: abs(z.y)), avg(lambda z: abs(z.y-z.x)), avg(lambda z: abs(z.y+z.x)),
            avg(lambda z: abs(z.y)-abs(z.y-z.x)), avg(lambda z: agree(z.x, z.y)))


def by_day(items):
    days = defaultdict(list)
    for x in items:
        days[x.mid.day].append(x)
    return dict(sorted(days.items()))


def aggregate(values):
    groups = defaultdict(list)
    for day, score in values.items():
        groups[GROUP[day]].append(score)
    return {g: mean(seq) for g, seq in sorted(groups.items())}


def weighted(days, f):
    return mean(aggregate({day: mean(map(f, seq)) for day, seq in days.items()}).values())


def show(values):
    return " ".join(f"{float(x):.7f}" for x in values)


def report(name, triples):
    days = by_day(triples)
    print("\n"+name, "middles", len(triples), "unique calls", len(set.union(*(z.ids for z in triples))))
    print("date middles unique zero literal opposite gain sign")
    table = {}
    for d, seq in days.items():
        table[d] = stats(seq)
        print(d, len(seq), len(set.union(*(z.ids for z in seq))), show(table[d]))
    summary = [aggregate({d: v[j] for d, v in table.items()}) for j in range(5)]
    overall = [mean(q.values()) for q in summary]
    print("equal groups", show(overall))
    print("gains by group", show(summary[3].values()))
    print("omit one group", show(mean(v for k, v in summary[3].items() if k != j) for j in summary[3]))
    return overall, summary[3]


def ordering(days):
    scores = {}
    print("\nDisjoint pairs of triples within 120 s")
    for day, seq in days.items():
        comp = [agree(a.x-b.x, a.y-b.y) for a, b in itertools.combinations(seq, 2)
                if (a.mid.side, a.mid.sign) == (b.mid.side, b.mid.sign) and a.ids.isdisjoint(b.ids)
                and abs(a.mid.X[0]-b.mid.X[0]) <= 120]
        if comp:
            scores[day] = mean(comp)
        print(day, len(comp), "pairs, wins ties losses", comp.count(1), comp.count(Q(1, 2)),
              comp.count(0), show([scores[day]]) if comp else "-")
    groups = aggregate(scores)
    print("order by group", {k: round(float(v), 7) for k, v in groups.items()},
          "equal groups", show([mean(groups.values())]) if groups else "-")
    return sum(v > Q(1, 2) for v in groups.values())


def reciprocal(calls, days):
    flipped = {q.mid.ids: q for q in bracket(calls, opposite=True)}
    print("\nReciprocal cases: n, agreement between references, x with same, x with opposite")
    for d, seq in days.items():
        pairs = [(p, flipped[p.mid.ids]) for p in seq if p.mid.ids in flipped]
        print(d, len(pairs), show([mean(agree(p.y, q.y) for p, q in pairs),
              mean(agree(p.x, p.y) for p, _ in pairs), mean(agree(p.x, q.y) for p, q in pairs)]) if pairs else "-")


def synthetic():
    # Y-X = 3 s + t * rate, with X on its own time axis.
    def make(start, rate, sign=1, axis="credited"):
        a = tuple(Q(start)+Q(i, 4) for i in range(5))
        b = tuple(v+3+v*rate for v in a)
        return Call("test", False, sign, (start, -start), a, b, axis)
    for sign, rate in itertools.product((1, -1), map(Q, ("-.001", "0", ".001"))):
        t = Triple(*(make(j, rate, sign) for j in (0, 3, 6)))
        target = sign*1000*rate/(1 if sign == 1 else 1+rate)
        assert t.x == t.y == target
        # The review example has exact 200 ms X gaps. Leave 10 ms
        # extra per gap for a contracting Y clock.
        marks = [(0, 184, 186, 188, 190), (210, 212, 214, 216, 218),
                 (238, 240, 242, 244, 428)]
        def uneven(i, row, axis):
            a = tuple(Q(v+i*(rate < 0), 100) for v in row)
            b = tuple(3+v*(1+rate) for v in a)
            return Call("test", False, sign, (i, -i), a, b, axis)
        for axis in ("original", "median-x", "credited"):
            q, = bracket([uneven(i, row, axis) for i, row in enumerate(marks)])
            assert q.x == target
            if axis == "original" and sign == 1 and rate > 0:
                assert q.y == Q(10, 23) and abs(q.x-q.y) > abs(q.y)
            if axis == "median-x":
                assert q.y == sign*1000*rate
            if axis == "credited":
                assert q.x == q.y
    a, b, c = [make(i, Q(0)) for i in (0, 3, 6)]
    late = Call(b.day, b.side, b.sign, b.ids, b.X, b.Y[:-1]+(b.Y[-1]+Q(".001"),))
    assert Triple(a, late, c).x == 1 and Triple(a, late, c).y == 0
    print("synthetic offsets, rates and fifth-click error OK")


def run(folder, axis):
    synthetic()
    if axis != "original":
        print("unequal spacing OK, reference axis", axis)
    calls = select(folder, axis)
    main = bracket(calls)
    days = by_day(main)
    overall, gains = report("main", main)
    wide, _ = report("20 s", bracket(calls, 20))
    sparse, _ = report("no call twice", disjoint(main))
    print("\nBest common scale with outcomes visible")
    grid = {Q(0), Q(1)} | {q.y/q.x for q in main if q.x and 0 <= q.y/q.x <= 1}
    loss, scale = min((weighted(days, lambda z: abs(z.y-k*z.x)), k) for k in grid)
    print("scale error gain", show((scale, loss, overall[0]-loss)))
    print("mean gain with added common rate", show([weighted(days, lambda z:
          (abs(z.y+1)+abs(z.y-1))/2-abs(z.y-z.x))]))
    passes = ordering(days)
    reciprocal(calls, days)
    print("\nSign and sensitivity: wins ties losses, certified agreements/contradictions at .1 and 1 ms")
    for d, seq in [*days.items(), ("all", main)]:
        signs = [agree(z.x, z.y) for z in seq]
        print(d, signs.count(1), signs.count(Q(1, 2)), signs.count(0),
              *(sum(z.certified(e) and agree(z.x, z.y) == v for z in seq)
                for e in (Q(".1"), Q(1)) for v in (1, 0)))
    for f in (min, max):
        z = f(main, key=lambda a: abs(a.y)-abs(a.y-a.x))
        print("example", z.left.ids, z.mid.ids, z.right.ids, "x y", show([z.x, z.y]))
    print("middle X row numbers")
    for day, seq in days.items():
        print(day, *(z.mid.ids[0] for z in seq))
    ok = min(gains.values()) > 0 and min(wide[3], sparse[3]) > 0 and overall[4] >= Q(".6") and passes >= 2
    print("decision", "insufficient" if len(gains) < 3 or len(main) < 30 else "passes" if ok else "retire")


def options():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path)
    axis = parser.add_mutually_exclusive_group()
    for name in ("original", "median-x"):
        axis.add_argument("--"+name, dest="axis", action="store_const", const=name)
    args = parser.parse_args()
    return args.folder, args.axis or "credited"


if __name__ == "__main__":
    run(*options())

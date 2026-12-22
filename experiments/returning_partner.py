"""Two-candidate forecast from an opening change. See returning-partner-plan.md."""
import argparse
import csv
import hashlib
import itertools
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean

SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
REPLAY = "sw091b sw097a sw100b sw103a sw115b sw133b sw134a".split()
FLAGS = dict(sw106a=30655, sw114b=23390, sw119a=33470,
             sw061b=26830, sw078a=35600, sw085a=34260)
S = 1_000_000


@dataclass(frozen=True)
class Mark:
    line: int
    group: tuple
    role: int
    t: int
    g: int
    h: int
    ipi: tuple

    @property
    def third(self):
        return self.t + self.g + self.h

    @property
    def valid(self):
        return 15_000 <= min(self.g, self.h) and max(self.g, self.h) <= 600_000


@dataclass(frozen=True)
class Forecast:
    a: Mark
    x: Mark
    f: Mark
    recent: Mark
    older: Mark
    change: bool
    stale: bool | None

    @property
    def other(self):
        return self.recent.role if self.f.role == self.older.role else self.older.role

    @property
    def prediction(self):
        return self.other if self.change else self.f.role


def read(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S19A table")
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            if r["Tag"] not in DEV + REPLAY:
                continue
            key = r["Tag"], r["REC"], r["Bout"]
            t, g, h = [round(Decimal(r[k]) * S) for k in ("TsTo", "ICI1", "ICI2")]
            ipi = tuple(sorted(Decimal(r[f"IPI{j}"]) for j in (1, 2, 3)))
            groups[key].append(Mark(i, key, int(r["Whale"]), t, g, h, ipi))
    for v in groups.values():
        v.sort(key=lambda m: (m.t, m.line))
    return groups


def changed(a, b):
    # Compare normalized opening gaps by integer cross-products.
    for u, v in ((a.g, b.g), (a.h, b.h)):
        x, y = u * (b.g+b.h), v * (a.g+a.h)
        if 20*max(x, y) > 23*min(x, y):
            return True
    return False


def forecast(a, marks):
    if not a.valid:
        return "invalid A"
    window = [m for m in marks if a.t-30*S <= m.t <= a.third]
    if len(set(m.t for m in window)) != len(window):
        return "tied"
    if window[-1].line != a.line:
        return "early onset"
    prev = window[:-1]
    others = {}
    anchors = []
    for j in reversed(range(len(prev))):
        x = prev[j]
        if x.role == a.role:
            anchors.append(j)
        else:
            others.setdefault(x.role, x)
    if len(others) < 2:
        return "too few candidates"
    recent, older = list(others.values())[:2]
    if not anchors:
        return "no X"
    j = anchors[0]
    x = prev[j]
    if not x.valid:
        return "invalid X"
    if j+1 == len(prev):
        return "A followed X"
    f = prev[j+1]
    if f.role not in (recent.role, older.role):
        return "other prior follower"
    if not 100_000 <= f.t-x.third <= 4*S:
        return "prior timing"
    z = prev[anchors[1]] if len(anchors) >= 2 else None
    stale = changed(x, z) if z is not None and z.valid else None
    return Forecast(a, x, f, recent, older, changed(a, x), stale)


def outcome(q, future):
    if not future or future[0].t > q.a.third + 4*S:
        return "no timely onset"
    m = future[0]
    if len(future) >= 2 and future[1].t == m.t:
        return "tied outcome"
    if m.t < q.a.third + 100_000:
        return "too early"
    if m.role == q.a.role:
        return "same sender"
    if m.role not in (q.recent.role, q.older.role):
        return "outside pair"
    return m


def audit(q, y, literal=False):
    """Nested tiers. IPIs are used only after scoring."""
    def pulse(m):
        u, v, w = m.ipi
        if u <= 0 or w-u > Decimal(".10") or (not literal and w == 65535):
            return None
        return v

    refs = {m.role: pulse(m) for m in (q.a, q.recent, q.older)}
    if None in refs.values() or any(abs(u-v) < Decimal(".25")
                                   for u, v in itertools.combinations(refs.values(), 2)):
        return 0

    def follows(m):
        v = pulse(m)
        return (v is not None and abs(v-refs[m.role]) <= Decimal(".10")
                and all(abs(v-val) >= Decimal(".25") for r, val in refs.items() if r != m.role))

    if not follows(y):
        return 1
    return 3 if follows(q.x) and follows(q.f) else 2


def select(groups, tags):
    before, after = Counter(), Counter()
    scores, decisions, used = [], [], set()
    for key in sorted(groups, key=lambda k: (tags.index(k[0]) if k[0] in tags else 99, k[1:])):
        if key[0] not in tags:
            continue
        v = groups[key]
        for j, a in enumerate(v):
            q = forecast(a, v)
            if forecast(a, [x for x in v if x.t <= a.third]) != q:
                raise ValueError("Forecast used later starts")
            if isinstance(q, str):
                before[q] += 1
                continue
            before["forecast"] += 1
            y = outcome(q, v[j+1:])
            status = y if isinstance(y, str) else "scored"
            after[q.change, status] += 1
            decisions.append((q, y))
            if isinstance(y, str):
                continue
            ids = {x.line for x in (a, q.x, q.f, q.recent, q.older, y)}
            fresh = used.isdisjoint(ids)
            if fresh:
                used.update(ids)
            scores.append((q, y, fresh))
    print("All anchors", sum(before.values()), dict(before))
    for b in (False, True):
        print("change", b, {s: n for (flag, s), n in after.items() if flag == b})
    return scores, decisions


def by(rows, key):
    ans = defaultdict(list)
    for row in rows:
        ans[key(row)].append(row)
    return ans


def day(row):
    return row[0].a.group[0]


def hits(rows):
    rules = (lambda q: q.prediction, lambda q: q.f.role, lambda q: q.recent.role)
    return [sum(isinstance(y, Mark) and rule(q) == y.role for q, y, *_ in rows)
            for rule in rules]


def compare(label, rows, detail=False):
    dates = by(rows, day)
    print(label, "N", len(rows), "dates", len(dates), "cue / follower / recent", hits(rows))
    if not rows:
        return
    rates, gains = [], {}
    for d, v in dates.items():
        h = hits(v)
        rates.append([Fraction(100*x, len(v)) for x in h])
        gains[d] = rates[-1][0]-rates[-1][1]
        if detail:
            print("  ", d, "N", len(v), "groups", len(set(x[0].a.group for x in v)),
                  "hits", h, "changed", sum(q.change for q, _, _ in v),
                  "won", sum(q.change and q.prediction == y.role for q, y, _ in v))
    agg = [mean(v) for v in zip(*rates)]
    print("  equal-date %", [round(float(x), 3) for x in agg],
          "gains pp", [round(float(agg[0]-x), 3) for x in agg[1:]])
    if detail and len(dates) > 1:
        print("  omit one vs F", {d: round(float((sum(gains.values())-x)/(len(gains)-1)), 3)
                                   for d, x in gains.items()})
        n = sum(sum(a*b for a, b in zip(signs, gains.values())) >= sum(gains.values())
                for signs in itertools.product((-1, 1), repeat=len(gains)))
        print("  sign tail", n, "/", 2**len(gains))


def probe(rows, groups):
    def order(q):
        counts = Counter(m.role for m in groups[q.a.group] if q.a.t-30*S <= m.t < q.a.t)
        a, b = counts[q.recent.role], counts[q.older.role]
        return (a > b)-(a < b)

    def popular(q):
        return q.recent.role if order(q) >= 0 else q.older.role

    def summary(v):
        return [len(v), sum(q.f.role == y.role for q, y, _ in v),
                sum(popular(q) == y.role for q, y, _ in v),
                sum(q.recent.role == y.role for q, y, _ in v)]

    print("post-score N / F / frequent / recent", summary(rows))
    print("  by tag", {k: summary(v) for k, v in by(rows, day).items()})
    for name, check in [
            ("different from recent", lambda q: q.f.role != q.recent.role),
            ("different from frequent", lambda q: q.f.role != popular(q)),
            ("strictly less frequent", lambda q: q.f.role != popular(q) and order(q) != 0)]:
        data = [r for r in rows if check(r[0])]
        print(" ", name, summary(data), {k: summary(v) for k, v in by(data, day).items()})
    strata = by(rows, lambda r: (r[0].a.group, r[0].a.role, r[0].recent.role,
                                  r[0].older.role, order(r[0])))
    pairs = defaultdict(list)
    mixed = 0
    for v in strata.values():
        if len(set(q.f.role for q, _, _ in v)) != 2:
            continue
        mixed += 1
        for q, y, _ in v:
            hits = sum(t.f.role == y.role for t, _, _ in v if t.a.line != q.a.line)
            pairs[q.a.group[0]].append((int(q.f.role == y.role), Fraction(hits, len(v)-1)))
    print("  mixed local strata", mixed, "N / F / decoys", {
        k: (len(v), sum(a for a, _ in v), round(float(sum(b for _, b in v)), 4))
        for k, v in pairs.items()})


def turn_order(rows, groups):
    """Retrospective control on exactly the original F-selected sample."""
    gains, totals = [], Counter()
    for tag, sample in by(rows, day).items():
        tally = Counter()
        for q, y, _ in sample:
            middle = [m.role for m in groups[q.a.group] if q.x.t < m.t < q.a.t]
            pick = q.recent.role if len(middle) == 1 else q.older.role
            correct = q.f.role == y.role
            tally.update(dict(n=1, follower=correct, order=pick == y.role,
                              agree=pick == q.f.role,
                              abab=correct and len(middle) == 1,
                              abcab=correct and len(middle) == len(set(middle)) == 2,
                              four=len(set(middle)) >= 3))
        print("  order", tag, {k: int(x) for k, x in tally.items()})
        totals.update(tally)
        gains.append(Fraction(100*(tally["follower"]-tally["order"]), len(sample)))
    print("order totals", dict(totals), "F minus order pp",
          round(float(mean(gains)), 4) if gains else "NA")


def run(groups, tags, cases):
    rows, decisions = select(groups, tags)
    compare("primary", rows, True)
    compare("all decisions (yield)", decisions)
    for b in (False, True):
        v = [(q, y, m) for q, y, m in rows if q.change == b]
        print("change", b, "switches", sum(y.role != q.f.role for q, y, _ in v), "/", len(v),
              "by tag", {d: (sum(y.role != q.f.role for q, y, _ in g), len(g))
                         for d, g in by(v, day).items()})
    if tags == DEV:
        compare("omit Mar 2", [r for r in rows if day(r) != "sw061b"])
        compare("release flags", [r for r in rows if day(r) in FLAGS
                                  and r[1].t < S*(FLAGS[day(r)]-30)])
    compare("disjoint", [r for r in rows if r[2]])
    compare("300 ms", [r for r in rows if r[1].t-r[0].a.third >= 300_000])
    stale = [r for r in rows if r[0].stale is not None]
    compare("stale common", stale)
    if stale:
        def old(q):
            return q.other if q.stale else q.f.role
        gain = [mean(int(q.prediction == y.role)-int(old(q) == y.role) for q, y, _ in v)
                for v in by(stale, day).values()]
        print("  stale hits", sum(old(q) == y.role for q, y, _ in stale),
              "cue vs stale pp", round(100*mean(gain), 3))
    strata = by(rows, lambda r: (r[0].a.group, r[0].a.role, r[0].f.role, r[0].other))
    contrasts = defaultdict(list)
    matched_n = 0
    for v in strata.values():
        arms = by(v, lambda r: r[0].change)
        if len(arms) == 2:
            matched_n += len(v)
            a, b = [mean(y.role != q.f.role for q, y, _ in arms[flag]) for flag in (True, False)]
            contrasts[day(v[0])].append(a-b)
    print("matched N", matched_n, "strata", sum(map(len, contrasts.values())),
          "switch rate pp", {d: round(100*mean(x), 3) for d, x in contrasts.items()},
          round(100*mean(map(mean, contrasts.values())), 3) if contrasts else "NA")
    for literal in (False, True):
        print("literal", literal, "IPI at least tiers 1/2/3",
              [sum(audit(q, y, literal) >= i for q, y, _ in rows) for i in (1, 2, 3)])
    for i in (1, 2, 3):
        compare(f"IPI tier {i}", [r for r in rows if audit(r[0], r[1]) >= i])
    probe(rows, groups)
    turn_order(rows, groups)
    if cases:
        for q, y in decisions:
            print("decision", q.a.group[0], q.a.line, q.x.line, q.f.line, q.recent.line,
                  q.older.line, int(q.change), q.prediction, y if isinstance(y, str) else
                  (y.line, y.role, audit(q, y)), sep="\t")
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("table", type=Path)
    p.add_argument("--cases", action="store_true")
    args = p.parse_args()
    groups = read(args.table)
    for tags in (DEV, REPLAY):
        print("Development" if tags == DEV else "Separate replay")
        run(groups, tags, args.cases)

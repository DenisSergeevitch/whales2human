"""Preserve local roles and feasible adjacency while permuting complete coda records."""
from __future__ import annotations

import argparse
import csv
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import lru_cache
import hashlib
from itertools import combinations
import math
from pathlib import Path


SOURCE = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LINKS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
PAIR_FILE = Path(__file__).resolve().parents[2] / "tools" / "coda-pairs.csv"
MODELS = ("geometry", "bout", "role", "count", "fixed")


def read(path, digest):
    if hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() != digest:
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError("Check input version")
    with path.open(encoding="utf-8-sig", newline="") as src:
        return list(csv.DictReader(src))


def number(value):
    try:
        x = float(value)
        return x if math.isfinite(x) else math.nan
    except ValueError:
        return math.nan


def all_views(rows, calendar=True):
    out = defaultdict(lambda: defaultdict(list))
    for line, r in enumerate(rows, 2):
        day, tag = r["Date"].strip(), r["Tag"].strip()
        if day and tag:
            if calendar:
                day = day.replace("-מרץ-", "-03-").replace("-מאי-", "-05-")
            out[day][tag].append((line, r))
    return out


def preferred(views):
    return {day: min(tags, key=lambda tag: (-len(tags[tag]), tag))
            for day, tags in views.items()}


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    bout: str
    role: str
    time: float
    length: float
    clicks: int

    @property
    def value(self):
        return self.length / (self.clicks - 1) if self.clicks >= 3 else None


def category(t, next_time, duration):
    if next_time is None:
        return 0
    gap = next_time - (t + duration)
    if gap <= 0:
        return 1
    return 2 if gap <= 5. else 3


def doubled_ranks(values):
    totals = Counter(values)
    ranks = {}
    seen = 0
    for value, multiplicity in sorted(totals.items()):
        ranks[value] = 2 * seen + multiplicity - len(values)
        seen += multiplicity
    return [ranks[x] for x in values]


def list_slots(rows):
    groups = defaultdict(list)
    for line, r in rows:
        rec, bout, role = (r[key].strip() for key in ("REC", "Bout", "Whale"))
        t, d, n = (number(r[key]) for key in ("TsTo", "Duration", "nClicks"))
        if rec and bout and role and math.isfinite(t) and d > 0:
            k = round(n) if math.isfinite(n) else 0
            groups[rec, bout].append(Mark(line, rec, bout, role, t, d, k))
    slots, after = [], []
    for group in groups.values():
        group.sort(key=lambda c: (c.time, c.line))
        slots.extend(group)
        after.extend([v.time for v in group[1:]] + [None])
    return slots, after


class Day:
    def __init__(self, slots, after, required=6):
        self.slots = slots
        self.after = after
        self.edges = []
        self.signatures = [[None, None] for _ in slots]
        self.categories = []
        for i, x in enumerate(slots):
            code = category(x.time, after[i], x.length)
            self.categories.append(code)
            if code == 2 and min(x.clicks, slots[i + 1].clicks) >= 3:
                kind = int(x.role != slots[i + 1].role)
                self.edges.append((i, i + 1, kind))
                self.signatures[i][1] = self.signatures[i + 1][0] = kind
        self.q = [[0] * 4 for _ in slots]
        self.coef = []
        self.valid = False
        for kind in (0, 1):
            pairs = [(i, j) for i, j, k in self.edges if k == kind]
            if len(pairs) < required:
                return
            sizes = []
            for side, ids in enumerate(zip(*pairs)):
                x = doubled_ranks([slots[i].value for i in ids])
                sizes.append(sum(v * v for v in x))
                for i, value in zip(ids, x):
                    self.q[i][2 * kind + side] = value
            if min(sizes) == 0:
                return
            self.coef.append((1 - 2 * kind) / math.sqrt(math.prod(sizes)))
        self.valid = True
        self.observed = self.score(range(len(slots)))

    def score(self, source):
        return math.fsum(self.coef[k] * self.q[source[i]][2*k] * self.q[source[j]][2*k+1]
                         for i, j, k in self.edges)

    def partition(self, model):
        bins = defaultdict(list)
        for i, ((a, b), x) in enumerate(zip(self.signatures, self.slots)):
            if a is None and b is None:
                continue
            key = [x.rec, a, b]
            if model != "geometry":
                key.append(x.bout)
            if model in ("role", "count", "fixed"):
                key.append(x.role)
            if model == "count":
                key.append(x.clicks)
            if model != "fixed":
                key.append(self.categories[i])
            bins[tuple(key)].append(i)
        out = []
        for group in bins.values():
            if model == "fixed":
                out.append(group)
                continue
            def criterion(i):
                t = self.slots[i].time
                space = math.inf if self.after[i] is None else self.after[i] - t
                return space, t, self.slots[i].line
            out.extend(self.divide(sorted(group, key=criterion)))
        return sorted(out, key=lambda block: min(self.slots[i].line for i in block))

    def divide(self, block):
        durations = [self.slots[k].length for k in block]
        extremes = (min(durations), max(durations))
        # Gap category is monotone in duration at a fixed slot.
        if all(category(self.slots[i].time, self.after[i], d) == self.categories[i]
               for i in block for d in extremes):
            return [block]
        middle = len(block) // 2
        assert middle
        return self.divide(block[:middle]) + self.divide(block[middle:])


def block_powers(q, indices):
    """Integer sums over draws without replacement. Factors sharing a slot stay together."""
    @lru_cache(None)
    def single(cols):
        return sum(math.prod(q[i][c] for c in cols) for i in indices)

    @lru_cache(None)
    def total(terms):
        if not terms:
            return 1
        first, rest = terms[0], terms[1:]
        answer = single(first) * total(rest)
        for j, part in enumerate(rest):
            combined = tuple(sorted(part + first))
            smaller = tuple(sorted(rest[:j] + rest[j+1:] + (combined,)))
            answer -= total(smaller)
        return answer

    @lru_cache(None)
    def moment(terms):
        return total(terms) / math.perm(len(indices), len(terms))
    return moment


@dataclass
class Result:
    observed: float
    expected: float
    variance: float
    pairs: int
    movable: int
    touched: int
    blocks: int
    nodes: int

    @property
    def residual(self):
        return self.observed - self.expected


def moments(day, partition):
    membership = {i: k for k, block in enumerate(partition) for i in block}
    movable = {i for block in partition if len({day.slots[j].value for j in block}) > 1
               for i in block}
    variables = [block_powers(day.q, block) for block in partition]
    factors = [((i, 2*k), (j, 2*k + 1)) for i, j, k in day.edges]
    weights = [day.coef[k] for i, j, k in day.edges]

    def product_mean(f):
        by_slot = defaultdict(list)
        for i, column in f:
            by_slot[i].append(column)
        by_group = defaultdict(list)
        for i, columns in by_slot.items():
            by_group[membership[i]].append(tuple(sorted(columns)))
        return math.prod(variables[k](tuple(sorted(items))) for k, items in by_group.items())

    means = [product_mean(edge) for edge in factors]
    active = defaultdict(list)
    for e, (i, j, _) in enumerate(day.edges):
        for block in {membership[v] for v in (i, j) if v in movable}:
            active[block].append(e)

    def covariance_terms():
        for group, edges in active.items():
            for e in edges:
                i, j, _ = day.edges[e]
                keys = {membership[v] for v in (i, j) if v in movable}
                if min(keys) == group:
                    var = product_mean(factors[e] * 2) - means[e] ** 2
                    yield weights[e] ** 2 * var
            for u, v in combinations(edges, 2):
                a, b, _ = day.edges[u]
                i, j, _ = day.edges[v]
                if (a in movable and b in movable and membership[a] != membership[b]
                    and {membership[a], membership[b]} == {membership[i], membership[j]}
                    and group == max(membership[a], membership[b])):
                    continue
                cov = product_mean(factors[u] + factors[v]) - means[u] * means[v]
                yield 2. * weights[u] * weights[v] * cov

    expected = math.fsum(a * b for a, b in zip(weights, means))
    variance = math.fsum(covariance_terms())
    assert variance >= -1e-14
    touched = sum(i in movable or j in movable for i, j, _ in day.edges)
    return Result(day.observed, expected, max(0., variance), len(day.edges),
                  len(movable), touched, len(partition), len(membership))

def avg(xs):
    return math.fsum(xs) / len(xs) if xs else math.nan


def profile(records):
    obs = avg([z.observed for z in records])
    exp = avg([z.expected for z in records])
    u = len(records)
    var = math.fsum(r.variance for r in records) / (u*u)
    info = [r.residual for r in records if r.variance > 1e-14]
    movement = sum(r.touched for r in records)
    total = sum(r.pairs for r in records)
    lo = [avg([v.residual for j, v in enumerate(records) if i != j]) for i in range(u)]
    return dict(observed=obs, expected=exp, residual=obs-exp, var=var,
                informative=len(info), mean_info=avg(info), lo=min(lo), hi=max(lo),
                nodes=sum(z.nodes for z in records),
                moved=sum(z.movable for z in records), touched=movement, total=total)


def all_days(inventory):
    return {(d, tag): Day(*list_slots(rows)) for d, tags in inventory.items()
            for tag, rows in tags.items()}


def checked(rows, links, calendar):
    views = all_views(rows, calendar)
    labels = preferred(views)
    active = {i for d, t in labels.items() for i, _ in views[d][t]}
    linked = sum(a in active and b in active for a, b in links)
    days = all_days(views)
    chosen = [days[d, t] for d, t in sorted(labels.items()) if days[d, t].valid]
    d = avg([day.observed for day in chosen])
    pairs = sum(len(day.edges) for day in chosen)
    print("calendar" if calendar else "raw", "groups", len(labels), "selected rows",
          len(active), "direct links", linked, "eligible days", len(chosen),
          "pairs", pairs, "D", f"{d:.7f}")
    if calendar:
        assert (len(labels), len(active), linked, len(chosen), pairs) == (14, 3185, 0, 14, 1989)
        assert round(d, 4) == .4907
    else:
        assert (len(labels), len(active), linked, len(chosen), pairs) == (18, 3590, 287, 17, 2192)
        assert round(d, 4) == .4662
    return days, chosen


def selected_profile(chosen):
    result = {}
    print("model D E residual SD E/D informative mean-info leave-range movable/nodes touched/edges")
    for mode in MODELS:
        vals = [moments(d, d.partition(mode)) for d in chosen]
        summary = profile(vals)
        x, y = summary["observed"], summary["expected"]
        print(mode, f"{x:.7f} {y:.7f} {x-y:.7f} {math.sqrt(summary['var']):.7f} "
              f"{y/x:.6f} {summary['informative']} {summary['mean_info']:.7f} "
              f"{summary['lo']:.7f} {summary['hi']:.7f} "
              f"{summary['moved']}/{summary['nodes']} {summary['touched']}/{summary['total']}")
        result[mode] = vals
    main = result["role"]
    s = profile(main)
    support = s['informative'] >= 6 and 5 * s['touched'] >= s['total']
    tail = s['var'] / (s['var'] + s['residual'] ** 2) if s['residual'] > 0 else 1.
    evidence = support and max(s['residual'], s['hi'], s['mean_info']) <= .10
    opposed = support and s['residual'] > .10 and s['lo'] > 0 and tail <= .05
    print("role model", "support", support, "tail bound", round(tail, 7),
          "composition benchmark", evidence, "counterexample", opposed)
    large = max(r.pairs for r in main)
    print("largest group", large, "remaining residual", round(
          avg([r.residual for r in main if r.pairs != large]), 7))
    print("primary residuals in increasing order")
    print(" ".join(f"{r.residual:+.6f}" for r in sorted(main, key=lambda x:x.residual)))


def sensitivity(days):
    bydate = defaultdict(list)
    optional = set()
    for (date, tag), view in days.items():
        if view.valid:
            bydate[date].append(moments(view, view.partition("role")))
        else:
            optional.add(date)
    required = set(bydate) - optional
    print("views", len(days), "ineligible", sum(not d.valid for d in days.values()),
          "days with multiple qualifying views", sum(len(v) > 1 for v in bydate.values()),
          "qualifying choices", math.prod(map(len, bydate.values())),
          "mandatory days", len(required))
    for label in ("observed", "residual"):
        low = {d: min(getattr(z, label) for z in vals) for d, vals in bydate.items()}
        high = {d: max(getattr(z, label) for z in vals) for d, vals in bydate.items()}
        print("all dates", label, f"{avg(list(low.values())):.7f}", f"{avg(list(high.values())):.7f}")
        if label == "residual":
            extremes = []
            for mapping, reverse in ((low, False), (high, True)):
                forced = [mapping[d] for d in sorted(required)]
                extra = sorted([mapping[d] for d in set(bydate) - required], reverse=reverse)
                xs = [avg(forced + extra[:k]) for k in range(len(extra)+1) if len(forced)+k >= 6]
                extremes.append(max(xs) if reverse else min(xs))
            print("allow day removal via ineligible views", *(f"{v:.7f}" for v in extremes))


def main(path, replay_only):
    rows = read(path, SOURCE)
    pairs = [(int(r["line"]), int(r["other_line"])) for r in read(PAIR_FILE, LINKS)
             if r["table"] == "S19A"]
    print("input rows", len(rows))
    checked(rows, pairs, False)
    days, chosen = checked(rows, pairs, True)
    if not replay_only:
        selected_profile(chosen)
        sensitivity(days)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path)
    cli.add_argument("--replay-only", action="store_true")
    args = cli.parse_args()
    main(args.input, args.replay_only)

"""Two cues for selecting the next opening in a stream of annotated codas."""
import argparse
import csv
from collections import Counter, defaultdict
from datetime import date, timedelta
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
from statistics import median, mean
from typing import NamedTuple

S = 10**9
MS = S//1000
DEV = "106a 114b 119b 061b 078a 085a 090b".split()
FLAGS = dict(zip(DEV, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Call(NamedTuple):
    row: int
    day: str
    tag: str
    rec: str
    role: int
    count: int
    ticks: tuple
    gaps: tuple

    @property
    def span(self):
        return self.ticks[2]-self.ticks[0]

    @property
    def shape(self):
        return Fraction(self.gaps[0], self.span)

    @property
    def complete(self):
        return len(self.gaps)+1 == self.count and self.count >= 3


def read(path):
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError("Check S19A version")

    def ticks(v):
        return round(Decimal(v or 0)*S)

    with path.open(newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            tag = r["Tag"][2:]
            d = date(int(r["Date"][-4:]), 1, 1)+timedelta(days=int(tag[:3])-1)
            role = int(float(r["Focal"] or -1))
            assert (int(r["Whale"]) == 1) == (role == 1)
            n = int(r["nClicks"])
            gaps = []
            for j in range(1, n):
                x = ticks(r.get(f"ICI{j}"))
                if x <= 0:
                    break
                gaps.append(x)
            ts = tuple(accumulate(gaps, initial=ticks(r["TsTo"])))
            yield Call(i, str(d), tag, r["REC"], role, n, ts, tuple(gaps))


def birth(path):
    if sha256(path.read_bytes()).hexdigest() != "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7":
        raise ValueError("Check S05 version")
    with path.open(newline="") as src:
        for i, r in enumerate(csv.DictReader(src), 2):
            gaps = [round(Decimal(r[f"ICI{k}"] or 0)*S) for k in range(1, 40)]
            while gaps and gaps[-1] == 0:
                gaps.pop()
            count = len(gaps)+1
            if any(v <= 0 for v in gaps):
                gaps = gaps[:next(j for j, v in enumerate(gaps) if v <= 0)]
            ts = tuple(accumulate(gaps, initial=round(Decimal(r["TfS"])*S)))
            yield Call(i, "2023-07-08", "file"+r["Recording"], r["Recording"],
                       int(r["SegmentWhale"]), count, ts, tuple(gaps))


def match(u, v):
    return len(u) == len(v) and all(abs(x-y) <= 2*MS for x, y in zip(u, v))


def older(x, p, c):
    return abs(x-p) < abs(x-c)


class Trial(NamedTuple):
    p: Call
    c: Call
    a: Call
    n: Call
    habit: float
    paired: bool

    def scores(self, sham):
        p, c, a, n, h, _ = self
        old = older(n.span, p.span, c.span)
        shape = older(a.shape, p.shape, c.shape)
        pace = older(a.span, p.span, c.span)
        choices = [shape, pace, False, True, older(h, p.span, c.span),
                   older(sham, p.shape, c.shape)]
        estimates = [p.span if u else c.span for u in choices]
        estimates.extend([a.span, (p.span+c.span)/2])
        return (int(shape != pace), int(old), int(shape), int(pace),
                *(int(u == old) for u in choices),
                *(abs(v-n.span)/MS for v in estimates))


def select(calls, primary, multi=False):
    recs, focal, pulses = defaultdict(list), defaultdict(list), defaultdict(list)
    for x in calls:
        if not multi and x.role == 1 and x.complete:
            focal[x.day, x.count].append(x)
        if x.tag in primary:
            recs[x.day, x.rec].append(x)
            for t in x.ticks:
                pulses[x.tag, t//(2*MS)].append((t, x.row))

    def disputed(x):
        return x.complete and any(y.tag != x.tag and match(x.gaps, y.gaps)
                                  for y in focal[x.day, x.count])

    def collision(x):
        return any(abs(t-u) <= 2*MS and x.row != i
                   for t in x.ticks[:3] for d in (-1, 0, 1)
                   for u, i in pulses[x.tag, t//(2*MS)+d])

    def safe(x):
        return x.ticks[-1] < (FLAGS.get(x.tag, 10**7)-30)*S

    result, count = [], Counter()
    for key in sorted(recs):
        block = sorted(recs[key], key=lambda x: (x.ticks[0], x.row))
        assert len({x.tag for x in block}) == 1
        count.update(segments=1, codas=len(block), clicks=sum(x.count for x in block))
        by_role = defaultdict(list)
        for x in block:
            if multi or x.role == 1:
                by_role[x.role].append(x)
        count["centers"] += sum(map(len, by_role.values()))
        for bs, j, c in sorted(((series, j, x) for series in by_role.values()
                                for j, x in enumerate(series)), key=lambda v: v[2].ticks[0]):
            if not j or not c.complete or not bs[j-1].complete:
                count["short_history"] += 1
                continue
            p = bs[j-1]
            if not 0 < c.ticks[0]-p.ticks[-1] <= 10*S:
                count["spacing"] += 1
                continue
            if not safe(c) or disputed(c) or disputed(p) or collision(c) or collision(p):
                count["history_quality"] += 1
                continue
            if abs(p.span-c.span) < 20*MS or abs(p.shape-c.shape) < Fraction(15, 1000):
                count["similar_history"] += 1
                continue
            a = min((x for x in block if (x.role != c.role if multi else x.role == 0) and len(x.ticks) >= 3 and
                     c.ticks[-1] < x.ticks[0] and x.ticks[2] <= c.ticks[-1]+10*S),
                    key=lambda x: (x.ticks[2], x.row), default=None)
            if not a:
                count["no_A"] += 1
                continue
            if j+1 < len(bs) and bs[j+1].ticks[0] <= a.ticks[2]:
                count["underway"] += 1
                continue
            if collision(a) or any(x != a and a.ticks[0] <= x.ticks[0] <= a.ticks[2]
                                   for x in block):
                count["A_ambiguous"] += 1
                continue
            if j+1 == len(bs) or bs[j+1].ticks[0] > a.ticks[2]+10*S:
                count["no_N"] += 1
                continue
            n = bs[j+1]
            if not n.complete or not safe(n) or disputed(n) or collision(n):
                count["return_quality"] += 1
                continue
            if any(match(a.gaps[:2], v.gaps[:2]) for v in (p, c, n)):
                count["shared_prefix"] += 1
                continue
            if (2*a.shape == p.shape+c.shape or 2*a.span == p.span+c.span
                    or 2*n.span == p.span+c.span):
                count["tie"] += 1
                continue
            h = median([v.span for v in bs[:j+1] if v.complete and v.ticks[-1] < a.ticks[0]
                        and not disputed(v) and not collision(v)][-5:])
            result.append(Trial(p, c, a, n, h, disputed(a)))
            count["kept"] += 1
    assert sum(v for k, v in count.items() if k not in ("centers", "codas", "clicks", "segments")) == count["centers"]
    return result, count


def means(rows):
    bydate = defaultdict(list)
    for t, s in rows:
        bydate[t.c.day].append(s)
    stats = [tuple(map(mean, zip(*group))) for group in bydate.values()]
    return list(map(mean, zip(*stats)))


def show(label, rows):
    print(label, len(rows), len({t.c.day for t, _ in rows}),
          *[round(v, 6) for v in means(rows)])


def report(sample, raw, primary, details):
    cases, counts = select(raw, primary, sample == "birth")
    ordering = defaultdict(list)
    for x in raw:
        if x.tag in primary:
            ordering[x.rec].append(x)
    order = {x.row: j for v in ordering.values()
             for j, x in enumerate(sorted(v, key=lambda x: (x.ticks[0], x.row)))}

    def adjacent(t, _):
        return (all(order[x.row] == order[t.p.row]+i for i, x in enumerate(t[:4]))
                and t.c.ticks[0]-t.p.ticks[0] <= 10*S and t.n.ticks[0]-t.c.ticks[0] <= 10*S)

    def close(t, _):
        return (min(abs(t.a.shape-v.shape) for v in (t.p, t.c)) <= Fraction(15, 1000)
                and min(abs(t.a.span-v.span) for v in (t.p, t.c)) <= 20*MS)
    print(sample, dict(counts))
    # Descriptive only. The prediction clock stays at A's third click.
    print("REC with cases, cases with an intervening onset, cases with A ending at or after N starts",
          len({t.c.rec for t in cases}),
          sum(order[t.n.row] > order[t.a.row]+1 for t in cases),
          sum(t.a.ticks[-1] >= t.n.ticks[0] for t in cases))
    print("label N dates discord old_target old_shape old_pace",
          "accuracy then MAE in order shape pace C P habit rotated, MAE copy midpoint")
    byrec = defaultdict(list)
    for t in cases:
        byrec[t.c.rec].append(t)
    pairs = [(t, t.scores(group[j-1].a.shape)) for group in byrec.values()
             for j, t in enumerate(group)]
    if sample == "birth":
        counts_pace = Counter()
        for t, s in pairs:
            counts_pace[s[5], s[8]] += 1
        print("tempo,habit paired wins", dict(counts_pace))
        total = prev = 0
        for group in byrec.values():
            for j, t in enumerate(group):
                def hit(x):
                    guess = older(x.a.span, t.p.span, t.c.span)
                    return guess == older(t.n.span, t.p.span, t.c.span)
                prev += hit(group[j-1])
                total += mean([hit(x) for x in group if x != t] or [hit(t)])
        print("across nonzero rotations, one-place shift", total, prev)
    show("all", pairs)
    print("raw wins shape tempo latest", *(sum(s[i] for _, s in pairs) for i in (4, 5, 6)))
    if sample == "birth":
        for rec in sorted(byrec):
            show("omit_rec_"+rec, [(t, s) for t, s in pairs if t.c.rec != rec])
    for day in sorted({v.day for v in raw if v.tag in primary}):
        show(day, [(t, s) for t, s in pairs if t.c.day == day])
        show("omit_"+day, [(t, s) for t, s in pairs if t.c.day != day])
    for key, keep in [("adjacent", adjacent), ("close", close), ("discord", lambda t, s: s[0]),
                      ("shape_P_tempo_C", lambda t, s: s[0] and s[2]),
                      ("shape_C_tempo_P", lambda t, s: s[0] and not s[2]),
                      ("movable", lambda t, s: len(byrec[t.c.rec]) > 1),
                      ("lead250", lambda t, s: t.n.ticks[0]-t.a.ticks[2] >= 250*MS),
                      ("paired", lambda t, s: t.paired)]:
        sub = [(t, s) for t, s in pairs if keep(t, s)]
        show(key, sub)
        print(key, "raw wins shape tempo latest habit", *(sum(s[i] for _, s in sub)
                                                    for i in (4, 5, 6, 8)))
    used, unique = set(), []
    for t, s in pairs:
        if not used.intersection(t[:4]):
            used.update(t[:4])
            unique.append((t, s))
        if details:
            print("CASE", sample, t.c.day, t.c.rec, *(v.row for v in t[:4]),
                  *s[:7], int(t.paired))
    show("disjoint", unique)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("source", type=Path)
    cli.add_argument("--birth", type=Path)
    cli.add_argument("--details", action="store_true")
    args = cli.parse_args()
    raw = list(read(args.source))
    dev_days = {v.day for v in raw if v.tag in DEV}
    later = [min(v.tag for v in raw if v.day == d) for d in sorted({v.day for v in raw}-dev_days)]
    report("development", raw, DEV, args.details)
    report("replay", raw, later, args.details)
    if args.birth:
        extra = list(birth(args.birth))
        report("birth", extra, {x.tag for x in extra}, args.details)

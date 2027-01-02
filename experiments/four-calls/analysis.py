"""All attainable close/far tables among largest sets with no reused calls."""
import csv
import sys
from collections import defaultdict
from fractions import Fraction
from functools import cache
from hashlib import sha256
from pathlib import Path
from typing import NamedTuple
import numpy as np
from scipy.optimize import LinearConstraint, milp
from scipy.sparse import csc_matrix

ROOT = Path(__file__).resolve().parents[2]
EPS = 1e-9


class Call(NamedTuple):
    line: int
    who: str
    start: float
    stop: float
    clicks: int
    split: bool


class Trial(NamedTuple):
    day: str
    close: int
    both: int
    change: int
    keys: tuple
    lines: tuple


def data(path, digest, delimiter=","):
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open(newline="") as f:
        return list(csv.DictReader(f, delimiter=delimiter))


def read(path):
    raw = data(Path(path), "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    groups = defaultdict(list)
    for i, row in enumerate(raw, 2):
        n = int(float(row["nClicks"]))
        t = float(row["TsTo"])
        split = False
        if n == 5:
            a, b, c, d = (float(row[f"ICI{j}"] or 0) for j in range(1, 5))
            split = (min(a, b) >= .2-EPS and max(a, b) <= .32+EPS and
                     min(c, d) >= .1-EPS and max(c, d) <= .2+EPS and
                     a+b >= 1.4*(c+d)-EPS)
        groups[row["REC"]].append(Call(i, row["Whale"], t,
                                       t + float(row["Duration"]), n, split))
    calendar = data(ROOT / "experiments/s01-recording-dates.tsv",
                    "31cc0a739651440f163c21d11e46c1910560e62ac004a8139464b8fae9788fa7", "\t")
    days = {r["tag"]: r["date"] for r in calendar}
    links = data(ROOT / "tools/coda-pairs.csv",
                 "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
    twins = defaultdict(set)
    key = list(range(len(raw)+2))

    def root(i):
        while key[i] != i:
            i = key[i]
        return i

    for p in links:
        if p["table"] == "dialogues":
            i, j = int(p["line"]), int(p["other_line"])
            twins[i].add(j)
            twins[j].add(i)
            key[root(i)] = root(j)

    retained = set()
    for rec, rows in sorted(groups.items()):
        calls = sorted(rows, key=lambda r: (r.start, r.line))
        for x, y in zip(calls, calls[1:]):
            lag = y.start - x.start
            if x.who == y.who or min(x.clicks, y.clicks) < 2 or lag > 1.5+EPS:
                continue
            prior = [max((z for z in calls if z.who == u.who and z.stop <= x.start+EPS),
                         key=lambda z: z.start, default=None) for u in (x, y)]
            if any(p is None or u.start-p.start > 16+EPS for p, u in zip(prior, (x, y))):
                continue
            if any(tuple(sorted((a, b))) in retained for a in twins[x.line] for b in twins[y.line]):
                continue
            retained.add(tuple(sorted((x.line, y.line))))
            hit = x.split and y.split
            keys = tuple(root(z.line) for z in [x, y, *prior])
            yield Trial(days[rec[:6]], int(lag <= .25+EPS), int(hit),
                        int(hit and not any(p.split for p in prior)), keys,
                        tuple(z.line for z in [x, y, *prior]))


def counts(rows):
    return tuple((len(g), sum(t.both for t in g), sum(t.change for t in g))
                 for g in ([t for t in rows if t.close == flag] for flag in (1, 0)))


def choices(rows, width):
    rows = [t for t in rows if len(set(t.keys[:width])) == width]
    incidence = defaultdict(int)
    ii, jj = [], []
    for j, t in enumerate(rows):
        for k in t.keys[:width]:
            incidence[k] |= 1 << j
            ii.append(k)
            jj.append(j)
    mask = []
    for t in rows:
        blocked = 0
        for k in t.keys[:width]:
            blocked |= incidence[k]
        mask.append(blocked)
    # Independent binary packing check: at most one trial per key.
    M = csc_matrix((np.ones(len(ii)), (ii, jj)))
    opt = milp(-np.ones(len(rows)), integrality=1,
               constraints=LinearConstraint(M, ub=1), options={"mip_rel_gap": 0})
    assert opt.success
    best = round(-opt.fun)

    @cache
    def size(s):
        if not s:
            return 0
        bit = s & -s
        i = bit.bit_length()-1
        return max(size(s ^ bit), 1 + size(s & ~mask[i]))

    def tables(field):
        # Each tuple records (close trials, close hits, farther hits).
        @cache
        def visit(s):
            if not s:
                return {(0, 0, 0)}
            bit = s & -s
            i = bit.bit_length()-1
            skip, take = s ^ bit, s & ~mask[i]
            out = set()
            if size(skip) == size(s):
                out.update(visit(skip))
            if 1+size(take) == size(s):
                c = rows[i].close
                h = getattr(rows[i], field)
                out.update((n+c, a+c*h, b+(1-c)*h) for n, a, b in visit(take))
            return out

        def brute(m):
            values, nmax = set(), -1
            for s in range(1 << m):
                ix = [i for i in range(m) if s & (1 << i)]
                keys = [k for i in ix for k in rows[i].keys[:width]]
                if len(keys) != len(set(keys)) or len(ix) < nmax:
                    continue
                if len(ix) > nmax:
                    values.clear()
                    nmax = len(ix)
                values.add((sum(rows[i].close for i in ix),
                            *(sum(getattr(rows[i], field) for i in ix if rows[i].close == f)
                              for f in (1, 0))))
            assert size((1 << m)-1) == nmax and visit((1 << m)-1) == values

        brute(min(11, len(rows)))
        # Solve components separately, then add every feasible combination.
        totals = {(0, 0, 0)}
        for s in parts:
            totals = {(n+i, a+j, b+k) for n, a, b in totals for i, j, k in visit(s)}
        visit.cache_clear()
        return totals

    parts = []
    unseen = (1 << len(rows))-1
    while unseen:
        target = unseen & -unseen
        comp = 0
        while target:
            i = (target & -target).bit_length()-1
            comp |= 1 << i
            target = (target | mask[i]) & ~comp
        unseen &= ~comp
        parts.append(comp)
    assert best == sum(size(s) for s in parts)
    print("reserve", width, "usable", len(rows), "components", len(parts),
          "largest", max(s.bit_count() for s in parts), "keep", best)
    for field in ("change", "both"):
        opts = tables(field)
        valid = [(Fraction(a, n)-Fraction(b, best-n), n, a, b)
                 for n, a, b in opts if 0 < n < best]
        print(field, "distinct tables", len(opts), "undefined", len(opts)-len(valid))
        for delta, n, a, b in (min(valid), max(valid)):
            print(f"  {a}/{n} - {b}/{best-n} = {float(delta)*100:+.4f} pp")
    size.cache_clear()


if __name__ == "__main__":
    trials = list(read(sys.argv[1]))
    early = [t for t in trials if t.day < "2015-04-01"]
    later = [t for t in trials if t.day >= "2015-04-01"]
    assert counts(early) == ((213, 24, 3), (454, 17, 1))
    assert [v[:2] for v in counts(later)] == [(77, 5), (91, 4)]
    assert sum(t.change for t in trials) == 5
    # Post-score illustration. What else could use the later switch?
    only, = [t for t in later if t.change]
    print("Later switch and direct conflicts (current lines, histories)")
    for t in later:
        if set(t.keys).intersection(only.keys):
            print(t.day, t.lines, "change", t.change)
    for name, group in [("development", early), ("later", later),
                        ("without 2 March", [t for t in early if t.day != "2015-03-02"])]:
        print(name, "raw (trials, both, changes) close then farther", counts(group))
        for width in (4, 2):
            choices(group, width)

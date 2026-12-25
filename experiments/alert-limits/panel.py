"""Rebuild #73 with integer timing, original S01 rows and no external code."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
from statistics import mean
from typing import NamedTuple

HASH = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
DAYS = "106a 114b 119a 061b 078a 085a 090a".split()
SEC = 10**7


class Call(NamedTuple):
    row: int
    role: int
    t: int
    gaps: tuple

    @property
    def end(self):
        return self.t+sum(self.gaps)

    @property
    def span(self):
        return sum(self.gaps[:2])

    def usable(self):
        return len(self.gaps) >= 2 and min(self.gaps[:2]) > 0


def changed(x, y):
    return int(4*max(x.span, y.span) >= 5*min(x.span, y.span))


def load(path):
    def ticks(x):
        z = Decimal(x)*SEC
        assert z == int(z)
        return int(z)
    if sha256(path.read_bytes()).hexdigest() != HASH:
        raise ValueError(path)
    recs = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as f:
        for i, r in enumerate(csv.DictReader(f), 2):
            if r["REC"][2:6] in DAYS:
                gaps = tuple(ticks(r[f"ICI{j}"]) for j in range(1, int(r["nClicks"])))
                recs[r["REC"]].append(Call(i, int(r["Whale"]), ticks(r["TsTo"]), gaps))
    return {rec: sorted(block, key=lambda x: x.t) for rec, block in sorted(recs.items())}


class Row(NamedTuple):
    day: str
    rec: str
    ids: tuple
    h: tuple
    flag: int
    y: int
    disputed: bool
    overlap: bool


def panel(recs):
    audit, issued, rows = Counter(), {}, []
    for rec, events in recs.items():
        used = set()

        def clash(c):
            return any(b.role != c.role and abs(b.t-c.t) <= SEC and b.usable()
                       and max(abs(b.gaps[j]-c.gaps[j]) for j in (0, 1)) <= SEC//500 for b in events)

        for a in events:
            if a.role != 2:
                continue
            audit["starts"] += 1
            before = [b for b in events if 0 < a.t-b.t <= 20*SEC]
            aa = [b for b in before if b.role == 2]
            bb = [b for b in before if b.role == 1]
            if not aa or len(bb) < 2:
                audit["history"] += 1
                continue
            prev, u, v = aa[-1], bb[-2], bb[-1]
            inputs = (prev, u, v, a)
            if not all(c.usable() for c in inputs):
                audit["invalid"] += 1
                continue
            if max(prev.end, u.end, v.end) >= a.t:
                audit["unfinished"] += 1
                continue
            t = a.t+a.span
            if (any(c.role not in (1, 2) and c.t >= min(prev.t, u.t) for c in before)
                    or any(a.t <= c.t <= t and c != a for c in events)):
                audit["rival"] += 1
                continue
            if v.row in used:
                audit["repeated"] += 1
                continue
            used.add(v.row)
            context = changed(u, v), int(t-v.t <= 3*SEC), int(sum(a.t-b.t <= 10*SEC for b in before) >= 4)
            flag = changed(prev, a)
            ids = tuple(c.row for c in inputs)
            issued[ids] = context, flag
            target = next((c for c in events if c.role == 1 and 0 < c.t-t <= 10*SEC), None)
            if target is None:
                audit["missing"] += 1
            elif not target.usable() or sum(c.t == target.t for c in events) > 1:
                audit["ambiguous"] += 1
            elif target.t-t < SEC//10:
                audit["short"] += 1
            else:
                rows.append(Row(rec[2:6], rec, ids+(target.row,), context, flag, changed(v, target),
                                any(clash(c) for c in (*inputs, target)), target.t <= a.end))
    return rows, issued, audit


def groups(rows, fn):
    d = defaultdict(list)
    for r in rows:
        d[fn(r)].append(r)
    return d


def forecasts(rows):
    """Yield issued history, centered cue and weight as exact rationals."""
    by_day = groups(rows, lambda r: r.day)
    for d, test in by_day.items():
        train = [r for r in rows if r.day != d]
        cells = groups(train, lambda r: r.h)
        for x in test:
            def shrunk(field):
                pool = F(1+sum(getattr(r, field) for r in train), 2+len(train))
                return (sum(getattr(r, field) for r in cells[x.h])+5*pool)/(5+len(cells[x.h]))
            yield x, shrunk("y"), x.flag-shrunk("flag"), F(1, len(test)*len(by_day))


def clip(p):
    return min(F(1), max(F(0), p))


def score(records, step=F(1, 10)):
    blocks = groups(records, lambda f: f[0].rec)
    base = updated = shifted = F(0)
    for x, p, d, w in records:
        other = [y.flag for y, *_ in blocks[x.rec] if y != x] or [x.flag]
        base += w*(x.y-p)**2
        updated += w*(x.y-clip(p+step*d))**2
        shifted += w*mean((x.y-clip(p+step*(d+k-x.flag)))**2 for k in other)
    return tuple(float(z) for z in (base, updated, base-updated, base-shifted))


def write(path, lines):
    with path.open("w", newline="") as stream:
        w = csv.DictWriter(stream, fieldnames=list(lines[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(lines)


if __name__ == "__main__":
    import sys
    recs = load(Path(sys.argv[1]))
    rows, issued, audit = panel(recs)
    print(len(issued), len(rows), dict(audit))
    print("history, update, saving, shift", score(list(forecasts(rows))))

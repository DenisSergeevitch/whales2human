"""Independent extraction of the S01 design. Integer clock in microseconds."""

import csv
import sqlite3
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as Q
from hashlib import sha256
from itertools import accumulate
from statistics import mean

import numpy as np

SHA = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
GOAL = Q(1, 200)
DAYS = dict(
    zip(
        "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
        "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split(),
        strict=True,
    )
)

LATER = dict(
    zip(
        "sw091b sw097a sw100b sw115b sw133b sw134a".split(),
        "2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split(),
        strict=True,
    )
)
ALTERNATE = {
    (t[:5] + "a" if t[:5] in ("sw091", "sw100", "sw133") else t): v for t, v in LATER.items()
}
SQL = """
WITH w AS (
 SELECT *, lag(id) OVER (PARTITION BY rec ORDER BY t,id) AS aid,
        lead(t) OVER (PARTITION BY rec ORDER BY t,id) AS next_start,
        lag(id) OVER (PARTITION BY rec,role ORDER BY t,id) AS pid,
        count(*) OVER (PARTITION BY rec,t) AS ties,
        count(*) OVER (PARTITION BY rec ORDER BY t RANGE BETWEEN 5000000 PRECEDING
                       AND 1 PRECEDING) AS activity
 FROM c
)
SELECT b.day,b.rec,a.role,b.role,p.id,a.id,b.id,
       b.i,p.i,p.j,a.i,b.t-a.t,b.t-p.t,b.activity,a.j,b.j,
       b.t+b.i,a.t+a.i+a.j,coalesce(b.next_start < b.t+b.i,0)
FROM w b JOIN w a ON a.id=b.aid JOIN w p ON p.id=b.pid
WHERE a.role!=b.role AND p.ties+a.ties+b.ties=3
  AND b.t-p.t<=20000000 AND b.t-a.t<=5000000
  AND min(p.i,p.j,a.i,a.j,b.i)>=15000 AND max(p.i,p.j,a.i,a.j,b.i)<=600000
  AND a.t>=p.t+p.i+p.j+100000 AND b.t>=a.t+a.i+a.j+100000
  AND (b.t-a.t>1000000 OR abs(b.i-a.i)>2000)
ORDER BY b.day,b.rec,b.t,b.id
"""


@dataclass(frozen=True)
class Slot:
    day: str
    block: tuple
    src: int
    feat: tuple
    ga: int
    gb: int
    now: int
    raw: int
    clear: bool


def read(path, tags):
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Use S01 at the pinned revision")

    def us(x):
        return round(1000000 * Q(x))

    db = sqlite3.connect(":memory:")
    db.execute(
        "CREATE TABLE c(id INTEGER PRIMARY KEY,day TEXT,rec TEXT,role TEXT,t INT,i INT,j INT)"
    )
    times = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for n, r in enumerate(csv.DictReader(stream), 2):
            rec = r["REC"]
            if rec[:6] not in tags:
                continue
            t = us(r["TsTo"])
            gaps = [us(r["ICI" + str(k)]) for k in range(1, int(r["nClicks"]))]
            times[n] = list(accumulate(gaps, initial=t))
            db.execute(
                "INSERT INTO c VALUES(?,?,?,?,?,?,?)",
                (n, tags[rec[:6]], rec, r["Whale"], t, *(gaps + [None, None])[:2]),
            )
    result = []

    # Select on prefixes. Only the retrospective clear flag uses next_start
    # and post-decision marks. No S01 candidate lacks an in-range target.
    for s in db.execute(SQL):
        day, rec, ra, rb, p, a, b, *rest = s
        feat = tuple(rest[:7])
        ga, gb, now, raw, crowded = rest[7:]
        if gb is None or not 15000 <= gb <= 600000:
            raise ValueError("Expected a scored B3 for every eligible S01 prefix")
        clear = not crowded and all(
            abs(x - y) > 2000 for j in (p, a) for x in times[j] for y in times[b][:3]
        )
        result.append(Slot(day, (rec, ra, rb), b, feat, ga, gb, now, raw, clear))
    db.close()
    return result


@dataclass(frozen=True)
class Row:
    q: Slot
    p: Q
    y: int
    a: int
    x: int
    n1: int
    hits1: int
    target: int
    peer_x: tuple = ()

    @property
    def day(self):
        return self.q.day

    @property
    def z(self):
        return int(self.x > 0)

    def n(self, z):
        return self.n1 if z else 15 - self.n1

    def d(self, z):
        hits = self.hits1 if z else 15 * self.p - self.hits1
        return Q(hits, self.n(z)) - self.p if self.n(z) else Q(0)

    def adjust(self, z):
        return Q(self.n(z), self.n(z) + 5) * self.d(z)

    @property
    def e(self):
        return self.y - self.p

    @property
    def key(self):
        return self.q.block


def build(ref, query):
    feat = np.array([r.feat for r in ref], dtype=np.int64)
    ids = np.array([r.src for r in ref])
    days = np.array([r.day for r in ref])
    assert len(set(ids)) == len(ids)
    out = []
    for q in query:
        dist = np.abs(feat - q.feat) @ np.array([1500, 600, 600, 600, 15, 6, 10000000])
        order = np.lexsort((ids, dist))
        peers = [ref[i] for i in order[days[order] != q.day][:15]]
        assert len(peers) == 15 and all(t.day != q.day for t in peers)
        b = sorted(r.gb for r in peers)[7]
        a = sorted(r.ga for r in peers)[7]
        band = sorted(abs(r.ga - a) for r in peers)[7]
        high = [r for r in peers if abs(r.ga - a) > band]

        def miss(g, b=b):
            return int(abs(g - b) > 30000)

        v = Row(
            q,
            Q(sum(miss(r.gb) for r in peers), 15),
            miss(q.gb),
            q.ga - a,
            abs(q.ga - a) - band,
            len(high),
            sum(miss(r.gb) for r in high),
            b,
            tuple(abs(r.ga - a) - band for r in peers),
        )
        assert v.n1 <= 7 and v.n1 * v.d(1) + (15 - v.n1) * v.d(0) == 0
        out.append(v)
    return out


def prepare(path):
    bank = read(path, DAYS)
    early = build(bank, bank)
    later = build(bank, read(path, LATER))
    alt = build(bank, read(path, ALTERNATE))
    assert [len(q) for q in (early, later, alt)] == [509, 133, 74]
    folds = {}
    for d in sorted(DAYS.values()):
        keep = [r for r in bank if r.day != d]
        held = [r for r in bank if r.day == d]
        assert build(keep, held) == [r for r in early if r.day == d]
        folds[d] = build(keep, keep)
    return early, later, alt, folds


def groups(rows):
    out = defaultdict(list)
    for i, r in enumerate(rows):
        out[r.day, r.key].append(i)
    return [sorted(g, key=lambda i: rows[i].q.now) for g in out.values()]


def weights(rows):
    count = Counter(r.day for r in rows)
    return [Q(1, len(count) * count[r.day]) for r in rows]


def macro(rows, values):
    xs = defaultdict(list)
    for r, s in zip(rows, values, strict=True):
        xs[r.day].append(Q(s))
    return mean(mean(v) for v in xs.values())


def gain(rows, steps):
    return macro(rows, [r.e * r.e - (r.e - z) ** 2 for r, z in zip(rows, steps, strict=True)])

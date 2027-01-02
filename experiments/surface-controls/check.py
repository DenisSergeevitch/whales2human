"""Recount the pieces with SQL and check integer tails with separate algorithms."""
import csv
import hashlib
import math
from collections import defaultdict
from datetime import datetime, timezone
from fractions import Fraction as F
from pathlib import Path
import sqlite3
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pairs
import score


def sign_tail(values):
    # Subsets flipped from all positive with total weight <= observed losses.
    scale = math.lcm(*(x.denominator for x in values))
    a = [int(x*scale) for x in values if x]
    limit = -sum(x for x in a if x < 0)
    weights = {0: 1}
    for v in a:
        for s, w in list(weights.items()):
            t = s + abs(v)
            if t <= limit:
                weights[t] = weights.get(t, 0) + w
    return F(sum(weights.values()), 1 << len(a))


def polynomial(groups):
    # Pack the coefficient vector into a single integer product without carries.
    size = math.prod(len(g) for g in groups)
    bits = size.bit_length()
    product = math.prod(sum(1 << (x*bits) for x in g) for g in groups)
    rest = product >> (bits * sum(g[0] for g in groups))
    hits = 0
    while rest:
        hits += rest & ((1 << bits) - 1)
        rest >>= bits
    return F(hits, size)


def utc(t):
    return datetime.fromtimestamp(t, timezone.utc).date()


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def intervals(r):
    t = float(r["clock"])
    return {utc(t-4080), utc(t+4319.999)}


def grid(name, limited):
    root = Path("../group-turns") / name
    db = sqlite3.connect(":memory:")
    db.executescript("""
        create table g(t integer);
        create table p(i integer,t integer,s real,d real);
        create table y(i integer,t integer);
        create table h(i integer,t integer);
        create table a(i integer,call text);
        create index pt on p(i,t);
        create index yt on y(i,t);
        create index ht on h(i,t);
    """)
    records = read(root/"encounters.csv")
    db.executemany("insert into g values(?)", [(0,)] + [(-x,) for x in range(960,2161,5)])
    db.executemany("insert into a values(?,?)", [(r["encounter"], r["call"]) for r in records])
    db.executemany("insert into h values(?,?)", [(r["encounter"], 5*int(i)-4080)
                                                for r in records for i in r["holes"].split()])
    db.executemany("insert into p values(?,?,?,?)", [(r["encounter"], r["at"], r["way"], r["ms"])
                                                     for r in read(root/"pieces.csv")])
    db.executemany("insert into y values(?,?)", [(r["encounter"], r["at"]) for r in read(root/"leaving.csv")])
    by = defaultdict(dict)
    for call, m, age, starts, n, late, rise in db.execute("""
        select call, g.t,
        g.t-(select max(t) from p where i=a.i and t<=g.t-30 and s<=-0.3 and (d<=120 or ?=0)),
        (select count(*) from y where i=a.i and t>g.t+360 and t<=g.t+720),
        (select count(*) from p where i=a.i and t>g.t-1830 and t<=g.t-30),
        (select count(*) from p where i=a.i and t>g.t-930 and t<=g.t-30),
        (select count(*) from p where i=a.i and t>g.t-930 and t<=g.t-30 and s<=-0.3)
        from a cross join g where not exists
        (select 1 from h where i=a.i and t>=g.t-1830 and t<g.t+1140)
    """, (int(limited),)):
        rate = -8.40 + 1.63*math.log1p(n) + 1.02*round(rise/(late+3), 4)
        by[call][m] = age, starts, rate
    db.close()
    return {c: v for c, v in by.items() if 0 in v}


def check(subset, sql, parts):
    expected, choices = [], []
    draws = defaultdict(list)
    for c, (r, data, complete, _) in subset.items():
        v = sql[c]
        assert set(v) == complete
        assert all((data[m].age, data[m].count) == v[m][:2] for m in v)
        age, observed, rate = v[0]
        if age is None:
            continue
        for step, tol in ((180,180), (5,30), (5,180)):
            eligible = [m for m, (a, y, f) in v.items()
                        if m and m % step == 0 and a is not None and abs(a-age) <= tol]
            if not eligible:
                continue
            draws[step,tol].append([observed] + [v[m][1] for m in eligible])
            if (step, tol) == (5,180):
                eligible.sort(key=lambda t: (abs(v[t][0]-age), abs(v[t][2]-rate), -t))
                good = [m for m in eligible if 2/3 <= math.exp(v[m][2]-rate) <= 1.5]
                mean = F(sum(v[m][1] for m in eligible), len(eligible))
                day = (utc(float(r["clock"])) - utc(0)).days
                expected.append((day, observed, [mean, v[eligible[0]][1], v[good[0]][1] if good else None]))
                choices.append((day, r["deployment"], int(r["encounter"]), observed,
                                eligible[0], v[eligible[0]][1], good[0] if good else None,
                                v[good[0]][1] if good else None))
    actual = []
    assert expected == list(pairs.choices(subset, parts, actual))
    assert choices == actual
    for groups in draws.values():
        assert polynomial(groups) == score.exact(groups)[2]
    for j in range(3):
        diff = defaultdict(F)
        for day, y, alt in expected:
            if alt[j] is not None:
                diff[day] += y-alt[j]
        if diff:
            assert sign_tail(diff.values()) == pairs.summarize(expected,j)[5]
    return len(expected)


if __name__ == "__main__":
    for line in Path("group.sha256").read_text().splitlines():
        digest, file = line.split()
        assert hashlib.sha256(Path(file).read_bytes()).hexdigest() == digest
    root = Path("../group-turns")
    seen = {d for r in read(root/"known/encounters.csv") for d in intervals(r)}
    opened = {r["call"] for r in read(root/"opened.csv")}
    for name, limited, label, subset, parts in pairs.panels():
        if label == "all":
            sql = grid(name, limited)
        keep = {r["call"] for r in read(root/name/"encounters.csv")
                if r["call"] in sql and not (label in ("dates", "both") and intervals(r) & seen)
                and not (label in ("both", "unopened") and r["call"] in opened)}
        assert keep == set(subset)
        print(label, len(keep), "matched", check(subset, sql, parts))
    assert score.match(None, None, 180) and not score.match(180, None, 180)
    assert score.match(30, 210, 180) and not score.match(30, 215, 180)
    assert polynomial([[1, 0, 0], [1, 0]]) == F(1,6)
    assert sign_tail([F(1), F(-1), F(0)]) == F(3,4)
    print("SQL windows, masks, comparisons, polynomial and sign tails agree.")

"""Independent replay for #1383. SQLite, fixed 100 ns marks, no fit on later dates."""

import csv
import sqlite3
from collections import Counter, defaultdict
from decimal import Decimal as D
from fractions import Fraction as F
from hashlib import sha256
from math import lcm
from statistics import mean
from typing import NamedTuple

S01 = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
early = "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split()
late = "sw091b sw097a sw100b sw115b sw133b sw134a".split()
alt = "sw091a sw100a sw133a".split()
days = dict(
    zip(
        late,
        "2015-04-01 2015-04-07 2015-04-10 2016-04-24 2016-05-12 2016-05-13".split(),
        strict=True,
    )
)
days.update({x: days[x[:-1] + "b"] for x in alt})


def verify(b, msg):
    if not b:
        raise ValueError(msg)


def rows(path, digest):
    verify(sha256(path.read_bytes()).hexdigest() == digest, "Unexpected input " + path.name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def tick(t):
    n = D(t) * 10**7
    verify(n == int(n), "Off grid")
    return int(n)


def extract(path):
    """Header is row 1. Times in ord are us. All marks and deadlines are 100 ns ticks.
    x and y denote a call's first and second gaps. e-prefixed columns keep printed precision.
    The count of alternative annotations is never used as evidence of additional dates.
    """
    db = sqlite3.connect(":memory:")
    db.row_factory = sqlite3.Row
    db.executescript("""
    create table calls(i integer primary key,rec text,tag text,who int,t int,x int,y int,ex int,ey int,n int);
    create table increments(i int, k int, dn int, primary key(i,k));
    """)
    for i, r in enumerate(rows(path, S01), 2):
        tag = r["REC"][:6]
        if tag not in early + late + alt:
            continue
        n = int(r["nClicks"])
        raw = [tick(r["TsTo"])] + [tick(r["ICI" + str(j)]) for j in range(1, n)]
        verify(all(v > 0 for v in raw[1:]), "non-positive gap")
        # #88 opportunity times round starts and each gap separately to nearest us.
        t, x, y = [round(D(v) / 10) for v in (raw + [0, 0])[:3]]
        db.execute(
            "insert into calls values(?,?,?,?,?,?,?,?,?,?)",
            (i, r["REC"], tag, int(r["Whale"]), t, x, y, *(raw + [0, 0])[1:3], n),
        )
        db.executemany(
            "insert into increments values(?,?,?)", [(i, k, z) for k, z in enumerate(raw, 1)]
        )
    db.executescript("""
    create table marks as
       select i,k,sum(dn) over(partition by i order by k rows unbounded preceding) t from increments;
    create unique index im on marks(i,k);
    create table ord as
      select *,lag(i) over(partition by rec order by t,i) a,
             lag(i) over(partition by rec,who order by t,i) p,
             count(*) over(partition by rec,t) nt,
             count(*) over(partition by rec order by t range between 5000000 preceding and 1 preceding) act
      from calls;
    create unique index io on ord(i);
    create table ready as
    select b.i bid,a.i aid,p.i pid,b.tag,b.rec,b.x bx,b.y by2,
           a.x ax,a.y ay,p.x px,p.y py,b.t-a.t ba,b.t-p.t bp,b.act,
           b.ex eb,p.ex ep,p.ey e2,a.ex ea,cut.t deadline
    from ord b join ord a on a.i=b.a join ord p on p.i=b.p
    join marks cut on cut.i=b.i and cut.k=2
    where b.who<>a.who and b.nt*a.nt*p.nt=1
       and b.t-p.t<=20000000 and b.t-a.t<=5000000
       and p.t+p.x+p.y+100000<=a.t and a.t+a.x+a.y+100000<=b.t
       and min(p.x,p.y,a.x,a.y,b.x)>=15000
       and max(p.x,p.y,a.x,a.y,b.x)<=600000
       and (b.t-a.t>1000000 or abs(a.x-b.x)>2000);
    create table trials as select * from ready where by2 between 15000 and 600000;
    create unique index it on trials(bid);
    create table edges as
       select bid,pid l,aid r,'pa' kind,deadline from trials
       union all select bid,aid,bid,'ab',deadline from trials
       union all select bid,pid,bid,'pb',deadline from trials;
    create table pairs as
       select e.*,x.k k1,y.k k2,x.t t1,y.t t2,abs(x.t-y.t) delta,
              max(x.t,y.t)<=e.deadline seen
       from edges e join marks x on x.i=e.l join marks y on y.i=e.r;
    """)
    missing = [
        tuple(x)
        for x in db.execute("select tag,bid from ready where by2 not between 15000 and 600000")
    ]
    verify(not missing, ("B2 cases missing a scorable third mark", missing))
    return db


def peers(db):
    db.execute("create temp table bank(tag text primary key)")
    db.executemany("insert into bank values(?)", [(x,) for x in early])
    # Distances in common units of 1/(30 million), integer row tie breaker.
    dist = """
       with neighbors as (
       select t.bid q,v.bid j,v.by2 y,v.ay a,
        row_number() over(partition by t.bid order by
           1500*abs(t.bx-v.bx)+600*(abs(t.px-v.px)+abs(t.py-v.py)+abs(t.ax-v.ax))
           +15*abs(t.ba-v.ba)+6*abs(t.bp-v.bp)+10000000*abs(t.act-v.act),v.bid) pos
       from trials t cross join trials v join bank z on z.tag=v.tag where t.tag<>v.tag)
       select q,y,a from neighbors where pos<=15"""
    neigh = defaultdict(list)
    for q, b, a in db.execute(dist):
        neigh[q].append((b, a))
    return neigh


def descriptors(db):
    cases = {v["bid"]: dict(v) for v in db.execute("select * from trials order by bid")}
    nn = peers(db)
    verify(len(nn) == len(cases), "missing peers")
    for k, r in cases.items():
        verify(len(nn[k]) == 15, "wrong number")
        times, a = zip(*nn[k])
        m = sorted(times)[7]
        med = sorted(a)[7]
        x = abs(r["ay"] - med) - sorted(abs(t - med) for t in a)[7]
        y = int(abs(r["by2"] - m) > 30000)
        risk = sum(abs(v - m) > 30000 for v in times)
        c = int(abs(r["eb"] * r["e2"] - 10 * m * r["ep"]) > 300000 * r["ep"])
        mismatch = 4 * max(r["eb"], r["ea"]) >= 5 * min(r["ea"], r["eb"])
        r.update(m=m, k=risk, x=x, y=y, c=c, mm=mismatch)
    return cases


def learn(cases):
    """For a one-sided, clipped change in risk, find the best step using cumulative sufficient statistics."""
    train = [r for r in cases.values() if r["tag"] in early]
    n = Counter(r["tag"] for r in train)
    L = lcm(*n.values())
    best = (F(0), 0, F(0))
    tried = 0
    for sign in (-1, 1):
        terms = [(0, 0)] * 16
        bucket = defaultdict(list)
        for v in train:
            if v["x"] * sign > 0:
                bucket[v["x"] * sign].append(v)
        for cut in sorted(bucket, reverse=True):
            tried += 1
            for v in bucket[cut]:
                bound = v["k"] if sign < 0 else 15 - v["k"]
                w = L // n[v["tag"]]
                e = sign * (15 * v["y"] - v["k"])
                a, b = terms[bound]
                terms[bound] = (a + w, b + w * e)
            # Gains in units of 1/225 for changes of h/15.
            wt = sum(t[0] for t in terms)
            err = sum(t[1] for t in terms)
            sat = 0
            for j, (a, b) in enumerate(terms[:-1]):
                wt -= a
                err -= b
                sat += j * (2 * b - j * a)
                if wt <= 0:
                    break
                h = F(min((j + 1) * wt, max(j * wt, err)), wt)
                score = (sat + h * (2 * err - wt * h)) / (225 * len(n) * L)
                if score > best[0]:
                    best = (score, sign * cut, sign * h / 15)
    return best, tried


class Forecast(NamedTuple):
    tag: str
    y: int
    base: F
    control: F
    joint: F


def predict(cases):
    (improvement, cut, step), tried = learn(cases)
    verify(tried == 509 and improvement > 0, "earlier step search")
    verify((cut, step) == (-25017, -F(740277, 4162040)), "unmatched development procedure")
    data = {}
    for i, r in cases.items():
        if r["tag"] not in days:
            continue
        p = F(r["k"], 15)
        plain = (5 * p + r["c"]) / 6
        adjusted = p
        if r["x"] <= cut and not r["mm"]:
            adjusted = max(F(0), p + step)
        data[i] = Forecast(r["tag"], r["y"], p, plain, (5 * adjusted + r["c"]) / 6)
    return data


def recover(path):
    db = extract(path)
    cases = descriptors(db)
    data = predict(cases)
    ids = {i for i, v in data.items() if v.tag in late}
    verify((len(cases) - len(data), len(data), len(ids)) == (509, 177, 133), "unexpected roster")
    return db, cases, data, ids


def loss(row):
    base = (row.base - row.y) ** 2
    return base - (row.control - row.y) ** 2, base - (row.joint - row.y) ** 2


def scores(data, ids, fallback=frozenset()):
    """Average within dates first. Falling back to p gives both rules zero gain."""
    grouped = defaultdict(list)
    for i in sorted(ids):
        grouped[days[data[i].tag]].append(i)
    for date, part in sorted(grouped.items()):
        control, joint = map(
            mean, zip(*((F(0), F(0)) if i in fallback else loss(data[i]) for i in part))
        )
        updates = sum(data[i].control != data[i].joint for i in part if i not in fallback)
        yield date, len(part), sum(data[i].y for i in part), updates, control, joint


def overview(name, data, ids, fallback=frozenset(), daily=False):
    panel = list(scores(data, ids, fallback))
    if daily:
        for date, n, y, delta, p, q in panel:
            print(
                f"  {date}  n={n:2} misses={y} changed={delta}  P={float(p):.9f}  joint={float(q):.9f}"
            )
    joint = [v[-1] for v in panel]
    p = mean(v[-2] for v in panel)
    passed = sum(z >= F(1, 200) for z in joint)
    print(
        f"{name:20} n={len(ids):3} dates={passed}/{len(joint)} changed={sum(v[3] for v in panel)} "
        f"P={float(p):.9f} joint={float(mean(joint)):.9f} added={float(mean(joint) - p):+.9f}"
    )
    return panel


def edges(db, ids, limit=20000):
    """Only the two specified pairs and the marks already present at B2."""
    return [
        v
        for v in db.execute(
            "select * from pairs where seen and kind in ('pa','ab') and delta<=? order by bid,kind,k1,k2",
            (limit,),
        )
        if v["bid"] in ids
    ]

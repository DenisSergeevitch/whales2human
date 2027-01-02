"""A separate reader with SQL aggregation and integer movement coordinates."""
import csv
import hashlib
import sqlite3
import sys
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(path, expected):
    raw = Path(path).read_bytes()
    assert hashlib.sha256(raw).hexdigest() == expected
    return list(csv.reader(raw.decode().splitlines()))[1:]


def load(path, db):
    lines = (HERE / "inputs.sha256").read_text().splitlines()
    motion, deployments, wear, faults, pairs, overlaps = [
        read(HERE.parents[1] / fn, sha) for sha, fn in map(str.split, lines)]
    dialogs = read(path, "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2")
    day = {r[0]: r[1] for r in deployments}
    windows = {r[0]: tuple(map(int, r[1:3])) for r in wear}
    blocked = {int(r[i]) for r in pairs + overlaps if r[0] == "dialogues" for i in (2, 4)}
    db.execute("create table data (row primary key, rec, tag, day, role, hit, p, v)")
    for i, status, depth, speed, *_ in motion:
        if status != "ok" or int(i) in blocked:
            continue
        r = dialogs[int(i) - 2]
        name = r[0][:6]
        if name in {"sw078c", "sw091a", "sw133a"}:
            continue
        d = day[name]
        ident = "sw" + d[2:4] + "_" + name[2:]
        a = Fraction(r[-1]) - 7
        b = Fraction(r[-1]) + Fraction(r[2])
        on, off = windows[ident]
        if not (on <= a and b <= off and (name != "sw106a" or b <= 30625)):
            continue
        if any(k == ident and not (b < Fraction(start)-1 or a > Fraction(end)+1)
               for k, start, end, *_ in faults):
            continue
        n = int(r[1])
        if n < 2 or n > 29 or min(map(Fraction, r[3:n+2])) < Fraction(3, 200):
            continue
        p, v = (Fraction(q) * 100000 for q in (depth, speed))
        assert p.denominator == v.denominator == 1
        db.execute("insert into data values (?,?,?,?,?,?,?,?)",
                   (int(i), r[0], name, d, r[-2] == "1", n == 5, int(p), int(v)))


QUERY = """
with recording as (
    select t.row, c.day, c.rec, avg(c.hit) share
    from data t join data c
    on t.day != c.day and t.role=c.role and c.day != :omit
    and abs(t.p-c.p) <= :pressure and abs(t.v-c.v) <= :speed
    where t.tag=:tag
    group by t.row, c.day, c.rec
), eventday as (
    select row, day, avg(share) share from recording group by row, day
), reference as (
    select row, avg(share) share from eventday group by row having count(*) >= 3
), target as (
    select row, rec, hit, count(*) over (partition by rec) count
    from data where tag=:tag and (:role < 0 or role=:role)
), joined as (
    select hit, share, case when :equal then 1.0/count else 1.0 end w
    from target left join reference using (row)
)
select count(*), count(share), sum(w*hit)/sum(w),
       sum(case when share is not null then w*hit end)/sum(case when share is not null then w end),
       sum(w*share)/sum(case when share is not null then w end),
       sum(w*(hit-coalesce(share,1)))/sum(w), sum(w*(hit-coalesce(share,0)))/sum(w)
from joined
"""


def main(path):
    db = sqlite3.connect(":memory:")
    load(path, db)
    tag = ""
    checks = 0
    report = (HERE / "result.txt").read_text().split("upper_pp\n")[1]
    for line in report.splitlines():
        name, *items = line.split()
        if name in ("sw106a", "sw106b"):
            tag = name
            continue
        p, v = {"tight": (100000, 5000), "no_pressure": (10**12, 10**12)}.get(name, (200000, 10000))
        role = {"role1": 1, "others": 0}.get(name, -1)
        omit = name.removeprefix("omit_") if name.startswith("omit_") else ""
        args = dict(pressure=p, speed=v, tag=tag, role=role, omit=omit, equal=name == "equal_REC")
        n, k, share, observed, ref, lo, hi = db.execute(QUERY, args).fetchone()
        assert n == int(items[0]) and k == int(items[2])
        if k:
            scores = [share, observed, ref, observed-ref, lo, hi]
            assert len(items) == 12
            assert all(abs(100*x - float(y)) < .00000501 for x, y in zip(scores, items[-6:]))
        else:
            assert items[-1] == "unsupported"
        if name == "main":
            print(tag, "eligible", n, "with support", k)
        checks += 1
    assert checks == 36
    print(checks, "contrasts verified")


if __name__ == "__main__":
    main(sys.argv[1])

"""Rebuild the matches and main scores in SQLite without importing score.py."""

import csv
import gzip
import sqlite3
from math import expm1, log
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[1]
CROWD = ROOT / "crowd-pace"
db = sqlite3.connect(":memory:")
db.create_function("ln_interval", 1, lambda x: log(float(x)))


def load(table, path):
    with (gzip.open if path.suffix == ".gz" else open)(path, "rt") as stream:
        rows = csv.reader(stream)
        names = next(rows)
        columns = ", ".join(f'"{name}" text' for name in names)
        db.execute(f"create table {table} ({columns})")
        db.executemany(f"insert into {table} values ({','.join('?' for _ in names)})", rows)


for t in ("mixes", "whales", "tracks"):
    load(t, CROWD / f"from-sound/tables/{t}.csv.gz")
load("daytype", ROOT / "whale-minutes/days.csv")
load("coast", CROWD / "atlantic.csv.gz")
load("quality", CROWD / "atlantic-even.csv.gz")
db.executescript("""
create table bad as select 'AMAR'||substr(recorder,-3)||'.'||day d from daytype
    where recorder in ('BLE2018-384','BLE2019-705') and kind='other';
create table solo as
    select recording, count(nullif(whale,'')) n, round(noise*1000) bg,
           round(snr*100) db, interval*1.0 seconds
    from whales group by recording having n<=1;
create table eligible as
    select m.*, s.bg, s.db, coalesce(t.ok,0) ok from mixes m
    join solo s on m.host=s.recording
    left join (select recorder,mix,1 ok from tracks where which='planted'
               group by recorder,mix) t using(recorder,mix)
    where m."group"=cast(s.n as text) and substr(host,9,8)<>substr(lone,9,8)
      and substr(lone,1,16) not in bad and substr(host,1,16) not in bad;
create table matches as
    select a.*, z.host control, z.ok placebo,
           row_number() over(partition by a.lone,a.host order by abs(a.bg-z.bg),z.host) choice
    from eligible a join eligible z using(lone)
    where a."group"='1' and z."group"='0' and abs(a.bg-z.bg)<=1000;
create table rates as
    select h.recorder, h.lone, count(*) n, sum(h.ok) nh, sum(l.ok) nl,
           sum(h.placebo) eh, sum(l.placebo) el
    from matches h join matches l using(lone)
    where h.choice=1 and l.choice=1 and h.db-l.db>=300 and abs(h.bg-l.bg)<=1000
    group by h.lone;
create table real as
    select c.recorder,ln_interval(c.interval) y,
           count(*) over (partition by c.recorder,c.recording) size
    from coast c join quality q on c.rowid=q.rowid and c.recording=q.recording
    where c.recorder in ('bleAMAR384','bleAMAR705') and substr(c.recording,1,16) not in bad
      and q.unevenness<>'' and q.unevenness*1.0<0.10;
""")
rows = list(
    db.execute("""
select r.*,s.db,s.seconds from rates r join solo s on s.recording=r.lone
""")
)
quiet = []
selection = []
observed = []


def midpoint(group, j):
    values = sorted(r[j] for r in group)
    return (values[(len(values) - 1) // 2] + values[len(values) // 2]) / 2


def pace(group, j):
    weights = [(r[j] + r[j + 1]) / r[2] for r in group]
    return sum(log(r[-1]) * w for r, w in zip(group, weights)) / sum(weights)


for recorder in ("384", "705"):
    group = [r for r in rows if r[0] == recorder]
    snr, interval = midpoint(group, -2), midpoint(group, -1)
    quiet.extend(r for r in group if r[-2] <= snr and r[-1] >= interval)
    selection.append(pace(group, 3) - pace(group, 5))
    observed.append(
        db.execute(
            """
        select avg(case when size=2 then y end)-avg(case when size=1 then y end)
        from real where recorder=?
    """,
            ("bleAMAR" + recorder,),
        ).fetchone()[0]
    )
counts = (
    len(rows),
    sum(r[2] for r in rows),
    len(quiet),
    *(sum(r[i] for r in quiet) for i in range(2, 7)),
)
primary = mean((r[3] - r[4] - r[5] + r[6]) / r[2] for r in quiet)
values = [
    round(100 * x, 4)
    for x in (
        primary,
        expm1(mean(selection)),
        expm1(mean(observed)),
        expm1(mean(observed) - mean(selection)),
    )
]
print("donors pairs quiet-slow donors pairs H L EH EL", *counts)
print("net pp, selection %, observed %, remainder %", *values)
assert counts == (104, 663, 20, 123, 89, 100, 94, 87)
assert values == [-16.8269, 0.2133, -3.3114, -3.5172]

# Post-score coverage check. Both dates included, even if a partial day.
db.execute("""
    create view used as
    select h.lone b,h.host high,l.host low,h.control eh,l.control el
    from matches h join matches l using(lone)
    where h.choice=1 and l.choice=1 and h.db-l.db>=300 and abs(h.bg-l.bg)<=1000
""")


def during(name):
    return "20191028" <= name.split(".")[1][:8] <= "20191116"


matched = list(db.execute("select * from used"))
overlap = (
    sum(during(r[1]) for r in rows),
    sum(during(r[1]) for r in quiet),
    sum(during(n) for n in {x for r in matched for x in r[1:3]}),
    sum(during(r[1]) and during(r[2]) for r in matched),
    sum(during(n) for n in {x for r in matched for x in r[3:]}),
)
print("Overlapping dates: targets, quiet slow, hosts, host pairs, controls", *overlap)
assert overlap == (17, 0, 10, 0, 0)

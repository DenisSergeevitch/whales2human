"""Independent SQL recount of the unthinned and primary train scores."""
import csv
import gzip
import hashlib
import sqlite3
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path

here = Path(__file__).resolve().parent
root = here.parent
db = sqlite3.connect(":memory:")
db.create_function("rank_key", 1, lambda t: hashlib.sha256(str(t).encode("ascii")).hexdigest())
for pin in (here / "inputs.sha256").read_text().splitlines():
    digest, filename = pin.split()
    assert hashlib.sha256((root / filename).read_bytes()).hexdigest() == digest

db.execute("create table click (pair int, src int, t int, mark text)")
for pair in (12, 34):
    with gzip.open(root / f"watkins-masters/clicks/84015_{pair}.csv.gz", "rt") as f:
        db.executemany("insert into click values (?,?,?,?)", (
            (pair, row["source"], round(float(row["t_s"]) * 1e6), format(float(row["t_s"]), ".4f"))
            for row in csv.DictReader(f)))

db.executescript("""
create index arrivals on click(pair,t);
create table span as
select max(a)+20100000 lo, min(b)-20100000 hi
from (select min(t) a, max(t) b from click group by pair);
create table openings as
select pair, t, case pair when 34 then 1 else -1 end as direction,
       case pair when 34 then 12 else 34 end as opposite from (
  select *, lag(t) over(partition by pair,src order by t) prev from click
) cross join span where t between lo and hi and (prev is null or t-prev >= 600000);
create table shifts(s int);
insert into shifts values (-20),(-10),(-5),(0),(5),(10),(20);
create table candidate as
select 'single' arm, pair, t from openings where pair=34
union select 'union', pair, t from openings
union select cast(s as text), o.pair, o.t from openings o cross join shifts
where exists (
  select 1 from click c where c.pair=o.opposite
  and c.t between o.t+o.direction*s*1000000-50000 and o.t+o.direction*s*1000000+50000
);
create table ranked as
select *, dense_rank() over(partition by arm order by rank_key(t), t) as pos from candidate;
create table one_click as
select pair, mark, min(t) t from click group by pair, mark having count(*)=1;
create table ref(id text, at_us int);
create table placement(id text, pair int, mark text, whole int);
""")
quota = db.execute("select min(n) from (select max(pos) n from ranked group by arm)").fetchone()[0]
print("quota", quota)
with (root / "w04-order-align-anchors.csv").open() as f:
    db.executemany("insert into ref values (?,?)", (
        (r["coda"], round(float(r["start_s"]) * 1e6)) for r in csv.DictReader(f) if r["tape"] == "84015"))
with (root / "watkins-starts/located-corrected.csv").open() as f:
    db.executemany("insert into placement values (?,?,?,?)", (
        (r["coda"], r["table"][6:], r["start_s"], r["whole"]) for r in csv.DictReader(f)
        if r["table"].startswith("84015_") and r["start_kept"] == r["one_delay"] == "1"))
db.executescript("""
create table eligible as
select id,arm,t,pos,whole from ref join placement using(id)
join one_click using(pair,mark) join ranked using(pair,t) cross join span
where at_us between lo and hi and abs(t-at_us)<=50000;
""")
# If a time credits two IDs, distinct-ID counting is insufficient.
assert not db.execute("select arm,t from eligible group by arm,t having count(distinct id)>1").fetchall()
for arm, n in db.execute("select arm,max(pos) from ranked group by arm"):
    totals = db.execute("""
        select count(distinct id),count(distinct case when pos<=? then id end),
               count(distinct case when pos<=? and whole=1 then id end)
        from eligible where arm=?""", (quota, quota, arm)).fetchone()
    print(arm, "alerts", n, "all / limited / limited whole", *totals)
    if arm in ("0", "single"):
        print(*[x[0] for x in db.execute(
            "select distinct id from eligible where arm=? and pos<=? order by id", (arm, quota))])

# Post-score diagnostic in thinning.md. Each ID can have more than one chance.
for arm, n in db.execute("select arm,max(pos) from ranked group by arm"):
    multiplicities = Counter(r[0] for r in db.execute(
        "select count(distinct t) from eligible where arm=? group by id", (arm,)))
    expected = sum(freq * (1 - Fraction(comb(n - m, quota), comb(n, quota)))
                   for m, freq in multiplicities.items())
    print(arm, sorted(multiplicities.items()), "expected", round(float(expected), 4))

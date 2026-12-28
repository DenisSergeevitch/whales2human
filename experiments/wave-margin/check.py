"""Recount with SQL, exact fractions and scalar sample-index interpolation."""

import sqlite3
import sys
from csv import reader
from fractions import Fraction as F
from itertools import product
from math import floor, isfinite
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat

base = Path(__file__).resolve().parents[1]
db = sqlite3.connect(":memory:")
for tab, name in [
    ("lines", "gulf-mended/after-a-call/listeners"),
    ("eyes", "after-a-call/looks"),
    ("anchors", "gulf-mended/gulf-fast-start/around"),
    ("waves", "gulf-mended/echo-and-waves/waves"),
    ("sea", "echo-and-waves/weather"),
    ("pieces", "gulf-mended/echo-and-waves/pieces"),
]:
    with (base / (name + ".csv")).open() as f:
        csv = reader(f)
        cols = next(csv)
        db.execute(f'create table {tab} ("' + '","'.join(cols) + '")')
        db.executemany(f"insert into {tab} values (" + ",".join("?" * len(cols)) + ")", csv)

# Components by repeated expansion from each encounter to every shared date.
sql = """
with recursive dates as (
  select distinct encounter, date(moment,'unixepoch') as day from lines where training='0'
), reach(e,d) as (
  select encounter,day from dates
  union
  select e,b.day from reach join dates a on a.day=d join dates b on a.encounter=b.encounter
), blocks as (select e,min(d) as block from reach group by e),
spread as (
  select encounter,max(cast("begin" as real))-min(cast("begin" as real)) as width
  from pieces group by encounter
)
select block,l.encounter,l.moment,l.way,l.before,s.height,spread.width
from lines l join blocks on l.encounter=e
join anchors a using(encounter,deployment)
join waves w on w.call=a.call and w.deployment=l.deployment
join sea s on s.call=w.call
join spread on cast(spread.encounter as integer)=w.rowid-1
where l.training='0' and l.what='bout' and l.delay<>'' and l.own_ms=''
and l.call not in (select call from eyes where eye='not')
and l.deployment <> 'dep02_s7'
and not (l.deployment='dep04_s9' and date(l.moment,'unixepoch')>='2020-04-02')
and lower(l.way) not in ('','nan') and lower(l.before) not in ('','nan')
"""
corners = list(product((-1, 1), repeat=4))
days, flags = {}, []
for day, e, t, way, before, height, width in db.execute(sql):
    h = F(height)
    delays = [h * F(2, 3), h * F(4, 3), h * F(2, 3) + F(str(width)) / 2, F(str(width)) / 2]
    jump = abs(F(way) - F(before)) - F(1, 10000)
    marks = []
    for m in delays:
        changes = [m * (d - c) / 115 - m * (b - a) / 145 for a, b, c, d in corners]
        assert changes[0] == 0 and max(changes) == 2 * m * (F(1, 115) + F(1, 145))
        marks.append(jump > max(changes))
    flags.append(marks)
    days.setdefault(day, {}).setdefault((e, t), []).append(marks)
rates = [mean(mean(row[0] for row in v) for v in group.values()) for group in days.values()]
print(
    "All scenarios by group",
    [
        round(
            mean(
                mean(mean(row[i] for row in v) for v in group.values()) for group in days.values()
            ),
            8,
        )
        for i in range(4)
    ],
)
counts = list(map(sum, zip(*flags)))
print("Gulf", len(flags), counts, len(rates), mean(rates))
assert (len(flags), counts, len(rates)) == (247, [237, 228, 132, 140], 37)
assert abs(mean(rates) - 0.95157658) < 1e-8


def interpolate(d, t):
    z = d["depth_data"]
    x = (t - d["dive_start"]) * 25
    i = floor(x)
    j = i + 1
    while i >= 0 and not isfinite(z[i]):
        i -= 1
    while j < len(z) and not isfinite(z[j]):
        j += 1
    if i < 0 or j >= len(z):
        return float("nan")
    return z[i] + (z[j] - z[i]) * (x - i) / (j - i)


def mat(name, key):
    path = Path(sys.argv[1]) / ("sw17_196a_" + name + ".mat")
    return loadmat(path, simplify_cells=True)[key]


data = []
for k, (dive, echo) in enumerate(zip(mat("dive", "diving"), mat("echo", "echo"), strict=True)):
    for cell in np.atleast_1d(echo["surface"]):
        if np.ndim(cell) != 2 or cell.shape[1] != 3:
            continue
        for t, u, _ in cell:
            depth = (interpolate(dive, t) + interpolate(dive, t + u)) / 2
            if depth > 20 and u > 0:
                data.append((k, t, u, depth))

raw, scaled, errors, flat, wins = [], [], [], [], []
for k in sorted({r[0] for r in data}):
    factor = median(z / u for j, _, u, z in data if j != k)
    # Reciprocal of the median differs for even samples. Reconstruct it
    # from the harmonic mean of the two central conversion factors.
    values = sorted(z / u for j, _, u, z in data if j != k)
    n = len(values)
    if n % 2 == 0:
        factor = 2 / (1 / values[n // 2] + 1 / values[n // 2 - 1])
    points = [v for v in data if v[0] == k]
    times = np.array([v[1] for v in points])
    for _, t, u, p in points:
        raw.append(abs(750 * u - p))
        scaled.append(abs(factor * u - p))
        idx = np.lexsort((times, np.abs(times - (t + 115))))[0]
        _, s, v, q = points[idx]
        if 112.5 <= s - t <= 117.5:
            errors.append(abs(factor * (v - u) + p - q))
            flat.append(abs(p - q))
            wins.append([errors[-1] + factor * h / 750 < flat[-1] for h in range(3)])
medians = list(map(float, map(median, (raw, scaled, errors, flat))))
print("Azores", len(raw), len(errors), medians, list(map(int, np.sum(wins, axis=0))))
assert (len(raw), len(errors), list(map(sum, zip(*wins)))) == (1060, 541, [538, 533, 530])
np.testing.assert_allclose(
    medians, [46.58395109, 0.90686670, 0.59286609, 53.50003063], atol=1e-7, rtol=0
)

# Recount lead and quiet comparisons after the primary audit.
query = sql.replace("l.what='bout'", "l.what in ('bout','120 s before','quiet')").replace(
    "select block,l.encounter", "select l.what, block,l.encounter"
)
db.execute("create table selected as " + query)
assert db.execute("select what,count(*) from selected group by what order by what").fetchall() == [
    ("120 s before", 230),
    ("bout", 247),
    ("quiet", 1271),
]
db.create_function(
    "exceeds",
    3,
    lambda way, before, height: int(
        abs(F(way) - F(before)) - F(1, 10000) > F(4, 3) * F(height) * (F(1, 115) + F(1, 145))
    ),
)
out = db.execute("""
with moments as (
 select block,encounter,what,moment,avg(exceeds(way,before,height)) as share from selected group by block,encounter,what,moment
), per_enc as (
 select block,encounter,what,avg(share) as score from moments group by block,encounter,what
), full as (
 select block,encounter from per_enc group by block,encounter having count(*)=3
), per_day as (
 select block,what,count(*) as n,avg(score) as score from per_enc join full using (block,encounter) group by block,what
)
select what,count(*),sum(n),avg(score) from per_day group by what order by what
""").fetchall()
print("Matched shares", [(what, n, e, round(value, 8)) for what, n, e, value in out])
assert all(
    (n, e) == (33, 36) and abs(r - target) < 1e-8
    for (_, n, e, r), target in zip(out, [0.93141026, 0.93737374, 0.96600765], strict=True)
)

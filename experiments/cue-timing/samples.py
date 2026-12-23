"""T-804. Rebuild #88's triples in SQL, using only S01 unless transfer is requested."""

import csv
import sqlite3
from dataclasses import dataclass
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate, pairwise
from pathlib import Path

import numpy as np

from curves import Case

DAYS = dict(
    zip(
        "sw106a sw114b sw119a sw061b sw078a sw085a sw090a".split(),
        "2014-04-16 2014-04-24 2014-04-29 2015-03-02 2015-03-19 2015-03-26 2015-03-31".split(),
        strict=True,
    )
)
EXTERNAL = {"sw103a": "2016-04-12", "sw140b": "2018-05-20", "sw143a": "2018-05-23"}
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
SELECT b.day,b.rec,a.role,b.role,p.id,a.id,b.id,b.source,
       b.i,p.i,p.j,a.i,b.t-a.t,b.t-p.t,b.activity,a.j,b.j,
       b.t+b.i,a.t+a.i+a.j,coalesce(b.next_start < b.t+b.i,0)
FROM w b JOIN w a ON a.id=b.aid JOIN w p ON p.id=b.pid
WHERE a.role!=b.role AND p.ties+a.ties+b.ties=3
  AND b.t-p.t<=20000000 AND b.t-a.t<=5000000
  AND min(p.i,p.j,a.i,a.j,b.i,b.j)>=15000 AND max(p.i,p.j,a.i,a.j,b.i,b.j)<=600000
  AND a.t>=p.t+p.i+p.j+100000 AND b.t>=a.t+a.i+a.j+100000
  AND (b.t-a.t>1000000 OR abs(b.i-a.i)>2000)
ORDER BY b.day,b.rec,b.t,b.id
"""


def tick(v):
    return round(Decimal(v) * 1_000_000)


def prefix(values):
    for v in values:
        if v == "" or not Decimal(v).is_finite() or Decimal(v) <= 0:
            return
        yield tick(v)


def files(root, transfer):
    if not transfer:
        manifest = [
            "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2  S01/sperm-whale-dialogues.csv"
        ]
    else:
        # Match the S04 manifest from #88 before opening any workbooks.
        data = Path(__file__).resolve().parents[1] / "inputs.sha256"
        may = [
            line for line in data.read_text().splitlines(True) if line.split()[1].startswith("S04/")
        ]
        if (
            sha256("".join(may).encode()).hexdigest()
            != "95773d4471f83667d20babb1b9ce86c4fd0092492261ef60872dd8bbdd0ee47c"
        ):
            raise ValueError("S04 manifest changed")
        manifest = [
            "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856  S88A/dswp-2014-2016-retagged-maor-2025.csv",
            *may,
        ]
    for line in manifest:
        key, name = line.split()
        path = root / name
        rec = path.stem
        if path.suffix == ".xls" and (
            rec.startswith("sw140a") or rec in {"sw140b_Coda_27", "sw143a_Coda_8"}
        ):
            continue
        if sha256(path.read_bytes()).hexdigest() != key:
            raise ValueError(f"Wrong input: {name}")
        yield path


def calls(root, transfer):
    for path in files(root, transfer):
        if path.suffix == ".csv":
            with path.open(encoding="utf-8-sig", newline="") as f:
                for i, r in enumerate(csv.DictReader(f), 2):
                    rec = r["REC"]
                    if (transfer and r["Tag"] != "sw103a") or (
                        not transfer and rec[:6] not in DAYS
                    ):
                        continue
                    day = EXTERNAL["sw103a"] if transfer else DAYS[rec[:6]]
                    gs = [r["ICI" + str(k)] for k in range(1, int(Decimal(r["nClicks"])))]
                    gaps = list(prefix(gs)) if transfer else list(map(tick, gs))
                    yield i, day, rec, r["Whale"], tick(r["TsTo"]), gaps
        else:
            import xlrd

            rec = path.stem
            sh = xlrd.open_workbook(str(path)).sheet_by_index(0)
            if set(sh.col_values(1, 1)) - {0, 1}:
                continue
            for t in range(1, sh.nrows):
                row = sh.row_values(t)
                ts = [Decimal(str(u)) for u in row[4:] if u != ""]
                gaps = list(prefix(b - a for a, b in pairwise(ts)))
                yield t + 1, EXTERNAL[rec[:6]], rec, str(int(row[1])), tick(ts[0]), gaps


@dataclass(frozen=True)
class Query:
    day: str
    block: tuple
    source: int
    features: tuple
    a: int
    y: int
    now: int
    raw: int
    clear: bool


def select(root, transfer=False):
    db = sqlite3.connect(":memory:")
    db.execute(
        "CREATE TABLE c(id INTEGER PRIMARY KEY,source INT,day TEXT,rec TEXT,"
        "role TEXT,t INT,i INT,j INT)"
    )
    times = {}
    for i, (n, day, rec, role, t, gaps) in enumerate(calls(root, transfer)):
        times[i] = list(accumulate(gaps, initial=t))
        db.execute(
            "INSERT INTO c VALUES(?,?,?,?,?,?,?,?)",
            (i, n, day, rec, role, t, *(gaps + [None, None])[:2]),
        )
    result = []
    for s in db.execute(SQL):
        p, a, b = s[4:7]
        clean = not s[-1] and all(
            abs(x - y) > 2000 for j in (p, a) for x in times[j] for y in times[b][:3]
        )
        result.append(Query(s[0], s[1:4], s[7], s[8:15], s[15], s[16], s[17], s[18], clean))
    db.close()
    if not transfer:
        assert len(result) == 509 and sum(r.clear for r in result) == 426
    else:
        assert len(result) == 106
    return result


def forecast(bank, queries):
    # Integer distance, lexicographic tie break by S01 source line.
    x = np.array([r.features for r in bank], dtype=np.int64)
    order = np.array([r.source for r in bank])
    assert len(set(order)) == len(order)
    day = np.array([r.day for r in bank])
    out = []
    for q in queries:
        d = np.abs(x - q.features) @ np.array([1500, 600, 600, 600, 15, 6, 10000000])
        indices = np.lexsort((order, d))
        peers = [bank[j] for j in indices[day[indices] != q.day][:15]]
        assert len(peers) == 15 and all(p.day != q.day for p in peers)
        base = sorted(p.y for p in peers)[7]
        cue = q.a - sorted(p.a for p in peers)[7]
        out.append(Case(q.day, q.block, q.now, q.raw, cue, base, q.y, q.features[0], q.clear))
    return out


def prepare(root, transfer=False):
    sample = select(root)
    rows = forecast(sample, sample)
    later = forecast(sample, select(root, True)) if transfer else []
    folds = []
    for day in sorted({r.day for r in sample}):
        train = [r for r in sample if r.day != day]
        test = [r for r in sample if r.day == day]
        inside = forecast(train, train)
        outside = forecast(train, test)
        assert len({r.day for r in inside}) == 6
        assert outside == [r for r in rows if r.day == day]
        folds.append((inside, outside))
    return rows, later, folds

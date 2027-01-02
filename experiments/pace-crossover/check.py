"""Independent reconstruction by SQL joins and exhaustive breakpoint searches.

Selection follows the T-3368 plan and its checker's SQL approach. Does
not import score.py. The only shared files are the tables and manifest.
"""
import csv
import gzip
import hashlib
import sqlite3
from collections import defaultdict
from fractions import Fraction
from itertools import groupby, product
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent


def tables():
    db = sqlite3.connect(":memory:")
    cols = {
        "days": "recorder day kind",
        "whales": "recording whale steady uneven",
        "minutes": "recording whale minute depth bearing interval",
        "recordings": "recording seconds fit",
    }
    for table, names in cols.items():
        schema = [c + (" TEXT" if c in ("recording", "recorder", "kind", "day")
                       else " REAL") for c in names.split()]
        if table != "days":
            schema.insert(0, "recorder TEXT")
        db.execute(f"CREATE TABLE {table} ({','.join(schema)})")
    for line in (HERE / "inputs.sha256").read_text().splitlines():
        digest, name = line.split()
        path = HERE.parent / "whale-minutes" / name
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(name)
        table = "days" if name == "days.csv" else path.parent.name
        rec = [] if table == "days" else [path.name.split(".")[0]]
        fields = cols[table].split()
        slots = ",".join(["?"] * (len(fields) + len(rec)))
        with (open if table == "days" else gzip.open)(path, "rt") as handle:
            db.executemany(f"INSERT INTO {table} VALUES ({slots})", (
                rec + [r[field] or None for field in fields] for r in csv.DictReader(handle)))
    db.executescript("""
    CREATE UNIQUE INDEX idx ON minutes(recorder,recording,minute,whale);
    CREATE TEMP TABLE candidates AS
      SELECT m.*, round(10 * bearing) AS b10, seconds
      FROM minutes m JOIN whales USING(recorder,recording,whale)
        JOIN recordings USING(recorder,recording)
        JOIN days d ON m.recorder=d.recorder AND d.day=substr(m.recording,1,8)
      WHERE fit>=70 AND (kind IS NULL OR kind!='other') AND steady>=60
        AND uneven>=0.5 AND uneven<10 AND seconds>=60*(minute+1)
        AND bearing IS NOT NULL AND depth IS NOT NULL AND interval IS NOT NULL;
    CREATE INDEX match ON candidates(recorder,recording,minute);
    """)
    return db


SQL = """
WITH calendar AS (
  SELECT DISTINCT day FROM days WHERE (recorder LIKE 'BLE%')=?
), blocks AS (
  SELECT day, julianday(substr(day,1,4)||'-'||substr(day,5,2)||'-'||substr(day,7,2))
        - row_number() OVER(ORDER BY day) AS run FROM calendar
), links AS (
  SELECT b.recorder r,b.recording t,b.whale b,x.whale i,y.whale j,b.minute m,
      2*b.depth-p.depth h, x.depth dx,y.depth dy, x.interval ix,y.interval iy,
      abs(b.b10-x.b10) ax, abs(b.b10-y.b10) ay, abs(x.b10-y.b10) xy,
      CASE WHEN b.seconds>=60*(b.minute+3) THEN z.depth END AS target
  FROM candidates b
  JOIN candidates x USING(recorder,recording,minute)
  JOIN candidates y USING(recorder,recording,minute)
  JOIN minutes p ON p.recorder=b.recorder AND p.recording=b.recording
    AND p.minute=b.minute-1 AND p.whale=b.whale
  LEFT JOIN minutes z ON z.recorder=b.recorder AND z.recording=b.recording
    AND z.minute=b.minute+2 AND z.whale=b.whale
  WHERE x.whale < y.whale AND b.whale NOT IN (x.whale,y.whale)
    AND (b.recorder LIKE 'BLE%')=? AND p.depth IS NOT NULL
), ranking AS (
  SELECT *, row_number() OVER (PARTITION BY r,t,b,m
          ORDER BY min(ax,3600-ax,ay,3600-ay,xy,3600-xy) DESC,i,j) AS pos
  FROM links
  WHERE ax BETWEEN 200 AND 3400 AND ay BETWEEN 200 AND 3400 AND xy BETWEEN 200 AND 3400
)
SELECT run,r,t,b,i,j,cast(max(h-10,min(h+10,dx)) AS INT),
       cast(max(h-10,min(h+10,dy)) AS INT),ix>iy,cast(target AS INT)
FROM ranking JOIN blocks ON day=substr(t,1,8)
WHERE pos=1 AND ix!=iy ORDER BY run,r,t,b,i,j,m
"""


def search(sequence):
    # Enumerate every ordered rule pair and every break including both ends.
    n = len(sequence)
    static = min(sum(costs[i] for costs in sequence) for i in range(4))
    changed = min(sum(costs[i if k < m else j] for k, costs in enumerate(sequence))
                  for i, j, m in product(range(4), range(4), range(n+1)))
    return static, changed


def by_block(rows):
    scores, caps, favorable = [], [], []
    for x, y, fast, target in rows:
        forecasts = x, y, min(x,y), max(x,y)
        f = forecasts[fast]
        # A missing target at the high or low depth limit gives the endpoints.
        lo, hi = (0, 1500) if f == max(x,y) else (1500, 0)
        for dest, t in ((scores, lo), (favorable, hi)):
            if target is not None:
                t = target
            dest.append([abs(p-t) - abs(f-t) for p in forecasts])
        caps.append([abs(p-f) for p in forecasts])
    return len(rows), *search(caps), *search(scores), *search(favorable)


def verify(db, ble):
    cases = list(db.execute(SQL, (ble, ble)))
    resolved = [r for r in cases if r[-1] is not None]
    print("BLE" if ble else "Other deployments")
    print("issued, scored, differing", len(cases), len(resolved),
          sum(row[-4] != row[-3] for row in resolved))
    for label, panel in [("scored", resolved), ("issued", cases)]:
        if panel:
            recount(label, panel)


def recount(label, resolved):
    print(label)
    blocks = [(key, by_block([row[6:] for row in rows]))
              for key, rows in groupby(resolved, key=lambda r: r[:6])]
    print("blocks, positive ceilings (fixed, one change)", len(blocks),
          sum(s[1]>0 for _, s in blocks), sum(s[2]>0 for _, s in blocks))
    runs = defaultdict(list)
    for (run, _, _), group in groupby(blocks, key=lambda p: p[0][:3]):
        n, *totals = map(sum, zip(*(s for _, s in group)))
        runs[run].append([Fraction(v, n) for v in totals])
    print("runs", len(runs), "files", sum(map(len, runs.values())))
    print("cap, cap1, lower, lower1, upper, upper1")
    for k in range(6):
        value = mean(mean(row[k] for row in filelist) for filelist in runs.values())
        print(f"{float(value):.9f}", value)


if __name__ == "__main__":
    db = tables()
    verify(db, 1)
    verify(db, 0)
    print("non-BLE depth cells and raw file-minutes with >=3 depths")
    print(db.execute("""
       SELECT sum(n), sum(n>=3) FROM
         (SELECT count(depth) AS n FROM minutes WHERE recorder NOT LIKE 'BLE%'
          GROUP BY recorder, recording, minute)
    """).fetchone())

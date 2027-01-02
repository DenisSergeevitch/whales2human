"""Independently rebuild the audit with openpyxl, SQL and a score-equation solver."""
import argparse
from collections import Counter
from datetime import datetime
import hashlib
import math
import os
from pathlib import Path
import sqlite3

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np
from openpyxl import load_workbook
from openpyxl.utils.datetime import to_excel
from scipy.optimize import root

SHA = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
QUERY = """
WITH RECURSIVE
gaps AS (
    SELECT *, t - LAG(t, 1, t) OVER (PARTITION BY d ORDER BY t, rowid) > 7200 AS split
    FROM photos
),
numbered AS (
    SELECT *, SUM(split) OVER (PARTITION BY d ORDER BY t ROWS UNBOUNDED PRECEDING) AS run
    FROM gaps
),
ends AS (
    SELECT d, yr, run, MIN(t) AS lo, CAST((MAX(t) - MIN(t)) / 1200 AS INTEGER) AS last
    FROM numbered GROUP BY d, run
),
windows(d, yr, run, lo, slot, last) AS (
    SELECT d, yr, run, lo, 0, last FROM ends
    UNION ALL
    SELECT d, yr, run, lo + 1200, slot + 1, last FROM windows WHERE slot < last
),
qualified AS (
    SELECT d, c, MIN(t) AS lo, MAX(t) AS hi
    FROM photos WHERE c <> '' GROUP BY d, c HAVING MAX(n) >= 4
),
local AS (
    SELECT w.d, w.run, w.slot, COUNT(p.t) AS photos,
           MAX(CASE WHEN p.c <> '' THEN 1 ELSE 0 END) AS cluster,
           MAX(CASE WHEN p.c <> '' AND p.n IS NOT NULL THEN 1 ELSE 0 END) AS counted,
           MAX(CASE WHEN p.c <> '' AND p.n >= 4 THEN 1 ELSE 0 END) AS direct,
           MAX(CASE WHEN q.c IS NOT NULL THEN 1 ELSE 0 END) AS matching,
           MAX(CASE WHEN q.c IS NOT NULL AND p.n IS NOT NULL THEN 1 ELSE 0 END) AS match_count
    FROM windows w LEFT JOIN photos p
         ON p.d = w.d AND p.t >= w.lo AND p.t < w.lo + 1200
    LEFT JOIN qualified q ON q.d = p.d AND q.c = p.c
    GROUP BY w.d, w.run, w.slot
),
inherited AS (
    SELECT w.d, w.run, w.slot, COUNT(q.c) > 0 AS old,
           MIN(CASE WHEN p.t < w.lo THEN w.lo - p.t END) AS before,
           MIN(CASE WHEN p.t >= w.lo + 1200 THEN p.t - w.lo - 1200 END) AS after
    FROM windows w LEFT JOIN qualified q
         ON q.d = w.d AND q.lo < w.lo + 1200 AND q.hi >= w.lo
    LEFT JOIN photos p ON p.d = q.d AND p.c = q.c AND p.n >= 4
    GROUP BY w.d, w.run, w.slot
)
SELECT w.d, w.yr, w.run, w.lo, w.slot, w.slot = w.last, i.old, l.direct,
       l.photos > 0, l.cluster, l.counted,
       CASE WHEN l.direct THEN 0 WHEN NOT i.old THEN -1 WHEN l.match_count THEN 1
            WHEN l.matching THEN 2 WHEN l.photos > 0 THEN 3 ELSE 4 END,
       CASE WHEN i.old AND NOT l.direct THEN i.before END,
       CASE WHEN i.old AND NOT l.direct THEN i.after END
FROM windows w
JOIN local l USING(d, run, slot) JOIN inherited i USING(d, run, slot)
ORDER BY w.d, w.run, w.slot
"""


def workbook_rows(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Workbook SHA-256 differs")
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        data = workbook["Pix"].values
        headings = [str(s).strip() for s in next(data)]
        cols = [headings.index(n) for n in ("DateTime", "Year", "Cluster", "Adults")]
        first_year = {}
        rows = []
        for record in data:
            value, year, cluster, adults = [record[i] for i in cols]
            serial = to_excel(value, workbook.epoch) if isinstance(value, datetime) else float(value)
            day, second = divmod(round(serial * 86400), 86400)
            if day == 42470:
                continue
            count = ""
            if adults is not None:
                for char in str(adults).strip():
                    if not char.isdecimal():
                        break
                    count += char
            first_year[day] = first_year.get(day, 0) or int(float(year or 0))
            rows.append((day, second, str(cluster).strip() if cluster is not None else "",
                         int(count) if count else None))
        for day, second, cluster, count in rows:
            yield day, first_year[day], second, cluster, count
    finally:
        workbook.close()


def rebuilt(path):
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE photos(d INT, yr INT, t INT, c TEXT, n INT)")
        db.executemany("INSERT INTO photos VALUES (?, ?, ?, ?, ?)", workbook_rows(path))
        db.execute("CREATE INDEX date_and_time ON photos(d, t)")
        db.execute("CREATE INDEX cluster ON photos(d, c)")
        return db.execute(QUERY).fetchall()


def clock_coefficients(rows):
    dates, years, _, starts, slots, _, old, current, *_ = map(np.asarray, zip(*rows))
    years_used = sorted(y for y in set(years)
                        if len(set(old[years == y])) == 2 and len(set(current[years == y])) == 2)
    keep = np.isin(years, years_used)
    starts, slots, years = starts[keep], slots[keep], years[keep]
    clock = (starts + 600) / 3600
    age = slots / 3
    x = np.vstack([years == y for y in years_used] + [clock - clock.mean(), age - age.mean(), slots == 0]).T
    contrasts = []
    for labels in (old[keep], current[keep]):
        initial = np.zeros(x.shape[1])
        for i, y in enumerate(years_used):
            p = labels[years == y].mean()
            initial[i] = math.log(p / (1 - p))

        def equation(beta):
            linear = x @ beta
            prob = np.exp(-np.logaddexp(0, -linear))
            return x.T @ (labels - prob)

        solved = root(equation, initial, tol=1e-10)
        if not solved.success or np.max(np.abs(equation(solved.x))) > 1e-7:
            raise ArithmeticError(solved.message)
        contrasts.append(9 * solved.x[-3])
    return contrasts


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("workbook", type=Path)
    args = parser.parse_args()
    rows = rebuilt(args.workbook)
    categories = Counter(r[11] for r in rows)
    fingerprint = hashlib.sha256("".join(repr(r) + "\n" for r in rows).encode()).hexdigest()
    old, direct = clock_coefficients(rows)
    print("Window digest:", fingerprint)
    print(f"Windows {len(rows)}, dates {len({r[0] for r in rows})}, follows {len({(r[0], r[2]) for r in rows})}")
    print("Old, same-window, photo, cluster ID, ID+count:", *(sum(r[i] for r in rows) for i in range(6, 11)))
    print("Positive categories:", *(categories[i] for i in range(5)))
    print(f"OR old {math.exp(old):.6f}, same {math.exp(direct):.6f}, difference {old - direct:+.6f}, ratio {math.exp(old - direct):.6f}")


if __name__ == "__main__":
    main()

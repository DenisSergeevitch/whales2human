"""Independent SQL grouping and onset check on the 18 published hits.
Run after audit.py (which checks the input versions). No imports from that program.
"""
import csv
import math
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path
from statistics import median

import duckdb

ROOT = Path(__file__).resolve().parent.parent
DB = duckdb.connect()


def events(file, stamp, anchor, stop, grid=None):
    # Number adjacent clusters by a cumulative sum, then test both neighbours.
    return DB.execute("""
      WITH marks AS (
        SELECT second::DOUBLE AS t, bearing::DOUBLE AS az, low::DOUBLE AS lo, loud
        FROM read_parquet(?) WHERE recording=? AND second::DOUBLE < ?
        AND NOT echo AND alike::DOUBLE > .4 AND loud::DOUBLE > 11.8
        AND (x::DOUBLE*x + y::DOUBLE*y + up::DOUBLE*up) > .7744
        AND (x::DOUBLE*x + y::DOUBLE*y + up::DOUBLE*up) < 1.2544
      ), origin AS (
        SELECT min(t) AS t0, min(az) AS az0 FROM marks
        WHERE abs(t-?)<=.006 HAVING count(*)=1
        UNION ALL SELECT 0, ?::DOUBLE WHERE ? IS NOT NULL
      ), near_marks AS (
        SELECT *, lag(t,1,-1) OVER (ORDER BY t) AS prev
        FROM marks CROSS JOIN origin WHERE abs(az-az0)<6 OR abs(az-az0)>354
      ), blocks AS (
        SELECT *, sum((t-prev>.7)::INT) OVER (ORDER BY t) AS id FROM near_marks
      ), spans AS (
        SELECT min(t) AS s, max(t) AS e, first(lo ORDER BY loud DESC,t) AS freq,
               min(t0) AS origin, min(az0) AS azimuth FROM blocks GROUP BY id
      ), isolated AS (
        SELECT *, lag(e,1,-99) OVER (ORDER BY s) AS earlier,
               lead(s,1,1e9) OVER (ORDER BY s) AS later FROM spans
      )
      SELECT s, e, origin, azimuth FROM isolated
      WHERE s>=origin AND e-s<.6 AND freq>.55 AND s-earlier>2.5
        AND later-e>2.5 AND floor(e+2.5)+1<=? ORDER BY s
    """, [str(file), stamp, stop, anchor, grid, grid, stop]).fetchall()


def prior(file, stamp, cutoff, bearing, onset):
    """For the recount only, search just the grid positions that can match B."""
    valid = []
    for angle in range(-180, 180):
        if 6 <= abs(angle-bearing) <= 354:
            continue
        row = events(file, stamp, None, cutoff, angle)
        times = [s for s, e, *_ in row if int(e+3.5) < cutoff]
        if len(times) < 3 or times[-1] < cutoff-20:
            continue
        a, b, c = times[-3:]
        if not (4.3 < b-a < 8 and 4.3 < c-b < 8):
            continue
        residual = abs(math.log(b-a)-math.log(c-b))
        if residual < .12:
            valid.append((-c, residual, angle, (c-a)/2))
    if not valid:
        return "unknown"
    last, _, _, period = min(valid)
    fraction = (onset+last) / period % 1
    if .4 <= fraction <= .6:
        return "half"
    return "beat" if fraction <= .1 or fraction >= .9 else "other"


def detect(points, initial=True):
    if not points or (initial and points[0][0] != points[0][2]):
        return None
    periods = []
    for i in range(1, len(points)):
        dt = points[i][0]-points[i-1][0]
        if dt > 20:
            break
        if 3.5 < dt < 9:
            periods.append(math.log(dt))
        if (len(periods) < max(4, i/2)
                or not math.log(4.3) < median(periods) < math.log(8)):
            continue
        error = 0
        for j, p in enumerate(periods):
            centre = median(v for k, v in enumerate(periods) if abs(k-j) <= 2)
            error += min(.16, (p-centre)**2)
        if math.sqrt(error / len(periods)) < .12:
            return i
    return None


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def main():
    directory = Path(sys.argv[1])
    heard = {(r["recording"], r["begin_s"]): r for r in read(ROOT / "heard.csv")}
    bouts = {}
    for year in ("2022", "2023", "2024"):
        for r in read(ROOT.parent / f"slow-listeners/{year}-bouts.csv"):
            bouts.setdefault((r["recording"], format(float(r["begin"]), ".1f")), []).append(
                (year, float(r["begin"]), float(r["end"]), float(r["gap"])))
    # after.py screens at recording level. Also require the same pair.
    screen = Counter()
    for row in read(ROOT / "cases.csv"):
        name = row["recording"]
        keys = [(name, x) for x in row["begins_s"].split()]
        good = [k for k in keys if float(heard[k]["still_found_when_moved"]) < .25]
        if len(good) < 2:
            continue
        screen["two clear"] += 1
        screen["any hit"] += int(row["at_most_60_s_apart"])
        matched = False
        for u, v in combinations(good, 2):
            first, second = bouts[u][0], bouts[v][0]
            a, b = first[1], second[1]
            echo = (b-a < 8 and abs(first[2]-second[2]) < 8
                    and abs(math.log(first[3]/second[3])) < .02)
            if b-a <= 60 and not echo:
                matched = True
        screen["same pair"] += matched
        if not matched and row["at_most_60_s_apart"] == "1":
            print("different pairs", name, "clear at", *(k[1] for k in good))
    print(dict(screen))
    seen = set()
    counts = Counter()
    print("stamp first-date clear A5 last D B B-earlier Bcheck drop-first mask")
    for row in read(ROOT / "cases.csv"):
        name = row["recording"]
        stamp = name.split(".")[1]
        first = stamp[:8] not in seen
        seen.add(stamp[:8])
        if row["at_most_60_s_apart"] != "1":
            continue
        keys = [(name, x) for x in row["begins_s"].split()[:2]]
        assert all(len(bouts[key]) == 1 for key in keys)
        (year, a), (_, b) = [bouts[key][0][:2] for key in keys]
        assert a < b <= a+60
        clear = all(float(heard[key]["still_found_when_moved"]) < .25 for key in keys)
        earlier = b - float(heard[keys[1]]["earlier_s"])
        file = directory / (year+".parquet")
        info = DB.execute("""SELECT seconds, fit FROM read_csv_auto(?)
                              WHERE recording=?""", [
            str(ROOT.parent / f"whale-minutes/recordings/{year}.csv.gz"), stamp]).fetchone()
        assert info[1] >= 70 and info[0] >= a+60
        x = events(file, stamp, a, a+60)
        y = events(file, stamp, b, info[0])
        i = detect(x)
        if x and y:
            assert 15 < abs(x[0][3]-y[0][3]) < 345
        available = i is not None and y and y[0][0] == y[0][2]
        if y and y[0][0] == y[0][2]:
            counts["prior A "+prior(file, stamp, a, y[0][3], b)] += 1
        counts["hits"] += 1
        counts["clear"] += clear
        counts["date-first"] += first
        if not available:
            print(stamp, int(first), int(clear), "unresolved", b)
            continue
        fifth, last, d = x[4][0], x[i][0], int(x[i][1]+3.5)
        if d < b:
            counts["prior D "+prior(file, stamp, d, y[0][3], b)] += 1
        check = detect(y) is not None
        mask = any(0 <= b-r[0] <= .5 for r in x[:i+1])
        later = b > d+.5 and not mask
        drop = "-"
        if check:
            midpoint = (y[0][0]+y[1][0])/2
            assert [g for g in y if g[0] != midpoint] == y
            drop = "lost"
            if y[1][0]-y[0][0] <= 20 and detect(y[1:], False) is not None:
                t = y[1][0]
                drop = "beyond" if t > a+60 else "later" if t > d+.5 else "already"
            counts["delete "+drop] += 1
            counts["newly later"] += drop == "later" and not later
        print(stamp, int(first), int(clear), round(fifth, 3), round(last, 3), d, b,
              round(earlier, 2), int(check), drop, int(mask))
        for label, yes in [("by fifth", b <= fifth), ("by last", b <= last),
                           ("by D", b <= d), ("later", later), ("both", later and check),
                           ("clear later", clear and later), ("clear both", clear and later and check)]:
            counts[label] += yes
            counts["date "+label] += yes and first
    print(dict(counts))


if __name__ == "__main__":
    main()

"""Recount the frozen eligibility and contrast inventory with SQLite."""
from collections import Counter
import csv
from decimal import Decimal
import hashlib
import io
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import sys

BASE = "8f90e2d502a94403471a2b97830e937c86f29dc1"


def source(path):
    return subprocess.check_output(("git", "show", BASE + ":" + path))


def load(db):
    hashes = {}
    for line in source("experiments/slow-two-ways/plan.md").decode().splitlines():
        fields = line.split()
        if len(fields) == 2 and re.fullmatch(r"[a-f0-9]{64}", fields[0]):
            hashes[fields[1]] = fields[0]
    for year in range(2022, 2025):
        for kind in ("recordings", "bouts", "listeners"):
            name = f"{year}-{kind}.csv"
            content = source("experiments/slow-listeners/" + name)
            if hashlib.sha256(content).hexdigest() != hashes[name]:
                raise ValueError(f"Digest mismatch: {name}")
            rows = csv.DictReader(io.StringIO(content.decode("utf-8")))
            if kind == "recordings":
                for row in rows:
                    rec = row["recording"]
                    day, clock = re.search(r"(\d{8})T(\d{6})", rec).groups()
                    stamp = f"{day[:4]}-{day[4:6]}-{day[6:]} {clock[:2]}:{clock[2:4]}:00"
                    db.execute("INSERT INTO rec VALUES (?, ?, ?, ?)",
                               (rec, year, stamp, int(row["seconds"])))
            elif kind == "bouts":
                db.executemany("INSERT INTO bout VALUES (?, ?, ?, ?, ?)", (
                    (year, i, row["recording"], int(Decimal(row["begin"]) * 1000),
                     int(Decimal(row["end"]) * 1000)) for i, row in enumerate(rows)
                ))
            else:
                for i, row in enumerate(rows):
                    if row["who"] != "listener":
                        continue
                    db.execute("INSERT INTO listener VALUES (?, ?, ?)", (year, i, row["recording"]))
                    db.executemany("INSERT INTO clickbin VALUES (?, ?, ?, ?)", (
                        (year, i, j, int(value, 36)) for j, value in enumerate(row["clicks_in_5s"])
                    ))
                    db.executemany("INSERT INTO pacebin VALUES (?, ?, ?, ?)", (
                        (year, i, j, int(value)) for j, value in enumerate(row["pace_in_10s_ms"].split())
                    ))


SCHEMA = """
CREATE TABLE rec (name PRIMARY KEY, season, stamp, seconds);
CREATE TABLE bout (season, id, rec REFERENCES rec(name), begin, end);
CREATE TABLE listener (season, id, rec REFERENCES rec(name));
CREATE TABLE clickbin (season, id, step, count);
CREATE TABLE pacebin (season, id, step, pace);
CREATE INDEX click_lookup ON clickbin (season, id);
CREATE INDEX pace_lookup ON pacebin (season, id);
CREATE INDEX bout_lookup ON bout (rec);
CREATE INDEX listener_lookup ON listener (rec);
"""

QUERY = """
WITH ordered AS (
    SELECT *, LAG(begin) OVER (PARTITION BY rec ORDER BY begin, end, id) previous
    FROM bout
), selected AS (
    SELECT o.*, CAST(strftime('%s', r.stamp) AS INTEGER) / 604800 week, o.begin / 5000 i
    FROM ordered o JOIN rec r ON o.rec = r.name
    WHERE (o.previous IS NULL OR o.begin - o.previous > 90000)
      AND o.begin BETWEEN 60000 AND 1000 * r.seconds - 60000
      AND o.begin / 5000 >= 37 AND o.begin / 5000 + 13 <= r.seconds / 5
      AND NOT EXISTS (
          SELECT 1 FROM bout p
          WHERE p.rec = o.rec AND p.id <> o.id
            AND p.begin / 5000 < o.begin / 5000
            AND p.end / 5000 >= o.begin / 5000 - 37
      )
), alternatives AS (
    SELECT s.*, l.id listener, guard.amount g
    FROM selected s JOIN listener l ON l.rec = s.rec
    CROSS JOIN (SELECT 5 amount UNION ALL SELECT 0) guard
), click_counts AS (
    SELECT a.season, a.id, a.listener, a.rec, a.week, a.g,
      SUM(CASE WHEN (c.step + 1) * 5000 <= a.begin - a.g THEN c.count ELSE 0 END) lower_n,
      CASE WHEN MAX(CASE WHEN c.step * 5000 < a.begin + a.g THEN c.count ELSE 0 END) = 35
        THEN NULL ELSE SUM(CASE WHEN c.step * 5000 < a.begin + a.g THEN c.count ELSE 0 END)
      END upper_n,
      SUM(c.step BETWEEN a.i - 25 AND a.i - 14 AND c.count >= 2) earlier,
      SUM(c.step BETWEEN a.i - 12 AND a.i - 1 AND c.count >= 2) before,
      SUM(c.step BETWEEN a.i + 1 AND a.i + 12 AND c.count >= 2) after
    FROM alternatives a JOIN clickbin c ON c.season = a.season AND c.id = a.listener
    GROUP BY a.season, a.id, a.listener, a.g
), gap_counts AS (
    SELECT a.season, a.id, a.listener, a.g,
      3 * SUM((p.step + 1) * 10000 <= a.begin - a.g AND p.pace > 0) lower_g
    FROM alternatives a JOIN pacebin p ON p.season = a.season AND p.id = a.listener
    GROUP BY a.season, a.id, a.listener, a.g
), labels AS (
    SELECT c.*, p.lower_g,
      CASE WHEN c.upper_n < 30 THEN 'impossible'
        WHEN c.lower_n >= 30 AND p.lower_g >= 20 THEN 'certified'
        ELSE 'indeterminate' END class
    FROM click_counts c JOIN gap_counts p USING (season, id, listener, g)
)
SELECT g.season, g.rec, g.id, g.listener, g.week, g.class, u.class,
       g.lower_n, g.lower_g, g.upper_n, g.earlier, g.before, g.after
FROM labels g JOIN labels u USING (season, id, listener)
WHERE g.g = 5 AND u.g = 0
"""


def synthetic(score_path):
    import runpy
    certify = runpy.run_path(str(score_path))["certificate"]
    counts = [3] * 10 + [0] * 10
    pace = [400] * 7 + [0] * 3
    assert certify(counts, pace, 70005) == ("certified", 30, 21, 30)
    assert certify(counts, [400] * 6 + [0] * 4, 70005) == ("indeterminate", 30, 18, 30)
    assert certify([0] * 14 + [35] + [0] * 5, pace, 70005) == ("indeterminate", 0, 21, None)
    assert certify([0] * 15 + [35] * 5, pace, 70005) == ("impossible", 0, 21, 0)
    after_cutoff = [*counts[:15], 35, 35, 35, 35, 35]
    after_pace = [*pace[:8], 400, 400]
    assert certify(counts, pace, 70005) == certify(after_cutoff, after_pace, 70005)


def main():
    db = sqlite3.connect(":memory:")
    db.execute("PRAGMA foreign_keys=ON")
    db.executescript(SCHEMA)
    load(db)
    cases = sorted(map(list, db.execute(QUERY)))
    weekly = {}
    for season, _, _, _, week, category, _, _, _, _, e, b, a in cases:
        values = weekly.setdefault((season, week, category), [0, 0, 0])
        values[0] += 1
        values[1] += abs(a - b) - abs(b - e)
        values[2] += a - b
    weeks = [[*key, *values] for key, values in sorted(weekly.items())]
    score_path = Path(__file__).with_name("score.py")
    reference = json.loads(subprocess.check_output((sys.executable, "-I", str(score_path), "--audit")))
    if cases != reference["cases"] or weeks != reference["weeks"]:
        raise ValueError("Independent SQL case inventory or weekly numerators differ")
    synthetic(score_path)
    primary = [row for row in cases if row[0] in (2022, 2024)]
    print(f"SQL agrees on {len(cases)} case rows and {len(weeks)} week-by-class rows.")
    print(f"Primary classes: {dict(sorted(Counter(row[5] for row in primary).items()))}")
    print("Synthetic threshold, saturation, and cutoff-invariance checks passed.")


if __name__ == "__main__":
    main()

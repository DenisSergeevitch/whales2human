"""Independent workbook replay with openpyxl and SQLite window queries."""

import argparse
from collections import Counter, defaultdict
from datetime import date, datetime
import hashlib
import json
from math import sqrt
from pathlib import Path
import re
import sqlite3

import openpyxl

SHA256 = "10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f"
EPOCH = datetime(1899, 12, 30)
TAIL = re.compile(
    r"NNF|ESCF|ESF|NN[0-9]F|SLOWF|^(?:F|FF|FFF|EF|RDF|LDF|DORSAL F|DORSAL FLUKE|"
    r"F - DORSAL SIDE|F- LOB|F - LOB|F - NOPIC)$"
)


def identifier(value):
    if value is None:
        return ""
    token = str(value).strip()
    whole, point, decimal = token.partition(".")
    if whole.isascii() and whole.isdecimal() and (not point or (decimal and set(decimal) == {"0"})):
        return str(int(whole))
    return token


def source_rows(path):
    if hashlib.sha256(path.read_bytes()).hexdigest() != SHA256:
        raise ValueError("unexpected workbook digest")
    book = openpyxl.load_workbook(path, read_only=True, data_only=True)
    try:
        records = iter(book.worksheets[0].values)
        head = next(records)
        cols = [head.index(label) for label in ["DateTime", "Cluster", "IDN", "Part", "Class"]]
        for index, row in enumerate(records):
            when, cluster, whale, part, kind = (row[i] for i in cols)
            second = round((when - EPOCH).total_seconds() if isinstance(when, datetime) else when * 86400)
            day = second // 86400
            observed = date.fromordinal(EPOCH.toordinal() + day)
            keep = (
                (observed.year, observed.month) not in ((2015, 2), (2015, 3))
                and not date(2010, 2, 3) <= observed <= date(2010, 2, 11)
                and observed != date(2009, 3, 18)
            )
            whale = identifier(whale)
            part = str(part or "").strip().upper()
            kind = str(kind or "").strip().upper()
            adult = kind in ("A", "AC", "AA", "CA")
            named = whale.isascii() and whale.isdecimal() and whale != "0"
            yield (
                index, second, day, identifier(cluster), whale, kind, keep, named,
                adult and bool(TAIL.search(part)), adult and part in ("LD", "RD"),
                part.startswith("F"),
            )
    finally:
        book.close()


COHORT = """
WITH age_day AS (
    SELECT day, whale, SUM(kind LIKE 'C%') <= SUM(kind LIKE 'A%') AS adult_day
    FROM photo GROUP BY day, whale
), age_life AS (
    SELECT whale,
           SUM(kind LIKE 'M%') <= SUM(kind LIKE 'A%' OR kind LIKE 'C%') AS adult_life,
           SUM(kind = 'M') = 0 AS no_m
    FROM photo GROUP BY whale
), candidate AS (
    SELECT photo.*,
           LAG(t) OVER (PARTITION BY day, whale ORDER BY t, row_no) AS previous
    FROM photo
    WHERE CASE WHEN :old THEN starts_f AND whale NOT IN ('', '0') ELSE fluke AND named END
)
SELECT candidate.day, cluster, candidate.whale, MIN(t) AS t
FROM candidate JOIN age_day USING (day, whale) JOIN age_life USING (whale)
WHERE cluster <> '' AND adult_day AND (previous IS NULL OR t - previous >= 120)
  AND CASE WHEN :old THEN no_m ELSE adult_life END
GROUP BY candidate.day, cluster, candidate.whale
"""
PAIRS = """
SELECT a.day, a.cluster, a.whale, b.whale, a.t, b.t
FROM dives a JOIN dives b ON (a.day, a.cluster) = (b.day, b.cluster) AND a.whale < b.whale
WHERE a.old = :old AND b.old = :old AND ABS(a.t - b.t) BETWEEN 1 AND 300
  AND (:old OR (a.whale <> '5562' AND b.whale <> '5562' AND a.day IN (SELECT day FROM good_day)))
"""
DORSALS = """
WITH firsts AS (
    SELECT day, cluster, whale, MIN(t) AS t
    FROM photo WHERE cluster <> '' AND keep AND named AND dorsal AND whale <> '5562'
    GROUP BY day, cluster, whale
), ranks AS (
    SELECT firsts.*, DENSE_RANK() OVER (PARTITION BY day, cluster ORDER BY t) AS r
    FROM firsts
)
SELECT day, cluster, COUNT(*) FILTER (WHERE r = 1), COUNT(*) FILTER (WHERE r = 2),
       MAX(CASE WHEN r = 1 THEN t END), MAX(CASE WHEN r = 2 THEN t END),
       MAX(CASE WHEN r = 1 THEN whale END), MAX(CASE WHEN r = 2 THEN whale END)
FROM ranks WHERE r <= 2 GROUP BY day, cluster
"""


def db_load(path):
    db = sqlite3.connect(":memory:")
    db.executescript("""
        CREATE TABLE photo (
            row_no INT, t INT, day INT, cluster TEXT, whale TEXT, kind TEXT,
            keep INT, named INT, fluke INT, dorsal INT, starts_f INT
        );
        CREATE TABLE dives (day INT, cluster TEXT, whale TEXT, t INT, old INT);
    """)
    db.executemany("INSERT INTO photo VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", source_rows(path))
    db.execute("CREATE TABLE good_day AS SELECT DISTINCT day FROM photo WHERE keep")
    for old in (0, 1):
        db.executemany("INSERT INTO dives VALUES (?, ?, ?, ?, ?)", [
            (*dive, old) for dive in db.execute(COHORT, {"old": old})
        ])
    db.execute("CREATE INDEX dives_idx ON dives (day, cluster, old, whale)")
    db.execute("CREATE INDEX photo_idx ON photo (day, cluster, whale, t)")
    return db


def score(db):
    cohort = {row[:4]: row[4:] for row in db.execute(PAIRS, {"old": 0})}
    overlap = {row[:4] for row in db.execute(PAIRS, {"old": 1})}
    counts = Counter()
    scored = []
    matched = set()
    daily = defaultdict(Counter)
    for (day, _, a, b), (ta, tb) in cohort.items():
        daily[a, b][day] += 1 if ta < tb else -1

    for day, cluster, at_open, at_end, start, end, first, second in db.execute(DORSALS):
        counts["clusters_with_dorsal"] += 1
        if at_open > 1:
            counts["opening_tie"] += 1
            continue
        if end is None or end - start > 300:
            counts["no_second_in_window"] += 1
            continue
        if at_end > 1:
            counts["freeze_tie"] += 1
            continue
        a, b = sorted((first, second))
        before = db.execute("""
            SELECT 1 FROM photo
            WHERE day = ? AND cluster = ? AND whale IN (?, ?) AND fluke AND t <= ? LIMIT 1
        """, (day, cluster, a, b, end)).fetchone()
        if before:
            counts["pre_fluke"] += 1
            continue
        counts["frozen"] += 1
        votes = daily.get((a, b), {})
        prior = [v for d, v in votes.items() if d < day]
        net = sum(v > 0 for v in prior) - sum(v < 0 for v in prior)
        if net:
            counts["frozen_with_history"] += 1
        key = day, cluster, a, b
        if key not in cohort:
            found = db.execute("""
                SELECT COUNT(*) FROM dives
                WHERE day = ? AND cluster = ? AND whale IN (?, ?) AND old = 0
            """, key).fetchone()[0]
            counts["no_joint_order" if found == 2 else "missing_eligible_fluke"] += 1
            continue
        matched.add(key)
        ta, tb = cohort[key]
        if min(ta, tb) <= end or max(ta, tb) > end + 300:
            counts["cohort_outside_horizon"] += 1
            continue
        counts["cohort_in_horizon"] += 1
        if net == 0:
            counts["in_horizon_history_abstention"] += 1
            continue
        historical = a if net > 0 else b
        earliest = a if ta < tb else b
        scored.append((key, first, int(first == earliest), int(historical == earliest)))

    def date_stats(cases):
        dates = defaultdict(lambda: [0, 0, 0])
        for key, _, dorsal, history in cases:
            stat = dates[key[0]]
            stat[0] += dorsal
            stat[1] += history
            stat[2] += 1
        n = len(dates)
        if not n:
            return [], None, None, None
        first_accuracy = sum(a / k for a, _, k in dates.values()) / n
        history_accuracy = sum(b / k for _, b, k in dates.values()) / n
        effects = [(a - b) / k for a, b, k in dates.values()]
        return effects, first_accuracy, history_accuracy, sum(effects) / n

    def delete(index):
        groups = {row[0][:1] if index == 0 else row[0][2:] for row in scored}
        trials = []
        for group in groups:
            selected = [row for row in scored if (row[0][:1] if index == 0 else row[0][2:]) != group]
            effects, _, _, difference = date_stats(selected)
            if selected:
                trials.append((difference, len(selected), len(effects)))
        if not trials:
            return None
        return {field: [min(vals), max(vals)] for field, vals in zip(
            ("difference", "cases", "dates"), zip(*trials)
        )}

    effects, first_accuracy, history_accuracy, difference = date_stats(scored)
    n = len(effects)
    interval = None
    if n >= 10:
        radius = 2.262 * sqrt(sum((e - difference) ** 2 for e in effects) / (n * (n - 1)))
        interval = [difference - radius, difference + radius]
    conflicts = [row for row in scored if row[2] != row[3]]
    seen = defaultdict(set)
    for key, first, _, _ in scored:
        seen[key[2:]].add((key[0], first))
    switched = {
        pair for pair, sightings in seen.items()
        if len({d for d, _ in sightings}) > 1 and len({w for _, w in sightings}) == 2
    }
    switch_conflicts = [row for row in conflicts if row[0][2:] in switched]

    def hits(cases):
        return [sum(row[index] for row in cases) for index in (2, 3)]

    return {
        "cohort_cases": len(cohort), "cohort_dates": len({key[0] for key in cohort}),
        "cohort_clusters": len({key[:2] for key in cohort}), "cohort_pairs": len({key[2:] for key in cohort}),
        "cohort_overlap": len(cohort.keys() & overlap),
        "cohort_without_frozen_dorsal": len(cohort.keys() - matched), "cascade": dict(counts),
        "scored": len(scored), "scored_dates": n, "scored_clusters": len({row[0][:2] for row in scored}),
        "scored_pairs": len(seen), "scored_overlap": sum(key in overlap for key, *_ in scored),
        "raw_hits": hits(scored), "date_weighted_hits": [first_accuracy, history_accuracy] if n else None,
        "date_weighted_difference": difference, "interval": interval, "disagreements": len(conflicts),
        "disagreement_dates": len({row[0][0] for row in conflicts}),
        "disagreement_pairs": len({row[0][2:] for row in conflicts}), "disagreement_wins": hits(conflicts),
        "switched_pairs": len(switched), "switched_conflicts": len(switch_conflicts),
        "switched_conflict_wins": hits(switch_conflicts), "delete_date": delete(0), "delete_pair": delete(2),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photos", type=Path)
    args = parser.parse_args()
    with db_load(args.photos) as db:
        results = score(db)
    print(json.dumps(results, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

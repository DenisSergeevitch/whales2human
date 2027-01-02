"""Independent T-3117 SQLite pairing and augmented least-squares replay."""

from collections import Counter, defaultdict
import csv
import hashlib
import json
import math
from pathlib import Path
import sqlite3
import sys

import numpy as np


SHA = {
    "listeners": "8afddbdfb2eef8f40ba88d7572dd0d8e92b2422f71ad2b539fb05df1ecd5067d",
    "looks": "68866c6853e9b85477cc7efdb8eccceb203e593d2c7e9deb4146ab2e86badd10",
}


def finite(value):
    try:
        return math.isfinite(float(value))
    except (ValueError, TypeError):
        return False


def read_tables(folder):
    with sqlite3.connect(":memory:") as database:
        database.create_function("finite", 1, finite)
        database.create_function("ln", 1, math.log)
        database.create_function("log2", 1, math.log2)
        for name, digest in SHA.items():
            path = folder / (name + ".csv")
            if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                raise ValueError(f"Unexpected digest: {name}")
            with path.open(encoding="utf-8", newline="") as stream:
                reader = csv.reader(stream)
                fields = next(reader)
                columns = ",".join('"' + f.replace('"', '""') + '"' for f in fields)
                database.execute(f"CREATE TABLE {name} ({columns})")
                parameters = ",".join("?" for _ in fields)
                database.executemany(f"INSERT INTO {name} VALUES ({parameters})", reader)
        invalid = database.execute("""
            SELECT count(*) FROM listeners
            WHERE training NOT IN ('0','1') OR
              (what IN ('bout','quiet','120 s before') AND NOT finite(moment))
        """).fetchone()[0]
        if invalid:
            raise ValueError("Unexpected training flag or timestamp")
        return database.execute("""
            WITH permitted AS (
                SELECT training AS tr, encounter AS e, deployment AS dep, CAST(moment AS REAL) AS t,
                       what AS w, call, CAST(delay AS REAL) AS d, CAST(before AS REAL) AS b,
                       CAST(strength AS REAL) AS s, CAST(last AS REAL) AS z,
                       ln(CAST(age AS REAL)) AS a,
                       CASE WHEN finite(way) THEN CAST(way AS REAL) END AS y
                FROM listeners AS track
                WHERE ((training='1' AND what='quiet') OR
                    (training='0' AND what IN ('bout','quiet','120 s before')))
                  AND NOT (deployment='dep04_s9' AND CAST(moment AS REAL)>=1585785600)
                  AND NOT EXISTS (SELECT 1 FROM looks WHERE eye='not' AND looks.call=track.call)
                  AND delay<>'' AND own_ms='' AND finite(delay) AND finite(before)
                  AND finite(strength) AND finite(last) AND finite(age) AND CAST(age AS REAL)>0
            ), ranked AS (
                SELECT *, row_number() OVER (PARTITION BY tr,e,dep,t,w,call ORDER BY d) AS lo,
                          row_number() OVER (PARTITION BY tr,e,dep,t,w,call ORDER BY d DESC) AS hi,
                          count(*) OVER (PARTITION BY tr,e,dep,t,w,call,d) AS ties,
                          count(*) OVER (PARTITION BY tr,e,dep,t,w,call) AS n
                FROM permitted
            )
            SELECT l.tr,l.e,l.dep,l.t,l.w,l.call,
                   abs(l.b-h.b),(l.b+h.b)/2,(abs(l.b)+abs(h.b))/2,
                   (l.s+h.s)/2,(l.z+h.z)/2,(l.a+h.a)/2,(l.d+h.d)/2,h.d-l.d,log2(1+l.n),
                   l.d,l.b,l.s,l.z,l.a,h.d,h.b,h.s,h.z,h.a,log2(1+l.n),l.y,h.y
            FROM ranked l JOIN ranked h USING(tr,e,dep,t,w,call)
            WHERE l.lo=1 AND h.hi=1 AND l.ties=1 AND h.ties=1 AND h.d-l.d>=30
            ORDER BY 1,2,3,4,5,6
        """).fetchall()


def standardize(values, sample, weights):
    center = np.average(values[sample], axis=0, weights=weights)
    spread = np.sqrt(np.average((values[sample] - center) ** 2, axis=0, weights=weights))
    return (values - center) / np.where(spread < 1e-12, 1, spread)


def calculate_panel(weeks, expected_columns):
    if not weeks:
        return None
    by_week = [np.mean(np.asarray(rows), axis=0) for rows in weeks.values()]
    statistics = np.mean(by_week, axis=0)
    signs = (1, -1) if expected_columns == 2 else (1, -1, -1, 1)
    agreement = [r[0] for r in statistics]
    excess = [a - (p*q + (1-p)*(1-q)) for a, p, q in statistics]
    return {
        "arms_agreement_low_high": statistics.tolist(),
        "contrast": sum(a*s for a, s in zip(agreement, signs)),
        "marginal_adjusted_contrast": sum(a*s for a, s in zip(excess, signs)),
    }


def replay(rows):
    matching = np.array([r[6:15] for r in rows])
    regressors = np.array([r[15:26] for r in rows])
    targets = np.array([r[26:] for r in rows], dtype=float)
    epoch = [r[3] for r in rows]
    week = [int(t // 604800) for t in epoch]
    good = np.isfinite(targets).all(axis=1)
    training = [i for i, r in enumerate(rows) if r[0] == "1" and good[i]]
    bouts = [i for i, r in enumerate(rows) if r[0] == "0" and r[4] == "bout"]
    leads = [i for i, r in enumerate(rows) if r[0] == "0" and r[4] == "120 s before"]
    if any(len({rows[i][5] for i in indices}) != len(indices) for indices in (bouts, leads)):
        raise ValueError("Duplicate bout or lead IDs")
    lead_by_call = {rows[i][5]: i for i in leads}
    quiet = defaultdict(list)
    for i, r in enumerate(rows):
        if r[0] == "0" and r[4] == "quiet":
            quiet[r[1:3]].append(i)
    all_weeks = defaultdict(list)
    paired_weeks = defaultdict(list)
    fold_counts, ids = [], []
    for period in sorted({week[i] for i in bouts}):
        test = [i for i in bouts if week[i] == period]
        held = {rows[i][1] for i in test}
        embargo = [r[3] for r in rows if r[0] == "0" and r[1] in held]
        sample = [
            i for i in training if week[i] != period and rows[i][1] not in held
            and all(abs(epoch[i] - value) > 86400 for value in embargo)
        ]
        sizes = Counter(week[i] for i in sample)
        fold_counts.append([period, len(test), len(sample), len(sizes), len(training) - len(sample)])
        if len(sample) < 50 or len(sizes) < 8:
            continue
        weights = np.array([1 / sizes[week[i]] for i in sample], dtype=float)
        weights /= weights.sum()
        z = standardize(matching, sample, weights)
        x = np.column_stack((np.ones(len(rows)), standardize(regressors, sample, weights)))
        root = np.sqrt(weights)[:, None]
        regularization = np.column_stack((np.zeros(11), np.eye(11) * np.sqrt(0.1)))
        beta, _, _, _ = np.linalg.lstsq(
            np.vstack((x[sample] * root, regularization)),
            np.vstack((targets[sample] * root, np.zeros((11, 2)))),
            rcond=None,
        )
        raw = targets - x @ beta
        probability = np.where(raw > 0, 1, np.where(raw < 0, 0, 0.5))

        def outcome(group):
            signs = probability[group]
            same = np.sum(np.where(np.any(signs == 0.5, axis=1), 0.5,
                                   np.equal(signs[:, 0], signs[:, 1])))
            return [same / len(group), *signs.mean(axis=0)]

        def take(i):
            def ranking(j):
                differences = (z[i] - z[j]).tolist()
                return (4 * differences[0] ** 2 + math.fsum(v*v for v in differences[1:]),
                        epoch[j], rows[j][5])

            chosen = []
            for j in sorted(quiet[rows[i][1:3]], key=ranking):
                if all(epoch[j] != epoch[k] for k in chosen):
                    chosen.append(j)
                if len(chosen) == 3:
                    break
            if len(chosen) != 3 or not all(good[j] for j in [i, *chosen]):
                return None
            return [outcome([i]), outcome(chosen)], [epoch[j] for j in chosen]

        for i in test:
            selection = take(i)
            if selection is None:
                continue
            arms, matches = selection
            all_weeks[period].append(arms)
            j = lead_by_call.get(rows[i][5])
            lead_matches = []
            if j is not None and rows[i][1:3] == rows[j][1:3] and abs((epoch[j] + 120) - epoch[i]) <= 0.0011:
                control = take(j)
                if control is not None:
                    lead_arms, lead_matches = control
                    paired_weeks[period].append(arms + lead_arms)
            ids.append([rows[i][5], matches, lead_matches])
    return {
        "pre_pairs": len(rows), "folds": fold_counts,
        "calls": sum(map(len, all_weeks.values())), "paired_calls": sum(map(len, paired_weeks.values())),
        "match_sha256": hashlib.sha256(json.dumps(sorted(ids), separators=(",", ":")).encode()).hexdigest(),
        "primary": calculate_panel(all_weeks, 2), "paired": calculate_panel(paired_weeks, 4),
    }


if __name__ == "__main__":
    print(json.dumps(replay(read_tables(Path(sys.argv[1]))), indent=2, allow_nan=False))

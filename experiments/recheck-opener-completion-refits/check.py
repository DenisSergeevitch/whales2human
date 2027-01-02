"""Independent SQL interval screen and direct weighted least-squares replay."""
import itertools
import json
import os
import runpy
import sqlite3
import sys
from pathlib import Path

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np

CASES = runpy.run_path(str(Path(__file__).with_name("cases.py")))
DB = sqlite3.connect(":memory:")
DB.execute("CREATE TABLE span (i INTEGER PRIMARY KEY, start REAL, end REAL)")
TOLERANCE = 1e-9
TIE = 1e-10


def sql_runs(rows):
    DB.execute("DELETE FROM span")
    DB.executemany("INSERT INTO span VALUES (?, ?, ?)", [
        (i, start, mark["end"] if mark else None)
        for i, (start, mark) in enumerate(rows)
    ])
    ids = DB.execute("""
        WITH clean AS (
            SELECT x.*,
              CASE WHEN x.end IS NOT NULL AND NOT EXISTS (
                SELECT 1 FROM span AS y
                WHERE y.end IS NOT NULL AND (
                  (y.i < x.i AND x.start - y.end < .05) OR
                  (x.i < y.i AND y.start - x.end < .05)
                )
              ) THEN 1 ELSE 0 END AS keep
            FROM span AS x
        ), prior AS (
            SELECT *, LAG(end) OVER (ORDER BY i) AS prev_end,
                   LAG(keep) OVER (ORDER BY i) AS prev_keep
            FROM clean
        ), runs AS (
            SELECT *, SUM(CASE WHEN keep = 0 OR COALESCE(prev_keep, 0) = 0
                                    OR start - prev_end > 60 THEN 1 ELSE 0 END)
                      OVER (ORDER BY i) AS run
            FROM prior
        )
        SELECT run, i FROM runs WHERE keep = 1 ORDER BY i
    """).fetchall()
    return [[rows[i][1] for _, i in items]
            for _, items in itertools.groupby(ids, key=lambda pair: pair[0])]


def check_raw_labels(path, cases):
    target_by_anchor = {}
    DB.execute("CREATE TABLE marks (i INTEGER PRIMARY KEY, id INTEGER, start REAL, end REAL, f INTEGER)")
    ids = {r["anchor"] for r in cases}
    for _, group in CASES["groups"](path):
        DB.execute("DELETE FROM marks")
        DB.executemany("INSERT INTO marks VALUES (?, ?, ?, ?, ?)", [
            (i, mark["id"] if mark else None, start, mark["end"] if mark else None,
             mark["focal"] if mark else None)
            for i, (start, mark) in enumerate(group)
        ])
        for a, next_id, label in DB.execute("""
            SELECT anchor.id,
                   CASE WHEN next.id IS NOT NULL AND next.start - anchor.end > 0
                         AND next.start - anchor.end <= 60 THEN next.id END,
                   CASE WHEN next.id IS NOT NULL AND next.start - anchor.end > 0
                         AND next.start - anchor.end <= 60
                     THEN CAST(next.f = 1 AND next.start - anchor.end <= 5 AS INTEGER) END
            FROM marks AS anchor LEFT JOIN marks AS next ON next.i = anchor.i + 1
            WHERE anchor.f = 0
        """):
            if a in ids:
                target_by_anchor[a] = (next_id, label)
    if target_by_anchor != {r["anchor"]: (r["target"], r["y"]) for r in cases}:
        raise ValueError("SQL successor identities or labels mismatch")


def solve(x, y, dates, pool):
    predictions = np.empty((len(y), len(x)))
    leakage_max = 0.
    for day in sorted(set(dates)):
        use = np.array([keep and d != day for keep, d in zip(pool, dates)])
        held = np.array([d == day for d in dates])
        groups = [d for d, yes in zip(dates, use) if yes]
        weights = np.array([1 / groups.count(d) for d in groups])
        weights /= sum(weights)
        train = x[use]
        centered = train - np.average(train, axis=0, weights=weights)
        scales = np.average(centered**2, axis=0, weights=weights)**.5
        scales[scales < 1e-12] = 1
        fit_rows = np.column_stack((np.ones(sum(use)), centered / scales))
        eval_rows = np.column_stack((np.ones(sum(held)),
                                     (x[held] - np.average(train, axis=0, weights=weights)) / scales))
        penalty = np.diag([0., *([np.sqrt(.1)] * train.shape[1])])
        design = np.vstack((weights[:, None]**.5 * fit_rows, penalty))
        # Solve both classes in one call, slicing the response before constructing the RHS.
        labels = np.concatenate((y[:, use].T, 1 - y[:, use].T), axis=1)
        r = np.vstack((weights[:, None]**.5 * labels,
                       np.zeros((penalty.shape[0], labels.shape[1]))))
        coefficients = np.linalg.lstsq(design, r, rcond=None)[0]
        p, q = np.split(np.clip(eval_rows @ coefficients, 0, 1), 2, axis=1)
        predictions[:, held] = np.divide(p, p + q, out=np.full_like(p, .5), where=p + q > 0).T
        alternative = y[0].copy()
        alternative[held] = 1 - alternative[held]
        alt_label = alternative[use]
        alt_rhs = np.vstack((weights[:, None]**.5 * np.column_stack((alt_label, 1 - alt_label)),
                             np.zeros((penalty.shape[0], 2))))
        alt = np.clip(eval_rows @ np.linalg.lstsq(design, alt_rhs, rcond=None)[0], 0, 1)
        alt_p = np.divide(alt[:, 0], alt.sum(axis=1), out=np.full(len(alt), .5),
                          where=alt.sum(axis=1) > 0)
        leakage_max = max(leakage_max, float(max(abs(alt_p - predictions[0, held]))))
    return predictions, leakage_max


def check(path, result):
    rows = CASES["collect"](path, screening=sql_runs)
    check_raw_labels(path, rows)
    known = [r["status"] == "retained" for r in rows]
    flexible = [i for i, keep in enumerate(known) if not keep]
    reference = [r["y"] or 0 for r in rows]
    dates = [r["date"] for r in rows]
    worlds = []
    constrained = []
    for assignment in itertools.product((0, 1), repeat=len(flexible)):
        y = reference[:]
        for i, value in zip(flexible, assignment):
            y[i] = value
        worlds.append(y)
        constrained.append(all(y[i] == reference[i] for i in flexible
                               if rows[i]["status"] == "excluded_recorded"))
    y = np.array(worlds)
    constrained = np.array(constrained)
    designs = [np.array([r["base"] for r in rows]), np.array([r["base"] + r["extra"] for r in rows])]
    fixed, refit = [], []
    maximum = 0.
    comparisons = 0

    def agree(actual, expected):
        nonlocal maximum, comparisons
        deviation = float(np.max(np.abs(np.asarray(actual) - np.asarray(expected))))
        maximum = max(maximum, deviation)
        comparisons += np.asarray(actual).size
        if deviation > TOLERANCE:
            raise ValueError(f"Independent replay discrepancy {actual!r} vs {expected!r}")

    for x in designs:
        q, leakage = solve(x, y[:1], dates, known)
        agree(leakage, 0.)
        fixed.append(q)
        q, leakage = solve(x, y, dates, [True] * len(rows))
        agree(leakage, 0.)
        refit.append(q)
    date_array = np.array(dates)
    unique = sorted(set(dates))
    agree((len(rows), sum(known), len(unique)), (result["cases"], result["retained"], result["dates"]))
    retained_by_date = [(date_array == d) & np.array(known) for d in unique]
    agree(
        [np.mean([2 * ((x[0, choose] - y[0, choose])**2).mean() for choose in retained_by_date])
         for x in fixed],
        result["retained_replay"],
    )
    for omit in (False, True):
        masks = [date_array == d for d in unique if not (omit and d == result["largest_date"])]
        losses = [np.column_stack([
            np.mean([2 * ((p[:, choose] - y[:, choose])**2).mean(1) for choose in masks], axis=0)
            for p in forecasts
        ]) for forecasts in (fixed, refit)]
        for use, name in ((np.ones(len(y), dtype=bool), "all"), (constrained, "recorded_fixed")):
            key = "omit_largest_" + name if omit else name
            stated = result["scenarios"][key]
            agree(sum(use), stated["worlds"])
            sign = []
            for loss, model in zip(losses, ("fixed", "refit")):
                b, a = loss[use].T
                g = b - a
                rel = g[b > 0] / b[b > 0]
                for values, field in ((b, "history"), (a, "history_plus_cue"),
                                      (g, "gain"), (rel, "relative")):
                    if values.size:
                        agree((min(values), max(values)), stated[model][field])
                    elif stated[model][field] is not None:
                        raise ValueError("Empty relative summary mismatch")
                for count, field in ((sum(g > TIE), "positive"), (sum(g < -TIE), "negative"),
                                     (sum(abs(g) <= TIE), "tie"), (sum(rel >= .02), "at_least_2pct"),
                                     (sum(b <= 0), "undefined_relative")):
                    agree(count, stated[model][field])
                sign.append(g)
            gap = sign[1] - sign[0]
            agree((min(gap), max(gap)), stated["refit_minus_fixed_gain"])
            worlds_here = np.flatnonzero(use)
            for edge, value in (("min_refit_gain", min(sign[1])), ("max_refit_gain", max(sign[1]))):
                i = worlds_here[np.flatnonzero(abs(sign[1] - value) <= TIE)[0]]
                point = stated["points"][edge]
                agree(i, point["world"])
                agree(losses[0][i], point["fixed_loss"])
                agree(losses[1][i], point["refit_loss"])
            witness = worlds_here[(sign[0] > TIE) & (sign[1] < -TIE)]
            point = stated["points"]["first_counterexample"]
            if len(witness):
                agree(witness[0], point["world"])
                agree(losses[0][witness[0]], point["fixed_loss"])
                agree(losses[1][witness[0]], point["refit_loss"])
            elif point is not None:
                raise ValueError("Unexpected counterexample")
    return {
        "agreements": comparisons, "max_absolute_discrepancy": maximum,
        "sql_cases": len(rows), "worlds": len(y),
        "held_out_label_guard": "passed",
    }


if __name__ == "__main__":
    with open(sys.argv[2], encoding="utf-8-sig") as f:
        result = json.load(f)
    print(json.dumps(check(sys.argv[1], result), indent=2, sort_keys=True, allow_nan=False))

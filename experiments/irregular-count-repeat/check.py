"""Rebuild issues and outcomes from the table and independently fit both models."""

import argparse
import csv
from collections import Counter, defaultdict
from math import log
from pathlib import Path
from runpy import run_path
from statistics import mean

import numpy as np

primary = run_path(str(Path(__file__).with_name("score.py")))
EPS, RELEASE, TAGS, VIEWS, execute = (
    primary[name] for name in ("EPS", "RELEASE", "TAGS", "VIEWS", "execute")
)


def recount(path):
    groups = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for line, raw in enumerate(csv.DictReader(stream), 2):
            rec = raw["REC"]
            if rec[:6] not in VIEWS:
                continue
            count = int(raw["nClicks"])
            gaps = tuple(float(raw[f"ICI{i}"]) for i in range(1, count))
            assert all(g > 0 and np.isfinite(g) for g in gaps)
            start = float(raw["TsTo"])
            groups[rec].append((start, start + sum(gaps), int(raw["Whale"]), line, gaps))
    views = [(rec[:6], row) for rec, rows in groups.items() for row in rows
             if row[2] == 1 and row[4]]
    disputes = {a[3] for tag, a in views for oth, b in views
                if tag != oth and VIEWS[tag] == VIEWS[oth] and len(a[4]) == len(b[4])
                and max(abs(x - y) for x, y in zip(a[4], b[4])) < .002}
    issued = {}
    for rec, rows in groups.items():
        tag = rec[:6]
        if tag not in TAGS:
            continue
        cut = RELEASE.get(tag, float("inf")) - 30
        rows.sort()
        b_rows = [r for r in rows if r[2] == 1]
        used = set()

        def clear(row):
            return sum(start <= row[1] + EPS and end >= row[0] - EPS
                       for start, end, _, _, _ in rows) == 1

        for a in (row for row in rows if row[2] == 2):
            if len(a[4]) < 3 or a[1] >= cut or not clear(a):
                continue
            prior = [r for r in b_rows if 0 < a[0] - r[0] <= 60]
            if len(prior) < 2 or any(p[1] >= a[0] or p[3] in disputes for p in prior):
                continue
            p, q = prior[-2:]
            if max(p[1], q[1]) >= cut or q[3] in used:
                continue
            used.add(q[3])
            next_b = next((r for r in b_rows if r[0] > a[1]), None)
            future = None
            if next_b and .25 - EPS <= next_b[0] - a[1] <= 10 + EPS:
                if next_b[1] < cut and next_b[3] not in disputes and clear(next_b):
                    future = (next_b[3], int(len(next_b[4]) == len(q[4])))
            logs = np.log(a[4][:3])
            p_count, q_count = len(p[4]) + 1, len(q[4]) + 1
            features = [log(q_count), log(p_count), int(p_count == q_count),
                        mean(len(r[4]) + 1 == q_count for r in prior),
                        mean(len(u[4]) == len(v[4]) for u, v in zip(prior, prior[1:])),
                        log(mean(q[4])) if q[4] else 0, int(not q[4]),
                        log(mean(p[4])) if p[4] else 0, int(not p[4]),
                        q[0] - p[0], a[0] - q[1], log(len(a[4]) + 1),
                        float(logs.mean()),
                        sum(0 < a[0] - r[0] <= 60 for r in rows), len(prior)]
            issued[a[3]] = (q[3], p[3], future, features, float(logs.std()))
    return issued


def descent(train, test, extra):
    def matrix(rows):
        return np.array([r["features"] + ([r["cue"]] if extra else []) for r in rows])

    x, y = matrix(train), np.array([row["y"] for row in train])
    counts = Counter(r["date"] for r in train)
    w = np.array([1 / (len(counts) * counts[r["date"]]) for r in train])
    if min(y) == max(y):
        return np.full(len(test), (sum(y) + 1) / (len(y) + 2))
    center = np.average(x, axis=0, weights=w)
    sd = np.sqrt(np.average((x - center) ** 2, axis=0, weights=w))
    sd[sd < 1e-12] = 1
    z = np.column_stack((np.ones(len(x)), (x - center) / sd))
    beta = np.zeros(z.shape[1])
    shrink = np.array([0] + [.2] * x.shape[1])
    rate = 1 / (np.linalg.norm((w ** .5)[:, None] * z, ord=2) ** 2 / 4 + .2)
    for _ in range(50000):
        probs = 1 / (1 + np.exp(-(z @ beta)))
        update = rate * (z.T @ (w * (probs - y)) + shrink * beta)
        beta -= update
        if max(abs(update)) < 1e-12:
            break
    else:
        raise RuntimeError("Independent fit did not converge")
    return 1 / (1 + np.exp(-(beta[0] + ((matrix(test) - center) / sd) @ beta[1:])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    args = parser.parse_args()
    _, details = execute(args.input)
    independent = recount(args.input)
    assert set(independent) == {row["a"] for row in details["issued"]}
    for row in details["issued"]:
        last, prev, outcome, features, cue = independent[row["a"]]
        assert (last, prev) == (row["last"], row["prev"])
        assert outcome == ((row["b"], row["y"]) if "y" in row else None)
        np.testing.assert_allclose(row["features"], features, atol=1e-9)
        assert abs(row["cue"] - cue) < 1e-9
    groups = primary["load"](args.input)
    ambiguity = primary["disputes"](groups)
    for row in details["issued"]:
        marks = groups[row["rec"]]
        a = next(c for c in marks if c.row == row["a"])
        cut = RELEASE.get(row["rec"][:6], float("inf")) - 30
        prefix = [c for c in marks if c.start <= row["time"] + EPS]
        full = primary["issue"](a, marks, ambiguity, cut)
        masked = primary["issue"](a, prefix, ambiguity, cut)
        assert masked == full
        assert masked[1]["features"] == row["features"]
    scored = details["predictions"]
    for day in sorted({r["date"] for r in scored}):
        train = [r for r in scored if r["date"] != day]
        test = [r for r in scored if r["date"] == day]
        for extra, col in ((False, "context"), (True, "added")):
            p = descent(train, test, extra)
            np.testing.assert_allclose(p, [r[col] for r in test], atol=1e-9, rtol=0)
            print(day, col, len(p), f"{mean((x - r['y']) ** 2 for x, r in zip(p, test)):.10f}")
    print(f"Rebuilt {len(independent)} issues and {len(scored)} scored outcomes")


if __name__ == "__main__":
    main()

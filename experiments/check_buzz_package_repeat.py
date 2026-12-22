"""Reconstruct the cohort from source records and refit via augmented least squares."""
import argparse
import csv
import os
import sys
from bisect import bisect_right
from collections import defaultdict
from math import isclose, isfinite
from pathlib import Path
from statistics import mean

os.environ["OPENBLAS_NUM_THREADS"] = "1"
os.environ["OMP_NUM_THREADS"] = "1"
os.environ["MKL_NUM_THREADS"] = "1"
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from buzz_rdx import read_table

TAGS = {1: ("241a", "241b"), 3: ("244a", "245a"),
        8: ("255b", "255c"), 9: ("259a", "259b")}
FLAGS = ("BUZZ_pres", "DW_2h", "UPAS_2h", "TS")


def grid(rows, lo, hi):
    return (0 <= lo <= hi < len(rows)
            and all(abs(y["datetime"] - x["datetime"] - 60) <= .001
                    for x, y in zip(rows[lo:hi], rows[lo + 1:hi + 1])))


def valid(row):
    return (row["baseline"] == 1 and isfinite(row["depth_first"])
            and isfinite(row["fluken"]) and row["fluken"] >= 0
            and all(row[key] in (0, 1) for key in FLAGS))


def mechanical(rows, idx):
    before = rows[idx - 4:idx]
    depth = rows[idx]["depth_first"]
    deep = 1
    for offset in range(1, 10):
        i = idx - offset
        if not grid(rows, i, i + 1) or not (
            isfinite(rows[i]["depth_first"]) and rows[i]["depth_first"] >= 100
        ):
            break
        deep += 1
    steps = [later["depth_first"] - earlier["depth_first"]
             for earlier, later in zip(before, rows[idx - 3:idx + 1])]
    return [depth, deep, *steps, *(r["fluken"] for r in before),
            *(before[-1][name] for name in FLAGS[1:])]


def histories(a, a_times, b, j):
    t = b[j]["datetime"]
    i = bisect_right(a_times, t - 60) - 1
    if not grid(a, i - 6, i) or not grid(b, j - 4, j):
        return None
    if not all(valid(row) for row in a[i - 6:i] + b[j - 4:j]):
        return None
    lag = t - a_times[i]
    if not (60 <= lag < 120 and all(isfinite(r["depth_first"]) and r["depth_first"] >= 100
                                   for r in (a[i], b[j]))):
        return None
    h = mechanical(b, j) + [row[FLAGS[0]] for row in b[j - 4:j]]
    c = h + mechanical(a, i) + [
        mean(r[FLAGS[0]] for r in a[i - 6:i - 3]),
        a[i]["depth_first"] - b[j]["depth_first"], lag,
    ]
    return i, h, c


def marked_pair(rows, j):
    if not grid(rows, j, j + 1) or not all(valid(row) for row in rows[j:j + 2]):
        return None
    return int(all(row[FLAGS[0]] == 1 for row in rows[j:j + 2]))


def reconstruct(table):
    tags = defaultdict(list)
    for i, tag in enumerate(table["tag"]):
        tags[tag].append({name: values[i] for name, values in table.items()})
    for rows in tags.values():
        rows.sort(key=lambda row: row["datetime"])
    events = {}
    for pair, names in TAGS.items():
        for a_name, b_name in (names, names[::-1]):
            a, b = (tags["sw19_" + name] for name in (a_name, b_name))
            a_times = [row["datetime"] for row in a]
            for j in range(4, len(b) - 1):
                p = histories(a, a_times, b, j)
                if p is None:
                    continue
                i, h, c = p
                pattern = "".join(str(int(row[FLAGS[0]])) for row in a[i - 3:i])
                if pattern not in ("011", "101"):
                    continue
                y = marked_pair(b, j)
                if y is None:
                    continue
                cue = int(pattern == "011")
                key = pair, a[i - 3]["row"], b[j]["row"]
                assert key not in events
                row = dict(y=y, H=h, C=c, F=c + [cue], cue=cue, pair=pair,
                           b=b[j]["tag"], a=a[i]["tag"], lead=b[j]["datetime"] - a_times[i])
                events[key] = row
                k = j - 8
                if not grid(b, k, j) or abs(b[j]["datetime"] - b[k]["datetime"] - 480) > .001:
                    continue
                old = histories(a, a_times, b, k)
                earlier_y = marked_pair(b, k)
                if old is None or earlier_y is None:
                    continue
                margin = a_times[i - 3] - b[k]["datetime"] - 120
                assert margin >= 59.996
                row.update(pre_first=b[k]["row"], margin=margin, pre_y=earlier_y,
                           pre_H=old[1], pre_C=old[2], pre_F=old[2] + [cue])
    return events


def fit_and_predict(train, test, model, prefix):
    columns = np.array([r[prefix + model] for r in train])
    target = np.array([r[prefix + "y"] for r in train])
    center, scales = columns.mean(axis=0), columns.std(axis=0)
    scales[scales == 0] = 1
    predictors = (columns - center) / scales
    design = np.column_stack((np.ones(len(train)), predictors))
    penalty = np.column_stack((np.zeros(columns.shape[1]), np.sqrt(10) * np.eye(columns.shape[1])))
    solution = np.linalg.lstsq(np.vstack((design, penalty)),
                               np.r_[target, np.zeros(columns.shape[1])], rcond=None)[0]
    return [min(1.0, max(0.0, solution[0] + sum(x * w for x, w in zip(
        (np.array(r[prefix + model]) - center) / scales, solution[1:])))) for r in test]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("details", type=Path)
    args = parser.parse_args()
    events = reconstruct(read_table(args.data))
    with args.details.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    scored = {tuple(int(row[key]) for key in ("pair", "a_first", "b_first")): row for row in rows}
    assert len(scored) == len(rows) and scored.keys() == events.keys()
    for key, expected in events.items():
        recorded = scored[key]
        for column in ("a", "b", "cue", "y", "pre_first", "pre_y"):
            actual = expected.get(column, "")
            assert str(actual) == recorded[column], (column, key, actual, recorded[column])
        for column in ("lead", "margin"):
            assert (recorded[column] == "" if column not in expected else
                    isclose(expected[column], float(recorded[column]), abs_tol=1e-9))
    keys = list(scored)
    matched = [key for key in keys if "pre_y" in events[key]]
    print(f"Recounted {len(keys)} post rows and {len(matched)} matched rows from source.")
    for cohort, label, prefix in ((keys, "post", ""), (matched, "matched_post", ""),
                                  (matched, "matched_pre", "pre_")):
        totals = defaultdict(list)
        for pair in TAGS:
            held = [key for key in cohort if key[0] == pair]
            train = [key for key in cohort if key[0] != pair]
            if not held or not train:
                continue
            for model in ("H", "C", "F"):
                predictions = fit_and_predict([events[k] for k in train], [events[k] for k in held], model, prefix)
                residuals = defaultdict(list)
                for key, prediction in zip(held, predictions):
                    row = events[key]
                    recorded = float(scored[key][label + "_" + model])
                    assert isclose(prediction, recorded, abs_tol=1e-10), (label, model, key, prediction, recorded)
                    residuals[row["b"]].append((prediction - row[prefix + "y"]) ** 2)
                totals[model].append(mean(map(mean, residuals.values())))
            for cue in (1, 0):
                ys = [events[key][prefix + "y"] for key in held if events[key]["cue"] == cue]
                print(f"{label} pair {pair} cue {cue}: {sum(ys)}/{len(ys)}")
        losses = [mean(totals[model]) for model in ("H", "C", "F")]
        print(f"{label} H/C/F {losses[0]:.9f} {losses[1]:.9f} {losses[2]:.9f}; "
              f"C-F {losses[1] - losses[2]:+.9f}")
    print("All cohort, outcome and forecast comparisons passed.")


if __name__ == "__main__":
    main()

"""Independently verify the local trace's outcomes and refit its forecasts."""
import argparse
import csv
import os
from collections import defaultdict
from decimal import Decimal
from math import degrees, isclose, log, log1p, pi, sqrt
from pathlib import Path
from runpy import run_path
from statistics import mean, pstdev

for variable in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat

PARENT = Path(__file__).resolve().parents[1]
D = Decimal


def outcome(roll, fs, q, first_step, last_step):
    angles = [float(roll[int((q + D(k) / 2) * fs)])
              for k in range(first_step, last_step + 1)]
    speeds = []
    for a, b in zip(angles, angles[1:]):
        angle = abs(b - a) % (2 * pi)
        speeds.append(degrees(min(angle, 2 * pi - angle)) * 2)
    return log1p(sqrt(mean(v * v for v in speeds)))


def verify_motion(inputs, by_tag):
    with (inputs / "retag.csv").open(newline="", encoding="utf-8-sig") as f:
        source = dict(enumerate(csv.DictReader(f), 2))
    raw = [(name, tag) for tag in by_tag for name in inputs.glob(f"*_{tag}prh*.mat")]
    assert len(raw) == len(by_tag) and len({tag for _, tag in raw}) == len(by_tag)
    for path, tag in raw:
        fields = loadmat(path, variable_names=("roll", "fs"), squeeze_me=True)
        rate, roll = D(str(fields["fs"])), fields["roll"]
        for row in by_tag[tag]:
            mark = source[int(row["row"])]
            assert mark["Tag"][2:] == tag and mark["REC"] == row["rec"]
            assert mark["Focal"] == "0.0" and int(mark["Whale"]) > 1
            q = D(mark["TsTo"]) + 2
            assert int((q + D(".5")) * rate) == int(row["start_index"])
            g1, g2, g3, g4 = [D(mark[f"ICI{i}"]) for i in range(1, 5)]
            assert isclose(log(float((g3 + g4) / (g1 + g2))), float(row["cue"]), abs_tol=1e-12)
            for key, start, end in (("observed", 1, 9), ("repeat", -8, 0)):
                assert isclose(outcome(roll, rate, q, start, end), float(row[key]), abs_tol=1e-12)
    print("Motion and cue independently reconstructed for", sum(map(len, by_tag.values())), "rows")


def refit(train, test, columns):
    train_rows = [tuple(float(row[k]) for k in columns) for row in train]
    center = [mean(col) for col in zip(*train_rows)]
    scale = [pstdev(col) for col in zip(*train_rows)]
    active = [i for i, v in enumerate(scale) if v]

    def design(rows):
        return np.array([[1., *((float(r[columns[i]]) - center[i]) / scale[i]
                               for i in active)] for r in rows])

    penalty = np.zeros((len(active), len(active) + 1))
    penalty[:, 1:] = sqrt(10) * np.eye(len(active))
    augmented = np.vstack((design(train), penalty))
    targets = [float(row["observed"]) for row in train] + [0.] * len(active)
    weight = np.linalg.lstsq(augmented, targets, rcond=None)[0]
    return design(test) @ weight


def verify_forecasts(rows, by_tag):
    features = [f"x{i}" for i in range(21)]
    date_losses = []
    for tag, test in by_tag.items():
        wearer = test[0]["wearer"]
        train = [r for r in rows if r["tag"] != tag and
                 (wearer.strip().lower() in {"", "0", "-1", "9999", "unk", "unknown", "nan"} or
                  r["wearer"] != wearer)]
        day = []
        for key, columns in (("history", features), ("acoustic", features + ["cue"])):
            predictions = refit(train, test, columns)
            error = []
            for v, row in zip(predictions, test):
                assert isclose(v, float(row[key]), abs_tol=1e-11)
                resid = (v - float(row["observed"]))**2
                assert isclose(resid, float(row[key + "_loss"]), abs_tol=1e-11)
                error.append(resid)
            day.append(mean(error))
        date_losses.append(day)
    print("Independent augmented least-squares date-mean losses",
          *(f"{mean(col):.9f}" for col in zip(*date_losses)))


def main(inputs, trace, audit):
    with trace.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    by_tag = defaultdict(list)
    for row in rows:
        by_tag[row["tag"]].append(row)
    verify_motion(inputs, by_tag)
    verify_forecasts(rows, by_tag)
    if audit:
        paired = run_path(str(PARENT / "incoming" / "audit.py"))["paired"]
        scores = {int(r["row"]): tuple(float(r[k]) for k in ("observed", "history", "acoustic"))
                  for r in rows}
        print("The #688 timing diagnostics use its original landmarks. Use the paired link rows here.")
        paired(inputs / "retag.csv", scores, {})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", type=Path)
    parser.add_argument("trace", type=Path)
    parser.add_argument("--audit", action="store_true")
    args = parser.parse_args()
    main(args.inputs, args.trace, args.audit)

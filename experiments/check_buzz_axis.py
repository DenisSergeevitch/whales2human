import csv
import io
import math
import sys
from decimal import Decimal
from zipfile import ZipFile

import numpy as np

origins = dict(zip("199a 199b 199c 182a 182b 186a 186b".split(),
                   [47147-7200, 52995-7200, 61032-7200, 61235-282, 62236, 61431, 83333+5]))
events = []
with ZipFile(sys.argv[1]) as archive:
    text = archive.read("IsojunnoMiller_2018_btab.csv").decode()
    for row in csv.DictReader(io.StringIO(text)):
        tag = row["ind"][-4:]
        if tag in origins:
            row["start"] = origins[tag] + Decimal(row["sfromtot"])
            row["stop"] = row["start"] + Decimal(row["duration"])
            row["day"] = tag[:3]
            events.append(row)


def measures(row):
    h = math.sqrt(float(row["head_var"]))
    p = math.sqrt(float(row["pitch_var"]))
    return [h - p, h, p, float(row["depth_mean"]),
            float(row["vspeed_mean"]), float(row["odba_rms"])]


def previous(row):
    return max((x for x in events if x["ind"] == row["ind"] and x["start"] < row["start"]),
               key=lambda x: x["start"], default=None)


cases = {}
for b in events:
    day = b["day"]
    t = b["start"]
    if t >= {"182": 108052, "186": 128792}.get(day, math.inf):
        continue
    r = previous(b)
    if not r or not 30 <= t - r["stop"] <= 600:
        continue
    eligible = [x for x in events if x["day"] == day and x["ind"] != b["ind"]
                and 30 <= t - x["stop"] <= 600]
    if not eligible:
        continue
    a = max(eligible, key=lambda x: x["stop"])
    p = previous(a)
    if not p or not 0 < a["start"] - p["stop"] <= 600:
        continue
    features = measures(a) + measures(r) + [abs(measures(a)[3] - measures(r)[3])]
    features.extend(map(math.log, [t - a["stop"], t - r["stop"], float(p["duration"]), float(r["duration"])]))
    key = tuple(x[""] for x in (b, r, a, p))
    shift = math.log(float(a["duration"]) / float(p["duration"]), 2) / 50
    cases[key] = day, features, measures(b)[0], shift

with open(sys.argv[2]) as report:
    for line in report:
        if line.startswith("B,R,A,P,"):
            break
    scores = list(csv.reader(report))
assert len(scores) == len(cases) and {tuple(row[:4]) for row in scores} == cases.keys()
groups, features, targets, shifts = map(np.array, zip(*(cases[tuple(row[:4])] for row in scores)))
reported = np.array([row[4:8] for row in scores], float)
for day in np.unique(groups):
    held = groups == day
    train = features[~held]
    z = (features - train.mean(axis=0)) / train.std(axis=0)
    design = np.column_stack((np.ones(len(z)), z))
    penalty = np.sqrt(10) * np.eye(design.shape[1])[1:]
    matrix = np.vstack((design[~held], penalty))
    y = np.r_[targets[~held], np.zeros(len(penalty))]
    base = design[held] @ np.linalg.lstsq(matrix, y, rcond=None)[0]
    adjusted = base + shifts[held]
    check = np.column_stack((targets[held], features[held, 6], base, adjusted))
    np.testing.assert_allclose(check, reported[held], atol=1e-10, rtol=0)
    print(day, held.sum(), np.max(abs(check - reported[held])),
          np.mean((targets[held] - adjusted)**2))

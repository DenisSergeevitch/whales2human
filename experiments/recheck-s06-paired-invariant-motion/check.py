"""Read the same sources and independently recount windows and weighted fits."""

import argparse
import ast
import csv
from datetime import date, timedelta
from hashlib import sha256
import io
import json
import math
import os
from pathlib import Path
import subprocess
from collections import defaultdict

for thread_setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_setting] = "1"

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
PAIRS = [
    ("sw14_119a", "sw14_119b", 187017),
    ("sw15_078a", "sw15_078c", 246690),
    ("sw15_090a", "sw15_090b", 144972),
    ("sw15_091a", "sw15_091b", 201147),
]
OTHERS = ["sw14_106a", "sw14_114b", "sw15_061b", "sw15_085a", "sw15_097a",
          "sw15_100b", "sw16_103a", "sw16_115b", "sw16_134a"]
NANO = 10**9
WEAR_DIGEST = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def read_repository(relative):
    path = ROOT / relative
    if path.exists():
        return path.read_text(encoding="utf-8")
    return subprocess.check_output(["git", "show", f"HEAD:{relative}"], cwd=ROOT).decode()


def csv_rows(text):
    return list(csv.DictReader(io.StringIO(text)))


def deployment_day(tag):
    year = 2000 + int(tag[2:4])
    return (date(year, 1, 1) + timedelta(days=int(tag[5:8]) - 1)).isoformat()


class WindowSource:
    def __init__(self, tag, mat, stable, faults, release, offset, pair):
        self.tag = tag
        self.a = np.asarray(mat["A"], dtype=float)
        self.p = np.ravel(mat["p"]).astype(float)
        self.fs = float(mat["fs"].item())
        self.count = len(self.p)
        self.period = round(NANO / self.fs)
        if self.count != len(self.a) or self.a.shape[1] != 3 or self.period * self.fs != NANO:
            raise RuntimeError("Sensor schema or period differs from expected input")
        self.stable = stable
        self.faults = faults
        self.release = release
        self.offset = offset * (NANO // 100)
        self.skip = 6432 * NANO if tag == "sw15_091a" else None
        self.gap = 1123 * (NANO // 100) if pair and self.skip else 0

    def segments(self):
        if self.skip is None:
            return [(0, self.count, self.offset)]
        split = self.skip // self.period
        return [(0, split, self.offset), (split, self.count, self.offset + self.gap)]

    def last_second(self):
        return ((self.count - 1) * self.period + self.offset + self.gap) // NANO

    def locate(self, start, end):
        lo, hi = start * NANO, end * NANO
        for begin, finish, offset in self.segments():
            if lo >= begin * self.period + offset and hi <= finish * self.period + offset:
                return -((offset - lo) // self.period), -((offset - hi) // self.period), offset
        return None

    def admissible(self, issue, history):
        start, end = issue - history, issue + 20
        located = self.locate(start, end)
        if located is None:
            return False
        i, j, offset = located
        x, y = start - offset / NANO, end - offset / NANO
        if y > self.release:
            return False
        if not any(x >= left + 30 and y <= right - 30 for left, right in self.stable):
            return False
        if any(x <= right + 1 and y >= left - 1 for left, right in self.faults):
            return False
        if not (np.isfinite(self.a[i:j]).all() and np.isfinite(self.p[i:j]).all()):
            return False
        i, j, _ = self.locate(issue - 60, issue)
        return self.p[i:j].min() >= 100

    def level(self, left, right):
        i, j, _ = self.locate(left, right)
        difference = self.a[i + 1:j] - self.a[i:j - 1]
        return math.log(max(1e-12, self.fs * np.linalg.norm(difference) / math.sqrt(j - i - 1)))

    def moving(self, t):
        return [self.level(t - lag - 20, t - lag) for lag in (40, 20, 0)]

    def depth(self, t):
        out = []
        for lag in (40, 20, 0):
            i, j, _ = self.locate(t - lag - 20, t - lag)
            pressure = self.p[i:j]
            average = pressure.mean()
            elapsed = (np.arange(j - i) - (j - i - 1) / 2) / self.fs
            slope = sum(elapsed * (pressure - average)) / sum(elapsed * elapsed)
            out.extend((average, slope))
        return out

    def contrasts(self, t):
        return [self.level(t - lag - 20, t - lag) - self.level(t - lag - 40, t - lag - 20)
                for lag in (0, 60)]


def count_rows(folders, wear_path):
    wear_bytes = wear_path.read_bytes()
    if sha256(wear_bytes).hexdigest() != WEAR_DIGEST:
        raise ValueError("Unexpected wear input")
    wear = {row["tag"]: row for row in csv_rows(wear_bytes.decode())}
    stays = csv_rows(read_repository("experiments/nose-axis/stays.csv"))
    fault_rows = csv_rows(read_repository("experiments/pressure-faults/faults.csv"))
    pin_lines = read_repository("experiments/behaviour-labels/inputs.sha256").splitlines()
    pins = {line.split()[1]: line.split()[0] for line in pin_lines}
    definitions = ast.parse(read_repository("tools/s06.py")).body
    ends, = [ast.literal_eval(node.value) for node in definitions
             if isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "END"]
    all_tags = sorted(OTHERS + [tag for a, b, _ in PAIRS for tag in (a, b)])
    raw = {}
    for tag in all_tags:
        file, = [file for folder in folders for file in folder.glob(tag + "prh*.mat")]
        if sha256(file.read_bytes()).hexdigest() != pins[file.name]:
            raise ValueError(f"Unexpected source {file.name}")
        raw[tag] = loadmat(file, variable_names=("A", "p", "fs"))

    def source(tag, offset=0, pair=False):
        on, off = (float(wear[tag][field]) for field in ("on_whale_s", "off_whale_s"))
        file_end = raw[tag]["p"].size / raw[tag]["fs"].item()
        end = min(file_end, off, ends.get(tag, math.inf))
        stable = [(max(on, float(r["from_s"])), min(end, float(r["to_s"])))
                  for r in stays if r["tag"] == tag]
        faults = [(float(r["start_s"]), float(r["end_s"])) for r in fault_rows if r["tag"] == tag]
        release = min(file_end, 16346) if tag == "sw15_078c" else file_end
        return WindowSource(tag, raw[tag], stable, faults, release, offset, pair)

    paired, single = [], []
    for first, second, offset in PAIRS:
        a, b = source(first, pair=True), source(second, offset, True)
        day = deployment_day(first)
        for t in range(0, min(a.last_second(), b.last_second()) + 1, 60):
            if not (a.admissible(t, 104) and b.admissible(t, 104)):
                continue
            for donor, target in ((a, b), (b, a)):
                motion = target.moving(t)
                dp, tp = donor.depth(t), target.depth(t)
                paired.append({
                    "date": day, "target": target.tag, "donor": donor.tag, "time": t,
                    "base": motion + donor.moving(t)[:2] + tp + dp + [dp[-2] - tp[-2]],
                    "cues": donor.contrasts(t),
                    "clock": [donor.contrasts(t - 2 - offset) for offset in (-2, 0, 2)],
                    "outcome": target.level(t, t + 20) - motion[-1],
                })
    for tag in all_tags:
        tag_data = source(tag)
        for t in range(0, tag_data.last_second() + 1, 60):
            if not tag_data.admissible(t, 60):
                continue
            prior, previous, recent = tag_data.moving(t)
            single.append({
                "date": deployment_day(tag), "target": tag, "time": t,
                "base": [prior, previous] + tag_data.depth(t),
                "cues": [recent - previous], "outcome": tag_data.level(t, t + 20) - recent,
            })
    return paired, single


def folds(rows, joint=False):
    by_day = defaultdict(lambda: defaultdict(list))
    for i, row in enumerate(rows):
        by_day[row["date"]][row["target"]].append(i)
    groups = [[day] for day in sorted(by_day)]
    if joint:
        groups[-2:] = [[*groups[-2], *groups[-1]]]
    day_weights = {}
    for group in groups:
        for day in group:
            for tag_rows in by_day[day].values():
                for i in tag_rows:
                    day_weights[i] = 1 / len(group) / len(by_day[day]) / len(tag_rows)
    weights = np.array([day_weights[i] for i in range(len(rows))])
    return groups, by_day, weights


def fitted(rows, x, y, joint=False):
    groups, _, weights = folds(rows, joint)
    pred = np.empty(len(rows))
    for group in groups:
        train = np.array([row["date"] not in group for row in rows])
        v = x[train]
        w = weights[train] / sum(weights[train])
        center = np.average(v, weights=w, axis=0)
        stdev = np.sqrt(np.average((v - center)**2, weights=w, axis=0))
        stdev[np.ptp(v, axis=0) == 0] = 1
        v = (v - center) / stdev
        scale = np.sqrt(w)
        ridge = .1 * np.eye(x.shape[1])
        lhs = np.vstack((np.column_stack((scale, v * scale[:, None])),
                         np.column_stack((np.zeros(len(ridge)), ridge))))
        rhs = np.r_[y[train] * scale, np.zeros(len(ridge))]
        beta = np.linalg.lstsq(lhs, rhs, rcond=None)[0]
        pred[~train] = beta[0] + ((x[~train] - center) / stdev) @ beta[1:]
    return pred


def summarize(records, *, joint=False, clock=None):
    groups, by_day, _ = folds(records, joint)
    x = np.array([row["base"] for row in records])
    y = np.array([row["outcome"] for row in records])
    cues = np.array([row["cues"] if clock is None else row["clock"][clock] for row in records])
    predictions = np.column_stack([fitted(records, x, y, joint),
                                   *(fitted(records, np.c_[x, cue], y, joint) for cue in cues.T)])
    errors = (y[:, None] - predictions)**2
    daily = {day: np.array([errors[index].mean(axis=0) for index in by_day[day].values()]).mean(axis=0)
             for day in sorted(by_day)}
    aggregate = np.mean([np.mean([daily[day] for day in group], axis=0) for group in groups], axis=0)
    return predictions, daily, aggregate


def key(row):
    return row["date"], row["target"], row["time"]


def check_panel(label, records, cases):
    group, by_day, _ = folds(records)
    enough = len(group) == 4 and all(len(subset) >= 20 for d in by_day.values() for subset in d.values())
    predictions, dates, loss = summarize(records) if label == "single" or enough else (None, {}, [])
    print(f"{label} cases", len(records), "dates", len(by_day), "targets",
          len({row["target"] for row in records}))
    for day, values in dates.items():
        print(label, day, "counts", [len(i) for i in by_day[day].values()],
              "MSE", " ".join(f"{v:.9f}" for v in values))
    print(label, "overall", " ".join(f"{v:.9f}" for v in loss))
    if cases is not None:
        expected = {key(row): row for row in cases}
        if sorted(expected) != sorted(map(key, records)) or len(expected) != len(cases):
            raise AssertionError("Case keys differ")
        for i, row in enumerate(records):
            old = expected[key(row)]
            features = ("base", "cues", "outcome") + (("clock",) if label == "paired" else ())
            for field in features:
                np.testing.assert_allclose(row[field], old[field], rtol=1e-10, atol=1e-10,
                                           err_msg=f"{key(row)}: {field}")
            if predictions is not None:
                np.testing.assert_allclose(predictions[i], old["predictions"], rtol=1e-10,
                                           atol=1e-10, err_msg=f"{key(row)}: prediction")
        print(f"{label} case IDs, features, outcomes and predictions agree")
    if label == "paired" and enough:
        _, _, joint = summarize(records, joint=True)
        print("joint", " ".join(f"{v:.9f}" for v in joint))
        for i, shift in enumerate((-2, 0, 2)):
            _, _, shifted = summarize(records, clock=i)
            print("clock", shift, " ".join(f"{v:.9f}" for v in shifted))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s06", type=Path)
    parser.add_argument("extra_s06", type=Path)
    parser.add_argument("wear", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    paired, single = count_rows((args.s06, args.extra_s06), args.wear)
    cases = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else {}
    check_panel("paired", paired, cases.get("paired"))
    check_panel("single", single, cases.get("single"))


if __name__ == "__main__":
    main()

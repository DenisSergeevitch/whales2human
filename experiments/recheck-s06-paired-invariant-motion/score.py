import argparse
import ast
import csv
import hashlib
import io
import json
import os
import subprocess
from collections import Counter
from pathlib import Path

for thread_setting in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[thread_setting] = "1"

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
PAIR = (
    ("2014-04-29", "sw14_119a", "sw14_119b", 1870.17),
    ("2015-03-19", "sw15_078a", "sw15_078c", 2466.90),
    ("2015-03-31", "sw15_090a", "sw15_090b", 1449.72),
    ("2015-04-01", "sw15_091a", "sw15_091b", 2011.47),
)
EXTRA = (
    ("2014-04-16", "sw14_106a"), ("2014-04-24", "sw14_114b"),
    ("2015-03-02", "sw15_061b"), ("2015-03-26", "sw15_085a"),
    ("2015-04-07", "sw15_097a"), ("2015-04-10", "sw15_100b"),
    ("2016-04-12", "sw16_103a"), ("2016-04-24", "sw16_115b"),
    ("2016-05-13", "sw16_134a"),
)
NANO = 10**9
WEAR_HASH = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"


def tracked(path):
    file = ROOT / path
    if file.is_file():
        return file.read_bytes()
    return subprocess.check_output(["git", "show", f"HEAD:{path}"], cwd=ROOT)


def rows(raw):
    return list(csv.DictReader(io.StringIO(raw.decode("utf-8"))))


def get_sensors(folders, wear_file):
    manifest = {}
    for line in tracked("experiments/behaviour-labels/inputs.sha256").decode().splitlines():
        digest, name = line.split()
        manifest[name] = digest
    wear_bytes = wear_file.read_bytes()
    if hashlib.sha256(wear_bytes).hexdigest() != WEAR_HASH:
        raise ValueError("Wear file does not match the registered release")
    wear = {row["tag"]: row for row in rows(wear_bytes)}
    stays = rows(tracked("experiments/nose-axis/stays.csv"))
    pressure_faults = rows(tracked("experiments/pressure-faults/faults.csv"))
    reader = tracked("tools/s06.py").decode()
    # Use the pinned T-2428 table without importing its SciPy patching code.
    settings = {}
    for node in ast.parse(reader).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            name = node.targets[0].id
            if name in ("END", "FAULTS"):
                settings[name] = ast.literal_eval(node.value)
    ledger_faults = {}
    for record in pressure_faults:
        ledger_faults.setdefault(record["tag"], []).append(
            (float(record["start_s"]), float(record["end_s"]))
        )
    for tag, faults in settings["FAULTS"].items():
        if list(faults) != ledger_faults[tag]:
            raise ValueError(f"Pressure fault tables differ for {tag}")
    sensors = {}
    for tag in sorted({tag for _, a, b, _ in PAIR for tag in (a, b)} | {tag for _, tag in EXTRA}):
        files = [path for folder in folders for path in folder.glob(tag + "prh*.mat")]
        if len(files) != 1:
            raise ValueError(f"Expected exactly one pinned file for {tag}")
        file = files[0]
        with file.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest != manifest[file.name]:
            raise ValueError(f"SHA-256 mismatch for {file.name}")
        data = loadmat(file, variable_names=["A", "p", "fs"], squeeze_me=True)
        starts = [row for row in stays if row["tag"] == tag]
        sensors[tag] = Sensor(tag, data, wear[tag], starts, settings)
    return sensors


class Sensor:
    def __init__(self, tag, data, wear, stays, settings):
        self.tag = tag
        self.fs = float(data["fs"])
        self.acc = np.asarray(data["A"], dtype=np.float64)
        self.pressure = np.asarray(data["p"], dtype=np.float64)
        if self.pressure.ndim != 1 or self.acc.shape != (len(self.pressure), 3):
            raise ValueError(f"Unexpected sensor dimensions for {tag}")
        end = min(len(self.pressure) / self.fs, settings["END"].get(tag, np.inf),
                  float(wear["off_whale_s"]))
        self.wear = [(max(float(wear["on_whale_s"]), float(stay["from_s"])) + 30,
                      min(end, float(stay["to_s"])) - 30) for stay in stays]
        self.extent = len(self.pressure) / self.fs
        self.faults = [(start - 1, end + 1) for start, end in settings["FAULTS"].get(tag, ())]
        self.native = np.arange(len(self.pressure)) / self.fs
        if tag == "sw15_078c":
            self.extent = min(self.extent, 16346)
        self.change_time = 6432 if tag == "sw15_091a" else None
        delta = np.diff(self.acc, axis=0) * self.fs
        self.squared_difference = np.einsum("ij,ij->i", delta, delta)

    def clock(self, offset, paired):
        time = self.native + offset
        if paired and self.change_time is not None:
            time[self.native >= self.change_time] += 11.23
        return np.rint(time * NANO).astype(np.int64)

    def mask(self, time, start, stop, offset, paired):
        low, high = time.searchsorted([start * NANO, stop * NANO])
        if not self.wear:
            return "missing_stay"
        if self.change_time is not None:
            gap = self.change_time + offset
            gap_end = gap + (11.23 if paired else 0)
            if start < gap_end and stop > gap:
                return "clock_skip"
        if low == high or start < offset:
            return "extent"
        post = paired and self.change_time is not None and self.native[low] >= self.change_time
        shift = offset + (11.23 if post else 0)
        native_start, native_stop = start - shift, stop - shift
        if native_stop > self.extent:
            return "extent"
        if not any(native_start >= a and native_stop <= b for a, b in self.wear):
            return "wear_or_stay"
        if any(native_stop >= a and native_start <= b for a, b in self.faults):
            return "pressure_fault"
        if not (np.isfinite(self.pressure[low:high]).all()
                and np.isfinite(self.acc[low:high]).all()):
            return "nonfinite"
        return None

    def deep(self, time, issue):
        low, high = time.searchsorted([(issue - 60) * NANO, issue * NANO])
        return bool(np.all(self.pressure[low:high] >= 100))

    def intensity(self, time, start, stop):
        low, high = time.searchsorted([start * NANO, stop * NANO])
        if high - low < 2:
            raise ValueError("Window has fewer than two samples")
        rms = np.sqrt(np.mean(self.squared_difference[low:high - 1]))
        return float(np.log(max(1e-12, rms)))

    def pressure_features(self, time, issue):
        values = []
        for start in range(issue - 60, issue, 20):
            low, high = time.searchsorted([start * NANO, (start + 20) * NANO])
            p = self.pressure[low:high]
            x = self.native[low:high] - self.native[low:high].mean()
            values.extend([float(p.mean()), float(np.dot(x, p) / np.dot(x, x))])
        return values

    def motion(self, time, issue):
        return [self.intensity(time, start, start + 20) for start in range(issue - 60, issue, 20)]

    def cues(self, time, issue):
        recent = self.intensity(time, issue - 20, issue) - self.intensity(time, issue - 40, issue - 20)
        delayed = (self.intensity(time, issue - 80, issue - 60)
                   - self.intensity(time, issue - 100, issue - 80))
        return [recent, delayed]


def candidate_rows(sensors):
    paired, single, excluded = [], [], []
    for day, first, second, offset in PAIR:
        a, b = sensors[first], sensors[second]
        a_time, b_time = a.clock(0, True), b.clock(offset, True)
        for t in range(0, int(min(a_time[-1], b_time[-1]) / NANO) + 1, 60):
            invalid = {}
            for sensor, time, shift in ((a, a_time, 0), (b, b_time, offset)):
                reason = sensor.mask(time, t - 104, t + 20, shift, True)
                if reason is None and not sensor.deep(time, t):
                    reason = "past_depth"
                if reason:
                    invalid[sensor.tag] = reason
            if invalid:
                excluded.append(["paired", day, t, invalid])
                continue
            for donor, target, source_time, target_time in ((a, b, a_time, b_time), (b, a, b_time, a_time)):
                b_motion = target.motion(target_time, t)
                a_motion = donor.motion(source_time, t)[:2]
                b_depth = target.pressure_features(target_time, t)
                a_depth = donor.pressure_features(source_time, t)
                base = b_motion + a_motion + b_depth + a_depth + [a_depth[-2] - b_depth[-2]]
                paired.append({
                    "date": day, "time": t, "target": target.tag, "donor": donor.tag,
                    "base": base, "cues": donor.cues(source_time, t),
                    "clock": [donor.cues(source_time, t - 2 - shift) for shift in (-2, 0, 2)],
                    "outcome": target.intensity(target_time, t, t + 20) - b_motion[-1],
                })

    single_tags = sorted([*EXTRA, *((day, tag) for day, a, b, _ in PAIR for tag in (a, b))])
    for day, tag in single_tags:
        sensor = sensors[tag]
        time = sensor.clock(0, False)
        for t in range(0, int(time[-1] / NANO) + 1, 60):
            reason = sensor.mask(time, t - 60, t + 20, 0, False)
            if reason is None and not sensor.deep(time, t):
                reason = "past_depth"
            if reason:
                excluded.append(["single", day, t, {tag: reason}])
                continue
            motion = sensor.motion(time, t)
            single.append({
                "date": day, "time": t, "target": tag,
                "base": motion[:2] + sensor.pressure_features(time, t),
                "cues": [motion[-1] - motion[-2]],
                "outcome": sensor.intensity(time, t, t + 20) - motion[-1],
            })
    return paired, single, excluded


def weights(records, *, joint=False):
    date_counts = Counter(row["date"] for row in records)
    tag_counts = Counter((row["date"], row["target"]) for row in records)
    tags_per_day = Counter(day for day, tag in tag_counts)
    neighbors = {"2015-03-31", "2015-04-01"}
    if joint and not neighbors <= set(date_counts):
        raise ValueError("Joint group requires both original dates")
    result = np.array([
        1 / (tags_per_day[row["date"]] * tag_counts[row["date"], row["target"]])
        / (2 if joint and row["date"] in neighbors else 1)
        for row in records
    ])
    return result / result.sum()


def forecasts(records, features, outcome, *, joint=False):
    dates = np.array([row["date"] for row in records])
    buckets = sorted(set(dates))
    folds = [[day] for day in buckets]
    if joint:
        neighbors = ["2015-03-31", "2015-04-01"]
        folds = [[day] for day in buckets if day not in neighbors] + [neighbors]
    predicted = np.empty_like(outcome, dtype=float)
    for held in folds:
        test = np.isin(dates, held)
        train = ~test
        train_rows = [row for row, keep in zip(records, train) if keep]
        merged = joint and not ("2015-03-31" in held)
        w = weights(train_rows, joint=merged)
        x = features[train]
        y = outcome[train]
        center = w @ x
        sigma = np.sqrt(w @ np.square(x - center))
        sigma[np.ptp(x, axis=0) == 0] = 1
        z = (x - center) / sigma
        intercept = w @ y
        design = z.T * w
        coef = np.linalg.solve(design @ z + .01 * np.eye(z.shape[1]), design @ (y - intercept))
        predicted[test] = intercept + (features[test] - center) / sigma @ coef
    return predicted


def date_errors(records, loss):
    grouped = {}
    for i, row in enumerate(records):
        grouped.setdefault(row["date"], {}).setdefault(row["target"], []).append(i)
    return {day: np.mean([loss[index].mean(axis=0) for index in tags.values()], axis=0)
            for day, tags in sorted(grouped.items())}


def gain(mse):
    return 100 * (mse[..., 0] - mse[..., 1]) / mse[..., 0]


def passes_panels(values):
    full = values.mean(axis=0)
    omissions = (values.sum(axis=0) - values) / (len(values) - 1)
    return ((gain(full) >= 5) & (full[..., 1] < full[..., 2])
            & (gain(omissions) >= 5).all(axis=0)
            & (omissions[..., 1] < omissions[..., 2]).all(axis=0))


def calibration(records, base, design, cue):
    rng = np.random.default_rng(9406)
    n_draws = 200
    innovation = cue - forecasts(records, base, cue)
    rms = np.sqrt(weights(records) @ np.square(innovation))
    if rms == 0:
        return {"null": None, "plant": None, "reason": "zero donor innovation"}
    mean = .3 * (base[:, 2] - base[:, 1]) + .001 * base[:, 9]
    noise = np.empty((len(records), n_draws))
    for day, a, b, _ in PAIR:
        at = {}
        for i, row in enumerate(records):
            if row["date"] == day:
                at.setdefault(row["time"], {})[row["donor"]] = i
        previous = None
        for time, pair_rows in sorted(at.items()):
            normal = rng.normal(size=(3, n_draws))
            if previous is not None and time == previous + 60:
                normal = .5 * state + np.sqrt(.75) * normal
            state = normal
            previous = time
            for j, tag in enumerate((a, b), 1):
                noise[pair_rows[tag]] = np.sqrt(.5) * (state[0] + state[j])
    null = mean[:, None] + noise
    alternative = null + (innovation / rms / 3)[:, None]
    response = np.column_stack((null, alternative))
    loss = np.stack([np.square(response - forecasts(records, features, response))
                     for features in design], axis=-1)
    won = passes_panels(np.array(list(date_errors(records, loss).values())))
    return {"draws": n_draws, "null": int(won[:n_draws].sum()),
            "plant": int(won[n_draws:].sum()), "support_failures": 0}


def stats(records, design, *, joint=False):
    y = np.array([row["outcome"] for row in records])
    predictions = np.column_stack([forecasts(records, x, y, joint=joint) for x in design])
    loss = np.square(y[:, None] - predictions)
    by_date = date_errors(records, loss)
    date_values = list(by_date.values())
    if joint:
        neighbor_average = (by_date["2015-03-31"] + by_date["2015-04-01"]) / 2
        date_values = [by_date["2014-04-29"], by_date["2015-03-19"], neighbor_average]
    return by_date, np.mean(date_values, axis=0), predictions


def formatted(values):
    return " ".join(f"{value:.9f}" for value in np.atleast_1d(values))


def score(paired, single, excluded):
    for category in ("paired", "single"):
        counts = Counter((day, tag, reason) for kind, day, _, invalid in excluded
                         if kind == category for tag, reason in invalid.items())
        print(category, "exclusions (separate tag reasons)")
        for (day, tag, reason), n in sorted(counts.items()):
            print(f"  {day} {tag} {reason} {n}")

    for label, records in (("paired", paired), ("single", single)):
        counts = Counter((row["date"], row["target"]) for row in records)
        print(label, "availability")
        for (day, tag), n in sorted(counts.items()):
            print(f"  {day} {tag} {n}")
        if label == "paired":
            enough = all(counts[day, tag] >= 20 for day, a, b, _ in PAIR for tag in (a, b))
            print("paired support", enough)
            if not enough:
                print("Paired estimate inconclusive; no primary models scored")
                continue
        base = np.array([row["base"] for row in records])
        cue = np.array([row["cues"] for row in records])
        design = [base, *(np.column_stack([base, feature]) for feature in cue.T)]
        dates, average, predict = stats(records, design)
        for day, values in dates.items():
            print(label, "MSE", day, formatted(values))
        print(label, "overall MSE", formatted(average), "gain_pct", formatted(gain(average)))
        for row, predictions in zip(records, predict.tolist()):
            row["predictions"] = predictions
            loss = [(prediction - row["outcome"]) ** 2 for prediction in predictions]
            row["recent_misses"] = [
                name for i, name in ((0, "history"), (2, "delayed"))
                if i < len(loss) and loss[1] > loss[i]
            ]
        if label == "single":
            continue
        for day, lost in dates.items():
            remain = (sum(dates.values()) - lost) / (len(dates) - 1)
            print("omit", day, "MSE", formatted(remain), "gain_pct", formatted(gain(remain)))
        print("paired criterion", bool(passes_panels(np.array(list(dates.values())))))
        _, merged, _ = stats(records, design, joint=True)
        print("paired joint MSE", formatted(merged), "gain_pct", formatted(gain(merged)))
        random = np.random.default_rng(9405)
        dates_array = np.array(list(dates.values()))
        boot = dates_array[random.integers(0, 4, size=(10000, 4))].mean(axis=1)
        print("paired gain_pct quantiles", formatted(np.quantile(gain(boot), [.025, .975])))
        print("paired delayed-minus-recent MSE quantiles",
              formatted(np.quantile(boot[:, 2] - boot[:, 1], [.025, .975])))
        for shift_index, shift in enumerate((-2, 0, 2)):
            features = np.array([row["clock"][shift_index] for row in records]).T
            staggered = [base, *(np.column_stack([base, x]) for x in features)]
            _, clock_result, _ = stats(records, staggered)
            print("clock shift", shift, "MSE", formatted(clock_result))
        print("calibration", json.dumps(calibration(records, base, design, cue[:, 0])))
        errors = np.square(predict - np.array([row["outcome"] for row in records])[:, None])
        for j, name in ((0, "history"), (2, "delayed")):
            win = errors[:, 1] < errors[:, j]
            tie = errors[:, 1] == errors[:, j]
            print("recent versus", name, "wins / ties / losses", int(win.sum()),
                  int(tie.sum()), int((~win & ~tie).sum()))


def parser():
    result = argparse.ArgumentParser(description=__doc__)
    result.add_argument("s06", type=Path)
    result.add_argument("extra_s06", type=Path)
    result.add_argument("wear", type=Path)
    result.add_argument("--cases", type=Path)
    return result


def main():
    args = parser().parse_args()
    readings = get_sensors((args.s06, args.extra_s06), args.wear)
    paired, single, excluded = candidate_rows(readings)
    score(paired, single, excluded)
    if args.cases:
        args.cases.write_text(json.dumps({"paired": paired, "single": single,
                                         "excluded": excluded}, separators=(",", ":")) + "\n",
                              encoding="utf-8")


if __name__ == "__main__":
    main()

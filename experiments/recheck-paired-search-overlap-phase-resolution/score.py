"""Frozen mixed-window calibration. Accepts local, pinned inputs only."""
import argparse
import csv
from functools import lru_cache
from hashlib import sha256
import json
from math import log, log1p
import os
from pathlib import Path
import subprocess

for name in ("OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[name] = "1"

import numpy as np
from scipy.io import loadmat

ROOT = Path(__file__).resolve().parents[2]
PAIRS = (
    ("2014-04-29", "sw14_119a", "sw14_119b", 1870170, (697, 33363), (0, 31572), 252),
    ("2015-03-02", "sw15_061b", "sw15_061c", 3833840, (0, 26738), (0, 21743), 288),
    ("2015-03-31", "sw15_090a", "sw15_090b", 1449720, (0, 36851), (0, 32423), 374),
    ("2015-04-01", "sw15_091a", "sw15_091b", 2011470, (0, 31504), (5373, 29500), 300),
    ("2015-03-19", "sw15_078a", "sw15_078b", 1224220, (0, 35538), (642, 18930), 113),
)
CLICKS_PIN = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
WEAR_PIN = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
FAULTS_PIN = "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2"
PERIODS = np.arange(16, 49) / 20
SHIFTS = (0, -0.1, 0.1)


def pin(path, expected, normalize=False):
    digest = sha256()
    if normalize:
        digest.update(path.read_bytes().replace(b"\r\n", b"\n"))
    else:
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                digest.update(block)
    if digest.hexdigest() != expected:
        raise ValueError(f"Unexpected input version: {path.name}")


def checkout_input(relative):
    path = ROOT / relative
    if path.is_file():
        return path.read_bytes()
    return subprocess.check_output(
        ["git", "show", "HEAD:" + relative], cwd=ROOT)

def input_tables(clicks, wear, read_marks=None):
    pin(clicks, CLICKS_PIN)
    pin(wear, WEAR_PIN, normalize=True)
    faults = checkout_input("experiments/pressure-faults/faults.csv").replace(b"\r\n", b"\n")
    if sha256(faults).hexdigest() != FAULTS_PIN:
        raise ValueError('Unexpected pressure mask version')
    with wear.open(newline="") as stream:
        attachments = {row["tag"]: row for row in csv.DictReader(stream)}
    tags = {tag for pair in PAIRS for tag in pair[1:3]}
    if not tags <= attachments.keys():
        raise ValueError("Wear records missing")
    marks = {tag: [] for tag in tags}
    if read_marks is None:
        with clicks.open() as stream:
            next(stream)
            for line in stream:
                _, seconds, deployment, _ = line.split()
                deployment = deployment.strip('"')
                if deployment in marks:
                    marks[deployment].append(float(seconds))
        marks = {tag: np.unique(values) for tag, values in marks.items()}
    else:
        marks = read_marks(clicks, tags)
    bad = {tag: [] for tag in tags}
    for row in csv.DictReader(faults.decode("utf-8").splitlines()):
        tag = row["tag"]
        if tag in bad:
            bad[tag].append((float(row["start_s"]) - 19, float(row["end_s"]) + 19))
    return marks, bad


def sensors(tags, directories):
    manifest = checkout_input("experiments/behaviour-labels/inputs.sha256").decode("utf-8")
    pins = {name: digest for digest, name in map(str.split, manifest.splitlines())}
    signals = []
    for tag in tags:
        name = f"{tag}prh10.mat"
        paths = [directory / name for directory in directories if (directory / name).is_file()]
        if not paths:
            raise FileNotFoundError(name)
        pin(paths[0], pins[name])
        data = loadmat(paths[0], variable_names=("A", "fs"), squeeze_me=True)
        acceleration = np.asarray(data["A"], dtype=float)
        if float(data["fs"]) != 10 or acceleration.ndim != 2 or acceleration.shape[1] != 3:
            raise ValueError(f"Unexpected sensor layout: {name}")
        signals.append(np.linalg.norm(acceleration, axis=1))
    return signals


def feasible(times):
    states = {(-1, -1)}
    for index, mark in enumerate(times):
        states = {
            tuple(sorted((index, other)))
            for state in states
            for own, other in (state, state[::-1])
            if own == -1 or 249 <= mark - times[own] <= 1501
        }
        if not states:
            return False
    return True


def decode(times):
    """Minimize the T-2648 gap penalty on an anonymous prefix."""
    @lru_cache(maxsize=None)
    def penalty(previous, latest, index):
        if latest == -1:
            return 0.0
        gap = int(times[index] - times[latest])
        if not 249 <= gap <= 1501:
            return None
        if previous == -1:
            return 0.0
        return log1p((log(gap / (times[latest] - times[previous])) / 0.1) ** 2)

    states = {((-1, -1), (-1, -1)): (0.0, 0)}
    for index in range(len(times)):
        next_states = {}
        for last, (loss, path) in states.items():
            for stream, (previous, latest) in enumerate(last):
                cost = penalty(previous, latest, index)
                if cost is None:
                    continue
                end = (latest, index)
                state = (end, last[1]) if stream == 0 else (last[0], end)
                item = (loss + cost, 2 * path + stream)
                if item < next_states.get(state, (float("inf"), 0)):
                    next_states[state] = item
        if not next_states:
            penalty.cache_clear()
            return None
        states = next_states
    code = min(states.values())[1]
    penalty.cache_clear()
    return np.array([int(bit) for bit in f"{code:0{len(times)}b}"], dtype=bool)


def panel(pair, marks, bad, bridge=feasible):
    _, first, second, offset, one, two, expected = pair
    jump = 11230 if first == "sw15_091a" else 0
    upper = min(one[1] + jump / 1000, two[1] + offset / 1000)
    middle = (max(one[0], two[0] + offset / 1000) + upper) / 2
    original = np.r_[marks[first], marks[second] + offset / 1000]
    times = np.r_[np.floor(1000 * marks[first] + 0.5),
                  np.floor(1000 * marks[second] + 0.5) + offset].astype(int)
    order = np.argsort(times, kind="stable")
    times = times[order]
    original = original[order]
    labels = order >= len(marks[first])
    halves = [[], []]
    for start in range(0, int(upper // 30) * 30, 30):
        end = start + 30
        if jump and start <= 6443.23 + 19 and end >= 6432 - 19:
            continue
        if end >= middle - 60 and start <= middle + 60:
            continue
        shifts = (jump if start > 6443.23 else 0, offset)
        native = [(start - shift / 1000, end - shift / 1000) for shift in shifts]
        if any(a < lower + 48 or b > high - 48
               for (a, b), (lower, high) in zip(native, (one, two), strict=True)):
            continue
        if any(a <= hi and b >= lo for tag, (a, b) in zip((first, second), native, strict=True)
               for lo, hi in bad[tag]):
            continue
        i, j = np.searchsorted(times, [start * 1000, end * 1000])
        if j - i >= 20:
            halves[int(start > middle)].append((start, shifts, slice(i, j)))
    selected = []
    for side, windows in enumerate(halves):
        if len(halves[1 - side]) < 20:
            continue
        for start, shifts, index in windows:
            window = times[index]
            if (len(window) >= 40 and np.ptp(window) >= 25000
                    and np.count_nonzero(np.diff(window) < 249) >= 6 and bridge(window)):
                selected.append((start, shifts, window, labels[index], original[index]))
    if len(selected) != expected:
        raise ValueError(f"{pair[0]}: expected {expected} windows, found {len(selected)}")
    return selected


def has_copy(times, labels):
    first, second = times[~labels], times[labels]
    for i in range(len(first) - 4):
        gaps = np.diff(first[i:i + 5])
        if np.any(gaps <= 0.2):
            continue
        low, high = np.searchsorted(second[:-4], [first[i] - 3, first[i] + 3])
        for j in range(low, high):
            if np.all(np.abs(gaps - np.diff(second[j:j + 5])) < 0.002):
                return True
    return False


def classify(times, labels, cutoff):
    if labels is None:
        return None
    outcomes = []
    for first_shift, second_shift in ((0, 0), (0, -10), (0, 10), (-10, 0), (10, 0)):
        a = times[~labels] + first_shift
        b = times[labels] + second_shift
        a = a[(a >= cutoff - 3000) & (a < cutoff)]
        b = b[(b >= cutoff - 3000) & (b < cutoff)]
        if min(len(a), len(b)) < 2:
            return None
        smallest = np.min(np.abs(a[:, None] - b))
        outcomes.append("close" if smallest <= 20 else "spaced" if 100 <= smallest <= 250 else None)
    return outcomes[0] if len(set(outcomes)) == 1 else None


def edit_prefix(times, labels, cutoff):
    in_gate = times >= cutoff - 3000
    pair = min(
        (abs(int(times[i] - times[j])), int(min(times[i], times[j])), min(i, j), max(i, j))
        for i in np.flatnonzero(in_gate & ~labels) for j in np.flatnonzero(in_gate & labels)
    )
    _, _, earlier, later = pair
    return (
        (np.delete(times, later), np.delete(labels, later)),
        (np.insert(times, earlier + 1, times[earlier]),
         np.insert(labels, earlier + 1, not labels[earlier])),
    )


def harmonic(times, data, period, solve=np.linalg.lstsq):
    omega = 2 * np.pi / period
    matrix = np.column_stack((np.ones(len(times)), times,
                              np.sin(omega * times), np.cos(omega * times)))
    if not np.isfinite(data).all():
        return None
    trend = matrix[:, :2]
    base = np.square(data - trend @ solve(trend, data, rcond=None)[0]).sum()
    linear = solve(matrix, data, rcond=None)[0]
    loss = np.square(data - matrix @ linear).sum()
    sine, cosine = linear[2:]
    if base <= 0 or (sine == 0 and cosine == 0):
        return None
    return float(loss), float(np.arctan2(cosine, sine) / (2 * np.pi)), float(1 - loss / base)


def circular(value):
    return (value + 0.5) % 1 - 0.5


def phase_code(phase):
    if phase is None:
        return None
    if 0.125 <= phase <= 0.375:
        return "+"
    if -0.375 <= phase <= -0.125:
        return "-"
    return "0"


def take_grid(signal, cutoff, begin, end):
    left, right = (int(np.ceil((cutoff + bound) * 10 - 1e-8)) for bound in (begin, end))
    if left < 0 or right > len(signal):
        raise ValueError("Expected padded sensor coverage")
    return np.arange(left, right), signal[left:right]


def motion(signal, cutoff, window_start, fit=harmonic, interpret=phase_code):
    indices, data = take_grid(signal, cutoff, -10, 0)
    x = indices / 10 - cutoff
    fits = [(fit(x, data, p), p) for p in PERIODS]
    resolved = [(item[0], p, item) for item, p in fits if item is not None]
    selected = min(resolved) if resolved else None
    result = []
    if selected is None:
        return [None] * len(SHIFTS)
    period = selected[1]
    for shift in SHIFTS:
        boundary = cutoff + shift
        indices, data = take_grid(signal, boundary, -10, 0)
        x = indices / 10 - boundary
        full = fit(x, data, period)
        early = x < -4 - 1e-8
        split = fit(x[early], data[early], period)
        if (full is None or full[2] < 0.4 or split is None
                or abs(circular(full[1] - split[1])) > 0.125):
            result.append(None)
            continue
        indices, nominal = take_grid(signal, boundary, 1, 7)
        x = indices / 10 - boundary
        underlying = fit(x, nominal, period)
        codes, future_codes = [], []
        for step in (0, 0.25, -0.25):
            points = indices + 10 * step * period
            left = np.floor(points).astype(int)
            right = np.ceil(points).astype(int)
            if (left.min() < round(window_start * 10) or right.max() >= round((window_start + 30) * 10)
                    or not np.isfinite(signal[left.min():right.max() + 1]).all()):
                new = None
            else:
                fraction = points - left
                values = (1 - fraction) * signal[left] + fraction * signal[right]
                new = fit(x, values, period)
            valid = new is not None and new[2] >= 0.4
            codes.append(interpret(circular(new[1] - full[1])) if valid else None)
            future_codes.append(interpret(circular(new[1] - underlying[1]))
                                if valid and underlying is not None and underlying[2] >= 0.4 else None)
        result.append([codes, future_codes])
    return result


def evaluate(args, methods=()):
    read_marks, bridge, split, classify_marks, fit, interpret = methods or (
        None, feasible, decode, classify, harmonic, phase_code)
    marks, bad = input_tables(args.clicks, args.wear, read_marks)
    data = []
    for pair in PAIRS:
        date, first, second = pair[:3]
        signals = sensors((first, second), args.sensors)
        windows = panel(pair, marks, bad, bridge)
        for start, shifts, times, labels, originals in windows:
            cutoff = (start + 15) * 1000
            prefix = times < cutoff
            t, y = times[prefix], labels[prefix]
            reference = classify_marks(t, y, cutoff)
            decoded = classify_marks(t, split(t), cutoff)
            edits = []
            if reference is not None:
                for changed, named in edit_prefix(t, y, cutoff):
                    edits.append([classify_marks(changed, named, cutoff),
                                  classify_marks(changed, split(changed), cutoff)])
            data.append({
                "date": date, "start": start, "copy": has_copy(originals, labels),
                "reference": reference, "decoded": decoded, "edits": edits,
                "motion": [motion(signal, (cutoff - offset) / 1000,
                                  start - offset / 1000, fit, interpret)
                           for signal, offset in zip(signals, shifts, strict=True)],
            })
        print(f"{date}: {len(windows)} windows", flush=True)
    return data


def tabulate(rows, stress=0):
    table = {"windows": len(rows), "copies": sum(row["copy"] for row in rows), "joint": 0}
    for arm in ("close", "spaced"):
        references = [row for row in rows if row["reference"] == arm]
        values = [entry[stress] for row in references for entry in row["motion"]]
        included = [entry for entry in values if entry is not None]
        decisions = [entry[0] for entry in included]
        anchors = [entry[1] for entry in included]
        table[arm] = {
            "reference": len(references),
            "blind": sum(row["decoded"] == arm for row in references),
            "blind_refused": sum(row["decoded"] is None for row in references),
            "blind_total": sum(row["decoded"] == arm for row in rows),
            "eligible": len(included),
            "advance": sum(item[1] == "+" for item in decisions),
            "delay": sum(item[2] == "-" for item in decisions),
            "zero_call": sum(item[0] in ("+", "-") for item in decisions),
            "zero_missing": sum(item[0] is None for item in decisions),
            "advance_missing": sum(item[1] is None for item in decisions),
            "delay_missing": sum(item[2] is None for item in decisions),
            "advance_untreated": sum(item[1] == "+" for item in anchors),
            "delay_untreated": sum(item[2] == "-" for item in anchors),
            "joint_directions": sum(
                entry[stress] is not None and entry[stress][0] == ["0", "+", "-"]
                for row in references if row["decoded"] == arm for entry in row["motion"]),
        }
        table["joint"] += sum(row["decoded"] == arm and any(
            entry[stress] is not None and entry[stress][0] == ["0", "+", "-"]
            for entry in row["motion"]) for row in references)
        for index, name in enumerate(("omit", "copy")):
            for output, mode in enumerate(("label", "blind")):
                observed = [row["edits"][index][output] for row in references]
                table[arm][f"{name}_{mode}"] = [
                    observed.count(arm), len(observed) - observed.count(arm) - observed.count(None),
                    observed.count(None)]
            table[arm][f"{name}_both_edited_agree"] = sum(
                row["edits"][index][0] is not None and row["edits"][index][0] == row["edits"][index][1]
                for row in references)
    return table


def summary(rows):
    output = {}
    for name, selection, stress in (
        ("nominal", rows, 0), ("clock_early", rows, 1), ("clock_late", rows, 2),
        ("copy_free", [row for row in rows if not row["copy"]], 0),
        ("omit_090", [row for row in rows if row["date"] != "2015-03-31"], 0),
    ):
        output[name] = {"all": tabulate(selection, stress), "dates": {
            date: tabulate([row for row in selection if row["date"] == date], stress)
            for date in sorted({row["date"] for row in selection})
        }}
    return output


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("clicks", type=Path)
    parser.add_argument("sensors", nargs=2, type=Path)
    parser.add_argument("wear", type=Path)
    parser.add_argument("cases", type=Path, nargs="?")
    return parser.parse_args()


def main():
    args = arguments()
    rows = evaluate(args)
    report = summary(rows)
    if args.cases:
        args.cases.write_text(json.dumps({"rows": rows, "summary": report}) + "\n", encoding="utf-8")
    print(json.dumps(report))


if __name__ == "__main__":
    main()

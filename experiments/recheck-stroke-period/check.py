"""Independently recount labelled cue and grid locators from source recordings."""

import os

for variable in ("OMP_NUM_THREADS", "MKL_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ[variable] = "1"

import argparse
import csv
import hashlib
import json
from collections import Counter
from fractions import Fraction
from math import ceil, floor
from pathlib import Path
from statistics import median

import numpy as np
from scipy.io import loadmat
from scipy.linalg import qr, solve_triangular
from scipy.signal import butter, sosfilt

VIEWS = {
    "106a": ("sw14_106aprh10.mat", 9925, 30598),
    "114b": ("sw14_114bprh10.mat", 0, 23339),
    "119b": ("sw14_119bprh10.mat", 0, 31572),
    "061b": ("sw15_061bprh10.mat", 0, 26738),
    "078a": ("sw15_078aprh10.mat", 0, 35538),
    "085a": ("sw15_085aprh10.mat", 0, 34153),
    "090b": ("sw15_090bprh10.mat", 0, 32423),
}
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"


def digest(path, expected):
    with path.open("rb") as stream:
        assert hashlib.file_digest(stream, "sha256").hexdigest() == expected
    return path


def measure(values, period, hz):
    n = len(values)
    t = np.arange(n) / hz
    frequencies = sorted({1 / period} | {step / (100 * period) for step in range(70, 131, 5)
                                         if .1 <= step / (100 * period) <= .35})

    def fit(times, frequency):
        terms = [np.ones(len(times)), times]
        if frequency:
            terms.extend((np.cos(2 * np.pi * frequency * times),
                          np.sin(2 * np.pi * frequency * times)))
        return np.array(terms).T

    def evaluate(frequency, selected, predict):
        q, r = qr(fit(t[selected], frequency), mode="economic")
        coefficients = solve_triangular(r, q.T @ values[selected])
        differences = fit(t[predict], frequency) @ coefficients - values[predict]
        errors = np.sum(differences.reshape(-1, 2, 3) ** 2, axis=(0, 2))
        return coefficients, errors, differences

    def select(indices):
        baseline = evaluate(None, indices, indices)[1]
        if np.any(baseline == 0):
            return None
        return min(frequencies, key=lambda freq: (sum(evaluate(freq, indices, indices)[1] / baseline),
                                                   freq))

    def amplitudes(coefficients):
        return np.sqrt(np.sum(coefficients[-2:].reshape(2, 2, 3) ** 2, axis=(0, 2)))

    indices = np.arange(n)
    fixed = amplitudes(evaluate(1 / period, indices, indices)[0])
    best = select(indices)
    free = amplitudes(evaluate(best, indices, indices)[0]) if best else np.full(2, np.nan)
    residuals = evaluate(None, indices, indices)[2]
    k = np.arange(8 * n // 2 + 1)
    f = hz * k / (8 * n)
    wave = np.exp(-2j * np.pi * f[(f >= .10) & (f <= .35), None] * t[None, :])
    coefficients = wave @ (residuals * np.hanning(n)[:, None])
    power = np.sqrt(np.sum(np.abs(coefficients.reshape(-1, 2, 3)) ** 2, axis=(0, 2)))
    errors = np.zeros((3, 2))
    for j in range(4):
        test = np.arange(j * n // 4, (j + 1) * n // 4)
        train = np.setdiff1d(indices, test)
        f = select(train)
        errors[0] += evaluate(None, train, test)[1]
        errors[1] += evaluate(1 / period, train, test)[1]
        errors[2] += evaluate(f, train, test)[1] if f else np.full(2, np.nan)
    r2 = np.full((2, 2), np.nan)
    np.divide(errors[1:], errors[0], out=r2, where=errors[0] > 0)
    return np.array([fixed, free, power]), 1 - r2


def label(data, sensor, bounds, shift=0, crossings=None):
    rate = float(sensor["fs"].item())
    hz = Fraction(str(rate))
    p = sensor["p"].ravel()
    at = Fraction(data["t"])
    start = Fraction(data["start"])
    k = floor(at * hz)
    if crossings is None:
        filtered = sosfilt(butter(2, [.1, .35], btype="bandpass", fs=rate, output="sos"),
                           np.nan_to_num(sensor["pitch"].ravel(), nan=0., posinf=0., neginf=0.))
        crossings = np.where((filtered[1:] >= 0) & (filtered[:-1] < 0))[0] + 1
    preceding = crossings[(crossings > floor((at - 30) * hz)) & (crossings <= k)]
    period = median([Fraction(int(count), 1) / hz for count in np.diff(preceding)])
    phase = (at - int(preceding[-1]) / hz) / period
    prediction = int(preceding[-1]) / hz + (floor(phase) + 1) * period
    late = not np.any((crossings > k) & (crossings <= floor((prediction + period / 2) * hz)))
    assert k == data["k"] and period == Fraction(data["period"]) and phase == Fraction(data["phase"])
    assert late == data["late"]

    length = round(period * 2 * hz)
    middle = ceil(start * hz) + shift - length
    blocks = []
    for i in (middle - length, middle, k + 1 + shift):
        end = i + length
        if (i < bounds[0] * hz or end > min(len(p), bounds[1] * hz)
                or not np.all(np.isfinite(p[i:end]) & (p[i:end] >= 10))):
            blocks.append(None)
            continue
        indices = slice(i, end)
        vectors = [sensor[name] if sensor[name].shape[1] == 3 else sensor[name].T
                   for name in ("A", "M")]
        sample = np.hstack([axis[indices] for axis in vectors])
        blocks.append(measure(sample, float(period), rate)
                      if np.isfinite(sample).all() else None)
    old, recent, post = blocks
    early_available = old is not None and recent is not None
    early = early_available and bool(np.all(recent[0][2] < old[0][2] / 2))
    kind = "prior coverage"
    if early_available:
        baseline = old[0][[0, 2]]
        newest = recent[0][[0, 2]]
        stable = np.all((baseline > 0) & (newest <= baseline * 2) & (newest >= baseline / 2))
        kind = "prior unstable"
        if stable:
            kind = "post coverage"
            if post is not None:
                baseline = (old[0] + recent[0]) / 2
                relative = np.full((3, 2), np.nan)
                np.divide(post[0], baseline, out=relative, where=baseline > 0)
                fixed, free, power = relative
                kind = "no fixed loss"
                if max(fixed) < .5:
                    kind = "ambiguous fixed loss"
                    if np.all(free < .5) and max(power) < .5:
                        kind = "sustained attenuation"
                    fixed_r2, free_r2 = post[1]
                    if (np.all(free >= .5) and min(power) >= .5
                            and np.all(free_r2 >= .20) and np.all(free_r2 - fixed_r2 >= .05)):
                        kind = "period-compatible motion"
    return ("overdue" if phase >= 1 else kind), early_available, early, crossings



def comparison_rows(rows, tags):
    register = Path(__file__).resolve().parents[2] / "tools" / "encounters.csv"
    with register.open(encoding="utf-8-sig") as stream:
        groups = {view[5:]: row["encounter"] for row in csv.DictReader(stream)
                  for view in row["views"].split() if view.startswith("S19A:")}
    recorded = []
    keys = []
    for line, row in rows.items():
        tag = row["Tag"][2:]
        if groups.get(tag) not in {groups[key] for key in tags}:
            continue
        n = int(row["nClicks"])
        gaps = tuple(Fraction(row[f"ICI{j}"]) for j in range(1, min(n, 41)))
        start = Fraction(row["TsTo"])
        end = start + sum(gaps) if n <= 40 else None
        focal = row["Focal"] == "1.0"
        recorded.append((line, tag, start, end, focal))
        keys.append((groups[tag], n, gaps))
    duplicate = set()
    for left, (line, tag, _, _, wearer) in enumerate(recorded):
        if not wearer:
            continue
        group, count, gaps = keys[left]
        for right, other in enumerate(recorded):
            if other[1] == tag:
                continue
            group2, count2, gaps2 = keys[right]
            if (group, count) == (group2, count2) and all(
                    abs(a - b) <= Fraction(2, 1000) for a, b in zip(gaps, gaps2)):
                duplicate.update((line, other[0]))
    return {tag: [row for row in recorded if row[1] == tag] for tag in tags}, duplicate


def comparison_support(cue, sensor, bounds, rows, duplicates):
    """Recheck original grid calipers using raw marks and a separate filter form."""
    p = sensor["p"].ravel()
    pitch = sensor["pitch"].ravel()
    hz = int(sensor["fs"].item())
    filtered = sosfilt(butter(2, [.1, .35], fs=hz, btype="bandpass", output="sos"),
                       np.where(np.isfinite(pitch), pitch, 0))
    marks = np.where((filtered[1:] >= 0) & (filtered[:-1] < 0))[0] + 1
    when = Fraction(cue["t"])
    passed = set()
    for control in range(ceil((when - 600) / 10) * 10, floor((when - 30) / 10) * 10 + 1, 10):
        k = control * hz
        if k - 30 * hz + 1 < bounds[0] * hz or k >= bounds[1] * hz:
            continue
        past = slice(k - 30 * hz + 1, k + 1)
        if not (np.isfinite(p[past]).all() and np.isfinite(pitch[past]).all()) or p[k] < 20:
            continue
        history = marks[(marks > k - 30 * hz) & (marks <= k)]
        if len(history) < 4 or np.sqrt(np.mean(filtered[past] ** 2)) < np.deg2rad(1):
            continue
        gaps = np.diff(history)
        period = Fraction(str(median(gaps))) / hz
        phase = Fraction(int(k - history[-1]), hz) / period
        if not 3 <= period <= 10 or phase >= 1 or np.std(gaps) / np.mean(gaps) > .25:
            continue
        last = floor(k + (1.5 - phase) * period * hz)
        if last >= bounds[1] * hz or not (np.isfinite(p[k:last + 1]).all()
                                         and np.isfinite(pitch[k:last + 1]).all()):
            continue
        collision = False
        for line, _, start, end, _ in rows:
            if start > control:
                collision |= line in duplicates and start <= control + 15
            elif end is None:
                collision |= start > control - 30
            else:
                collision |= end > control - 10 or (line in duplicates and end > control - 30)
        if collision:
            continue
        passed.add("earlier grid")
        speed = (p[k] - p[k - 10 * hz]) / 10
        sign = lambda value: "rising" if value < -.30 else "falling" if value > .30 else "level"
        if sign(speed) != sign(cue["rate"]) or not np.all(p[k:cue["k"] + 1] >= 10):
            continue
        passed.add("same dive and direction")
        if (abs(p[k] - cue["depth"]) <= 25 and abs(float(phase) - float(Fraction(cue["phase"]))) <= .20
                and abs(period - Fraction(cue["period"])) <= 1):
            passed.add("depth, phase and period")
    return passed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("cases", type=Path)
    parser.add_argument("--retag", type=Path)
    parser.add_argument("--manifest", type=Path, default=Path(__file__).resolve().parents[1] /
                        "stroke-pause.sha256")
    args = parser.parse_args()
    hashes = {name: sha for sha, name in map(str.split, args.manifest.read_text().splitlines())}
    path = digest(args.retag or args.data / TABLE, hashes[TABLE])
    with path.open(encoding="utf-8-sig", newline="") as file:
        rows = dict(enumerate(csv.DictReader(file), 2))
    records = json.loads(args.cases.read_text(encoding="utf-8"))
    totals = Counter()
    grid_support = Counter()
    call_rows, duplicates = comparison_rows(rows, VIEWS)
    late_labels = Counter()
    control_labels = Counter()
    for tag, (name, on, off) in VIEWS.items():
        filename = args.data / "S06" / name
        if not filename.is_file():
            filename = args.data / name
        source = loadmat(digest(filename, hashes[f"S06/{name}"]),
                         variable_names=("A", "M", "p", "pitch", "fs"))
        crossings = None
        logged = [item for item in records if item["tag"] == tag]
        used = set()
        for item in logged:
            cue, control = item["cue"], item.get("control")
            row = rows[cue["line"]]
            assert row["Tag"] == f"sw{tag}" and row["Focal"] == "0.0"
            start = Fraction(row["TsTo"])
            end = start + sum(Fraction(row[f"ICI{j}"]) for j in range(1, int(row["nClicks"])))
            assert (start, end) == (Fraction(cue["start"]), Fraction(cue["t"]))
            tag_items = [(cue, item["result"], 0)]
            if control is not None:
                seconds = Fraction(control["t"])
                assert seconds % 10 == 0 and seconds not in used
                used.add(seconds)
                assert control["dive"] == cue["dive"] and 30 <= end - seconds <= 600
                assert Fraction(control["start"]) == seconds - (end - start)
                tag_items.append((control, item["comparison"], 0))
                for name, sign in (("minus second", -1), ("plus second", 1)):
                    shift = sign * round(float(source["fs"].item()))
                    tag_items.extend(zip((cue, control), item["shifts"][name], (shift, shift)))
            for name, sign in (("minus second", -1), ("plus second", 1)):
                if name in item.get("cue_shifts", {}):
                    tag_items.append((cue, item["cue_shifts"][name],
                                      sign * round(float(source["fs"].item()))))
            for index, (data, printed, shift) in enumerate(tag_items):
                result, available, earlier, crossings = label(data, source, (on, off), shift,
                                                               crossings=crossings)
                assert (result, available, earlier) == (printed["kind"], printed["early_available"],
                                                       printed["early"]), (tag, data["t"], shift, result)
                totals["measurements"] += 1
                if index == 0 and data["late"]:
                    late_labels[result] += 1
                    totals["earlier-covered late cues"] += available
                    totals["earlier weakening at late cues"] += earlier
                if control is not None and index == 1 and data["late"]:
                    control_labels[result] += 1
            if item["result"]["kind"] not in {"prior coverage", "post coverage", "prior unstable", "overdue"}:
                grid_support.update(comparison_support(cue, source, (on, off), call_rows[tag], duplicates))
            totals["cues"] += 1
            totals["matched pairs"] += control is not None
    print("Independent raw-locator recount", dict(totals))
    print("Late cues:", dict(sorted(late_labels.items())))
    print("Late matched controls:", dict(sorted(control_labels.items())))
    print("Independent grid support before density and motion checks:", dict(sorted(grid_support.items())))
    assert grid_support["depth, phase and period"] == 0


if __name__ == "__main__":
    main()

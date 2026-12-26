"""Offline T-426 stroke-period audit. See plan.md for the frozen rules."""

import os

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS"):
    os.environ[variable] = "1"

import argparse
import csv
import hashlib
import json
import math
from collections import Counter, defaultdict
from fractions import Fraction
from pathlib import Path
from statistics import mean, median

import numpy as np
from scipy.io import loadmat
from scipy.signal import butter, lfilter

EXPERIMENTS = Path(__file__).resolve().parents[1]
RETAG = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
VIEWS = {
    "106a": ("sw14_106aprh10.mat", 9925, 30598),
    "114b": ("sw14_114bprh10.mat", 0, 23339),
    "119b": ("sw14_119bprh10.mat", 0, 31572),
    "061b": ("sw15_061bprh10.mat", 0, 26738),
    "078a": ("sw15_078aprh10.mat", 0, 35538),
    "085a": ("sw15_085aprh10.mat", 0, 34153),
    "090b": ("sw15_090bprh10.mat", 0, 32423),
}


def checked(path, name, manifest):
    hashes = dict((name, digest) for digest, name in
                  map(str.split, manifest.read_text().splitlines()))
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[name]:
            raise ValueError(f"Unexpected SHA-256 for {name}")
    return path


def stamps(path, manifest):
    with (EXPERIMENTS.parent / "tools" / "encounters.csv").open(encoding="utf-8-sig") as stream:
        inventory = list(csv.DictReader(stream))
    # The published columns name the minimum group and its source-specific views.
    aliases = {}
    for row in inventory:
        date, group, views = row["date"], row["encounter"], row["views"]
        if group in {f"dm{tag[:3]}" for tag in VIEWS}:
            for view in views.split():
                if view.startswith("S19A:"):
                    aliases[view.split(":")[1]] = date
    per_tag = defaultdict(list)
    indexed = defaultdict(list)
    unassignable = Counter()
    with checked(path, RETAG, manifest).open(encoding="utf-8-sig", newline="") as stream:
        for line, row in enumerate(csv.DictReader(stream), 2):
            tag = row["Tag"][2:]
            if tag not in aliases:
                continue
            try:
                start = Fraction(row["TsTo"])
            except (ValueError, ZeroDivisionError):
                unassignable[tag] += 1
                continue
            n = int(row["nClicks"])
            try:
                intervals = tuple(Fraction(row[f"ICI{i}"]) for i in range(1, min(40, n - 1) + 1))
            except (ValueError, ZeroDivisionError):
                intervals = None
            end = start + sum(intervals) if 1 <= n <= 40 and intervals is not None else None
            flag = {"1.0": 1, "0.0": 0}.get(row["Focal"].strip())
            annotation = (line, tag, start, end, flag, intervals)
            per_tag[tag].append(annotation)
            indexed[aliases[tag], n].append(annotation)
    flags = set()
    for rows in indexed.values():
        for line, tag, _, _, focal, gaps in rows:
            if focal != 1 or gaps is None:
                continue
            for other, other_tag, _, _, _, other_gaps in rows:
                if tag == other_tag or other_gaps is None:
                    continue
                if all(abs(a - b) <= Fraction(1, 500) for a, b in zip(gaps, other_gaps)):
                    flags.update((line, other))
    return per_tag, aliases, flags, unassignable


def mark_pitch(pitch, fs):
    taps = butter(2, (0.10, 0.35), btype="bandpass", fs=float(fs))
    filtered = lfilter(*taps, np.where(np.isfinite(pitch), pitch, 0))
    crossings = np.flatnonzero((filtered[:-1] < 0) & (filtered[1:] >= 0)) + 1
    return filtered, crossings


def load_sensors(root, tag, manifest):
    name, on, off = VIEWS[tag]
    path = root / "S06" / name
    if not path.is_file():
        path = root / name
    raw = loadmat(checked(path, f"S06/{name}", manifest), variable_names=("p", "pitch", "fs", "A", "M"))
    fs = Fraction(str(float(raw["fs"].item())))
    depth = raw["p"].astype(float).ravel()
    pitch = raw["pitch"].astype(float).ravel()
    vectors = []
    for sensor in ("A", "M"):
        axes = raw[sensor].astype(float)
        if axes.shape == (3, len(depth)):
            axes = axes.T
        if axes.shape != (len(depth), 3):
            raise ValueError(f"Unexpected sensor dimensions on {tag}")
        vectors.append(axes)
    on, off = int(fs * on), min(len(depth), int(fs * off))
    filtered, crossings = mark_pitch(pitch, fs)
    submerged = np.isfinite(depth) & (depth >= 10)
    submerged[:on] = False
    submerged[off:] = False
    new_dive = submerged & ~np.r_[False, submerged[:-1]]
    dives = np.where(submerged, np.cumsum(new_dive), 0)
    return fs, depth, pitch, vectors, filtered, crossings, dives, on, off


def pitch_state(t, sensor):
    fs, depth, pitch, _, filtered, crossings, dives, on, off = sensor
    k = math.floor(t * fs)
    first = k - int(30 * fs) + 1
    if first < on or k >= off:
        return "history coverage", None
    if not (np.isfinite(depth[first:k + 1]).all() and np.isfinite(pitch[first:k + 1]).all()):
        return "history sensor gap", None
    if depth[k] < 20:
        return "shallow", None
    lo, hi = crossings.searchsorted([first, k + 1])
    marks = crossings[lo:hi]
    if len(marks) < 4:
        return "few crossings", None
    intervals = [Fraction(int(gap)) / fs for gap in np.diff(marks)]
    period = median(intervals)
    numeric_intervals = np.array(intervals, float)
    cv = float(np.std(numeric_intervals) / np.mean(numeric_intervals))
    if not (3 <= period <= 10 and cv <= .25):
        return "period or regularity", None
    rms = math.degrees(float(np.sqrt(np.mean(filtered[first:k + 1] ** 2))))
    if rms < 1:
        return "weak rhythm", None
    phase = (t - Fraction(int(marks[-1])) / fs) / period
    if phase > Fraction(3, 2):
        return "already interrupted", None
    forecast = t + (math.floor(phase) + 1 - phase) * period
    deadline = int((forecast + period / 2) * fs)
    if deadline >= off or not (np.isfinite(depth[k:deadline + 1]).all()
                               and np.isfinite(pitch[k:deadline + 1]).all()):
        return "pitch outcome coverage", None
    w10 = int(10 * fs)
    return None, {
        "k": k, "t": t, "period": period, "phase": phase, "cv": cv, "rms": rms,
        "depth": float(depth[k]), "rate": float((depth[k] - depth[k - w10]) / 10),
        "pitch": float(np.degrees(np.mean(pitch[k - w10 + 1:k + 1]))),
        "dive": int(dives[k]), "late": bool(hi == len(crossings) or crossings[hi] > deadline),
    }


def context(t, cue, rows, flags):
    density = 0
    for line, _, start, end, focal, _ in rows:
        if start > t:
            if start <= t + 15 and line in flags:
                return "duplicate future", None
            continue
        if end is None:
            if start > t - 30:
                return "unknown end", None
            continue
        ongoing = t < end
        if focal == 1 and (ongoing or (cue is not None and cue[2] <= start)):
            return "wearer calling", None
        if line in flags and (ongoing or end > t - 30):
            return "duplicate history", None
        if cue is None and (ongoing or end > t - 10):
            return "nearby annotation", None
        if end <= t and end > t - 30 and (cue is None or line != cue[0]):
            density += 1
    return None, density


def candidates(rows, sensor, flags):
    fs, *_, on, off = sensor
    counts = {"cue": Counter(), "grid": Counter()}
    result = {"cue": [], "grid": []}
    known = []
    for cue in rows:
        if cue[4] != 0:
            continue
        if cue[3] is None:
            counts["cue"]["unknown cue end"] += 1
        elif cue[0] in flags:
            counts["cue"]["duplicate cue"] += 1
        else:
            known.append((cue[3], cue))
    cues = sorted(known)
    grid = ((Fraction(t), None) for t in range(0, math.ceil(off / fs), 10))
    for kind, moments in (("cue", cues), ("grid", grid)):
        last = None
        for t, cue in moments:
            reason, state = pitch_state(t, sensor)
            if reason is None:
                reason, density = context(t, cue, rows, flags)
            if reason is None and kind == "cue" and last is not None and t - last < 10:
                reason = "spacing"
            counts[kind][reason or "retained"] += 1
            if reason is None:
                last = t
                state.update(density=density, line=cue[0] if cue else None, start=cue[2] if cue else t)
                result[kind].append(state)
    return result, counts


def design(length, fs, frequency=None):
    index = np.arange(length)
    trend = np.column_stack((np.ones(length), index / length))
    if frequency is None:
        return trend
    angle = 2 * np.pi * frequency * index / fs
    return np.column_stack((trend, np.cos(angle), np.sin(angle)))


def regression(matrix, values, keep, test):
    weights = np.linalg.lstsq(matrix[keep], values[keep], rcond=None)[0]
    error = (matrix[test] @ weights - values[test]) ** 2
    return weights, error.sum(axis=0).reshape(2, 3).sum(axis=1)


def select_frequency(trend, matrices, raw, keep):
    _, training_null = regression(trend, raw, keep, keep)
    if np.any(training_null == 0):
        return None
    return min(matrices, key=lambda f: (
        float(np.mean(regression(matrices[f], raw, keep, keep)[1] / training_null)), f))


def narrow_models(raw, period, fs):
    length = len(raw)
    base = 1 / period
    frequencies = sorted({base} | {base * (step / 100) for step in range(70, 131, 5)
                                   if .10 <= base * (step / 100) <= .35})
    matrices = {f: design(length, fs, f) for f in frequencies}
    trend = design(length, fs)
    full = np.arange(length)
    chosen = []
    errors = np.zeros((3, 2))
    for fold in range(5):
        if fold == 4:
            keep = test = full
        else:
            is_test = (full >= fold * length // 4) & (full < (fold + 1) * length // 4)
            keep, test = full[~is_test], full[is_test]
        best = select_frequency(trend, matrices, raw, keep)
        if fold == 4:
            free = (np.linalg.norm(regression(matrices[best], raw, keep, test)[0][2:]
                                   .reshape(2, 2, 3), axis=(0, 2))
                    if best is not None else np.full(2, np.nan))
        else:
            errors[0] += regression(trend, raw, keep, test)[1]
            errors[1] += regression(matrices[base], raw, keep, test)[1]
            errors[2] += (regression(matrices[best], raw, keep, test)[1]
                          if best is not None else np.full(2, np.nan))
        chosen.append(best)
    fitted_r2 = np.full((2, 2), np.nan)
    np.divide(errors[1:], errors[0], out=fitted_r2, where=errors[0] > 0)
    return free, 1 - fitted_r2, chosen


def power_and_fixed(raw, period, fs):
    length = len(raw)
    full = np.arange(length)
    matrix = design(length, fs)
    trend, _ = regression(matrix, raw, full, full)
    residual = raw - matrix @ trend
    fft = np.fft.rfft(residual * np.hanning(length)[:, None], n=8 * length, axis=0)
    frequencies = np.fft.rfftfreq(8 * length, d=1 / fs)
    band = (frequencies >= .10) & (frequencies <= .35)
    power = np.linalg.norm(fft[band].reshape(-1, 2, 3), axis=(0, 2))
    weights, _ = regression(design(length, fs, 1 / period), raw, full, full)
    fixed = np.linalg.norm(weights[2:].reshape(2, 2, 3), axis=(0, 2))
    return power, fixed


def blocks(case, sensor, start=None, shift=0):
    fs, _, _, vectors, _, _, dives, on, off = sensor
    start = case["start"] if start is None else start
    stop = math.ceil(start * fs) + shift
    length = round(2 * case["period"] * fs)
    post = case["k"] + 1 + shift
    starts = (stop - 2 * length, stop - length, post)
    data = []
    for low in starts:
        high = low + length
        if low < on or high > off or not np.all(dives[low:high] > 0):
            data.append(None)
            continue
        raw = np.column_stack([axis[low:high] for axis in vectors])
        data.append(raw if np.isfinite(raw).all() else None)
    return data, starts, length


def phenotype(data, period, fs):
    older, recent, post = data
    output = {"early_available": older is not None and recent is not None, "early": False}
    if not output["early_available"]:
        return dict(output, kind="prior coverage")
    power0, fixed0 = power_and_fixed(older, period, fs)
    power1, fixed1 = power_and_fixed(recent, period, fs)
    output["early"] = bool(np.all(power1 < .5 * power0))
    if any(np.any((new < .5 * old) | (new > 2 * old) | (old <= 0))
           for old, new in ((power0, power1), (fixed0, fixed1))):
        return dict(output, kind="prior unstable")
    if post is None:
        return dict(output, kind="post coverage")
    power2, fixed2 = power_and_fixed(post, period, fs)
    power = power2 / ((power0 + power1) / 2)
    fixed = fixed2 / ((fixed0 + fixed1) / 2)
    free0, _, _ = narrow_models(older, period, fs)
    free1, _, _ = narrow_models(recent, period, fs)
    free2, r2, frequencies = narrow_models(post, period, fs)
    free_base = (free0 + free1) / 2
    free = np.full(2, np.nan)
    np.divide(free2, free_base, out=free, where=free_base > 0)
    kind = "no fixed loss"
    if np.all(fixed < .5):
        kind = "ambiguous fixed loss"
        if np.all(free >= .5) and np.all(power >= .5) and np.all(r2[1] >= .20) and np.all(r2[1] - r2[0] >= .05):
            kind = "period-compatible motion"
        if np.all(free < .5) and np.all(power < .5):
            kind = "sustained attenuation"
    return dict(output, kind=kind, fixed=fixed, free=free, power=power, r2=r2, frequencies=frequencies)


def sensor_result(case, sensor, start=None, shift=0):
    data, _, _ = blocks(case, sensor, start, shift)
    result = phenotype(data, float(case["period"]), float(sensor[0]))
    if case["phase"] >= 1:
        result["kind"] = "overdue"
    return result


def direction(rate):
    return -1 if rate < -.3 else 1 if rate > .3 else 0


def matching(cue, grid, used, sensor, audit):
    duration = cue["t"] - cue["start"]
    _, cue_starts, _ = blocks(cue, sensor)
    distances = []
    passed = set()
    for control in grid:
        t = control["t"]
        lag = cue["t"] - t
        if t in used or not 30 <= lag <= 600 or control["phase"] >= 1:
            continue
        passed.add("candidate 30-600 seconds earlier")
        if control["dive"] != cue["dive"] or direction(control["rate"]) != direction(cue["rate"]):
            continue
        passed.add("same dive and direction")
        deltas = {key: float(cue[key] - control[key]) for key in
                  ("depth", "rate", "phase", "period", "pitch", "cv", "rms", "density")}
        if any(abs(deltas[key]) > limit for key, limit in
               (("depth", 25), ("phase", .20), ("period", 1))):
            continue
        passed.add("within depth, phase and period calipers")
        if abs(deltas["density"]) > 2:
            continue
        passed.add("within density caliper")
        data, starts, length = blocks(control, sensor, t - duration)
        if any(block is None for block in data) or starts[-1] + length > cue_starts[0]:
            continue
        passed.add("covered nonoverlapping windows")
        distance = (float(lag) / 600) ** 2 + sum((deltas[key] / scale) ** 2 for key, scale in
                    (("depth", 25), ("rate", .30), ("phase", .20), ("period", 1),
                     ("pitch", 10), ("cv", .10), ("rms", 1), ("density", 2)))
        distances.append((distance, t, control, data))
    audit.update(passed)
    for _, t, control, data in sorted(distances):
        outcome = phenotype(data, float(control["period"]), float(sensor[0]))
        if outcome["kind"] != "prior unstable":
            audit["stable match"] += 1
            return control, outcome, t - duration
    return None, None, None


def other_start(case, rows, sensor, start=None):
    _, starts, length = blocks(case, sensor, start)
    end = Fraction(starts[-1] + length - 1) / sensor[0]
    return any(case["t"] < row[2] <= end for row in rows)


def safe(value):
    if isinstance(value, Fraction):
        return str(value)
    if isinstance(value, np.ndarray):
        return safe(value.tolist())
    if isinstance(value, list):
        return [safe(item) for item in value]
    if isinstance(value, dict):
        return {key: safe(item) for key, item in value.items()}
    if isinstance(value, float) and not math.isfinite(value):
        return None
    return value


def useful(result):
    return result["kind"] not in {"prior coverage", "post coverage", "prior unstable", "overdue"}


def joint(case, result):
    return int(case["late"] and result["kind"] == "sustained attenuation")


def summary(records, diagnostics, attrition):
    late = [item for item in records if item["cue"]["late"]]
    fixed_loss = {"period-compatible motion", "sustained attenuation", "ambiguous fixed loss"}
    print("date tag cue (late) grid (late) late classes")
    for date, tag in sorted(diagnostics):
        counts, cue_late, grid_late = diagnostics[date, tag]
        classes = Counter(item["result"]["kind"] for item in late if item["tag"] == tag)
        print(date, tag, counts["cue"]["retained"], cue_late, counts["grid"]["retained"], grid_late,
              dict(sorted(classes.items())))
        for kind in ("cue", "grid"):
            print(" ", kind, dict(sorted(counts[kind].items())))
    print("Cues with any remaining comparator by screen", dict(sorted(attrition.items())))
    print("Late examples by S19A source line")
    for item in late:
        result, cue = item["result"], item["cue"]
        print(item["tag"], cue["line"], f"dive {cue['dive']}", result["kind"],
              "early", result["early"] if result["early_available"] else None,
              "shifted classes", {name: value["kind"] for name, value in item["cue_shifts"].items()},
              "comparative grid", item.get("control", {}).get("t"))
    for selection in ("all dates", "omit 061b"):
        subset = [item for item in records if selection == "all dates" or item["tag"] != "061b"]
        late_loss = [item for item in subset if item["cue"]["late"] and item["result"]["kind"] in fixed_loss]
        counts = Counter(item["result"]["kind"] for item in late_loss)
        early = Counter((item["result"]["early_available"], item["result"]["early"]) for item in subset)
        early_late = Counter((item["result"]["early_available"], item["result"]["early"])
                             for item in subset if item["cue"]["late"])
        matched = [item for item in subset if "control" in item]
        print(selection, "late fixed losses", len(late_loss), dict(sorted(counts.items())),
              "dates", len({item["date"] for item in late_loss}),
              "earlier weakening cue", early[True, True], sum(v for (a, _), v in early.items() if a),
              "late cue", early_late[True, True], sum(v for (a, _), v in early_late.items() if a),
              "matches", len(matched), "eligible", sum(useful(item["result"]) for item in subset))
        for variant in ("original", "minus second", "plus second", "no later mark"):
            by_date = defaultdict(list)
            cue_hits = control_hits = cue_only = control_only = 0
            for item in matched:
                if variant == "no later mark" and item["next_mark"]:
                    continue
                left = item["result"] if variant in ("original", "no later mark") else item["shifts"][variant][0]
                right = item["comparison"] if variant in ("original", "no later mark") else item["shifts"][variant][1]
                if not (useful(left) and useful(right)):
                    continue
                a, b = joint(item["cue"], left), joint(item["control"], right)
                cue_hits += a
                control_hits += b
                cue_only += a > b
                control_only += b > a
                by_date[item["date"]].append(a - b)
            effects = [mean(values) for values in by_date.values()]
            omissions = [mean(effects[:i] + effects[i + 1:]) for i in range(len(effects))] if len(effects) > 1 else []
            print(" ", variant, cue_hits, control_hits, "of", sum(map(len, by_date.values())),
                  "discordant", cue_only, control_only,
                  "equal-date difference", mean(effects) if effects else None,
                  "leave-one-date", [min(omissions), max(omissions)] if omissions else [],
                  "date counts", {date: (sum(diffs), len(diffs)) for date, diffs in sorted(by_date.items())})


def self_test():
    fs, period = 10, 5
    times = np.arange(100) / fs
    multipliers = np.arange(1, 7)
    def block(frequency, phase=0, amplitude=1):
        return amplitude * np.cos(2 * np.pi * frequency * times[:, None]
                                  + multipliers[None, :] / 3 + phase) * multipliers[None, :]
    baseline = block(.2)
    for future, expected in ((block(.2, 1.3), "no fixed loss"),
                             (block(.25), "no fixed loss"),
                             (block(.26, 1, .85), "period-compatible motion"),
                             (block(.2, amplitude=.25), "sustained attenuation"),
                             (np.zeros_like(baseline), "ambiguous fixed loss")):
        result = phenotype((baseline, baseline, future), period, fs)
        if result["kind"] != expected:
            raise AssertionError((expected, result))
    # Changing the held-out fold cannot influence that fold's frequency selection.
    previous = block(.25)
    edited = previous.copy()
    edited[25:50] *= -100
    train = np.r_[0:25, 50:100]
    trend = design(100, fs)
    models = {f: design(100, fs, f) for f in (.15, .20, .25)}
    assert select_frequency(trend, models, previous, train) == .25
    assert select_frequency(trend, models, edited, train) == .25

    # Samples after issue may change the delay outcome, but the pitch history is fixed.
    depth = np.full(800, 100.)
    pitch = .1 * np.sin(2 * np.pi * np.arange(800) / (fs * period))
    altered_pitch = pitch.copy()
    altered_pitch[401:] = -3
    altered_depth = depth.copy()
    altered_depth[401:] = 300
    prefixes = []
    for p, x in ((depth, pitch), (altered_depth, altered_pitch)):
        filtered, crossings = mark_pitch(x, fs)
        reason, state = pitch_state(Fraction(40), (Fraction(fs), p, x, None,
                                                   filtered, crossings, np.ones(800), 0, 800))
        assert reason is None
        prefixes.append({key: value for key, value in state.items() if key != "late"})
    assert prefixes[0] == prefixes[1]
    print("Synthetic phase, frequency, attenuation, flat-block and cutoff checks passed.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path, nargs="?")
    parser.add_argument("--retag", type=Path)
    parser.add_argument("--manifest", type=Path, default=EXPERIMENTS / "stroke-pause.sha256")
    parser.add_argument("--cases", type=Path, help="Write private cue and match diagnostics")
    parser.add_argument("--self-test", action="store_true")
    args = parser.parse_args()
    if args.self_test:
        self_test()
    if args.data is None:
        if args.self_test:
            return
        parser.error("data is required for a replay")
    annotations, aliases, flags, unassignable = stamps(args.retag or args.data / RETAG, args.manifest)
    print("Date groups", len(set(aliases.values())), "duplicate row flags", len(flags),
          "unassignable starts", dict(unassignable))
    records, diagnostics = [], {}
    attrition = Counter()
    for tag in sorted(VIEWS):
        sensor = load_sensors(args.data, tag, args.manifest)
        rows = annotations[tag]
        opportunities, counts = candidates(rows, sensor, flags)
        diagnostics[aliases[tag], tag] = (counts, sum(c["late"] for c in opportunities["cue"]),
                                           sum(c["late"] for c in opportunities["grid"]))
        used = set()
        for cue in opportunities["cue"]:
            result = sensor_result(cue, sensor)
            entry = {"tag": tag, "date": aliases[tag], "cue": cue, "result": result}
            records.append(entry)
            steps = round(sensor[0])
            if cue["late"]:
                entry["cue_shifts"] = {name: sensor_result(cue, sensor, shift=shift)
                                       for name, shift in (("minus second", -steps),
                                                           ("plus second", steps))}
            if not useful(result):
                continue
            control, comparison, start = matching(cue, opportunities["grid"], used, sensor, attrition)
            if control is None:
                continue
            used.add(control["t"])
            control = dict(control, start=start)
            entry.update(control=control, comparison=comparison, shifts={
                name: [sensor_result(cue, sensor, shift=shift), sensor_result(control, sensor, shift=shift)]
                for name, shift in (("minus second", -steps), ("plus second", steps))
            }, next_mark=other_start(cue, rows, sensor) or other_start(control, rows, sensor))
    summary(records, diagnostics, attrition)
    if args.cases:
        args.cases.write_text(json.dumps(safe(records), indent=2, allow_nan=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()

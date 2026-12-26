"""Recount cases and verify T-2399 profile scores using a separate implementation."""

import argparse
from bisect import bisect_left, bisect_right
from collections import defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score

import numpy as np

D = Decimal


@dataclass
class Case:
    tag: str
    key: tuple
    chain: tuple
    residual: float
    coverage: bool
    strict: bool
    history: np.ndarray | None = None
    outcome: np.ndarray | None = None


def annotations(path):
    tags = {name[-4:]: name for name in score.INPUTS}
    tag_rows = {name: [] for name in score.INPUTS}
    with score.digest(path, score.RETAG_HASH).open(encoding="utf-8-sig", newline="") as handle:
        for locator, raw in enumerate(csv.DictReader(handle), start=2):
            rec = raw["REC"]
            name = tags.get(rec[2:6])
            if not name:
                continue
            label, focal, animal = int(raw["Whale"]), D(raw["Focal"]), int(raw["IDN"])
            if not ((label == 1 and focal == 1 and animal != 0) or (label > 1 and focal == 0 and animal == 0)):
                raise ValueError(f"Unresolved label on row {locator}")
            gaps = [D(raw[f"ICI{n}"]) for n in range(1, min(41, int(raw["nClicks"])))]
            tag_rows[name].append((D(raw["TsTo"]), locator, rec, label, tuple(gaps)))
    for rows in tag_rows.values():
        rows.sort()
    return tag_rows


def rows_for_scorer(rows):
    return [score.Mark(line, rec, role, t, gaps) for t, line, rec, role, gaps in rows]


def qualification(rows, signal, tag):
    times = defaultdict(list)
    voices = defaultdict(list)
    for onset, line, rec, local, gaps in rows:
        for click in accumulate((onset, *gaps)):
            times[click].append(line)
        if local > 1:
            voices[rec, local].append((onset, line, gaps))
    all_times = sorted(times)
    candidates = []
    for (rec, _), series in voices.items():
        starts = [row[0] for row in series]
        for j in range(1, len(series)):
            u, v = series[j - 1], series[j]
            if not D(2) <= v[0] - u[0] <= D(8):
                continue
            beat = 2 * v[0] - u[0]
            first = bisect_left(starts, beat - D(".6"), lo=j + 1)
            if first != j + 1:
                continue
            count = bisect_right(starts, beat + D(".6"), lo=first) - first
            if count <= 1:
                candidates.append((beat, v[1], rec, u, v, series[first] if count else None))
    candidates.sort()

    def collision(references, cutoff, tolerance):
        for onset, line, _ in references:
            start = bisect_left(all_times, onset - tolerance)
            stop = bisect_right(all_times, min(onset + tolerance, cutoff))
            if any(other != line for click in all_times[start:stop] for other in times[click]):
                return True
        return False

    last = None
    chain = {}
    for beat, _, rec, u, v, reply in candidates:
        cutoff = beat + D(".6")
        references = (u, v, reply) if reply else (u, v)
        if collision(references, cutoff, D(".005")):
            continue
        tick = int(beat * 10)
        if tick < 200 or tick + 6 >= len(signal) or not np.isfinite(signal[tick - 200:tick - 5]).all():
            continue
        if last is not None and beat < last + 2:
            continue
        last = beat
        if reply is None or reply[0] == beat:
            continue
        if rec in chain and beat - chain[rec][0] <= 12:
            identity = chain[rec][1]
        else:
            identity = tag, beat, v[1]
        chain[rec] = beat, identity
        _, lo, hi, _ = score.INPUTS[tag]
        available = (
            tick - 200 >= lo * 10 and tick + 50 < min(hi * 10, len(signal) - 600)
            and np.isfinite(signal[tick - 200:tick + 51]).all()
        )
        strict = (len(reply[2]) >= 2 and min(reply[2][:2]) > 0
                  and reply[0] + sum(reply[2][:2]) <= cutoff and abs(reply[0] - beat) > D(".10")
                  and not collision(references, cutoff, D(".020")))
        yield beat, u, v, reply, identity, available, strict


def steps_degrees(records):
    # Unit quaternions in w,x,y,z in independently expanded ZYX order.
    yaw, tilt, roll = (records[:, 1:] * [.5, -.5, .5]).T
    c_yaw, c_tilt, c_roll = np.cos(yaw), np.cos(tilt), np.cos(roll)
    s_yaw, s_tilt, s_roll = np.sin(yaw), np.sin(tilt), np.sin(roll)
    real = c_roll * c_tilt * c_yaw + s_roll * s_tilt * s_yaw
    vector = np.stack([
        s_roll * c_tilt * c_yaw - c_roll * s_tilt * s_yaw,
        c_roll * s_tilt * c_yaw + s_roll * c_tilt * s_yaw,
        c_roll * c_tilt * s_yaw - s_roll * s_tilt * c_yaw,
    ], axis=-1)
    v0, v1 = vector[:-1], vector[1:]
    w0, w1 = real[:-1, None], real[1:, None]
    relative_vector = w0 * v1 - w1 * v0 - np.cross(v0, v1)
    scalar = (w0 * w1).ravel() + (v0 * v1).sum(axis=1)
    return np.degrees(2 * np.arctan2(np.linalg.norm(relative_vector, axis=1), np.abs(scalar)))


def outcomes_and_history(rows, signal, beat, u, v, reply):
    tick = int(10 * beat)
    offsets = (0, -60)
    steps = steps_degrees(signal[tick - 200:tick + 51])
    angles = signal[tick - 200:tick + 51, 2]
    pressure = signal[tick - 200:tick + 51, 0]
    results, inputs = [], []
    for offset in offsets:
        end = 194 + offset
        marker = beat - D(".6") + D(offset) / 10
        active = [row for row in rows if marker - 20 <= row[0] < marker]
        focal = [row[0] for row in active if row[3] == 1]
        last = max(focal, default=marker - 20)
        times = np.arange(end - 100, end, 20)
        pitch = angles[end - 100:end]
        wave = np.fft.rfft(pitch - pitch.mean())[2]
        inputs.append([
            *[np.log1p(sum(steps[idx:idx + 20]) / 2) for idx in times],
            pressure[end], angles[end], signal[tick - 200 + end, 3],
            (pressure[end] - pressure[end - 20]) / 2,
            (pressure[end] - pressure[end - 100]) / 10,
            -wave.imag, wave.real, len(focal), len(active) - len(focal), float(marker - last),
            float(v[0] - u[0]), abs(float(reply[0] - beat)),
        ])
        values = np.array([np.log1p(2 * sum(steps[idx:idx + 5])) for idx in range(210 + offset, 250 + offset, 5)])
        results.append(values - np.average(values))
    return np.array(inputs), np.array(results)


def signatures(issues):
    return [(slot.key, chain, strict) for slot, chain, _, strict in issues]


def cutoff_checks(tag, rows, sensor, issued):
    checks = 0
    for index in sorted({0, len(issued) // 2, len(issued) - 1}):
        slot, _, covered, _ = issued[index]
        cutoff = slot.t + D(".6")
        prefix = [(t, line, rec, label, tuple(gaps[:bisect_right(list(accumulate(gaps, initial=t)), cutoff) - 1]))
                  for t, line, rec, label, gaps in rows if t <= cutoff]
        short = sensor[:slot.tick + 7]
        expected = signatures([item for item in issued if item[0].t <= slot.t])
        actual = signatures(score.select(tag, rows_for_scorer(prefix), short)[0])
        if expected != actual:
            raise AssertionError(f"{tag}: annotation and sensor prefix changed issuance")
        if covered:
            known = set(line for _, line, *_ in rows)
            added = (cutoff, max(known) + 1, slot.v.rec, slot.v.role, ())
            amended = signatures(score.select(tag, rows_for_scorer(sorted(prefix + [added])), short)[0])
            if slot.key in [key for key, _, _ in amended]:
                raise AssertionError(f"{tag}: an extra same-role start at the deadline was ignored")
        checks += 1
    return checks


def individual_weights(cases):
    nested = defaultdict(lambda: defaultdict(list))
    for index, case in enumerate(cases):
        nested[case.tag][case.chain].append(index)
    output = np.empty(len(cases))
    for tag in nested.values():
        for indices in tag.values():
            output[indices] = 1 / (len(nested) * len(tag) * len(indices))
    return output


def alternatives(cases):
    groups = defaultdict(list)
    for i, row in enumerate(cases):
        groups[row.chain].append(i)
    offsets = np.array([row.residual for row in cases])
    shifted = offsets.copy()
    for tag in score.INPUTS:
        order = sorted(key for key in groups if key[0] == tag)
        for j, key in enumerate(order):
            dest = groups[key]
            src = groups[order[(j + 1) % len(order)]]
            shifted[dest] = [offsets[src[i * len(src) // len(dest)]] for i in range(len(dest))]
    return np.zeros(len(cases)), offsets, shifted


def interpolation(arguments):
    # Locate a bracketing pair and evaluate their linear interpolation.
    at = 2 * arguments - 1
    left = np.floor(at).astype(int)
    frac = at - left
    weights = np.zeros((*at.shape, 11))
    i, j = np.indices(at.shape)
    weights[i, j, left] = 1 - frac
    weights[i, j, left + 1] = frac
    return weights - np.mean(weights, axis=1, keepdims=True)


def independent_fit(cases, lead):
    model_shifts = alternatives(cases)
    centers = np.linspace(1.25, 4.75, 8)
    axes = (centers - 3) / 2
    parabola = axes ** 2 - (axes ** 2).mean()
    y = np.array([row.outcome[lead] for row in cases])
    history = np.array([row.history[lead] for row in cases])
    groups = list(score.DEV) + ["later"]
    held_predictions = np.zeros((len(cases), 5, 8))
    for group in groups:
        if group == score.FORK[1]:
            continue
        hold = score.FORK if group == score.FORK[0] else score.LATER if group == "later" else (group,)
        train = [i for i, case in enumerate(cases) if case.tag in score.DEV and case.tag not in hold]
        test = [i for i, case in enumerate(cases) if case.tag in hold]
        w = individual_weights([cases[i] for i in train])
        mu = np.average(history[train], axis=0, weights=w)
        sd = np.sqrt(np.average((history[train] - mu) ** 2, axis=0, weights=w))
        standardized = (history - mu) / np.where(sd < 1e-12, 1, sd)
        base = np.stack([standardized[:, None] * axes[None, :, None],
                         standardized[:, None] * parabola[None, :, None]], axis=-1).reshape(len(cases), 8, -1)
        bin_weight = np.sqrt(np.repeat(w / 8, 8))
        designs = [base] + [np.concatenate([base, interpolation(centers - delay[:, None])], axis=-1)
                            for delay in model_shifts]
        for model, design in enumerate(designs, 1):
            width = design.shape[-1]
            a = np.vstack([design[train].reshape(len(train) * 8, width) * bin_weight[:, None],
                           np.sqrt(.05) * np.eye(width)])
            b = np.concatenate([y[train].ravel() * bin_weight, np.zeros(width)])
            coeff = np.linalg.lstsq(a, b, rcond=None)[0]
            held_predictions[test, model] = design[test] @ coeff
    return ((held_predictions - y[:, None]) ** 2).mean(axis=-1)


def verify(retag, directories):
    checked, main_events = [], []
    max_history, max_outcome, cutoffs = 0, 0, 0
    for tag, rows in annotations(retag).items():
        signal = score.read_sensor(tag, directories)
        primary_rows = rows_for_scorer(rows)
        primary_issues, _ = score.select(tag, primary_rows, signal)
        if not primary_issues:
            raise AssertionError(f"No issued cases to verify on {tag}")
        cutoffs += cutoff_checks(tag, rows, signal, primary_issues)
        audit = list(qualification(rows, signal, tag))
        found = [(u[1], v[1], r[1], chain, keep, strict) for _, u, v, r, chain, keep, strict in audit]
        expected = [(*slot.key, chain, keep, strict) for slot, chain, keep, strict in primary_issues]
        if expected != found:
            raise AssertionError(f"{tag}: issuance, chain, coverage or strict disagreement")
        by_key = {slot.key: slot for slot, _, _, _ in primary_issues}
        for beat, u, v, r, chain, coverage, strict in audit:
            if not coverage:
                continue
            x, y = outcomes_and_history(rows, signal, beat, u, v, r)
            key = u[1], v[1], r[1]
            event = score.event(tag, by_key[key], chain, strict, signal, primary_rows)
            max_history = max(max_history, np.max(np.abs(x - event.x)))
            max_outcome = max(max_outcome, np.max(np.abs(y - event.y)))
            checked.append(Case(tag, key, chain, float(r[0] - beat), coverage, strict, x, y))
            main_events.append(event)
        print(tag, "checked issued", len(audit), "covered", sum(row[5] for row in audit),
              "chains", len({row[4] for row in audit if row[5]}))
    for lead in (0, 1):
        errors = independent_fit(checked, lead)
        primary, _ = score.predict(main_events, np.array([row.y[lead] for row in main_events]), bool(lead))
        np.testing.assert_allclose(errors, primary, rtol=0, atol=1e-10)
        for name, panel in (("development", score.DEV), ("later", score.LATER)):
            relevant = [i for i, item in enumerate(checked) if item.tag in panel]
            independent = individual_weights([checked[i] for i in relevant]) @ errors[relevant]
            score.display(("lead" if lead else "future") + "_" + name, independent)
        print("Maximum case loss difference", np.max(np.abs(errors - primary)))
    if max_history > 1e-10 or max_outcome > 1e-10:
        raise AssertionError(f"History/profile disagreement {max_history}, {max_outcome}")
    print(f"Verified {len(checked)} covered opportunities, {cutoffs} prefix checks. "
          f"Max history difference {max_history:.3g}, max profile difference {max_outcome:.3g}.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s06", type=Path, nargs="+")
    args = parser.parse_args()
    verify(args.retag, args.s06)

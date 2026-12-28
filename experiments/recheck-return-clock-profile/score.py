"""Score frozen T-2399 movement profiles on the common forecast grid."""

import argparse
from bisect import bisect_left
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from decimal import Decimal
from hashlib import file_digest
from itertools import accumulate, pairwise
import os
from pathlib import Path

for variable in ("OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "OMP_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation

D = Decimal
BAND = D(".6")
CLOSE = D(".005")
# Date, attachment interval in seconds, SHA-256 from experiments/inputs.sha256.
INPUTS = {
    "14_106a": ("2014-04-16", 9925, 30598, "22565bea4ff573ea949fd30f37bd0ce32a242f5a995c503c2feaa39929d7460c"),
    "14_114b": ("2014-04-24", 0, 23339, "f0a42b091984a804904e307dec6a76041d9007ec9c511731f23d9bd554a1fee6"),
    "14_119a": ("2014-04-29", 697, 33363, "1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48"),
    "15_061b": ("2015-03-02", 0, 26738, "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"),
    "15_078a": ("2015-03-19", 0, 35538, "d5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c"),
    "15_085a": ("2015-03-26", 0, 34153, "4eb203ba4c8e54d6a8531677f4bcaae9f7388c2899bfa65f1e012993b87491bc"),
    "15_090a": ("2015-03-31", 0, 36851, "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371"),
    "15_097a": ("2015-04-07", 0, 23060, "10bc24d323132cfc7db2fbde61b60b9dd98e6ec460ed84d7e96b86cac378aac5"),
    "15_100b": ("2015-04-10", 0, 33917, "4d379bf111dc7341e2115b9fc4dc101b877f0358a546630e89f8c696a008467b"),
    "16_103a": ("2016-04-12", 0, 22118, "5a6a8e10032a2e332dacbd10a29df5ffca0023308f6287500fb1381a1717171d"),
}
TAG_KEYS = {tag[-4:]: tag for tag in INPUTS}
PARENT_OFF = dict(zip(list(INPUTS)[:6], (30655, 23390, 33470, 26830, 35600, 34260)))
RETAG_HASH = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
DEV = tuple(INPUTS)[:7]
LATER = tuple(INPUTS)[7:]
FORK = ("15_078a", "15_085a")
CENTERS = 1.25 + .5 * np.arange(8)
KNOTS = .5 + .5 * np.arange(11)
CLOCKS = ("zero", "history", "beat", "return", "decoy")


@dataclass(frozen=True)
class Mark:
    line: int
    rec: str
    role: int
    time: Decimal
    gaps: tuple


@dataclass(frozen=True)
class Opportunity:
    t: Decimal
    u: Mark
    v: Mark
    r: Mark | None

    @property
    def key(self):
        return self.u.line, self.v.line, self.r.line if self.r else 0

    @property
    def tick(self):
        return int(10 * self.t)

    @property
    def d(self):
        return self.r.time - self.t


@dataclass
class Event:
    tag: str
    chain: tuple
    slot: Opportunity
    strict: bool
    x: np.ndarray
    y: np.ndarray


def digest(path, expected):
    with path.open("rb") as stream:
        actual = file_digest(stream, "sha256").hexdigest()
    if actual != expected:
        raise ValueError(f"{path.name}: expected {expected}, found {actual}")
    return path


def sensor_file(tag, directories):
    name = f"sw{tag}prh10.mat"
    matches = [directory / name for directory in directories if (directory / name).is_file()]
    if len(matches) != 1:
        raise ValueError(f"{name}: expected one source, found {len(matches)}")
    return digest(matches[0], INPUTS[tag][3])


def read_marks(path):
    records = defaultdict(list)
    with digest(path, RETAG_HASH).open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            tag = TAG_KEYS.get(row["REC"][2:6])
            if tag is None:
                continue
            role = int(row["Whale"])
            wearer = role == 1 and row["Focal"] == "1.0" and row["IDN"] != "0"
            other = role > 1 and row["Focal"] == "0.0" and row["IDN"] == "0"
            if not (wearer or other):
                raise ValueError(f"Unexpected source labels in row {line}")
            gaps = tuple(D(row[f"ICI{i}"]) for i in range(1, min(int(row["nClicks"]), 41)))
            records[tag].append(Mark(line, row["REC"], role, D(row["TsTo"]), gaps))
    return {tag: sorted(records[tag], key=lambda m: (m.time, m.line)) for tag in INPUTS}


def read_sensor(tag, directories):
    keys = ("p", "head", "pitch", "roll")
    extras = ("A", "Aw", "M", "Mw") if tag == "14_114b" else ()
    fields = loadmat(sensor_file(tag, directories), squeeze_me=True, variable_names=(*keys, "fs", *extras))
    if fields["fs"] != 10 or any(fields[key].ndim != 1 for key in keys):
        raise ValueError(f"{tag}: unexpected sensor dimensions or sampling rate")
    if extras:
        def unit(vectors):
            return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)

        def frame(acc, mag):
            x = unit(acc)
            y = unit(np.cross(x, unit(mag)))
            return np.stack([x, y, np.cross(x, y)], axis=-1)

        transform = frame(fields["Aw"], fields["Mw"]) @ frame(fields["A"], fields["M"]).transpose(0, 2, 1)
        corrected = np.einsum("nij,nj->ni", transform, fields["M"] * [-1, 1, 1])
        aw = fields["Aw"]
        pitch = np.arcsin(np.clip(unit(aw)[:, 0], -1, 1))
        roll = np.arctan2(aw[:, 1], aw[:, 2])
        mx, my, mz = corrected.T
        x = mx * np.cos(pitch) - (my * np.sin(roll) + mz * np.cos(roll)) * np.sin(pitch)
        y = my * np.cos(roll) - mz * np.sin(roll)
        fields.update(head=np.arctan2(-y, x), pitch=pitch, roll=roll)
    return np.column_stack([fields[key] for key in keys])


def schedule(marks, counts):
    role_marks = defaultdict(list)
    for mark in marks:
        if mark.role != 1:
            role_marks[mark.rec, mark.role].append(mark)
    result = []
    for voice in role_marks.values():
        for next_index, (u, v) in enumerate(pairwise(voice), 2):
            counts["pairs"] += 1
            gap = v.time - u.time
            if not 2 <= gap <= 8:
                counts["gap"] += 1
                continue
            t = v.time + gap
            following = voice[next_index:next_index + 2]
            if following and following[0].time < t - BAND:
                counts["too_early"] += 1
            elif len(following) == 2 and following[1].time <= t + BAND:
                counts["multiple"] += 1
            else:
                r = following[0] if following and following[0].time <= t + BAND else None
                result.append(Opportunity(t, u, v, r))
    return sorted(result, key=lambda slot: (slot.t, slot.v.line))


def click_index(marks):
    clicks = sorted((time, mark.line) for mark in marks for time in accumulate(mark.gaps, initial=mark.time))
    return [time for time, _ in clicks], [line for _, line in clicks]


def competes(slot, clicks, radius):
    times, lines = clicks
    for mark in (slot.u, slot.v, slot.r):
        if mark is None:
            continue
        low = bisect_left(times, mark.time - radius)
        high = min(slot.t + BAND, mark.time + radius)
        for index in range(low, len(times)):
            if times[index] > high:
                break
            if lines[index] != mark.line:
                return True
    return False


def finite(sensor, low, high):
    return 0 <= low <= high < len(sensor) and np.isfinite(sensor[low:high + 1]).all()


def select(tag, marks, sensor, parent=False):
    counts = Counter()
    click_data = click_index(marks)
    candidates = schedule(marks, counts)
    issued = []
    previous = None
    chains = {}
    last_sample = len(sensor) - 600
    parent_end = min(last_sample, 10 * (PARENT_OFF.get(tag, 10 ** 9) - 30))
    for slot in candidates:
        k = slot.tick
        if competes(slot, click_data, CLOSE):
            counts["competing"] += 1
            continue
        history_end = k + 6 if parent else k - 6
        if k + 6 >= len(sensor) or not finite(sensor, k - 200, history_end):
            counts["history"] += 1
            continue
        if parent and (k + 40 >= parent_end or not finite(sensor, k - 200, k + 40)):
            counts["followup"] += 1
            continue
        if previous is not None and slot.t - previous < 2:
            counts["spacing"] += 1
            continue
        previous = slot.t
        if slot.r is None or not slot.d:
            counts["unmarked" if slot.r is None else "zero"] += 1
            continue
        sign = "early" if slot.d < 0 else "late"
        counts[f"issued_{sign}"] += 1
        rec = slot.v.rec
        if rec not in chains or slot.t - chains[rec][0] > 12:
            chains[rec] = (slot.t, (tag, slot.t, slot.v.line))
        chain = chains[rec][1]
        chains[rec] = (slot.t, chain)
        if parent:
            issued.append((slot, chain, True, False))
            continue
        _, on, off, _ = INPUTS[tag]
        attached = k - 200 >= 10 * on and k + 50 < 10 * off
        covered = attached and k + 50 < last_sample and finite(sensor, k - 200, k + 50)
        if not covered:
            reason = "attachment" if not attached else "sensor"
            counts[f"dropped_{reason}_{sign}"] += 1
        strict = (
            len(slot.r.gaps) >= 2
            and min(slot.r.gaps[:2]) > 0
            and slot.r.time + sum(slot.r.gaps[:2]) <= slot.t + BAND
            and abs(slot.d) > D(".10")
            and not competes(slot, click_data, D(".020"))
        )
        issued.append((slot, chain, covered, strict))
    return issued, counts


def centered(values):
    return values - values.mean(axis=-1, keepdims=True)


def features(slot, marks, sensor, steps, shift):
    end = 194 - shift
    depth, _, pitch, roll = sensor[end]
    angles = sensor[end - 100:end, 2]
    wave = np.arange(100) * (2 * np.pi / 50)
    cutoff = slot.t - BAND - D(shift) / 10
    previous = [mark for mark in marks if cutoff - 20 <= mark.time < cutoff]
    own = [mark.time for mark in previous if mark.role == 1]
    lag = cutoff - (own[-1] if own else cutoff - 20)
    rates = np.log1p(steps[end - 100:end].reshape(5, 20).sum(axis=1) / 2)
    return np.array([
        *rates, depth, pitch, roll, (depth - sensor[end - 20, 0]) / 2, (depth - sensor[end - 100, 0]) / 10,
        centered(angles) @ np.sin(wave), centered(angles) @ np.cos(wave), len(own), len(previous) - len(own),
        float(lag), float(slot.v.time - slot.u.time), abs(float(slot.d)),
    ])


def event(tag, slot, chain, strict, data, marks):
    window = data[slot.tick - 200:slot.tick + 51]
    rotation = Rotation.from_euler("ZYX", window[:, 1:] * [1, -1, 1])
    steps = np.degrees((rotation[:-1].inv() * rotation[1:]).magnitude())
    x = np.array([features(slot, marks, window, steps, shift) for shift in (0, 60)])
    y = np.array([centered(np.log1p(steps[start:start + 40].reshape(8, 5).sum(axis=1) * 2)) for start in (210, 150)])
    return Event(tag, chain, slot, strict, x, y)


def build(retag, directories):
    marks = read_marks(retag)
    events = []
    for tag, rows in marks.items():
        sensor = read_sensor(tag, directories)
        issued, counts = select(tag, rows, sensor)
        old, _ = select(tag, rows, sensor, parent=True)
        old_keys = {slot.key for slot, _, _, _ in old}
        issued_keys = {slot.key for slot, _, _, _ in issued}
        kept = [event(tag, slot, chain, strict, sensor, rows) for slot, chain, covered, strict in issued if covered]
        events.extend(kept)
        signs = Counter("early" if row.slot.d < 0 else "late" for row in kept)
        counts["covered_early"] = signs["early"]
        counts["covered_late"] = signs["late"]
        counts["covered_chains"] = len({row.chain for row in kept})
        counts["strict"] = sum(row.strict for row in kept)
        counts["parent"] = len(old)
        counts["parent_only"] = len(old_keys - issued_keys)
        counts["issued_only"] = len(issued_keys - old_keys)
        print(tag, " ".join(f"{key}={value}" for key, value in sorted(counts.items())))
    return events


def weights(events):
    chains = Counter(row.chain for row in events)
    per_date = Counter(key[0] for key in chains)
    return np.array([1 / (len(per_date) * per_date[row.tag] * chains[row.chain]) for row in events])


def decoy_offsets(events):
    chains_by_tag = defaultdict(lambda: defaultdict(list))
    for i, row in enumerate(events):
        chains_by_tag[row.tag][row.chain].append(i)
    shifts = np.array([float(row.slot.d) for row in events])
    decoy = shifts.copy()
    for chains in chains_by_tag.values():
        keys = sorted(chains)
        for key, next_key in zip(keys, keys[1:] + keys[:1]):
            target, source = chains[key], chains[next_key]
            for number, index in enumerate(target):
                decoy[index] = shifts[source[number * len(source) // len(target)]]
    return decoy


def make_design(x, train, event_weights, clock, shifts):
    mean = event_weights @ x[train]
    scale = np.sqrt(event_weights @ (x[train] - mean) ** 2)
    scale[scale < 1e-12] = 1
    standardized = (x - mean) / scale
    time = (CENTERS - 3) / 2
    terms = np.column_stack((time, centered(time ** 2)))
    base = (standardized[:, None, :, None] * terms[None, :, None, :]).reshape(len(x), 8, -1)
    if clock == "history":
        return base
    arguments = CENTERS - shifts[:, None]
    profile = np.maximum(1 - np.abs(arguments[:, :, None] - KNOTS) / .5, 0)
    return np.concatenate((base, profile - profile.mean(axis=1, keepdims=True)), axis=2)


def predict(events, targets, lead=False):
    tags = np.array([row.tag for row in events])
    dev = np.isin(tags, DEV)
    groups = [set(FORK)] + [{tag} for tag in DEV if tag not in FORK]
    fit_masks = [(dev & ~np.isin(tags, list(g)), np.isin(tags, list(g))) for g in groups]
    fit_masks.append((dev, ~dev))
    x = np.array([row.x[int(lead)] for row in events])
    result = np.zeros((len(events), len(CLOCKS), len(CENTERS)))
    shift = {
        "beat": np.zeros(len(events)),
        "return": np.array([float(row.slot.d) for row in events]),
        "decoy": decoy_offsets(events),
    }
    template = None
    for train, test in fit_masks:
        if not test.any():
            continue
        if not train.any():
            raise ValueError("No training events for a scored fold")
        w = weights([row for row, keep in zip(events, train) if keep])
        bin_weights = np.repeat(w / 8, 8)
        for column, clock in enumerate(CLOCKS[1:], 1):
            design = make_design(x, train, w, clock, shift.get(clock))
            a = design[train].reshape(sum(train) * 8, -1)
            weighted = a.T * bin_weights
            coeff = np.linalg.solve(weighted @ a + .05 * np.eye(a.shape[1]), weighted @ targets[train].ravel())
            result[test, column] = design[test] @ coeff
            if clock == "return" and np.array_equal(train, dev):
                nominal = np.maximum(1 - np.abs(CENTERS[:, None] - KNOTS) / .5, 0)
                template = centered(nominal @ coeff[-len(KNOTS):])
    if template is None:
        raise ValueError("No later panel for full-development fit")
    errors = np.mean((result - targets[:, None, :]) ** 2, axis=2)
    return errors, template


def losses(events, errors, tags):
    keep = [row.tag in tags for row in events]
    if not any(keep):
        raise ValueError("No events in scoring group")
    return weights([row for row, use in zip(events, keep) if use]) @ errors[keep]


def panel(events, errors):
    return np.array([losses(events, errors, tags) for tags in (DEV, LATER)])


def gains(values):
    return 100 * (1 - values[..., 3] / values[..., 2])


def display(label, values):
    print(label, " ".join(f"{clock}={value:.9f}" for clock, value in zip(CLOCKS, values)),
          f"gain={gains(values):+.6f}% return_vs_decoy={values[4] - values[3]:+.9f}")


def case_report(path, events, future, earlier):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(["tag", "rec", "u_line", "v_line", "return_line", "projected", "delta", "strict",
                         *[f"future_{name}" for name in CLOCKS], *[f"lead_{name}" for name in CLOCKS]])
        for row, f, e in zip(events, future, earlier):
            slot = row.slot
            writer.writerow([row.tag, slot.v.rec, *slot.key, slot.t, slot.d, row.strict, *f, *e])


def summarize(events, private_cases):
    future_y = np.array([row.y[0] for row in events])
    earlier_y = np.array([row.y[1] for row in events])
    future, template = predict(events, future_y)
    earlier, _ = predict(events, earlier_y, lead=True)
    for tag in INPUTS:
        display(tag, losses(events, future, (tag,)))
    for name, values in (("future", panel(events, future)), ("lead", panel(events, earlier))):
        for group, loss in zip(("development", "later"), values):
            display(f"{name}_{group}", loss)
    print("return_template", " ".join(f"{value:+.9f}" for value in template))
    for labels, label in ((("14_114b",), "no_114b"), ((), "strict")):
        subset = [row for row in events if row.tag not in labels and (label != "strict" or row.strict)]
        errors, _ = predict(subset, np.array([row.y[0] for row in subset]))
        print(label, "counts", *[sum(row.tag in tags for row in subset) for tags in (DEV, LATER)])
        for group, loss in zip(("development", "later"), panel(subset, errors)):
            display(f"{label}_{group}", loss)
    groups = [FORK] + [(tag,) for tag in DEV if tag not in FORK]
    for omit in groups:
        kept = [row for row in events if row.tag not in omit]
        errors, _ = predict(kept, np.array([row.y[0] for row in kept]))
        print("omit", "/".join(omit), "development/later gains", *[f"{gain:+.6f}%" for gain in gains(panel(kept, errors))])
    for omit in LATER:
        score = losses(events, future, set(LATER) - {omit})
        print("omit", omit, f"later gain {gains(score):+.6f}%")
    shifts = np.array([float(row.slot.d) for row in events])[:, None]
    for plant, offset in (("beat_plant", 0), ("return_plant", shifts)):
        targets = centered(-.35 * np.exp(-.5 * ((CENTERS - offset - 3) / .6) ** 2))
        if targets.ndim == 1:
            targets = np.broadcast_to(targets, future_y.shape)
        errors, _ = predict(events, targets)
        for group, loss in zip(("development", "later"), panel(events, errors)):
            display(f"{plant}_{group}", loss)
    if private_cases:
        case_report(private_cases, events, future, earlier)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("retag", type=Path)
    parser.add_argument("s06", type=Path, nargs="+")
    parser.add_argument("--cases", type=Path, help="Write event details to a private CSV outside the public tree")
    args = parser.parse_args()
    events = build(args.retag, args.s06)
    summarize(events, args.cases)


if __name__ == "__main__":
    main()

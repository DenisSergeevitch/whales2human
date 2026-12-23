"""Rebuild the frozen primary forecasts from pinned inputs and check the scored CSVs."""
import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import defaultdict
from decimal import Decimal
from hashlib import file_digest
from itertools import accumulate, combinations
from pathlib import Path
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

DEV = "106a 114b 119b 061b 078a 085a 090b".split()
LATER = "097a 100b 103a 115b 134a".split()
RELEASE = dict(zip(DEV, (30655, 23390, 31620, 26830, 35600, 34260, 32485)))
RETAG = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


def verified(path, pin):
    with path.open("rb") as source:
        if file_digest(source, "sha256").hexdigest() != pin:
            raise ValueError(f"Checksum mismatch for {path.name}")
    return path


class Opening(NamedTuple):
    time: Decimal
    line: int
    rec: str
    own: bool
    gaps: tuple


def read_annotations(root):
    dates = {tag[:3] for tag in DEV + LATER}
    per_tag, wearer_ids, credits = (defaultdict(list), defaultdict(set), defaultdict(list))
    with verified(root / "retag.csv", RETAG).open(encoding="utf-8-sig", newline="") as source:
        for line, row in enumerate(csv.DictReader(source), 2):
            tag = row["Tag"][2:]
            if tag[:3] not in dates:
                continue
            own = Decimal(row["Focal"]) == 1
            if Decimal(row["Focal"]) not in (0, 1) or own != (int(row["Whale"]) == 1) or int(row["Whale"]) < 1:
                raise ValueError(f"Unexpected role at line {line}")
            gaps = tuple(Decimal(row[f"ICI{i}"] or "0") for i in range(1, 41))
            event = Opening(Decimal(row["TsTo"]), line, row["REC"], own, gaps)
            per_tag[tag].append(event)
            if own:
                wearer_ids[tag].add(row["IDN"])
                credits[tag[:3], int(row["nClicks"])].append((tag, event))
    disputed = set()
    for (_, clicks), events in credits.items():
        for (tag, left), (other_tag, right) in combinations(events, 2):
            if tag != other_tag and all(abs(a - b) <= Decimal(".002") for a, b in
                                        zip(left.gaps[:clicks - 1], right.gaps)):
                disputed.update((left.line, right.line))
    return per_tag, wearer_ids, disputed


def reconstruct(root, tag, events, disputed):
    pins = Path(__file__).resolve().parents[1] / "translator" / "sensors.sha256"
    (pin, name), = (line.split() for line in pins.read_text().splitlines() if f"_{tag}prh" in line)
    fields = ("p", "head", "pitch", "roll")
    mat = loadmat(verified(root / name, pin), squeeze_me=True, variable_names=(*fields, "fs"))
    rate = Decimal(str(mat["fs"]))
    samples = np.column_stack([mat[field] for field in fields])
    if tag in RELEASE:
        samples = samples[:int((RELEASE[tag] - 30) * rate)]
    events = sorted(events)
    marks = sorted((time, event.line) for event in events for time in
                   accumulate((gap for gap in event.gaps if gap > 0), initial=event.time))
    mark_times = [time for time, _ in marks]

    def span(event):
        first, second = event.gaps[:2]
        start = bisect_left(mark_times, event.time - Decimal(".1"))
        end = bisect_right(mark_times, event.time + 1)
        if min(first, second) >= Decimal(".015") and first + second <= 1:
            if all(line == event.line for _, line in marks[start:end]):
                return np.log(float(first + second))

    def excursion(values):
        return np.log1p(10 * np.ptp(values))

    latest, used = defaultdict(list), set()
    starts = {own: [event.time for event in events if event.own == own] for own in (True, False)}
    ready = Decimal("-Infinity")
    for event in events:
        time, line, rec, own, _ = event
        if own:
            latest[rec].append(event)
            continue
        earlier = latest[rec]
        index = bisect_left(earlier, time, key=lambda onset: onset.time) - 1
        if index < 0 or time < ready or time < 13:
            continue
        ref = earlier[index]
        age = time - ref.time
        if ref.line in used or not 1 <= age <= 30:
            continue
        log_a, log_b = span(event), span(ref)
        if log_a is None or log_b is None:
            continue
        ticks = [int((time + offset) * rate) for offset in range(-13, 6)]
        if ticks[14] >= len(samples) or not np.isfinite(samples[ticks[0]:ticks[14] + 1]).all():
            continue
        used.add(ref.line)
        ready = time + 4
        if ref.line in disputed or ticks[-1] >= len(samples) or not np.isfinite(samples[ticks[14]:ticks[-1] + 1]).all():
            continue
        depth, _, pitch, roll = samples[ticks].T
        k = np.sin(roll) * np.cos(pitch)
        q = 14
        repeat = excursion(k[q - 4:q + 1])
        history = [depth[q], pitch[q], k[q]]
        history.extend(values[q] - values[q - lag] for values in (depth, pitch) for lag in (2, 8))
        history.extend(np.diff(k[q - 8:q + 1]))
        history.extend((excursion(k[q - 8:q - 3]), repeat))
        for times in starts.values():
            left, right = bisect_left(times, time - 10), bisect_left(times, time)
            history.extend((right - left, float(time - times[right - 1]) if right > left else 10))
        history.extend((float(age), log_b))
        yield (tag, line, ref.line), (excursion(k[q:]), repeat, history + [log_a, abs(log_a - log_b)])


def forecast(x, y, test):
    active = np.ptp(x, axis=0) > 0
    center, scale = x[:, active].mean(axis=0), x[:, active].std(axis=0)
    design = np.column_stack((np.ones(len(x)), (x[:, active] - center) / scale))
    penalty = np.column_stack((np.zeros(active.sum()), np.sqrt(10) * np.eye(active.sum())))
    coefficients = np.linalg.lstsq(np.vstack((design, penalty)), np.r_[y, np.zeros(active.sum())], rcond=None)[0]
    return coefficients[0] + ((test[:, active] - center) / scale) @ coefficients[1:]


def check_panel(panel, path, all_cases, wearers, minimum):
    expected = {}
    support = []
    by_date = []
    for tag in panel:
        cases = {key: case for key, case in all_cases.items() if key[0] == tag}
        if not cases:
            continue
        dev = [case for key, case in all_cases.items()
               if key[0] in DEV and key[0] != tag and not wearers[key[0]] & wearers[tag]]
        y, _, x = zip(*dev)
        observed, repeat, test = zip(*cases.values())
        x, test = np.asarray(x), np.asarray(test)
        predictions = [forecast(x[:, :width], y, test[:, :width]) for width in (-2, -1, x.shape[1])]
        losses = (np.asarray(predictions) - observed)**2
        by_date.append(losses.mean(axis=1))
        expected.update(zip(cases, zip(observed, *predictions, repeat, losses[1]-losses[2], test[:, -1])))
        if len(cases) >= 5 and np.ptp(test[:, -1]) > 0:
            support.append(tag)
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            key = row["tag"], int(row["row"]), int(row["ref"])
            if key not in expected:
                raise ValueError(f"Unexpected or duplicate pair {key} in {path.name}")
            actual = [float(row[field]) for field in ("observed", "history", "both", "mismatch", "repeat", "gain", "M")]
            np.testing.assert_allclose(actual, expected.pop(key), rtol=1e-9, atol=1e-10, err_msg=str(key))
    if expected:
        raise ValueError(f"{path.name} missing {len(expected)} pairs including {next(iter(expected))}")
    print(f"{path.name}: pairs, observations and predictions agree. Qualifying dates {len(support)},",
          f"need {minimum}.", *support)
    print("equal-date H C C+M", np.mean(by_date, axis=0))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("development", type=Path)
    parser.add_argument("later", type=Path)
    args = parser.parse_args()
    annotations, wearers, disputed = read_annotations(args.data)
    cases = dict(item for tag in DEV + LATER for item in reconstruct(args.data, tag, annotations[tag], disputed))
    check_panel(DEV, args.development, cases, wearers, 4)
    check_panel(LATER, args.later, cases, wearers, 3)

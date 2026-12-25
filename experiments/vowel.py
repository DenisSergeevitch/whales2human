"""T-56. Forecast the next focal coda's spectral category from another voice."""

import argparse
import csv
import hashlib
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from functools import cache
from itertools import accumulate, product
from pathlib import Path
from runpy import run_path

import numpy as np
from scipy.io import loadmat


DEVELOPMENT = ("sw106a", "sw114b", "sw119a", "sw061b", "sw078a", "sw085a", "sw090a")
TRANSFER = "sw103a"
# S01 tag days mapped to dates, plus the one additional Assayag deployment.
DATES = {"106": "2014-04-16", "114": "2014-04-24", "119": "2014-04-29",
         "061": "2015-03-02", "078": "2015-03-19", "085": "2015-03-26",
         "090": "2015-03-31", "103": "2016-04-12"}
RELEASE = {"sw106a": 30655, "sw114b": 23390, "sw119a": 33470,
           "sw061b": 26830, "sw078a": 35600, "sw085a": 34260}
SECOND = 10**9
MILLISECOND = 10**6


@cache
def input_hashes():
    """Select the launch inputs and verify the four extra T-56 checksums."""
    study_manifest = run_path(str(Path(__file__).with_name("check_inputs.py")))["study_manifest"]
    return study_manifest("vowel.sha256")


def verified(root, relative):
    hashes = input_hashes()
    path = root / relative
    with path.open("rb") as stream:
        if hashlib.file_digest(stream, "sha256").hexdigest() != hashes[relative]:
            raise ValueError(f"Unexpected source version for {relative}")
    return path


def table(root, name, key):
    """Join by unique coda identifier, never by row order or onset alone."""
    path = verified(root, f"vowel/{name}.csv")
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            if row[key] in records:
                raise ValueError(f"Repeated {key} in {name}")
            records[row[key]] = row
    return records


def ticks(seconds):
    return round(Decimal(seconds) * SECOND)


@dataclass(frozen=True)
class Call:
    number: str
    recording: str
    focal: bool
    start: int
    duration: int
    gaps: tuple
    label: str
    automated: str

    @property
    def end(self):
        return self.start + self.duration


def read_calls(root, tags, automated_only):
    timings = table(root, "dswp-2014-2016-retagged-maor-2025", "codaNUM2018")
    manual = table(root, "codamd", "codanum")
    automated = table(root, "codasp", "codanum")
    calls = defaultdict(list)
    discrepancies = set()
    wearers = defaultdict(set)
    days = {selected[:5] for selected in tags}
    for number, row in timings.items():
        tag = row["Tag"]
        if tag[:5] not in days:
            continue
        focal = row["Focal"] == "1.0"
        role = int(row["Whale"])
        if row["Focal"] not in ("0.0", "1.0") or role < 1 or focal != (role == 1):
            raise ValueError(f"Conflicting roles at {number}")
        duration = ticks(row["Duration"])
        hand = machine = ""
        if number in manual:
            label = manual[number]
            if (not focal or label["focal"] != "True" or automated[number]["focal"] != "True"
                    or abs(ticks(label["Duration"]) - duration) > MILLISECOND):
                raise ValueError(f"Disputed join at {number}")
            hand, machine = label["handv"], automated[number]["autovbycoda"]
            if tag in tags:
                if label["whale"]:
                    wearers[tag].add(label["whale"])
                if len(automated[number]["autovpkcodastr"]) != int(row["nClicks"]):
                    discrepancies.add(number)
        # Only 40 intervals are supplied. Preserve internal zeros for mark screening.
        gaps = tuple(ticks(row[f"ICI{index}"]) for index in range(1, min(int(row["nClicks"]), 41)))
        calls[tag].append(Call(number, row["REC"], focal, ticks(row["TsTo"]), duration,
                               gaps, machine if automated_only else hand, machine))
    for group in calls.values():
        group.sort(key=lambda call: call.start)
    return calls, discrepancies, wearers


def disputed(calls, tag):
    """Screen both focal endpoints for near-identical focal credits on another tag."""
    peers = [call.gaps for other, group in calls.items() if tag[:5] == other[:5] and tag != other
             for call in group if call.focal]
    return {call.number for call in calls[tag] if call.focal and len(call.gaps) >= 3
            and any(len(call.gaps) == len(peer) and
                    all(abs(left - right) <= 2 * MILLISECOND for left, right in zip(call.gaps, peer))
                    for peer in peers)}


def movement(root, tag):
    year = DATES[tag[2:5]][2:4]
    path = verified(root, f"S06/sw{year}_{tag[2:]}prh10.mat")
    data = loadmat(path, squeeze_me=True, variable_names=["p", "pitch", "fs"])
    if data["fs"] != 10 or data["p"].shape != data["pitch"].shape or data["p"].ndim != 1:
        raise ValueError(f"Invalid 10 Hz fields for {tag}")
    stop = 10 * (RELEASE[tag] - 30) if tag in RELEASE else len(data["p"])
    return np.column_stack((data["p"][:stop], data["pitch"][:stop]))


@dataclass(frozen=True)
class Forecast:
    tag: str
    prior: Call
    cue: Call
    target: Call | None
    features: tuple

    @property
    def long(self):
        return self.cue.gaps[0] >= 200 * MILLISECOND


def select(calls, tag, sensors, unscored=None):
    group = calls[tag]
    conflicts = disputed(calls, tag)
    focal = [call for call in group if call.focal]
    starts = [call.start for call in focal]
    others = [call.start for call in group if not call.focal]
    marks = sorted((time, call.number) for call in group
                   for time in accumulate(call.gaps, initial=call.start))
    taken = set()
    counts = Counter()
    for cue in group:
        if cue.focal:
            continue
        cutoff = cue.start + 320 * MILLISECOND
        if not cue.gaps or not 15 * MILLISECOND <= cue.gaps[0] <= 320 * MILLISECOND:
            counts["gap"] += 1
            continue
        second = cue.start + cue.gaps[0]
        left = bisect_left(marks, (cue.start - 5 * MILLISECOND,))
        right = bisect_left(marks, (cutoff + 1,))
        if any(number != cue.number and min(abs(time - cue.start), abs(time - second)) <= 5 * MILLISECOND
               for time, number in marks[left:right]):
            counts["collision"] += 1
            continue
        position = bisect_left(starts, cue.start)
        if position < len(starts) and starts[position] <= cutoff:
            counts["started"] += 1
            continue
        if not position:
            counts["history"] += 1
            continue
        prior = focal[position - 1]
        age = cue.start - prior.start
        if (prior.recording != cue.recording or age > 20 * SECOND or prior.end > cue.start
                or not prior.gaps):
            counts["history"] += 1
            continue
        if prior.label not in ("a", "i"):
            counts["unlabelled_prior"] += 1
            continue
        if prior.number in conflicts:
            counts["disputed_prior"] += 1
            continue
        if prior.number in taken:
            counts["repeat"] += 1
            continue
        # Lock this opportunity even when its later outcome is missing.
        taken.add(prior.number)
        end = cue.start * 10 // SECOND - 10
        if end < 100 or cutoff * 10 // SECOND >= len(sensors):
            counts["coverage"] += 1
            continue
        posture = sensors[end-100:end].reshape(2, 50, 2).mean(axis=1).ravel()
        if not np.isfinite(posture).all():
            counts["coverage"] += 1
            continue
        activity = [bisect_left(times, cue.start) - bisect_left(times, cue.start - 20 * SECOND)
                    for times in (starts, others)]
        features = (prior.label == "i", prior.duration / SECOND, prior.gaps[0] / SECOND,
                    age / SECOND, *activity, *posture)
        if (position == len(focal) or focal[position].recording != cue.recording
                or focal[position].start > cutoff + 10 * SECOND):
            counts["followup"] += 1
        elif focal[position].number in conflicts:
            counts["disputed_target"] += 1
        elif focal[position].label not in ("a", "i"):
            counts["unlabelled"] += 1
        else:
            counts["scored"] += 1
            yield Forecast(tag, prior, cue, focal[position], features)
            continue
        if unscored is not None:
            unscored.append(Forecast(tag, prior, cue, None, features))
    labels = Counter(call.label for call in focal)
    print(tag, len(group), len(marks), len(focal), len(others), dict(labels), dict(counts))


def predict(training, testing, include_gap):
    """Leave the intercept unpenalized. Fit scaling and slopes on training only."""
    def design(rows):
        return np.array([row.features + ((row.long,) if include_gap else ()) for row in rows])

    features = design(training)
    outcomes = np.array([row.target.label == "i" for row in training], dtype=float)
    center = features.mean(axis=0)
    scale = features.std(axis=0)
    varying = np.ptp(features, axis=0) > 0
    standardized = (features - center)[:, varying] / scale[varying]
    slopes = np.linalg.solve(standardized.T @ standardized + 10 * np.eye(varying.sum()),
                             standardized.T @ (outcomes - outcomes.mean()))
    held = (design(testing) - center)[:, varying] / scale[varying]
    estimates = np.clip(outcomes.mean() + held @ slopes, 0, 1)
    long_effect = slopes[-1] / scale[-1] if include_gap and varying[-1] else 0
    return estimates, long_effect


def score(training, testing):
    baseline, _ = predict(training, testing, False)
    augmented, effect = predict(training, testing, True)
    truth = np.array([row.target.label == "i" for row in testing])
    losses = (truth[:, None] - np.column_stack((baseline, augmented))) ** 2
    return losses, baseline, augmented, effect


def persistence(sample):
    """Average all cyclic shifts exactly. Every target visits each position once."""
    if not sample:
        return
    repeats = sum(row.prior.label == row.target.label for row in sample)
    print("Prior label repeated", repeats, "of", len(sample))
    for period in ("date", "block"):
        groups = defaultdict(list)
        for row in sample:
            block = row.cue.start // (300 * SECOND) if period == "block" else 0
            groups[row.tag, block].append(row)
        expected = 0
        movable = 0
        for group in groups.values():
            totals = Counter(row.target.label for row in group)
            expected += sum(totals[row.prior.label] for row in group) / len(group)
            if len(totals) > 1:
                movable += len(group)
        print(period, "expected repeats", f"{expected:.3f}", "movable", movable)


def compare(sample, tags, report=False, events=False, wearers=None):
    """Give each date with evaluable targets the same weight."""
    gains = []
    errors = defaultdict(list)
    counts = Counter()
    for tag in tags:
        testing = [row for row in sample if row.tag == tag]
        training = [row for row in sample if row.tag != tag
                    and (wearers is None or wearers[tag].isdisjoint(wearers[row.tag]))]
        if not testing:
            if report:
                print(tag, "no scored forecast")
            continue
        losses, baseline, augmented, effect = score(training, testing)
        long = np.array([row.long for row in testing])
        outcomes = np.array([row.target.label == "i" for row in testing])
        means = losses.mean(axis=0)
        gains.append(means[0] - means[1])
        if not report:
            continue
        print(tag, len(testing), long.sum(), outcomes[long].sum(), outcomes[~long].sum(),
              f"{means[0]:.6f} {means[1]:.6f} {gains[-1]:+.6f} {effect:+.6f}")
        delay = np.array([row.target.start - row.cue.start - 320 * MILLISECOND
                          for row in testing])
        automatic = np.array([row.target.automated for row in testing])
        auto_errors = ((automatic == "i")[:, None] - np.column_stack((baseline, augmented))) ** 2
        checks = {
            "all": (np.ones(len(testing), dtype=bool), losses),
            "delay>=250ms": (delay >= 250 * MILLISECOND, losses),
            "automated": (np.isin(automatic, ["a", "i"]), auto_errors),
            "after_A": (np.array([row.target.start > row.cue.end for row in testing]), losses),
        }
        for label, (mask, values) in checks.items():
            counts[label] += mask.sum()
            if mask.any():
                errors[label].append(values[mask].mean(axis=0))
        for index, row in enumerate(testing):
            if (row.prior.label != row.target.label or (baseline[index] >= .5) != outcomes[index]
                    or (augmented[index] >= .5) != outcomes[index]):
                print("miss", row.cue.number, row.target.number, row.prior.label,
                      row.target.label, f"{baseline[index]:.6f} {augmented[index]:.6f}")
            if events:
                print("event", tag, row.prior.number, row.cue.number, row.target.number,
                      int(row.long), row.prior.label, row.target.label, row.target.automated,
                      f"{delay[index] / MILLISECOND:.4f}", int(row.target.start <= row.cue.end),
                      f"{baseline[index]:.9f} {augmented[index]:.9f}",
                      f"{losses[index, 0] - losses[index, 1]:+.9f}")
    if report:
        for label, values in errors.items():
            first, second = np.mean(values, axis=0)
            print(label, counts[label], len(values), f"{first:.6f} {second:.6f} {first-second:+.6f}")
    return np.array(gains)


def controls(sample, observed):
    flipped = np.array(list(product((-1, 1), repeat=len(observed)))) @ observed
    print("Date sign flips at least as favorable:", sum(flipped >= observed.sum() - 1e-12),
          "of", len(flipped))
    for omitted in DEVELOPMENT:
        reduced = [row for row in sample if row.tag != omitted]
        print("Refit without", omitted, f"{compare(reduced, DEVELOPMENT).mean():+.6f}")

    blocks = defaultdict(list)
    for index, row in enumerate(sample):
        blocks[row.tag, row.cue.start // (300 * SECOND)].append(index)
    generator = np.random.default_rng(20261220)
    movable = [indices for indices in blocks.values()
               if len({sample[index].long for index in indices}) > 1]
    draws = []
    for _ in range(999):
        shifted = sample.copy()
        for indices in movable:
            offset = generator.integers(len(indices))
            for position, index in enumerate(indices):
                donor = indices[(position - offset) % len(indices)]
                shifted[index] = replace(sample[index], cue=sample[donor].cue)
        draws.append(compare(shifted, DEVELOPMENT).mean())
    tail = (1 + sum(value >= observed.mean() - 1e-12 for value in draws)) / (1 + len(draws))
    print("Movable forecasts", sum(map(len, movable)), "blocks", len(movable))
    print(f"Rotations mean {np.mean(draws):+.6f} SD {np.std(draws):.6f} upper tail {tail:.3f}")


def main(root, events, transfer, automated_only):
    tags = DEVELOPMENT + ((TRANSFER,) if transfer else ())
    calls, discrepancies, wearers = read_calls(root, tags, automated_only)
    print("Automated-only sensitivity" if automated_only else "Manual labels")
    print("tag calls available_marks focal other focal_labels exclusions_and_scored")
    sample = [row for tag in DEVELOPMENT for row in select(calls, tag, movement(root, tag))]
    print("tag scored long i_long i_short baseline augmented gain long_coefficient")
    if events:
        print("event tag prior cue target long prior_label outcome automated delay_ms overlap baseline augmented gain")
    observed = compare(sample, DEVELOPMENT, report=True, events=events)
    persistence(sample)
    if not automated_only:
        controls(sample, observed)
    # Post-score diagnostics leave the primary folds and transfer model intact.
    consistent = [row for row in sample if row.prior.number not in discrepancies
                  and row.target.number not in discrepancies]
    print("Click count discrepancies", sorted(discrepancies))
    print("Count-consistent cases", len(consistent), "gain",
          f"{compare(consistent, DEVELOPMENT).mean():+.6f}")
    print("Holding shared wearers out together, gain",
          f"{compare(sample, DEVELOPMENT, wearers=wearers).mean():+.6f}")
    if transfer:
        print("Reserved transfer")
        unscored = []
        reserved = list(select(calls, TRANSFER, movement(root, TRANSFER), unscored))
        compare(sample + reserved, (TRANSFER,), report=True, events=True)
        persistence(reserved)
        if unscored:
            baseline, _ = predict(sample, unscored, False)
            augmented, _ = predict(sample, unscored, True)
            for row, first, second in zip(unscored, baseline, augmented):
                print("Unscored prior and cue", row.prior.number, row.cue.number,
                      f"long={int(row.long)} P(i) {first:.6f} {second:.6f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path, help="Parent of vowel and S06 directories")
    parser.add_argument("--events", action="store_true", help="Show individual development forecasts")
    parser.add_argument("--transfer", action="store_true", help="Also score the reserved April 2016 date")
    parser.add_argument("--automated", action="store_true",
                        help="Run the separate automated-only measurement check")
    arguments = parser.parse_args()
    main(arguments.root, arguments.events, arguments.transfer, arguments.automated)

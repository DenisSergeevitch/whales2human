"""T-1520. Forecast the temporal spread of acceleration changes on a tag."""

import argparse
import csv
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal
from itertools import pairwise
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import rhythm_disruption as rhythm

# Disputed S01 lines and the 090b copies from the three-gap screen.
# Keep their marks as potential conflicts. Only 090a supplies forecasts.
DISPUTED = {2100, 2152, 2386, 2437}


def assignments(root):
    """Index S19A prefixes separately from S01. Both describe the same recordings."""
    path = rhythm.acc.verified(root, "S19A/dswp-2014-2016-retagged-maor-2025.csv")
    labels = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for number, row in enumerate(csv.DictReader(stream), 2):
            if row["Tag"] in rhythm.acc.DEPLOYMENTS and int(row["nClicks"]) >= 5:
                prefix = tuple(Decimal(row[key]) for key in ("TsTo", "ICI1", "ICI2", "ICI3", "ICI4"))
                labels[row["Tag"]].append((number, prefix, int(row["Whale"]), row["Focal"]))
    return labels


def credit(call, labels):
    if call["row"] in DISPUTED:
        return None
    opening = call["clicks"][:5]
    prefix = (opening[0], *(right - left for left, right in pairwise(opening)))
    tolerance = Decimal(".001")
    matches = [(number, role, focal) for number, candidate, role, focal in labels
               if all(abs(left - right) <= tolerance for left, right in zip(prefix, candidate))]
    if len(matches) == 1:
        number, role, focal = matches[0]
        if role == call["role"] and role > 1 and focal == "0.0":
            return number
    return None


def check_prefix(calls, current, previous):
    """Delete all S01 marks after issue and reselect both openings."""
    cutoff = current["clicks"][4]
    truncated = [dict(call, clicks=call["clicks"][:bisect_right(call["clicks"], cutoff)])
                 for call in calls if call["clicks"][0] <= cutoff]
    kept = rhythm.openings(truncated, Counter())
    position = next(index for index, call in enumerate(kept) if call["row"] == current["row"])
    earlier = rhythm.previous(kept, position, False)
    for original, replayed in ((previous, earlier), (current, kept[position])):
        if (replayed is None or original["row"] != replayed["row"]
                or original["clicks"][:5] != replayed["clicks"][:5]):
            raise ValueError(f"Opening changed at S01 line {current['row']}")


def movement(root, tag):
    date, release = rhythm.acc.DEPLOYMENTS[tag]
    path = rhythm.acc.verified(root, f"S06/sw{date[2:4]}_{tag[2:]}prh10.mat")
    data = loadmat(path, variable_names=["A", "p", "pitch", "fs"], squeeze_me=True)
    stop = None if release is None else (release - 30) * 10
    acceleration = data["A"][:stop].astype(float)
    depth, pitch = data["p"][:stop], data["pitch"][:stop]
    if data["fs"] != 10 or acceleration.shape != (len(depth), 3) or pitch.shape != depth.shape:
        raise ValueError(f"Unexpected sensor layout for {tag}")
    steps = np.linalg.norm(np.diff(acceleration, axis=0), axis=1)
    return steps, np.linalg.norm(acceleration, axis=1), np.column_stack((depth, pitch))


def spread(steps):
    """A step at index i uses readings i and i+1. Ten bins need 101 readings."""
    if len(steps) != 100 or not np.isfinite(steps).all():
        return None
    totals = steps.reshape(10, 10).sum(axis=1)
    total = totals.sum()
    if total > 0:
        return total**2 / (totals @ totals), log(total)
    return None


def measure(sensors, first, fifth):
    steps, magnitude, posture = sensors
    if first < 210 or fifth >= len(magnitude):
        return None, None
    early = spread(steps[first-210:first-110])
    recent = spread(steps[first-110:first-10])
    activity = [rhythm.logsd(magnitude[start:end]) for start, end in (
        (first-210, first-110), (first-110, first-10), (first-10, fifth))]
    depth_pitch = posture[first-110:first-10].reshape(2, 50, 2).mean(axis=1).ravel()
    if not early or not recent or None in activity or not np.isfinite(depth_pitch).all():
        return None, None
    history = [*recent, *early, *activity, *depth_pitch]
    outcome = spread(steps[fifth+10:fifth+110])
    return history, None if outcome is None else outcome[0]


@dataclass
class Forecast:
    tag: str
    row: int
    previous: int
    s19: int
    prior_s19: int
    recording: str
    fifth: Decimal
    prior_pattern: tuple
    switch: bool
    change: int
    before_last_depth: bool
    windows: dict


def build(root, check):
    labels = assignments(root)
    events = []
    for tag, calls in rhythm.read(root).items():
        counts = Counter(rows=len(calls), clicks=sum(len(call["clicks"]) for call in calls),
                         wearer=sum(call["role"] == 1 for call in calls))
        kept = rhythm.openings(calls, counts)
        credits = {call["row"]: credit(call, labels[tag]) for call in kept}
        counts["short"] = len(calls) - counts["wearer"] - counts["non-wearer five-click"]
        starts = [sorted(call["clicks"][0] for call in calls
                         if call["row"] not in DISPUTED and (call["role"] == 1) == wearer)
                  for wearer in (True, False)]
        sensors = movement(root, tag)
        last_depth = np.flatnonzero(sensors[2][:, 0] > 5)[-1]
        for index, current in enumerate(kept):
            prior = rhythm.previous(kept, index, False)
            if prior is None:
                counts["no previous"] += 1
                continue
            earlier, now = credits[prior["row"]], credits[current["row"]]
            if not now or not earlier:
                counts["unconfirmed pair"] += 1
                continue
            if check:
                check_prefix(calls, current, prior)
                counts["prefix replay"] += 1
            onset, issue = current["clicks"][0], current["clicks"][4]
            first, fifth = int(10 * onset), int(10 * issue)
            pattern = rhythm.contour(prior["clicks"])
            change = int(rhythm.disruption(rhythm.contour(current["clicks"]), pattern))
            switch = current["role"] != prior["role"]
            context = [bisect_left(times, onset-1) - bisect_left(times, onset-21) for times in starts]
            context.extend([*pattern, log(issue-onset), log(prior["clicks"][4]-prior["clicks"][0]),
                            log(onset-prior["clicks"][4]), switch])
            windows = {}
            for window, shift in ((0, 0), (-5, -5), (5, 5), ("before", first-fifth-120)):
                history, target = measure(sensors, first+shift, fifth+shift)
                if target is None:
                    if shift == 0:
                        reason = "history" if history is None else "follow-up"
                        counts[f"missing {reason} change={change}"] += 1
                    continue
                windows[window] = (history + context, target)
            if 0 in windows:
                counts[f"scored change={change}"] += 1
                events.append(Forecast(tag, current["row"], prior["row"], now, earlier,
                                       current["rec"], issue, pattern, switch, change,
                                       fifth+110 < last_depth, windows))
        print(tag, dict(counts))
    return events


class Comparison:
    """Fit once per held-out group and weight the seven dates equally at scoring."""

    def __init__(self, events, window=0, inject=False):
        self.features = np.array([event.windows[window][0] for event in events])
        self.observed = np.array([event.windows[window][1] for event in events])
        self.changes = np.array([event.change for event in events])
        self.folds = np.array([rhythm.FOLD.get(event.tag, event.tag) for event in events])
        self.dates = np.array([rhythm.acc.DEPLOYMENTS[event.tag][0] for event in events])
        if inject:
            self.observed = np.maximum(1, self.observed - .5 * self.changes)
        self.history, _ = rhythm.fit(self.features, self.observed, self.folds)
        self.augmented, self.slopes = self.predict(self.changes)
        self.baseline = self.error(self.history)
        self.gain = self.baseline - self.error(self.augmented)
        self.better = abs(self.observed-self.augmented) < abs(self.observed-self.history)

    def predict(self, changes):
        return rhythm.fit(np.column_stack((self.features, changes)), self.observed, self.folds)

    def error(self, predictions):
        return rhythm.date_mse(self.dates, self.observed, predictions)

    def report(self, label):
        print(f"{label} n={len(self.dates)} better={self.better.sum()} "
              f"H={self.baseline:.8f} H+change={self.error(self.augmented):.8f} "
              f"gain={self.gain:+.8f} ({self.gain/self.baseline:+.4%})")

    def by_date(self):
        supported = 0
        print("date n changed helped history augmented gain")
        for date in sorted(set(self.dates)):
            here = self.dates == date
            changed = np.count_nonzero(self.changes[here])
            supported += int(changed >= 10 and here.sum() - changed >= 3)
            baseline, augmented = (np.mean((self.observed[here]-model[here])**2)
                                   for model in (self.history, self.augmented))
            print(date, here.sum(), changed, self.better[here].sum(),
                  f"{baseline:.7f} {augmented:.7f} {baseline-augmented:+.7f}")
        print("Dates with support", supported, "slopes",
              " ".join(f"{fold}={value:+.6f}" for fold, value in self.slopes.items()))
        print("Repeat last spread", self.error(self.features[:, 0]))
        return supported

    def rotations(self, events):
        # With previous pattern fixed, rotating changes is identical to
        # rotating current contours and recounting their differences.
        groups = defaultdict(list)
        for index, event in enumerate(events):
            groups[event.recording, event.prior_pattern, event.switch].append(index)
        blocks = [indices for _, indices in sorted(groups.items())]
        movable = sum(len(indices) for indices in blocks if np.ptp(self.changes[indices]))
        generator = np.random.default_rng(0)
        null = []
        for _ in range(999):
            shifted = self.changes.copy()
            for indices in blocks:
                offset = generator.integers(len(indices))
                shifted[indices] = self.changes[indices[-offset:] + indices[:-offset]]
            predictions, _ = self.predict(shifted)
            null.append(self.baseline - self.error(predictions))
        tail = (1 + sum(gain >= self.gain for gain in null)) / 1000
        print("Rotations, strata, movable, mean gain, tail", len(blocks), movable, np.mean(null), tail)
        return tail

    def save(self, events, path, earlier_gains):
        with path.open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow("date row previous s19 prior_s19 change observed history augmented "
                            "history_loss augmented_loss earlier_gain recording issue slope".split())
            for index, event in enumerate(events):
                observed = self.observed[index]
                history, augmented = self.history[index], self.augmented[index]
                writer.writerow([self.dates[index], event.row, event.previous, event.s19,
                                 event.prior_s19, event.change, observed, history, augmented,
                                 (observed-history)**2, (observed-augmented)**2,
                                 earlier_gains.get(event.row), event.recording, event.fifth,
                                 self.slopes[self.folds[index]]])


def challenges(events, primary, path):
    deletions = []
    for fold in sorted(set(primary.folds)):
        remaining = [event for event, group in zip(events, primary.folds) if group != fold]
        refit = Comparison(remaining)
        refit.report("omit " + fold)
        deletions.append(refit.gain)
    print("Delete-fold jackknife SE", np.std(deletions) * np.sqrt(len(deletions)-1))

    common = [event for event in events if "before" in event.windows]
    forward, earlier = Comparison(common), Comparison(common, "before")
    forward.report("forward on common cases")
    earlier.report("before onset")
    earlier_gain = (earlier.observed-earlier.history)**2 - (earlier.observed-earlier.augmented)**2
    primary.save(events, path, {event.row: gain for event, gain in zip(common, earlier_gain)})
    spaced = []
    for event in events:
        if not spaced or event.tag != spaced[-1].tag or event.fifth - spaced[-1].fifth >= 11:
            spaced.append(event)
    Comparison(spaced).report("nonoverlapping")
    Comparison([event for event in events if not event.switch]).report("same role")
    Comparison([event for event in events if event.before_last_depth]).report("attachment screen")
    for shift in (-5, 5):
        eligible = [shift in event.windows for event in events]
        shifted = Comparison([event for event in events if shift in event.windows], shift)
        shifted.report(f"shift {shift} samples")
        print("Winner switches", np.count_nonzero(shifted.better != primary.better[eligible]))
    Comparison(events, inject=True).report("injected")
    return min(deletions) > 0 and earlier.gain/earlier.baseline < min(.02, forward.gain/forward.baseline)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--rows", type=Path, required=True, help="Local CSV outside the checkout")
    parser.add_argument("--check-prefixes", action="store_true", help="Repeat selection at each cutoff")
    arguments = parser.parse_args()
    events = build(arguments.root, arguments.check_prefixes)
    print("Recordings", len({event.recording for event in events}), "changes",
          Counter(event.change for event in events))
    primary = Comparison(events)
    primary.report("primary")
    support = primary.by_date()
    tail = primary.rotations(events)
    robust = challenges(events, primary, arguments.rows)
    negative = sum(slope < 0 for slope in primary.slopes.values())
    verdict = "inconclusive"
    if support >= 4:
        if primary.gain <= 0 or len(primary.slopes) - negative > len(primary.slopes)/2:
            verdict = "failed"
        elif (primary.gain >= .02 * primary.baseline and negative >= 5 and robust
              and tail <= .05 and primary.error(primary.augmented) < primary.error(primary.features[:, 0])):
            verdict = "exploratory candidate"
    print("Verdict", verdict)


if __name__ == "__main__":
    main()

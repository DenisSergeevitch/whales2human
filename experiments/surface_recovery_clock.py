'''Replay the frozen plan in surface-recovery-clock-plan.md.'''
import argparse
from collections import defaultdict
from dataclasses import dataclass
from hashlib import file_digest
from itertools import combinations, product
from math import log
from pathlib import Path

import numpy as np
from scipy.io import loadmat

PAIRS = {
    "2014-04-29": ("sw14_119a", "sw14_119b", 1870.17),
    "2015-03-19": ("sw15_078a", "sw15_078c", 2466.84),
    "2015-03-31": ("sw15_090a", "sw15_090b", 1449.72),
    "2015-04-01": ("sw15_091a", "sw15_091b", 2011.47),
}
CUTS = {
    "sw14_119a": 33470, "sw14_119b": 31620, "sw15_078a": 35600,
    "sw15_078c": 16316, "sw15_090b": 32485,
}
FS = 10
SEED, DRAWS = 20261223, 9999


@dataclass(frozen=True)
class Arrival:
    tag: str
    index: int
    start: int
    workload: float

    @property
    def age(self):
        return self.index / FS

    @property
    def duration(self):
        return (self.index - self.start) / FS


def runs(mask):
    edges = np.flatnonzero(np.diff(np.r_[False, mask, False]))
    return edges.reshape(-1, 2)


def load(folder):
    manifest = Path(__file__).with_name("after-tagging") / "inputs.sha256"
    pins = {Path(name).name: digest for digest, name in
            (line.split() for line in manifest.read_text(encoding="utf-8").splitlines())}
    for tag in sorted(tag for a, b, _ in PAIRS.values() for tag in (a, b)):
        path = folder / f"{tag}prh10.mat"
        with path.open("rb") as handle:
            if file_digest(handle, "sha256").hexdigest() != pins[path.name]:
                raise ValueError(f"Pin mismatch for {path.name}")
        mat = loadmat(path, variable_names=["p", "fs"], squeeze_me=True)
        if float(mat["fs"]) != FS:
            raise ValueError(f"Unexpected sampling rate for {path.name}")
        trace = mat["p"].astype(float)
        shallow_runs = runs(np.isfinite(trace) & (trace < 10))
        end = len(trace)
        if len(shallow_runs) and shallow_runs[-1, 1] == end:
            end = int(shallow_runs[-1, 0])
        trace = trace[:min(end, CUTS.get(tag, end) * FS)]
        if tag == "sw15_091a":
            trace[6402 * FS:6462 * FS + 1] = np.nan
        yield tag, trace


def arrivals(tag, trace):
    eligible = []
    coverage_miss = incomplete = 0
    for lo, hi in runs(np.isfinite(trace)):
        for start, end in runs(trace[lo:hi] >= 10):
            start, end = int(start + lo), int(end + lo)
            block = trace[start:end]
            if block.max() < 200:
                continue
            if start <= lo or start < 60 * FS or end >= hi:
                incomplete += 1
            elif end + 1800 * FS >= hi:
                coverage_miss += 1
            else:
                eligible.append(Arrival(tag, end, start, float((block - 10).sum() / FS)))
    return eligible, incomplete, coverage_miss


def common(event, offsets, rest=0):
    local = (event.index + rest) / FS
    if event.tag == "sw15_091a" and local > 6432:
        local += 11.23
    return round(local + offsets.get(event.tag, 0), 2)


def pairs_for(events, offsets):
    pending = defaultdict(list)
    pairs = []
    for _, (a, b, _) in PAIRS.items():
        arrivals_by_time = sorted(events[a] + events[b],
                                  key=lambda event: (common(event, offsets), event.tag))
        for event in arrivals_by_time:
            other = b if event.tag == a else a
            if pending[other] and common(event, offsets) - common(pending[other][-1], offsets) <= 720:
                pairs.append((pending[other].pop(), event))
            else:
                pending[event.tag].append(event)
    return pairs


def swaps_for(events):
    swaps = {}
    blocks = []
    for tag in sorted(events):
        edges = []
        for left, right in combinations(events[tag], 2):
            age = abs(right.age - left.age)
            duration = abs(right.duration - left.duration)
            ratio = max(left.workload, right.workload) / min(left.workload, right.workload)
            if age <= 10800 and duration <= 600 and ratio <= 1.5:
                distance = age / 10800 + duration / 600 + log(ratio) / log(1.5)
                edges.append((distance, left.index, right.index, left, right))
        for _, _, _, left, right in sorted(edges):
            if left in swaps or right in swaps:
                continue
            swaps[left] = right
            swaps[right] = left
            blocks.append((left, right))
    return swaps, sorted(blocks, key=lambda block: (block[0].tag, block[0].index, block[1].index))


def outcome(trace, event):
    trace = trace[event.index:event.index + 1800 * FS + 1]
    for start, end in runs(trace >= 10):
        if start > 1500 * FS:
            break
        if np.any(trace[start:end] >= 200):
            return int(start)
    return None


def hit(left, right, left_rest, right_rest, offsets):
    if left_rest is None or right_rest is None:
        return False
    a = common(left, offsets, left_rest)
    b = common(right, offsets, right_rest)
    landmark = max(common(left, offsets), common(right, offsets))
    return min(a, b) >= landmark and round(abs(a - b), 2) <= 60


def dates_for(trial_pairs):
    tag_date = {tag: date for date, (a, b, _) in PAIRS.items() for tag in (a, b)}
    days = defaultdict(list)
    for left, right in trial_pairs:
        days[tag_date[left.tag]].append((left, right))
    return days


def support(days):
    return sum(map(len, days.values())) >= 12 and len(days) >= 3


def score(days, offsets, swaps, labels, bits=None, detail=False):
    observed, expected, random = {}, {}, {}
    for date, trials in days.items():
        obs, exp, draws = [], [], []
        for left, right in trials:
            possibilities = np.array([
                hit(left, right, labels[a], labels[b], offsets)
                for a, b in product((left, swaps[left]), (right, swaps[right]))
            ])
            obs.append(int(possibilities[0]))
            exp.append(float(possibilities.mean()))
            if bits is not None:
                draws.append(possibilities[2 * bits[left] + bits[right]])
            if detail:
                print(f"  {date} {left.tag}:{left.index} {right.tag}:{right.index} "
                      f"labels={labels[left]},{labels[right]} joint={obs[-1]} matched={exp[-1]:.2f}")
        observed[date] = sum(obs) / len(trials)
        expected[date] = sum(exp) / len(trials)
        if bits is not None:
            random[date] = np.mean(draws, axis=0)
        if detail:
            print(f"{date} observed {sum(obs)}/{len(trials)} = {observed[date]:.3f}; "
                  f"matched {sum(exp):.2f}/{len(trials)} = {expected[date]:.3f}")
    return observed, expected, random


def offsets_for(changes=None):
    changes = changes or {}
    return {b: shift + changes.get(date, 0) for date, (_, b, shift) in PAIRS.items()}


def eligible_pairs(events, offsets, swaps):
    paired = pairs_for(events, offsets)
    return dates_for(paired), dates_for((a, b) for a, b in paired if a in swaps and b in swaps)


def mean(values):
    return float(np.mean(list(values)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--coverage-only", action="store_true")
    args = parser.parse_args()
    traces = dict(load(args.folder))
    events = {}
    for tag, trace in traces.items():
        events[tag], incomplete, coverage_miss = arrivals(tag, trace)
        print(f"{tag}: eligible {len(events[tag])}, incomplete prior dive {incomplete}, "
              f"incomplete 30-min window {coverage_miss}")
    swaps, blocks = swaps_for(events)
    offsets = offsets_for()
    paired, days = eligible_pairs(events, offsets, swaps)
    for date in PAIRS:
        print(f"{date}: paired {len(paired.get(date, []))}; "
              f"matched for both wearers {len(days.get(date, []))}")
    print(f"Per-tag control swaps: {len(blocks)}")
    if not support(days):
        print("Inconclusive: below 12 scoreable pairs on at least three dates. Outcomes unscored.")
        return
    if args.coverage_only:
        return

    labels = {event: outcome(traces[tag], event) for tag, group in events.items() for event in group}
    pattern = np.random.default_rng(SEED).integers(0, 2, size=(DRAWS, len(blocks)), dtype=np.int8)
    bits = {event: pattern[:, column] for column, block in enumerate(blocks) for event in block}
    observed, expected, random = score(days, offsets, swaps, labels, bits=bits, detail=True)
    actual = mean(observed.values())
    baseline = mean(expected.values())
    excess = actual - baseline
    null = np.mean(list(random.values()), axis=0)
    p = (1 + np.count_nonzero(null >= actual - 1e-12)) / (DRAWS + 1)
    low, high = np.percentile(null, [2.5, 97.5])
    print(f"Equal date: observed {actual:.4f}; expected {baseline:.4f}; "
          f"excess {excess:+.4f}; null 95% [{low:.4f}, {high:.4f}]; p={p:.4f}")

    contributions = {date: observed[date] - expected[date] for date in days}
    omissions = [mean(value for date, value in contributions.items() if date != omitted)
                 for omitted in days]
    print(f"Leave-date-out excess range: {min(omissions):+.4f} to {max(omissions):+.4f}")

    clock_checks = []
    for groups in [(date,) for date in PAIRS] + [tuple(PAIRS)]:
        for change in (-10, 10):
            offset_check = offsets_for(dict.fromkeys(groups, change))
            _, sample = eligible_pairs(events, offset_check, swaps)
            label = ",".join(groups) if len(groups) == 1 else "all dates"
            if not support(sample):
                print(f"Offset check {label} {change:+d} s: below support floor")
                clock_checks.append(None)
                continue
            obs, exp, _ = score(sample, offset_check, swaps, labels)
            effect = mean(obs.values()) - mean(exp.values())
            print(f"Offset check {label} {change:+d} s: excess {effect:+.4f}")
            clock_checks.append(effect)
    if any(value is None or (excess > 0 and value <= 0) for value in clock_checks):
        print("Inconclusive: clock stability not established.")
    elif p <= 0.05 and excess >= 0.10 and min(omissions) > 0:
        print("Exploratory support for excess against the specified recovery clock.")
    else:
        print("The prediction did not pass.")


if __name__ == "__main__":
    main()

"""Replay the frozen two-band forecast and retain key-level checks privately."""
import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, replace
from itertools import chain
import json
from pathlib import Path
from random import Random
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import CLASSES, MINUTE, PAIRS, load, valid


class Stream:
    def __init__(self, rows):
        self.rows = rows
        self.times = [row.time for row in rows]
        self.run_starts = []
        start = None
        for index, row in enumerate(rows):
            if not valid(row) or row.depth < 100:
                start = None
            elif start is None:
                start = index
            self.run_starts.append(start)

    def floor(self, time):
        return bisect_right(self.times, time) - 1


@dataclass
class Forecast:
    group: int
    donor: str
    recipient: str
    j: int
    k: int
    t: int
    landmark: int
    recipient_window: int
    cue: int
    bucket: tuple
    features: tuple
    opposition: str
    outcome: int | None = None
    probs: tuple | None = None
    new_probs: tuple | None = None
    swap_probs: tuple | None = None

    def key(self):
        return self.donor, self.recipient, self.k, self.j, self.t


def sign(delta):
    return int(delta > 0) - int(delta < 0)


def bin_depth(rows, index):
    return (rows[index].depth + rows[index + 1].depth) / 2


def eligible_window(rows, i, leading, following):
    return (
        i >= leading
        and i + following < len(rows)
        and all(valid(row) for row in rows[i - leading:i + following + 1])
        and all(row.flag in (0, 1) for row in rows[i - leading:i + following])
    )


def opposition(b, at, older, latest):
    u = b.floor(at)
    if not eligible_window(b.rows, u, 6, 0):
        return "unavailable"
    prior = next((i for i in range(u - 1, u - 7, -1) if b.rows[i].flag == 1), None)
    if prior is None:
        return "unavailable"
    bz = b.rows[u].depth
    projection = bz + 2 * (bz - b.rows[u - 1].depth)
    votes = [sign(abs(z - latest) - abs(z - older)) for z in (projection, bin_depth(b.rows, prior))]
    if 0 in votes:
        return "tied"
    return {(1, 1): "opposing", (-1, -1): "concordant"}.get(tuple(votes), "mixed")


def issue(a, b, i, group, donor, recipient):
    ar, br = a.rows, b.rows
    t = br[i].time
    edge = a.floor(t - MINUTE)
    j = edge - 1
    if j < 0 or t - ar[edge].time >= 2 * MINUTE:
        return "donor clock edge", None
    if ar[j].flag != 1:
        return ("latest donor flag unmarked" if ar[j].flag == 0 else "latest donor flag unknown"), None
    k = j - 1
    while k >= 0 and ar[j].time - ar[k].time <= 15 * MINUTE:
        if ar[k].flag == 1:
            break
        if ar[k].flag != 0:
            return "earlier donor flag unknown", None
        k -= 1
    if k < 0 or ar[j].time - ar[k].time > 15 * MINUTE:
        return "no earlier donor mark", None

    last_a = a.floor(t)
    start_a, start_b = a.run_starts[last_a], b.run_starts[i]
    first_b = b.floor(ar[k].time)
    if start_a is None or start_b is None or start_a > k or start_b > first_b:
        return "outside joint deep run", None
    older, latest = bin_depth(ar, k), bin_depth(ar, j)
    shallow, deep = sorted((older, latest))
    if deep - shallow <= 60:
        return "donor bands overlap", None
    if not eligible_window(br, i, 6, 0):
        return "recipient prior history unavailable", None
    if last_a < 2 or not all(valid(row) for row in ar[last_a - 2:last_a + 1]):
        return "donor prior movement unavailable", None

    midpoint = (shallow + deep) / 2
    prev_b = next((index for index in range(i - 1, i - 7, -1) if br[index].flag == 1), None)
    bz = br[i].depth
    step_b = bz - br[i - 1].depth
    run_at_a = ar[start_a].time
    run_at_b = br[start_b].time
    block = (t - max(run_at_a, run_at_b)) // (30 * MINUTE)
    bucket = (donor, recipient, ar[start_a].row, br[start_b].row, block, sign(bz + 2 * step_b - midpoint))
    features = (
        bz, step_b, bz - br[i - 3].depth,
        sum(row.flag for row in br[i - 3:i]), sum(row.flag for row in br[i - 6:i]),
        int(prev_b is not None), bin_depth(br, prev_b) - midpoint if prev_b is not None else 0,
        ar[last_a].depth, ar[last_a].depth - ar[last_a - 2].depth, shallow, deep,
        min(900, (t - run_at_b) / 1000), min(900, (t - run_at_a) / 1000),
    )
    return "issued", Forecast(group, donor, recipient, ar[j].row, ar[k].row, br[i].row, t, i,
                              sign(latest - older), bucket, features,
                              opposition(b, ar[j].time, older, latest))


def label(b, i, shallow, deep):
    if not eligible_window(b.rows, i, 0, 3):
        return None
    for j in range(i, i + 3):
        if b.rows[j].flag == 1:
            depth = bin_depth(b.rows, j)
            if abs(depth - shallow) <= 30:
                return 0
            if abs(depth - deep) <= 30:
                return 1
            return 2
    return 3


def check_prefix(a, b, i, original):
    prefix_a = Stream(a.rows[:a.floor(b.times[i]) + 1])
    prefix_rows = b.rows[:i + 1]
    prefix_b = Stream(prefix_rows)
    assert issue(prefix_a, prefix_b, i, original.group, original.donor, original.recipient)[1] == original
    prefix_rows[i] = replace(prefix_rows[i], flag=float("nan"))
    assert issue(prefix_a, Stream(prefix_rows), i, original.group, original.donor, original.recipient)[1] == original


def collect(tags, shift):
    rows, counts = [], {}
    for group, pair in enumerate(PAIRS):
        for donor, recipient in (pair, pair[::-1]):
            a = Stream([replace(mark, time=mark.time + 1000 * shift) for mark in tags[donor]])
            b = Stream(tags[recipient])
            tally = Counter()
            known = set()
            for i in range(len(b.rows)):
                state, row = issue(a, b, i, group, donor, recipient)
                if row is not None and row.j in known:
                    state, row = "repeated donor minute", None
                tally[state] += 1
                if row is None:
                    continue
                known.add(row.j)
                if shift == 0:
                    check_prefix(a, b, i, row)
                row.outcome = label(b, i, *row.features[9:11])
                tally["unavailable follow-up" if row.outcome is None else "covered follow-up"] += 1
                rows.append(row)
            counts[f"{donor}>{recipient}"] = dict(tally)
    return rows, counts


def adjust(probs, cue):
    shallow, deeper = probs[:2]
    adjusted = deeper * (1.5 if cue == 1 else 1 / 1.5)
    new_deep = (shallow + deeper) * adjusted / (shallow + adjusted)
    return (shallow + deeper - new_deep, new_deep, *probs[2:])


def fit(rows):
    available = [row for row in rows if row.outcome is not None]
    for group in range(len(PAIRS)):
        training = sorted((row for row in available if row.group != group),
                          key=lambda row: (row.group, row.donor, row.j, row.t))
        if not training:
            continue
        features = np.array([row.features for row in training])
        scale = features.std(axis=0)
        scale[scale == 0] = 1
        center = features.mean(axis=0)
        normalized = (features - center) / scale
        for row in available:
            if row.group == group:
                distance = np.abs(normalized - (row.features - center) / scale).sum(axis=1)
                neighbors = np.argsort(distance, kind="stable")[:15]
                votes = Counter(training[index].outcome for index in neighbors)
                row.probs = tuple((votes[k] + 1) / (len(neighbors) + 4) for k in range(4))
                row.new_probs = adjust(row.probs, row.cue)
                row.swap_probs = adjust(row.probs, -row.cue)


def losses(rows):
    def average(group):
        totals = [[], [], []]
        for row in group:
            for values, probs in zip(totals, (row.probs, row.new_probs, row.swap_probs)):
                values.append(-np.log(probs[row.outcome]))
        return [fmean(values) for values in totals]

    by_group = {}
    for group in range(len(PAIRS)):
        kept = [row for row in rows if row.group == group and row.probs is not None]
        if kept:
            by_group[str(group)] = average(kept)
    mean = list(map(fmean, zip(*by_group.values()))) if by_group else None
    return by_group, mean


def gain_group_values(values):
    return fmean(base - cue for base, cue, _ in values)


def control(rows, observed):
    buckets = defaultdict(list)
    for row in rows:
        buckets[row.bucket].append(row)
    buckets = [sorted(bucket, key=lambda row: row.landmark) for bucket in buckets.values()]
    mutable = [bucket for bucket in buckets if len({row.cue for row in bucket}) > 1]
    hits = [row for row in chain.from_iterable(mutable) if row.probs is not None and row.outcome < 2]
    result = dict(mutable_issues=sum(map(len, mutable)), mutable_hits=len(hits),
                  hit_groups=len({row.group for row in hits}), tail=None)
    if observed is None:
        return result
    scoreable = [row for row in rows if row.probs is not None]
    sizes = Counter(row.group for row in scoreable)
    weights = {group: 1 / (len(sizes) * size) for group, size in sizes.items()}
    gains = {}
    for row in scoreable:
        if row.outcome < 2:
            gains[row.key()] = {
                cue: weights[row.group] * np.log(adjust(row.probs, cue)[row.outcome] / row.probs[row.outcome])
                for cue in (-1, 1)
            }
    nominal = sum(gains[row.key()][row.cue] for row in scoreable if row.key() in gains)
    fixed = sum(gains[row.key()][row.cue] for bucket in buckets if len({row.cue for row in bucket}) == 1
                for row in bucket if row.key() in gains)
    rng = Random(20261225)
    exceed = 0
    for draw in range(999):
        total = fixed
        for bucket in buckets:
            offset = rng.randrange(len(bucket))
            if len({row.cue for row in bucket}) > 1:
                for i, row in enumerate(bucket):
                    if row.key() in gains:
                        total += gains[row.key()][bucket[(i + offset) % len(bucket)].cue]
        exceed += int(total >= nominal - 1e-12)
    result.update(exceed=exceed, tail=(1 + exceed) / 1000)
    return result


def quick_counts(rows):
    outcomes = Counter("unavailable" if row.outcome is None else CLASSES[row.outcome] for row in rows)
    cue_outcome = Counter(
        f"{'deeper' if row.cue == 1 else 'shallower'}/{CLASSES[row.outcome] if row.outcome is not None else 'unavailable'}"
        for row in rows
    )
    changes = Counter()
    for row in rows:
        if row.probs is not None:
            old, new = row.probs[row.outcome], row.new_probs[row.outcome]
            change = 0 if row.outcome >= 2 else sign(new - old)
            changes[{1: "helped", -1: "hurt", 0: "tied"}[change]] += 1
            changes["argmax misses"] += int(max(range(4), key=row.new_probs.__getitem__) != row.outcome)
    return {"outcomes": dict(outcomes), "cue_outcomes": dict(cue_outcome), "changes": dict(changes)}


def sweep(tags):
    rows, stages = {}, {}
    for shift in (0, -20, 20):
        rows[shift], stages[shift] = collect(tags, shift)
        fit(rows[shift])
    nominal = rows[0]
    by_group, mean = losses(nominal)
    aligned = control(nominal, mean)
    group_counts = [quick_counts([r for r in nominal if r.group == g]) for g in range(4)]
    supported = []
    omissions = {}
    for group in by_group:
        ys = group_counts[int(group)]["outcomes"]
        if sum(ys.get(c, 0) for c in CLASSES) >= 8 and ys.get("shallower", 0) and ys.get("deeper", 0):
            if ys["shallower"] + ys["deeper"] >= 4:
                supported.append(group)
        other = [values for g, values in by_group.items() if g != group]
        if other:
            omissions[group] = gain_group_values(other)
    comparisons = {}
    base_keys = {row.key(): row for row in nominal if row.probs is not None}
    for shift in (-20, 20):
        shifted = {row.key(): row for row in rows[shift] if row.probs is not None}
        shared = sorted(shifted.keys() & base_keys.keys())
        comparisons[str(shift)] = dict(
            full=losses(rows[shift]), nominal_common=losses([base_keys[key] for key in shared]),
            shifted_common=losses([shifted[key] for key in shared]), common=len(shared),
            dropped=len(base_keys.keys() - shifted.keys()), added=len(shifted.keys() - base_keys.keys()),
            changed_outcomes=sum(base_keys[key].outcome != shifted[key].outcome for key in shared),
            directions={f"{a}>{b}": quick_counts([r for r in rows[shift] if (r.donor, r.recipient) == (a, b)])
                        for p in PAIRS for a, b in (p, p[::-1])},
            stages=stages[shift],
        )

    verdict = "inconclusive: support"
    if len(supported) >= 3 and aligned["mutable_hits"] >= 10 and aligned["hit_groups"] >= 3:
        verdict = "retired"
        if mean[0] - mean[1] >= .005 and mean[2] > mean[1] and aligned["tail"] <= .05 and min(omissions.values()) > 0:
            verdict = "exploratory candidate"
            for comparison in comparisons.values():
                coverage, common_mean = comparison["shifted_common"]
                if not set(supported) <= coverage.keys() or common_mean[0] <= common_mean[1]:
                    verdict = "inconclusive: clock-sensitive"

    summary = dict(
        verdict=verdict, group_counts=group_counts, stages=stages[0], losses=by_group, mean=mean,
        controls=aligned, supported=supported, omissions=omissions, clocks=comparisons,
        directions={f"{a}>{b}": quick_counts([r for r in nominal if (r.donor, r.recipient) == (a, b)])
                    for p in PAIRS for a, b in (p, p[::-1])},
        history_preferences=dict(Counter(row.opposition for row in nominal)),
        opposing=quick_counts([r for r in nominal if r.opposition == "opposing"]),
        opposing_losses=losses([r for r in nominal if r.opposition == "opposing"]),
    )
    return summary, rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--details", type=Path, required=True)
    args = parser.parse_args()
    summary, rows = sweep(load(args.input))
    scored = [row for row in rows[0] if row.probs is not None]
    data = {
        "summary": summary,
        "rows": {shift: [asdict(row) for row in selected] for shift, selected in rows.items()},
        "worsened": [row.key() for row in scored if row.outcome < 2
                     and row.new_probs[row.outcome] < row.probs[row.outcome]],
        "argmax_misses": [row.key() for row in scored
                          if max(range(4), key=row.new_probs.__getitem__) != row.outcome],
    }
    args.details.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()

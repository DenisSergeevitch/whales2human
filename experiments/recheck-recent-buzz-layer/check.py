"""Independent UTC-keyed recount of issued rows, labels and score."""
from collections import Counter, defaultdict
from math import isclose, isfinite, log, sqrt
from pathlib import Path
from random import Random
from statistics import fmean
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from source import PAIRS, load

M = 60_000


class Grid:
    def __init__(self, marks, offset):
        self.data = {mark.time + offset: mark for mark in marks}
        self.first = min(self.data)
        self.last = max(self.data)

    def floor(self, t):
        return min(self.last, t - (t - self.first) % M)

    def depth(self, t):
        return self.data[t].depth

    def flag(self, t):
        return self.data[t].flag

    def ready(self, t):
        return t in self.data and self.data[t].covered and isfinite(self.depth(t))

    def bottom(self, t):
        return self.ready(t) and self.depth(t) >= 100

    def midpoint(self, t):
        return fmean((self.depth(t), self.depth(t + M)))

    def masks(self, start, end):
        return all(self.ready(u) for u in range(start, end + M, M))

    def flags(self, start, end):
        return all(self.flag(u) in (0, 1) for u in range(start, end, M))

    def tail(self, t):
        while self.bottom(t - M):
            t -= M
        return t


def recount_direction(a, b, group, names):
    records = {}
    count = Counter()
    for t, current in b.data.items():
        j = a.floor(t - M) - M
        if j not in a.data or not M <= t - j - M < 2 * M:
            count["donor clock edge"] += 1
            continue
        if a.flag(j) in (0, 1):
            if a.flag(j) == 0:
                count["latest donor flag unmarked"] += 1
                continue
        else:
            count["latest donor flag unknown"] += 1
            continue
        past = range(j - M, max(j - 15 * M, a.first) - 1, -M)
        k = next((u for u in past if a.flag(u) != 0), None)
        if k is None:
            count["no earlier donor mark"] += 1
            continue
        if a.flag(k) != 1:
            count["earlier donor flag unknown"] += 1
            continue
        ta = a.floor(t)
        rows_a = range(k, ta + M, M)
        rows_b = range(b.floor(k), t + M, M)
        if not all(a.bottom(v) for v in rows_a) or not all(b.bottom(v) for v in rows_b):
            count["outside joint deep run"] += 1
            continue
        dl, dr = sorted([a.midpoint(k), a.midpoint(j)])
        if dl + 60 >= dr:
            count["donor bands overlap"] += 1
            continue
        if not b.masks(t - 6 * M, t) or not b.flags(t - 6 * M, t):
            count["recipient prior history unavailable"] += 1
            continue
        if not a.masks(ta - 2 * M, ta):
            count["donor prior movement unavailable"] += 1
            continue
        if any(key[3] == a.data[j].row for key in records):
            count["repeated donor minute"] += 1
            continue
        first_a, first_b = a.tail(ta), b.tail(t)
        depth = b.depth(t)
        delta = depth - b.depth(t - M)
        block = (t - max(first_a, first_b)) // (30 * M)
        target_mid = (dl + dr) / 2
        projection = depth + 2 * delta - target_mid
        projected_band = (projection > 0) - (projection < 0)
        fresh = 1 if a.midpoint(j) > a.midpoint(k) else -1
        positive_b = [u for u in range(t - 6 * M, t, M) if b.flag(u) == 1]
        features = [
            depth, delta, depth - b.depth(t - 3 * M),
            sum(u >= t - 3 * M for u in positive_b), len(positive_b), int(bool(positive_b)),
            b.midpoint(positive_b[-1]) - target_mid if positive_b else 0,
            a.depth(ta), a.depth(ta) - a.depth(ta - 2 * M), dl, dr,
            min((t - first_b) / 1000, 900), min((t - first_a) / 1000, 900),
        ]
        outcome = None
        if b.masks(t, t + 3 * M) and b.flags(t, t + 3 * M):
            hit = next((u for u in range(t, t + 3 * M, M) if b.flag(u) == 1), None)
            outcome = 3 if hit is None else next(
                (band for band, center in enumerate((dl, dr)) if center - 30 <= b.midpoint(hit) <= center + 30),
                2,
            )
        count["issued"] += 1
        count["unavailable follow-up" if outcome is None else "covered follow-up"] += 1
        key = (*names, a.data[k].row, a.data[j].row, current.row)
        bucket = (*names, a.data[first_a].row, b.data[first_b].row, block, projected_band)
        records[key] = (group, bucket, features, fresh, outcome)
    return records, dict(count)


def probability(features, training, scale, center):
    test = [(x - m) / d for x, m, d in zip(features, center, scale)]

    def distance(example):
        histories = [(x - m) / d for x, m, d in zip(example[1][2], center, scale)]
        return sum(abs(test_value - train_value) for test_value, train_value in zip(test, histories))

    chosen = sorted(training, key=distance)[:15]
    votes = Counter(example[1][-1] for example in chosen)
    return tuple((votes[category] + 1) / (len(chosen) + 4) for category in range(4))


def conditioned(probs, cue):
    band_mass = sum(probs[:2])
    weights = [probs[0], probs[1]]
    weights[int(cue > 0)] *= 1.5
    return [*(band_mass * weight / sum(weights) for weight in weights), *probs[2:]]


def compare(observed, expected, context):
    if not isclose(observed, expected, abs_tol=1e-12, rel_tol=0):
        raise AssertionError((context, observed, expected))


def control(records, scored, expected):
    buckets = defaultdict(list)
    for key, record in records.items():
        buckets[record[1]].append((key, record[3]))
    baseline_count = Counter(records[key][0] for key in scored)
    changeable = [bucket for bucket in buckets.values() if len({cue for _, cue in bucket}) > 1]
    hits = [key for bucket in changeable for key, _ in bucket if key in scored and records[key][-1] < 2]
    if (len(hits), len({records[key][0] for key in hits}), sum(map(len, changeable))) != (
        expected["mutable_hits"], expected["hit_groups"], expected["mutable_issues"]
    ):
        raise AssertionError("Control support mismatch")
    changes = {}
    for key, (p, _, _) in scored.items():
        group, _, _, _, outcome = records[key]
        if outcome < 2:
            changes[key] = {cue: log(conditioned(p, cue)[outcome] / p[outcome])
                            / (len(baseline_count) * baseline_count[group]) for cue in (-1, 1)}
    original = sum(changes[key][records[key][3]] for key in changes)
    random = Random(20261225)
    tail = 0
    for _ in range(999):
        gain = 0
        for bucket in buckets.values():
            offset = random.randrange(len(bucket))
            cues = [cue for _, cue in bucket]
            rotated = cues[offset:] + cues[:offset]
            gain += sum(changes[key][cue] for (key, _), cue in zip(bucket, rotated) if key in changes)
        tail += gain >= original - 1e-12
    if tail != expected["exceed"]:
        raise AssertionError((tail, expected["exceed"]))


def check(tags, output, shift):
    records, tallies = {}, {}
    for group, pair in enumerate(PAIRS):
        for a, b in (pair, pair[::-1]):
            events, tally = recount_direction(Grid(tags[a], shift * 1000), Grid(tags[b], 0), group, (a, b))
            records.update(events)
            tallies[f"{a}>{b}"] = tally
    label = str(shift)
    summary = output["summary"]
    scores = output["rows"][label]
    provided = {(r["donor"], r["recipient"], r["k"], r["j"], r["t"]): r for r in scores}
    if provided.keys() != records.keys():
        raise AssertionError(("case keys", shift, records.keys() ^ provided.keys()))
    stated_tallies = summary["stages"] if not shift else summary["clocks"][label]["stages"]
    if tallies != stated_tallies:
        raise AssertionError(("eligibility", shift, tallies, stated_tallies))
    for key, record in records.items():
        row = provided[key]
        expected = [record[0], list(record[1]), record[2], record[3], record[4]]
        observed = [row[k] for k in ("group", "bucket", "features", "cue", "outcome")]
        if observed != expected:
            raise AssertionError((key, observed, expected))
    by_group = defaultdict(list)
    predictions = {}
    for group in range(4):
        training = sorted(((key, r) for key, r in records.items() if r[0] != group and r[-1] is not None),
                          key=lambda item: (item[1][0], item[0][0], item[0][3], item[0][4]))
        if not training:
            continue
        columns = list(zip(*(data[2] for _, data in training)))
        center = [fmean(column) for column in columns]
        scale = [sqrt(fmean((v - mean) ** 2 for v in column)) or 1 for column, mean in zip(columns, center)]
        for key, (cohort, _, features, cue, outcome) in records.items():
            if cohort != group or outcome is None:
                continue
            base = probability(features, training, scale, center)
            updated = conditioned(base, cue)
            swapped = conditioned(base, -cue)
            predictions[key] = (base, updated, swapped)
            by_group[group].append(tuple(-log(probs[outcome]) for probs in predictions[key]))
            fields = ("probs", "new_probs", "swap_probs")
            for field, values in zip(fields, predictions[key]):
                for value, expected in zip(values, provided[key][field]):
                    compare(value, expected, (key, field))
    result = {str(group): list(map(fmean, zip(*values))) for group, values in by_group.items()}
    expected = summary["losses"] if shift == 0 else summary["clocks"][label]["full"][0]
    if result.keys() != expected.keys():
        raise AssertionError("Loss groups differ")
    for group, values in result.items():
        for value, target in zip(values, expected[group]):
            compare(value, target, (shift, group))
    if shift == 0:
        if result:
            control(records, predictions, summary["controls"])
        for value, expected in zip(map(fmean, zip(*result.values())), summary["mean"]):
            compare(value, expected, "equal deployment means")
    print(f"{shift:+d} s: {len(records)} issued, {len(predictions)} scored; all cases and scores agree")
    return records, predictions


if __name__ == "__main__":
    tags = load(Path(sys.argv[1]))
    report = json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    nominal, base_scores = check(tags, report, 0)
    for clock in (-20, 20):
        moved, moved_scores = check(tags, report, clock)
        common = base_scores.keys() & moved_scores.keys()
        expected = report["summary"]["clocks"][str(clock)]
        assert (len(common), len(base_scores.keys() - moved_scores.keys()),
                len(moved_scores.keys() - base_scores.keys())) == (
                    expected["common"], expected["dropped"], expected["added"])
        assert sum(nominal[key][-1] != moved[key][-1] for key in common) == expected["changed_outcomes"]
    print("UTC-keyed reconstruction, both clock stresses and local control agree.")

"""Recount all unique proposals from source locators, sharing only the short detector."""
from collections import Counter, defaultdict
from pathlib import Path
import math
import csv
import gzip
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detector as det
from detector import listen, np


def share(other, focal):
    # Binary search each lag instead of histogramming pairs.
    edges = np.arange(-2.6, 2.604, .004)
    top = 0.
    s = max(focal[0], other[0])
    while s < min(focal[-1], other[-1]):
        a = other[(other >= s - 3) & (other < s + 63)]
        b = focal[(focal >= s) & (focal < s + 60)]
        if min(len(a), len(b)) >= 20:
            delta = np.subtract.outer(a, b)
            bins = np.searchsorted(edges, delta[abs(delta) < 2.6], side="right") - 1
            counts = np.bincount(bins, minlength=2)
            top = max(top, max(counts[:-1] + counts[1:]) / len(b))
        s += 60
    return top


def peak(pair, start):
    left, right = [np.array(sorted(times)) for times in pair[:2]]
    top = 0.
    for source, target in [(left, right), (right, left)]:
        for i in range(-8, 9):
            warped = source + (source - start) * (i / 4000)
            top = max(top, share(warped, target), share(target, warped))
    return top


def inject(data, train, up, start, arm):
    # Reconstruct a sample one click at a time and trace each arrival to its parent.
    samples, parent = [], {}
    for row in data:
        if row[0] not in train:
            continue
        dt = row[0] - start
        delayed = arm != "alone" and dt >= 0 and (arm == "both" or int(dt / 6) % 2)
        if not delayed or arm == "both":
            samples.append(row)
            parent[row[0]] = row[0]
        if delayed:
            path = row.copy()
            path[0] += .25 + .002 * dt
            if path[0] >= start + 60:
                continue
            v = row[2:5]
            path[2:5] = 2 * up * np.dot(up, v) - v
            samples.append(path)
            parent[path[0]] = row[0]
    return np.array(sorted(samples, key=lambda x: x[0])), parent


def coverage(d, stamp, a, pair, target=None):
    follow = target is not None
    # After seeing missing depths, identify the bottleneck by counting paired times.
    end = 60 * (a + 1 + follow)
    d = d[d[:, 0] < end]
    _, rows, times, kept = det.rebuild(d, stamp, end, a)
    y = pair[1]
    matches = [k for k, s in times.items() if 2 * len(y & s) > max(len(y), len(s))] if follow else [
        k for k, s in times.items() if s == y]
    assert len(matches) == 1
    k, = matches
    t = kept[k][2]
    cal = listen.array(det.SITE, stamp) | {"T": np.eye(3)}
    echoes = list(det.tables.place.echoes(d[d[:, 8] < 4.6], cal))
    for m in ([a + 1] if follow else range(a - 2, a + 1)):
        times = set(t[(t >= 60 * m) & (t < 60 * (m + 1))])
        support = max((len(times.intersection(e[0])) for e in echoes), default=0)
        print(stamp, a, m, len(times), support)
    if follow:
        gaps = [b - a for a, b in zip(t, t[1:])]
        good = [round(float(y), 10) for x, y, z in zip(gaps, gaps[1:], t[2:])
                if z >= end - 60 and .35 < x < 2 and .35 < y < 2 and abs(x - y) < y / 5]
        assert len(good) >= 5 and target == float(rows[k, a + 1]["interval"])
        assert abs(target - np.median(good)) <= .00050001


def truncated(raw, stamp, a, pair, duration):
    c = 60 * (a + 1)
    d = raw[raw[:, 0] < duration]
    _, rows, times, kept = det.rebuild(d, stamp, c + 60, a)
    matches = [k for k, s in times.items() if det.majority(pair[1], s)]
    print("partial", stamp, a, duration - c, end=" ")
    if len(matches) != 1:
        print("matches", len(matches))
        return
    k, = matches
    t = kept[k][2]
    target = rows.get((k, a + 1))
    original = {}
    det.detect(raw, stamp, a, original)
    row, = [r for s, _, r in original.values() if s == pair[1]]
    if not det.score.pace_usable(target) or det.score.angular(float(row["bearing"]), float(target["bearing"])) > 15:
        print("unusable", sum(t >= c))
        return
    cal = listen.array(det.SITE, stamp) | {"T": np.eye(3)}
    echoes = list(det.tables.place.echoes(d[d[:, 8] < 4.6], cal))
    support = max((len(set(t[t >= c]).intersection(e[0])) for e in echoes), default=0)
    print(sum(t >= c), support, det.tables.places(echoes, t, a + 2, cal)[-1, 0])


def check(path):
    det.check(path, det.DIGEST)
    expected = defaultdict(list)
    measured, features, partial = {}, {}, set()
    with gzip.open(det.TABLE / "recordings" / (det.SITE + ".csv.gz"), "rt") as f:
        lengths = {r["recording"]: int(r["seconds"]) for r in csv.DictReader(f)}
    totals, errors = Counter(), []
    faster = Counter()
    for line in (Path(__file__).parent / "results.txt").read_text().splitlines():
        if line.startswith("proposal"):
            _, stamp, a, *args = line.split()
            expected[stamp, int(a)].append(args)
        elif line.startswith("alert"):
            field = line.split()[1], int(line.split()[2])
            features[field] = tuple(map(float, line.split()[-5:-1]))
            cue, now, earlier, prior = map(math.log, features[field])
        elif line.startswith("  incomplete"):
            partial.add(field)
        elif line.startswith("  target"):
            measured[field] = float(line.split()[1])
            _, target, _, *rest = line.split()
            history = now + min(math.log(1.1), max(-math.log(1.1), earlier - prior))
            adjust = min(math.log(1.25), max(-math.log(1.25), cue - now)) / 4
            predictions = np.array([history + adjust, history, history - adjust, now])
            assert max(abs(np.exp(predictions) - np.array(rest[:4], float))) < .00000051
            errors.append(abs(predictions - math.log(float(target))))
    data = det.detections(path, {key[0] for key in expected})
    print("stamp issue minute B_clicks best_echo_support")
    for (stamp, a), rows in expected.items():
        start = 60 * a
        d = data[stamp]
        d = d[d[:, 0] < start + 60]
        up = listen.array(det.SITE, stamp)["up"]
        trains = det.rebuild(d, stamp, start + 60, a)[3]
        for arm, index, n, m, value, survives in rows:
            if index != "-":
                sample, parent = inject(d, set(trains[int(index)][2]), up, start, arm)
            else:
                sample = det.variant(d, start + 60, arm)
            pair, = det.detect(sample, stamp, a)[2]
            assert [len(x) for x in pair[:2]] == [int(n), int(m)]
            v = peak(pair, start)
            assert abs(v - float(value)) <= .00000501 and (v < .25) == bool(int(survives))
            if arm == "alternate" and v < .25:
                assert {parent[t] for t in pair[0]}.isdisjoint(parent[t] for t in pair[1])
            if arm in ("alternate", "field") and v < .25:
                gaps = []
                for half in range(2):
                    t = sorted(t for t in pair[0] if int((t - start) // 30) == half)
                    i = np.diff(t)
                    gaps.append(np.median([y for x, y in zip(i, i[1:])
                                           if .35 < x < 2 and .35 < y < 2 and abs(x - y) < y / 5]))
                faster[arm] += int(gaps[1] < gaps[0])
            if arm == "field" and v < .25:
                assert pair[2] == features[stamp, a]
                coverage(data[stamp], stamp, a, pair)
                if (stamp, a) in measured:
                    coverage(data[stamp], stamp, a, pair, measured[stamp, a])
                if (stamp, a) in partial:
                    truncated(data[stamp], stamp, a, pair, lengths[stamp])
            totals[arm, survives] += 1
    print("accelerations", sorted(faster.items()))
    print("verified", sum(totals.values()), sorted(totals.items()))
    print("pooled errors", len(errors), *np.mean(errors, axis=0))


if __name__ == "__main__":
    check(Path(sys.argv[1]))

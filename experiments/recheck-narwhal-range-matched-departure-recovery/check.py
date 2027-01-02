"""Independent S2797N recount on raw row indices and a common-time minute grid."""
import argparse
from array import array
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import hashlib
import json
from math import isclose
from pathlib import Path

SHA256 = "1d2de3ea174d92a67ec01676f521eb52fe497444fda0b473f6b8eb6ad3580541"
# Published raw row boundaries and missing lengths, converted from hours.
INSERT = {
    "Asgeir": ((240481, 2031), (462241, 2031)),
    "Frederik": ((326161, 18279), (342472, 20026)),
    "Kyrri": ((487340, 273), (491404, 7532), (544681, 16567), (604801, 2031)),
}


class Deployment:
    def __init__(self):
        self.flags = bytearray()
        self.meters = array("d")
        self.pulses = []
        self.exclusions = []

    def add(self, buzz, gun, los, distance):
        flags = int(buzz == "1") | (int(gun) << 1) | (int(los) << 2)
        if buzz not in ("0", "1"):
            flags |= 8
        if (self.flags[-1] & 2 if self.flags else 0) != flags & 2:
            self.pulses.append(len(self.flags))
        self.flags.append(flags)
        self.meters.append(float(distance) if distance != "NA" else float("inf"))

    def set_clock(self, holes):
        flat = self.pulses[:]
        if len(flat) % 2:
            flat.append(len(self.flags))
        origin = next(left for left, right in zip(flat[::2], flat[1::2])
                      if abs(right - left - 49320) < 360)
        self.boundaries = [r for r, _ in holes]
        self.offsets = [0]
        for _, seconds in holes:
            self.offsets.append(self.offsets[-1] + seconds)
        self.origin = origin + self.offsets[bisect_right(self.boundaries, origin)]
        self.gap_starts = [row + offset - self.origin
                           for (row, _), offset in zip(holes, self.offsets)]
        self.gap_ends = [left + seconds for left, (_, seconds) in zip(self.gap_starts, holes)]
        self.times = [self.clock(i) for i in flat]

    def clock(self, index):
        return index + self.offsets[bisect_right(self.boundaries, index)] - self.origin

    def index(self, second):
        slot = bisect_right(self.gap_ends, second)
        return second + self.origin - self.offsets[slot]

    def mask(self, reference):
        self.clock_agrees = len(self.times) == len(set(self.times))
        self.clock_agrees &= set(self.times).issubset(reference)
        for beginning, ending in zip(self.gap_starts, self.gap_ends):
            left = bisect_right(self.times, beginning) - 1
            right = bisect_left(self.times, ending)
            a = self.times[left] if left >= 0 else beginning
            b = self.times[right] + 1 if right < len(self.times) else self.clock(len(self.flags))
            self.exclusions.append((a, b))

    def clear(self, a, b, strict):
        if strict and any(a < y and b > x for x, y in self.exclusions):
            return False
        return not any(a < y and b > x for x, y in zip(self.gap_starts, self.gap_ends))


def read(path):
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(65536), b""):
            digest.update(chunk)
    if digest.hexdigest() != SHA256:
        raise ValueError("Incorrect S2797N version")
    deployments = defaultdict(Deployment)
    with path.open(encoding="ascii") as table:
        next(table)
        for line in table:
            who, buzz, gun, distance, los = line.split()
            deployments[who].add(buzz, gun, los, distance)
    for who, deployment in deployments.items():
        deployment.set_clock(INSERT.get(who, ()))
    baseline = set(deployments["Helge18"].times)
    for deployment in deployments.values():
        deployment.mask(baseline)
    return deployments


def encounter_axes(deployments):
    passes = []
    near_seconds = set()
    for who, deployment in deployments.items():
        start = None
        near = []
        for i in range(len(deployment.flags) + 1):
            seen = i < len(deployment.flags) and deployment.flags[i] & 4
            if seen:
                if start is None:
                    start = i
                if deployment.clock(i) + deployment.origin >= 86400:
                    if deployment.meters[i] <= 12000:
                        near.append(i)
            elif start is not None:
                if near:
                    closest = min(near, key=deployment.meters.__getitem__)
                    passes.append((who, start, i, closest, near[0], near[-1]))
                    near_seconds.update(deployment.clock(j) for j in near)
                start = None
                near = []
    cluster_start = []
    previous = None
    for second in sorted(near_seconds):
        if previous is None or second - previous - 1 >= 14400:
            cluster_start.append(second)
        previous = second
    return passes, cluster_start


def secs_start(first):
    return ((first + 59) // 60) * 60


def phase_pairs(deployment, encounter, strict):
    _, first, end, minimum, near_first, near_last = encounter
    closest = deployment.clock(minimum)
    start = max(86400 - deployment.origin, deployment.clock(first), closest - 7200)
    stop = min(deployment.clock(end - 1) + 1, closest + 7200)
    buckets = defaultdict(lambda: ([], []))
    eligible = []
    for t in range(secs_start(start), stop - 59, 60):
        if t < closest < t + 60 or not deployment.clear(t, t + 60, False):
            continue
        i = deployment.index(t)
        (a, b) = i, i + 60
        flags = deployment.flags[a:b]
        if any(value & 8 for value in flags):
            continue
        gun = flags[0] & 2
        if any(value & 2 != gun for value in flags):
            continue
        distance = deployment.meters[a:b]
        ranked = sorted(distance)
        if ranked[0] < 12000 or ranked[-1] >= 16000:
            continue
        outward = t >= closest
        delta = distance[-1] - distance[0]
        if delta * (1 if outward else -1) <= 0:
            continue
        med = (ranked[29] + ranked[30]) / 2
        eligible.append(t)
        buckets[int(med // 1000), gun][outward].append((t, med, any(f & 1 for f in flags)))
    left = min([deployment.clock(near_first), *eligible])
    right = max([deployment.clock(near_last) + 1, *(t + 60 for t in eligible)])
    # Only the conservative excluded intervals apply between candidates and closest point.
    if strict and (not deployment.clock_agrees or
                   any(left < b and right > a for a, b in deployment.exclusions)):
        return []
    pairs = []
    for inbound, outbound in buckets.values():
        while inbound and outbound:
            left, right = min(
                ((i, j) for i in inbound for j in outbound),
                key=lambda pair: (abs(pair[0][1] - pair[1][1]), pair[0][0], pair[1][0]),
            )
            inbound.remove(left)
            outbound.remove(right)
            pairs.append((left[0] + deployment.origin, right[0] + deployment.origin,
                          int(left[2]), int(right[2])))
    return sorted(pairs)


def positive_control(deployments, clusters, strict):
    rows = defaultdict(lambda: [0, 0, 0.0, 0])
    for who, entry in deployments.items():
        if strict and not entry.clock_agrees:
            continue
        visible = [i for i, state in enumerate(entry.flags) if state & 4]
        active = Counter()
        total = Counter()
        near = []
        lo = 86400 - entry.origin
        hi = entry.clock(len(entry.flags))
        for time in range(secs_start(lo), hi - 59, 60):
            if not entry.clear(time, time + 60, strict):
                continue
            index = entry.index(time)
            states = entry.flags[index:index + 60]
            if any(s & 8 for s in states):
                continue
            has_buzz = any(s & 1 for s in states)
            hour = time // 3600 % 24
            if all(s & 4 for s in states) and max(entry.meters[index:index + 60]) <= 12000:
                near.append((bisect_right(clusters, time) - 1, hour, has_buzz))
            elif time - 7200 >= lo and time + 7260 <= hi and not any(s & 2 for s in states):
                a, b = time - 7200, time + 7260
                if entry.clear(a, b, strict):
                    ix = bisect_left(visible, entry.index(a))
                    if ix == len(visible) or entry.clock(visible[ix]) >= b:
                        total[hour] += 1
                        active[hour] += has_buzz
        for period, hour, event in near:
            accumulator = rows[period, who]
            if total[hour] > 0:
                accumulator[0] += 1
                accumulator[1] += event
                accumulator[2] += active[hour] / total[hour]
            else:
                accumulator[3] += 1
    return [sum(r[i] for r in rows.values()) for i in range(4)]


def compare(actual, expected):
    if isinstance(expected, dict):
        for key, value in expected.items():
            compare(actual[key], value)
    elif isinstance(expected, (list, tuple)):
        if len(actual) != len(expected):
            raise AssertionError((actual, expected))
        for observed, predicted in zip(actual, expected):
            compare(observed, predicted)
    elif isinstance(expected, float):
        if not isclose(actual, expected, abs_tol=1e-10):
            raise AssertionError((actual, expected))
    elif actual != expected:
        raise AssertionError((actual, expected))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    expected = json.loads(args.cases.read_text(encoding="utf-8")) if args.cases else None
    deployments = read(args.data)
    passes, clusters = encounter_axes(deployments)
    for key, strict in (("conservative", True), ("nominal", False)):
        results = defaultdict(lambda: defaultdict(list))
        recorded = {}
        for encounter in passes:
            who, _, _, minimum, _, _ = encounter
            deployment = deployments[who]
            period = bisect_right(clusters, deployment.clock(minimum)) - 1
            pairs = phase_pairs(deployment, encounter, strict)
            recorded[who, deployment.clock(minimum) + deployment.origin, period] = pairs
            if pairs:
                results[period][who].append(sum(o - i for _, _, i, o in pairs) / len(pairs))
        periods = {
            str(period): sum(sum(v) / len(v) for v in tags.values()) / len(tags)
            for period, tags in results.items()
        }
        pairs = [r for group in recorded.values() for r in group]
        summary = dict(
            total_passes=len(recorded), passes=sum(bool(r) for r in recorded.values()),
            tags=len({who for tags in results.values() for who in tags}),
            periods=len(results), pairs=len(pairs),
            approach=sum(i for _, _, i, _ in pairs), departure=sum(o for _, _, _, o in pairs),
            approach_only=sum(i and not o for _, _, i, o in pairs),
            departure_only=sum(o and not i for _, _, i, o in pairs),
            effect=sum(periods.values()) / len(periods) if periods else None,
            period_effects=periods, calibration=positive_control(deployments, clusters, strict),
        )
        if expected is not None:
            compare(expected[key]["summary"], summary)
            from_score = {(r["tag"], r["closest"], r["period"]): r["pairs"]
                          for r in expected[key]["records"]}
            if recorded.keys() != from_score.keys():
                raise AssertionError("Different encounter locators")
            for locator, cases in recorded.items():
                compare(from_score[locator], cases)
        print(key, json.dumps(summary, sort_keys=True))
    if expected is not None:
        print("Independent phase pairs, period counts, point contrasts and calibration agree.")


if __name__ == "__main__":
    main()

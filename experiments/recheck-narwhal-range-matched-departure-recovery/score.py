"""Replay the registered S2797N phase contrast and near-minute calibration."""
import argparse
from array import array
from collections import defaultdict
from itertools import groupby
import hashlib
import json
from math import nan
from pathlib import Path
from random import Random
from statistics import mean, median

DIGEST = "1d2de3ea174d92a67ec01676f521eb52fe497444fda0b473f6b8eb6ad3580541"
# Nominal insertions registered from T-2797's after.py. Clock seconds only.
HOLES = {
    "Asgeir": [(66.8, 2031), (128.4, 2031)],
    "Frederik": [(90.6, 18279), (95.131, 20026)],
    "Kyrri": [(135.372, 273), (136.501, 7532), (151.3, 16567), (168., 2031)],
}
MINUTE = 60
HOUR = 3600
DAY = 24 * HOUR
MARGIN = 2 * HOUR


def intervals(values, select):
    start = 0
    for value, block in groupby(values):
        end = start + sum(1 for _ in block)
        if select(value):
            yield start, end
        start = end


class Tag:
    def __init__(self):
        self.buzz = bytearray()
        self.air = bytearray()
        self.visible = bytearray()
        self.distance = array("d")

    def restore(self, holes):
        pulses = list(intervals(self.air, bool))
        anchor = next(a for a, b in pulses if abs((b - a) / HOUR - 13.7) < 0.1)
        offsets = [(int(hour * HOUR) + 1, seconds) for hour, seconds in holes]
        corrected = lambda i: i + sum(gap for pos, gap in offsets if pos <= i)
        anchor = corrected(anchor)
        self.start = -anchor
        self.edges = [
            (edge - anchor, corrected(edge) - anchor)
            for run in pulses for edge in run
        ]
        self.missing = bytearray(len(self.air))
        for pos, seconds in reversed(offsets):
            visible = self.visible[pos - 1] == self.visible[pos] == 1
            self.missing[pos:pos] = b"\x01" * seconds
            self.buzz[pos:pos] = b"\x00" * seconds
            self.air[pos:pos] = b"\x00" * seconds
            self.visible[pos:pos] = bytes([visible]) * seconds
            self.distance[pos:pos] = array("d", [nan]) * seconds
        self.mask = self.missing[:]

    def quarantine(self, reference):
        expected = {fixed for _, fixed in reference.edges}
        self.clock_ok = len(self.edges) == len({fixed for _, fixed in self.edges})
        self.clock_ok &= all(fixed in expected for _, fixed in self.edges)
        previous = None
        for raw, fixed in self.edges:
            lag = fixed - raw
            if previous is not None and lag != previous[1]:
                first = max(0, previous[0] - self.start)
                last = min(len(self.mask), fixed - self.start + 1)
                self.mask[first:last] = b"\x01" * (last - first)
            previous = fixed, lag
        if previous is not None:
            first = max(0, previous[0] - self.start)
            if any(self.missing[first:]):
                self.mask[first:] = b"\x01" * (len(self.mask) - first)


def load(path):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != DIGEST:
        raise ValueError("Unexpected S2797N source digest")
    tags = {}
    rows = iter(data.splitlines())
    if next(rows).split() != [b"Ind", b"Buzz", b"Seismik", b"Dist_Ship", b"LOS"]:
        raise ValueError("Unexpected S2797N columns")
    for row in rows:
        name, buzz, air, distance, visible = row.split()
        if name not in tags:
            tags[name] = Tag()
        tag = tags[name]
        tag.buzz.append(int(buzz) if buzz in (b"0", b"1") else 2)
        tag.air.append(int(air))
        tag.visible.append(int(visible))
        tag.distance.append(nan if distance == b"NA" else float(distance))
    for name, tag in tags.items():
        tag.restore(HOLES.get(name.decode(), []))
    for tag in tags.values():
        tag.quarantine(tags[b"Helge18"])
    return {name.decode(): tag for name, tag in tags.items()}


def passes_and_periods(tags):
    opportunities = []
    near = set()
    for name, tag in tags.items():
        for a, b in intervals(tag.visible, bool):
            eligible = [t for t in range(max(a, DAY), b) if tag.distance[t] <= 12000]
            if not eligible:
                continue
            closest = min(eligible, key=lambda t: tag.distance[t])
            opportunities.append((name, a, b, closest, eligible[0], eligible[-1]))
            near.update(t + tag.start for t in eligible)
    periods = []
    for second in sorted(near):
        if periods and second - periods[-1][1] < 4 * HOUR:
            periods[-1][1] = second + 1
        else:
            periods.append([second, second + 1])
    return opportunities, periods


def grid(a, b, origin):
    first = a + (origin - a) % MINUTE
    return range(first, b - MINUTE + 1, MINUTE)


def candidates(tag, a, b, closest):
    start = max(a, DAY, closest - MARGIN)
    end = min(b, closest + MARGIN)
    choices = defaultdict(lambda: ([], []))
    rejected = {}
    for i in grid(start, end, -tag.start):
        j = i + MINUTE
        distance = tag.distance[i:j]
        air = tag.air[i]
        departure = i >= closest
        if not departure and j > closest:
            reason = "straddles_closest"
        elif any(tag.missing[i:j]) or any(x > 1 for x in tag.buzz[i:j]):
            reason = "incomplete"
        elif any(not 12000 <= value < 16000 for value in distance):
            reason = "range"
        elif tag.air[i:j].count(air) != MINUTE:
            reason = "airgun_transition"
        elif (distance[-1] <= distance[0] if departure else distance[-1] >= distance[0]):
            reason = "slope"
        else:
            average = median(distance)
            choices[int(average // 1000), air][departure].append((i, average))
            continue
        rejected[i] = reason
    return choices, rejected


def assess_pass(tag, a, b, closest, first_near, last_near, conservative):
    choices, rejected = candidates(tag, a, b, closest)
    eligible = sorted(i for sides in choices.values() for side in sides for i, _ in side)
    lo = min([first_near, *eligible])
    hi = max([last_near + 1, *(i + MINUTE for i in eligible)])
    reason = None
    if conservative and not tag.clock_ok:
        reason = "clock_edges_unresolved"
    elif conservative and any(tag.mask[lo:hi]):
        reason = "ambiguous_time_between_candidate_and_near_segment"
    if reason:
        return [], eligible, rejected, reason

    pairs = []
    used = set()
    for inbound, outbound in choices.values():
        cross = sorted((abs(d_in - d_out), i, j)
                       for i, d_in in inbound for j, d_out in outbound)
        for _, i, j in cross:
            if i in used or j in used:
                continue
            used.update((i, j))
            pairs.append((i, j, int(any(tag.buzz[i:i + MINUTE])),
                          int(any(tag.buzz[j:j + MINUTE]))))
    return sorted(pairs), sorted(set(eligible) - used), rejected, None


def estimate(cells, tag_weights=None, period_weights=None):
    result = []
    for period, by_tag in cells.items():
        values = []
        for tag, value in by_tag.items():
            values.extend([value] * (1 if tag_weights is None else tag_weights.count(tag)))
        if values:
            result.extend([mean(values)] * (1 if period_weights is None
                                            else period_weights.count(period)))
    return mean(result) if result else None


def uncertainty(cells):
    tags = sorted({tag for by_tag in cells.values() for tag in by_tag})
    periods = sorted(cells)
    if len(tags) < 3 or len(periods) < 5:
        return None, None
    rng = Random(2797)
    values = []
    for _ in range(20000):
        drawn_periods = rng.choices(periods, k=len(periods))
        drawn_tags = rng.choices(tags, k=len(tags))
        point = estimate(cells, drawn_tags, drawn_periods)
        if point is not None:
            values.append(point)
    values.sort()
    unsupported = 20000 - len(values)
    if unsupported > 1000:
        return None, unsupported
    interval = []
    for percentile in (0.025, 0.975):
        position = percentile * (len(values) - 1)
        lower = int(position)
        fraction = position - lower
        interval.append(values[lower] + fraction * (values[lower + 1] - values[lower]))
    return interval, unsupported


def calibration(tags, periods, conservative):
    rows = defaultdict(lambda: [0, 0, 0.0, 0])
    for name, tag in tags.items():
        if conservative and not tag.clock_ok:
            continue
        mask = tag.mask if conservative else tag.missing
        reference = defaultdict(lambda: [0, 0])
        nearby = []
        for i in grid(DAY, len(tag.visible), -tag.start):
            j = i + MINUTE
            if any(mask[i:j]) or any(x > 1 for x in tag.buzz[i:j]):
                continue
            common = tag.start + i
            hour = common // HOUR % 24
            active = int(any(tag.buzz[i:j]))
            if all(tag.visible[i:j]) and all(d <= 12000 for d in tag.distance[i:j]):
                period = next(k for k, (a, b) in enumerate(periods) if a <= common < b)
                nearby.append((period, hour, active))
                continue
            left, right = i - MARGIN, j + MARGIN
            if left >= DAY and right <= len(mask) and not any(mask[left:right]):
                if not any(tag.visible[left:right]) and not any(tag.air[i:j]):
                    reference[hour][0] += active
                    reference[hour][1] += 1
        for period, hour, active in nearby:
            target = rows[period, name]
            count, total = reference[hour]
            if not total:
                target[3] += 1
                continue
            target[0] += 1
            target[1] += active
            target[2] += count / total
    return rows


def assess(tags, opportunities, periods, conservative):
    records = []
    cells = defaultdict(lambda: defaultdict(list))
    for name, start, end, closest, first, last in opportunities:
        tag = tags[name]
        clock = closest + tag.start
        period = next(i for i, (a, b) in enumerate(periods) if a <= clock < b)
        pairs, unmatched, rejected, reason = assess_pass(
            tag, start, end, closest, first, last, conservative
        )
        records.append(dict(tag=name, period=period, closest=closest, pairs=pairs,
                            unmatched=unmatched, rejected=rejected, reason=reason))
        if pairs:
            cells[period][name].append(mean(o - i for _, _, i, o in pairs))
    grouped = {period: {name: mean(stats) for name, stats in tags.items()}
               for period, tags in cells.items()}
    subject_names = sorted({name for names in grouped.values() for name in names})
    interval, unsupported = uncertainty(grouped)
    by_period_tag = calibration(tags, periods, conservative)
    counts = tuple(sum(x[i] for x in by_period_tag.values()) for i in range(4))
    pairs = [pair for r in records for pair in r["pairs"]]
    summary = dict(
        total_passes=len(records), passes=sum(bool(r["pairs"]) for r in records),
        tags=len(subject_names), periods=len(grouped), pairs=len(pairs),
        approach=sum(i for _, _, i, _ in pairs), departure=sum(o for _, _, _, o in pairs),
        approach_only=sum(i and not o for _, _, i, o in pairs),
        departure_only=sum(o and not i for _, _, i, o in pairs),
        effect=estimate(grouped), interval=interval, bootstrap_unsupported=unsupported,
        period_effects={period: mean(tags.values()) for period, tags in grouped.items()},
        depart_without_period=[estimate({p: t for p, t in grouped.items() if p != period})
                               for period in sorted(grouped)],
        depart_without_tag=[estimate(grouped, [t for t in subject_names if t != name])
                            for name in subject_names],
        calibration=counts,
        calibration_without_period=[
            [sum(v[i] for (p, _), v in by_period_tag.items() if p != period) for i in (1, 2)]
            for period in sorted({p for p, _ in by_period_tag})
        ],
        calibration_without_tag=[
            [sum(v[i] for (_, t), v in by_period_tag.items() if t != name) for i in (1, 2)]
            for name in sorted({t for _, t in by_period_tag})
        ],
    )
    return summary, records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("--cases", type=Path)
    args = parser.parse_args()
    tags = load(args.data)
    opportunities, periods = passes_and_periods(tags)
    result = {}
    for key, conservative in (("conservative", True), ("nominal", False)):
        summary, records = assess(tags, opportunities, periods, conservative)
        result[key] = dict(summary=summary, records=records)
        print(key, json.dumps(summary, sort_keys=True))
    if args.cases:
        args.cases.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n",
                              encoding="utf-8")


if __name__ == "__main__":
    main()

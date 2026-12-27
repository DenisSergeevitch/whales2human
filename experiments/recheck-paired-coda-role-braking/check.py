"""Independent graphs, pressure windows, match search and weighting for the primary contrast."""
from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal, ROUND_CEILING, ROUND_FLOOR
from hashlib import sha256
from itertools import combinations
import json
from math import isclose, isfinite
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score


@dataclass
class Event:
    day: str
    donor: score.Mark
    recipient: score.Mark
    time: Decimal
    sign: tuple
    state: tuple
    values: tuple
    lead: tuple
    burst: int = 0

    @property
    def stretched(self):
        return self.recipient.gaps[3] > self.recipient.gaps[2]

    @property
    def key(self):
        return self.day, self.recipient.tag, self.sign


def graph(first, second, offset):
    all_marks = sorted(first + second, key=lambda mark: mark.line)
    candidates = [[] for _ in all_marks]
    conflict = set()
    for i, left in enumerate(all_marks):
        left_count = len(left.gaps)
        if not 2 <= left_count <= 40 or not all(g.is_finite() and g > 0 for g in left.gaps):
            continue
        for j in range(i + 1, len(all_marks)):
            right = all_marks[j]
            if left.tag == right.tag or left_count != len(right.gaps):
                continue
            if not all(h.is_finite() and h > 0 and abs(g - h) <= score.EPS
                       for g, h in zip(left.gaps, right.gaps)):
                continue
            if left.role == right.role == "A":
                conflict.update((i, j))
            origin = offset if left.tag == first[0].tag else -offset
            lag = right.start - left.start - origin
            if -score.CLOCK <= lag <= score.CLOCK and abs(
                    lag + sum(right.gaps) - sum(left.gaps)) <= score.CLOCK:
                candidates[i].append(j)
                candidates[j].append(i)
    have_wearers = all(any(m.role == "A" for m in calls) for calls in (first, second))
    if not have_wearers:
        return
    for i, donor in enumerate(all_marks):
        if donor.role != "A" or i in conflict or len(donor.gaps) != 4 or len(candidates[i]) != 1:
            continue
        j = candidates[i][0]
        recipient = all_marks[j]
        if (recipient.role == "B" and len(candidates[j]) == 1
                and (donor.gaps[3] > donor.gaps[2]) == (recipient.gaps[3] > recipient.gaps[2])):
            yield donor, recipient


def pressure_window(samples, end):
    early = median(samples[end - 49:end - 39])
    late = median(samples[end - 9:end + 1])
    return late - early


def independently_measure(day, a, b, first, offset, samples):
    end = b.start + sum(b.gaps) + 1
    b_time_shift = Decimal(0) if b.tag == first else offset
    time = end - b_time_shift
    state, signs, outcomes, leads = [], [], [], []
    for number, mark in enumerate((a, b)):
        trace = samples[mark.tag]
        h = int(((mark.start - Decimal("0.8")) * 10).to_integral_value(rounding=ROUND_CEILING)) - 1
        zone = Decimal(0) if mark.tag == first else offset
        k = int(((time + zone) * 10).to_integral_value(rounding=ROUND_FLOOR)) + 50
        if h < 149 or h >= len(trace) or k < h + 50 or not all(
                isfinite(x) for x in trace[h - 149:h + 1]):
            return None
        previous, middle, recent = (pressure_window(trace, h - lag) for lag in (100, 50, 0))
        direction = (recent > 0) - (recent < 0)
        if direction == 0:
            return None
        projected = direction * (middle - recent)
        state.extend((recent, projected, trace[h]))
        signs.append(direction)
        leads.append(direction * (2 * middle - previous - recent))
        variants = []
        for shift in (-5, 0, 5):
            t = k + (shift if number == 0 else 0)
            if t >= len(trace) or not all(isfinite(x) for x in trace[h + 1:t + 1]):
                variants.append(None)
                continue
            d = pressure_window(trace, t)
            variants.append(direction * (recent - d) - (t - h) / 50 * projected)
        outcomes.append(variants)
    return Event(day, a, b, time, tuple(signs), tuple(state), tuple(zip(*outcomes)), tuple(leads))


def select(events):
    last = None
    burst = 0
    for event in sorted(events, key=lambda item: (item.day, item.time, item.recipient.line)):
        if last is None or event.day != last.day or event.time - last.time >= 5:
            burst += 1
        event.burst = burst
        last = event
    edges = []
    for left, right in combinations(events, 2):
        if left.key != right.key or left.stretched == right.stretched:
            continue
        gap = abs(left.time - right.time)
        if gap < 5 or gap > 60:
            continue
        scaled = [(x - y) / z for x, y, z in zip(left.state, right.state, score.SCALE)]
        edges.append((sum(v * v for v in scaled), gap,
                      left if left.stretched else right, right if left.stretched else left))
    matches = []
    while edges:
        _, _, s, o = min(edges, key=lambda p: (p[0], p[1], p[2].recipient.line, p[3].recipient.line))
        matches.append((s, o))
        used = {s.recipient.line, o.recipient.line}
        edges = [edge for edge in edges if all(e.recipient.line not in used for e in edge[2:])]
    return matches


def values(row, index):
    return row.lead if index is None else row.values[index]


def replay_matches(matches, index, plant=False):
    rows = []
    incident = Counter()
    for s, o in matches:
        left, right = values(s, index), values(o, index)
        if None in (*left, *right):
            continue
        a = left[0] - right[0]
        b = left[1] - right[1] + (0.10 if plant else 0)
        rows.append((s, o, (b, a, b - a)))
        incident[s.day, s.burst] += 1
        incident[o.day, o.burst] += 1
    totals = defaultdict(lambda: [0.0, 0.0, 0.0])
    day_count = Counter(day for day, _ in incident)
    for s, o, delta in rows:
        weight = (1 / incident[s.day, s.burst] + 1 / incident[o.day, o.burst]) / day_count[s.day]
        for coordinate in range(3):
            totals[s.day][coordinate] += weight * delta[coordinate]
    mean = [sum(row[i] for row in totals.values()) / len(totals) for i in range(3)] if totals else None
    return mean, len(rows), len(incident), dict(totals)


def replay_broader(events, mode):
    """Use event-level contrast weights instead of differences of class means."""
    strata = defaultdict(list)
    for event in events:
        if None not in event.values[1]:
            strata[event.key].append(event)
    days = defaultdict(list)
    counts = {}
    for (day, tag, signs), cases in strata.items():
        cases.sort(key=lambda event: (event.time, event.recipient.line))
        flags = [event.stretched for event in cases]
        n = Counter(flags)
        if len(n) != 2:
            continue
        counts["/".join(map(str, (day, tag, *signs)))] = [n[False], n[True]]
        if mode == "rotated":
            flags = flags[-1:] + flags[:-1]
        parts = [[], [], []]
        for flag, event in zip(flags, cases):
            a, b = event.lead if mode == "lead" else event.values[1]
            if mode == "planted" and event.stretched:
                b += 0.10
            weight = (1 if flag else -1) / n[flag]
            for i, value in enumerate((b, a, b - a)):
                parts[i].append(value * weight)
        days[day].append([sum(part) for part in parts])
    scores = {day: [sum(v[i] for v in rows) / len(rows) for i in range(3)]
              for day, rows in days.items()}
    aggregate = [sum(v[i] for v in scores.values()) / len(scores) for i in range(3)] if scores else None
    return aggregate, scores, counts

def equal(actual, expected):
    if actual is None or expected is None:
        if actual != expected:
            raise AssertionError((actual, expected))
    elif not all(isclose(a, b, rel_tol=1e-11, abs_tol=1e-11) for a, b in zip(actual, expected)):
        raise AssertionError((actual, expected))


def second_replay(csv_path, folders):
    calls, paths = score.inputs(csv_path, folders)
    # Shared audited pressure decoding and official repairs; all window arithmetic is separate.
    samples = {tag: trace.tolist() for tag, trace in score.pressure(paths).items()}
    count, events = Counter(), []
    for day, first, second, offset in score.DEPS:
        for donor, recipient in graph(calls[first], calls[second], offset):
            count[day] += 1
            event = independently_measure(day, donor, recipient, first, offset, samples)
            if event is not None:
                events.append(event)
    return count, events, select(events)


def main(csv_path, folders):
    count, events, matches = second_replay(csv_path, folders)
    baseline = score.run(csv_path, folders)
    observed_frozen = sorted((s.recipient.line, o.recipient.line) for s, o in matches)
    digest = sha256("".join(f"{s},{o}\n" for s, o in observed_frozen).encode()).hexdigest()
    assert digest == baseline["match_key_sha256"]
    assert len(matches) == baseline["frozen_matches"]
    observed_history = Counter((event.day, event.stretched) for event in events)
    for day, flow in baseline["flow"].items():
        assert count[day] == flow.get("five_click_links", 0)
        for flag in (False, True):
            assert observed_history[day, flag] == flow.get(f"history_eligible_{int(flag)}", 0)
    matched, n, bursts, dates = replay_matches(matches, 1)
    assert n == baseline["complete_matches"] and bursts == baseline["matched"]["bursts"]
    equal(matched, baseline["matched"]["means"])
    assert dates.keys() == baseline["matched"]["dates"].keys()
    for day, vector in dates.items():
        equal(vector, baseline["matched"]["dates"][day])
    complete = [(s, o) for s, o in matches if None not in (*s.values[1], *o.values[1])]
    other = {}
    for name, index, plant in (("lead", None, False), ("planted", 1, True),
                               ("shift_A_minus_5_ticks", 0, False), ("shift_A_plus_5_ticks", 2, False)):
        means, size, _, _ = replay_matches(complete, index, plant=plant)
        equal(means, baseline[name]["means"])
        assert size == baseline[name].get("matches", n)
        other[name] = means
    broader = {}
    for mode, expected in baseline["broader"].items():
        means, dates, counts = replay_broader(events, mode)
        assert counts == expected["mixed_strata"] and dates.keys() == expected["dates"].keys()
        equal(means, expected["means"])
        for day, vector in dates.items():
            equal(vector, expected["dates"][day])
        broader[mode] = means
    return {"links_by_date": dict(count), "history_eligible": len(events),
            "frozen": len(matches), "complete": n, "bursts": bursts,
            "match_key_sha256": digest, "means": matched, "other": other, "broader": broader, "agrees": True}


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("usage: check.py RETAG_CSV MAT_DIR OTHER_MAT_DIR")
    print(json.dumps(main(Path(sys.argv[1]), list(map(Path, sys.argv[2:]))),
                     indent=2, sort_keys=True, allow_nan=False))

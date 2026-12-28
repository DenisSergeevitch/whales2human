"""Read the pinned dates and compare pre-mark and post-issue changes."""
import csv
import json
import sys
from collections import Counter
from dataclasses import dataclass
from hashlib import sha256
from itertools import product
from math import ceil, floor, isfinite
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.io import loadmat

DATES = (
    ('2015-03-19', '078a', '078c', -2466.838),
    ('2015-03-31', '090a', '090b', -1449.715),
    ('2015-04-01', '091a', '091b', -2000.202),
)
PINS = (
    '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856',
    'd5ddb1935a153bfd8e9d95d2ba59e22f3a9465989e3c7f15a3b68f5ace7a011c',
    '88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704',
    '3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371',
    '277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8',
    'f8a49612a76605918ee1876c7d5b16911c81ad5a3e2c3ced080f019aa879d82e',
    'b7baa5cc481c90b2492d3cb0ade81c56fd33735ef0a8d885e965e5388c059853',
)
TAG_BOUNDS = {
    '078a': (0, 355380), '078c': (0, 361430),
    '090a': (0, 368510), '090b': (0, 324230),
    '091a': (0, 315040), '091b': (53730, 295000),
}
FAULTS = {'078a': ((0, 12), (39991, 39991)), '090b': ((0, 10),), '091b': ((0, 11),)}


@dataclass(frozen=True)
class Mark:
    line: int
    tag: str
    start: float
    end: float
    gaps: tuple
    role: str


@dataclass(frozen=True)
class Event:
    caller: Mark
    measured: Mark
    prior_a: Mark
    prior_b: Mark
    quick: bool
    early: int
    issue: int
    offset: float

    @property
    def lines(self):
        return self.caller.line, self.measured.line


@dataclass(frozen=True)
class History:
    event: Event
    bout: int
    run: int
    phase: tuple
    depth: tuple
    fraction: tuple


def load(paths):
    tags = tuple(TAG_BOUNDS)
    if len(paths) != len(PINS):
        raise SystemExit('Supply RETAG MAT078A MAT078C MAT090A MAT090B MAT091A MAT091B.')
    for path, pin in zip(paths, PINS):
        with Path(path).open('rb') as source:
            if sha256(source.read()).hexdigest() != pin:
                raise ValueError(f'Wrong input version for {Path(path).name}')
    records = {tag: [] for tag in tags}
    with open(paths[0], newline='', encoding='utf-8-sig') as source:
        for i, row in enumerate(csv.DictReader(source), 2):
            tag = row['Tag'].removeprefix('sw')
            if tag not in records:
                continue
            count = int(row['nClicks'])
            if not 3 <= count <= 41:
                continue
            gaps = tuple(float(row[f'ICI{k}']) for k in range(1, count))
            role_key = row['Focal'], row['Whale']
            role = 'unknown'
            if role_key == ('1.0', '1'):
                role = 'A'
            if role_key[0] == '0.0' and role_key[1] not in ('', '1'):
                role = 'B'
            start = float(row['TsTo'])
            records[tag].append(Mark(i, tag, start, start + sum(gaps), gaps, role))
    if not all(records.values()):
        raise ValueError('Missing one or more pinned annotation tags')
    signals = {}
    for tag, path in zip(tags, paths[1:]):
        mat = loadmat(path, squeeze_me=True, variable_names=['p', 'A', 'fs'])
        depth, accel = mat['p'].astype(float), mat['A'].astype(float)
        if mat['fs'] != 10 or accel.shape != (len(depth), 3):
            raise ValueError(f'Invalid pressure or acceleration sampling on {tag}')
        for lo, hi in FAULTS.get(tag, ()):
            depth[lo:hi + 1] = np.nan
        signals[tag] = depth, accel
    return records, signals


def cohort(records, first, second, offset):
    x, y = records[first], records[second]
    candidates = [
        (a, b) for a, b in product(x, y)
        if len(a.gaps) == len(b.gaps)
        and all(u > 0 and v > 0 and abs(u - v) <= 0.002000000001 for u, v in zip(a.gaps, b.gaps))
    ]
    disputed = {m for a, b in candidates if a.role == b.role == 'A' for m in (a, b)}
    edges = [(a, b) for a, b in candidates
             if max(abs(b.start - a.start - offset), abs(b.end - a.end - offset)) <= .5]
    degree = Counter(m for edge in edges for m in edge)
    both_credited = all(any(m.role == 'A' for m in records[tag]) for tag in (first, second))
    pairs = []
    for a, b in edges:
        if (degree[a] != 1 or degree[b] != 1 or {a.role, b.role} != {'A', 'B'}
                or a in disputed or b in disputed or len(a.gaps) != 4 or not both_credited):
            continue
        pairs.append((a, b) if a.role == 'A' else (b, a))
    events = []
    for a, b in pairs:
        prior = [(x, y) for x, y in pairs if x.tag == a.tag
                 and 0 <= a.start - x.end <= 60 and y.end <= b.start]
        if not prior:
            continue
        x, y = max(prior, key=lambda p: (p[0].end, p[0].line, p[1].line))
        events.append(Event(a, b, x, y, a.start - x.end < 5,
                            ceil(10 * y.start) - 6, floor(10 * (b.end + 1)),
                            offset if b.tag == second else 0.0))
    return len(edges), len(pairs), events


def bout_ids(events):
    spans = [(e.early - 99 - 10 * e.offset, e.issue + 50 - 10 * e.offset, e.lines) for e in events]
    ids, end, bout = {}, -float('inf'), 0
    for start, stop, lines in sorted(spans):
        if start > end:
            bout += 1
        ids[lines] = bout
        end = max(end, stop)
    return ids


def fraction(accel, end, magnitude):
    values = accel[end - 49:end + 1]
    if not np.isfinite(values).all():
        return None
    if magnitude:
        values = np.linalg.norm(values, axis=1, keepdims=True)
    values = values - values[0]
    total = np.square(values - values.mean(axis=0)).sum()
    if total == 0:
        return None
    blocks = values.reshape(5, 10, -1)
    return float(np.square(blocks - blocks.mean(axis=1, keepdims=True)).sum() / total)


def tag_covers(mark):
    low, high = TAG_BOUNDS[mark.tag]
    return low <= 10 * mark.start <= 10 * mark.end < high


def clock_covers(event, day, start, end):
    boundaries = {
        '2015-03-19': {'078a': 18812.838, '078c': 16346},
        '2015-04-01': {'091a': 6432, '091b': 4431.798},
    }
    if day not in boundaries:
        return True
    boundary = boundaries[day]
    marks = (event.caller, event.measured, event.prior_a, event.prior_b)
    if day == '2015-03-19':
        return end / 10 < boundary[event.measured.tag] and all(
            mark.end < boundary[mark.tag] for mark in marks)
    return start / 10 > boundary[event.measured.tag] and all(
        mark.start > boundary[mark.tag] for mark in marks)


def target_available(event, shift, signals):
    tag = event.measured.tag
    end = event.issue + shift + 50
    return end < min(len(signals[tag][1]), TAG_BOUNDS[tag][1])


def history(event, bout, day, shift, magnitude, signals):
    tag = event.measured.tag
    e, t = event.early + shift, event.issue + shift
    start = e - 99
    depth, accel = signals[tag]
    low, high = TAG_BOUNDS[tag]
    if not all(map(tag_covers, (event.caller, event.prior_a, event.measured, event.prior_b))):
        return 'mark_outside_attachment', None
    if not clock_covers(event, day, start, t + 50):
        return 'known_clock_discontinuity', None
    if start < low or t >= min(high, len(depth)):
        return 'history_outside_attachment', None
    before = t
    while before >= low and isfinite(depth[before]) and depth[before] >= 20:
        before -= 1
    if before < low or not isfinite(depth[before]) or t - before < 100 or start <= before:
        return 'no_common_observed_pressure_run', None
    ends = e - 50, t
    depth_end = tuple(float(depth[i]) for i in ends)
    velocity = tuple((depth[i] - depth[i - 49]) / 4.9 for i in ends)
    phase = tuple((int(v > .10) - int(v < -.10)) for v in velocity)
    baseline = tuple(fraction(accel, i, magnitude) for i in ends)
    if None in baseline:
        return 'invalid_history_fraction', None
    return None, History(event, bout, before + 1, phase, depth_end, baseline)


def select(histories):
    edges = []
    rejected = Counter()
    for quick, slow in product((h for h in histories if h.event.quick),
                               (h for h in histories if not h.event.quick)):
        if quick.bout == slow.bout:
            rejected['same_bout'] += 1
            continue
        if quick.event.measured.tag != slow.event.measured.tag or quick.run != slow.run:
            rejected['different_tag_or_run'] += 1
            continue
        if quick.phase != slow.phase:
            rejected['different_phase'] += 1
            continue
        issue_gap = abs(quick.event.issue - slow.event.issue)
        if issue_gap > 600 or max(abs(a - b) for a, b in zip(quick.depth, slow.depth)) > 10:
            rejected['outside_time_or_depth_caliper'] += 1
            continue
        differences = tuple(abs(a - b) for a, b in zip(quick.fraction, slow.fraction))
        if max(differences) > .10:
            rejected['outside_history_caliper'] += 1
            continue
        ordering = sum(differences), issue_gap, quick.event.lines, slow.event.lines
        edges.append((ordering, quick, slow))
    used, selected = set(), []
    for _, quick, slow in sorted(edges):
        if quick.bout not in used and slow.bout not in used:
            selected.append((quick, slow))
            used.update((quick.bout, slow.bout))
    return len(edges), selected, rejected


def evaluate(day, events, signals, shift, magnitude, details):
    bouts = bout_ids(events)
    accepted, excluded = [], Counter()
    for event in events:
        reason, row = history(event, bouts[event.lines], day, shift, magnitude, signals)
        if reason:
            excluded[reason, event.quick] += 1
            details.append(('history_exclusion', event.lines, reason))
        else:
            accepted.append(row)
    edges, selected, rejected = select(accepted)
    matched = {row.event.lines for pair in selected for row in pair}
    for row in accepted:
        if row.event.lines not in matched:
            details.append(('unmatched', row.event.lines, row.bout))
    differences = []
    for pair in selected:
        changes = []
        for row in pair:
            event = row.event
            if not target_available(event, shift, signals):
                changes = []
                break
            accel = signals[event.measured.tag][1]
            targets = (fraction(accel, event.early + shift, magnitude),
                       fraction(accel, event.issue + shift + 50, magnitude))
            if None in targets:
                changes = []
                break
            changes.append(tuple(target - start for target, start in zip(targets, row.fraction)))
        ids = tuple(row.event.lines for row in pair)
        if changes:
            early, late = (a - b for a, b in zip(*changes))
            differences.append((early, late, late - early))
            details.append(('scored', ids, early, late))
        else:
            details.append(('missing_target', ids))
    return {
        'bouts': len(set(bouts.values())),
        'eligible_bouts': len({row.bout for row in accepted}),
        'eligible_quick_slow': [sum(row.event.quick == quick for row in accepted) for quick in (True, False)],
        'excluded': {f'{reason}:{int(quick)}': n for (reason, quick), n in sorted(excluded.items())},
        'failed_edge_guards': dict(sorted(rejected.items())),
        'edges': edges, 'matched': len(selected), 'complete': len(differences),
        'contrast': list(map(mean, zip(*differences))) if differences else None,
        'later_minus_early_wins_ties_losses': [
            sum((value < 0 if sign < 0 else value == 0 if sign == 0 else value > 0)
                for _, _, value in differences) for sign in (-1, 0, 1)],
    }


def summary(rows):
    observed = {day: row['contrast'] for day, row in rows.items() if row['complete']}
    if not observed:
        return None
    gains = tuple(values[2] for values in observed.values())
    return {
        'equal_date': list(map(mean, zip(*observed.values()))),
        'omit_date': {day: mean(other[2] for key, other in observed.items() if key != day)
                      for day in observed} if len(observed) > 1 else {},
        'sign_flips': sorted(mean(sign * gain for sign, gain in zip(signs, gains))
                             for signs in product((-1, 1), repeat=len(gains))),
    }


def main(paths):
    records, signals = load(paths)
    all_details, results, cohort_counts = {}, {}, {}
    cohorts = {}
    for day, first, second, offset in DATES:
        edges, links, events = cohort(records, first, second, offset)
        cohorts[day] = events
        cohort_counts[day] = [edges, links, sum(e.quick for e in events), sum(not e.quick for e in events)]
    for name, shift, magnitude in (('nominal', 0, False), ('earlier', -5, False),
                                   ('later', 5, False), ('magnitude', 0, True)):
        details = {day: [] for day in cohorts}
        rows = {day: evaluate(day, events, signals, shift, magnitude, details[day])
                for day, events in cohorts.items()}
        results[name] = {'dates': rows, 'summary': summary(rows)}
        all_details[name] = details
    # Source-line locators are written only if replay stdout is explicitly saved privately.
    return {'cohort': cohort_counts, 'results': results}, all_details


if __name__ == '__main__':
    aggregate, private = main(sys.argv[1:])
    print(json.dumps({'aggregate': aggregate, 'private': private}, indent=2))

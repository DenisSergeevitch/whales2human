"""Verify linked opportunities, matching and variance ratios independently."""
from collections import Counter, defaultdict
from itertools import combinations
from math import fsum, isclose
from pathlib import Path
from statistics import mean
import runpy
import sys

import numpy as np

# Shared pinned file reader only. The entry point is run separately for comparison.
primary = runpy.run_path(str(Path(__file__).with_name('score.py')))


def bind(left, right, offset):
    right_by_count = defaultdict(list)
    for mark in right:
        if min(mark.gaps) > 0:
            right_by_count[len(mark.gaps)].append(mark)
    valid, double_credit = {}, set()
    for a in left:
        if min(a.gaps) <= 0:
            continue
        for b in right_by_count[len(a.gaps)]:
            if max(map(abs, (g - h for g, h in zip(a.gaps, b.gaps)))) > .002000000001:
                continue
            if a.role == b.role == 'A':
                double_credit.update((a.line, b.line))
            if all(abs(delta - offset) <= .5 for delta in (b.start - a.start, b.end - a.end)):
                valid[a.line, b.line] = a, b
    degree = Counter(line for edge in valid for line in edge)
    matches = []
    if any(mark.role == 'A' for mark in left) and any(mark.role == 'A' for mark in right):
        for (i, j), (a, b) in valid.items():
            if (degree[i] == degree[j] == 1 and not {i, j}.intersection(double_credit)
                    and len(a.gaps) == 4 and sorted((a.role, b.role)) == ['A', 'B']):
                matches.append((a, b) if a.role == 'A' else (b, a))
    return len(valid), matches


def opportunities(marks, second, offset):
    cases = []
    for a, b in marks:
        for x, y in sorted(marks, key=lambda link: (link[0].end, link[0].line, link[1].line), reverse=True):
            spacing = a.start - x.end
            if a.tag == x.tag and 0 <= spacing <= 60 and y.end <= b.start:
                early = int(np.ceil(y.start * 10)) - 6
                issue = int(np.floor((b.end + 1) * 10))
                cases.append((a, b, x, y, spacing < 5, early, issue,
                              offset if b.tag == second else 0.0))
                break
    return cases


def group_components(cases):
    bounds = [(early - 99 - offset * 10, issue + 50 - offset * 10)
              for _, _, _, _, _, early, issue, offset in cases]
    labels = list(range(len(bounds)))
    for i, j in combinations(range(len(bounds)), 2):
        l, r = bounds[i]
        a, b = bounds[j]
        if l <= b and a <= r:
            old = labels[j]
            labels = [labels[i] if value == old else value for value in labels]
    return labels


def ratio(values, magnitude):
    if values.shape != (50, 3) or not np.all(np.isfinite(values)):
        return None
    if magnitude:
        values = np.sqrt(np.sum(values * values, axis=1))[:, None]
    separation = (values[:, None, :] - values[None, :, :]) ** 2
    denominator = float(np.sum(separation))
    if denominator == 0:
        return None
    within = fsum(float(np.sum(separation[i:i + 10, i:i + 10])) for i in range(0, 50, 10))
    return 5 * within / denominator


def acceptable(case, day, samples, shift, magnitude):
    a, b, x, y, quick, e, t, _ = case
    e, t = e + shift, t + shift
    start, end = e - 99, t + 50
    dep, acc = samples[b.tag]
    start_on, stop_on = primary['TAG_BOUNDS'][b.tag]
    for mark in (a, b, x, y):
        lo, hi = primary['TAG_BOUNDS'][mark.tag]
        if min(mark.start, mark.end) * 10 < lo or max(mark.start, mark.end) * 10 >= hi:
            return None
    if start < start_on or t >= min(len(dep), stop_on):
        return None
    if day == '2015-03-19':
        cutoff = {'078a': 18812.838, '078c': 16346}
        if max(end / 10 - cutoff[b.tag], *(m.end - cutoff[m.tag] for m in (a, b, x, y))) >= 0:
            return None
    if day == '2015-04-01':
        cutoff = {'091a': 6432, '091b': 4431.798}
        if min(start / 10 - cutoff[b.tag], *(m.start - cutoff[m.tag] for m in (a, b, x, y))) <= 0:
            return None
    below = np.flatnonzero(~(dep[start_on:t + 1] >= 20))
    if not below.size:
        return None
    boundary = int(below[-1]) + start_on
    if not np.isfinite(dep[boundary]) or start <= boundary or t - boundary < 100:
        return None
    positions = e - 50, t
    state = tuple(float(dep[i]) for i in positions)
    rates = [(dep[i] - dep[i - 49]) / 4.9 for i in positions]
    phases = tuple(-1 if rate < -.10 else 1 if rate > .10 else 0 for rate in rates)
    histories = tuple(ratio(acc[i - 49:i + 1], magnitude) for i in positions)
    if None in histories:
        return None
    return (b.tag, boundary + 1, phases), state, histories


def independently_match(day, cases, spans, signals, shift, magnitude):
    by_stratum = defaultdict(list)
    for idx, case in enumerate(cases):
        result = acceptable(case, day, signals, shift, magnitude)
        if result is not None:
            key, pressure, baseline = result
            by_stratum[key].append((idx, pressure, baseline))
    candidates = {}
    for stratum in by_stratum.values():
        for q, s in combinations(stratum, 2):
            if not cases[q[0]][4]:
                q, s = s, q
            qi, qp, qr = q
            si, sp, sr = s
            first, second = cases[qi], cases[si]
            separation = abs(first[6] - second[6])
            dist = [abs(h - k) for h, k in zip(qr, sr)]
            if (first[4] and not second[4] and spans[qi] != spans[si] and separation <= 600
                    and max(abs(h - k) for h, k in zip(qp, sp)) <= 10 and max(dist) <= .10):
                key = (sum(dist), separation, (first[0].line, first[1].line),
                       (second[0].line, second[1].line))
                candidates[key] = qi, si, qr, sr
    # Histories and locator keys are all the matcher reads. Targets are absent.
    occupied, pairs = set(), []
    for key in sorted(candidates):
        q, s, qr, sr = candidates[key]
        if not occupied.intersection((spans[q], spans[s])):
            pairs.append((key[-2:], q, s, qr, sr))
            occupied.update((spans[q], spans[s]))
    eligible = sum(len(group) for group in by_stratum.values())
    return len(candidates), pairs, eligible


def differences(pairs, cases, samples, shift, magnitude):
    out, matched_locs = [], []
    for loc, q, s, qr, sr in pairs:
        transitions = []
        for index, start_fractions in ((q, qr), (s, sr)):
            _, b, _, _, _, early, issue, _ = cases[index]
            acc = samples[b.tag][1]
            e, t = early + shift, issue + shift + 50
            targets = (ratio(acc[e - 49:e + 1], magnitude), ratio(acc[t - 49:t + 1], magnitude))
            if None in targets or t >= primary['TAG_BOUNDS'][b.tag][1]:
                break
            transitions.append([targets[j] - start_fractions[j] for j in range(2)])
        if len(transitions) == 2:
            early, later = (x - y for x, y in zip(*transitions))
            out.append((early, later, later - early))
        matched_locs.append(loc)
    return out, matched_locs


def main(paths):
    reference, reference_details = primary['main'](paths)
    records, signals = primary['load'](paths)
    for day, a, b, offset in primary['DATES']:
        edges, marks = bind(records[a], records[b], offset)
        cases = opportunities(marks, b, offset)
        cases.sort(key=lambda case: (case[0].line, case[1].line))
        _, _, events = primary['cohort'](records, a, b, offset)
        counts = [edges, len(marks), sum(c[4] for c in cases), sum(not c[4] for c in cases)]
        assert counts == reference['cohort'][day], (day, counts)
        spans = group_components(cases)
        for mode, shift, magnitude in (('nominal', 0, False), ('earlier', -5, False),
                                       ('later', 5, False), ('magnitude', 0, True)):
            n_edges, pairs, eligible = independently_match(day, cases, spans, signals, shift, magnitude)
            contrasts, ids = differences(pairs, cases, signals, shift, magnitude)
            row = reference['results'][mode]['dates'][day]
            assert eligible == sum(row['eligible_quick_slow']), (day, mode)
            for case, event in zip(cases, sorted(events, key=lambda item: item.lines)):
                a_mark, b_mark, *_ = case
                assert (a_mark.line, b_mark.line) == event.lines
                independent = acceptable(case, day, signals, shift, magnitude)
                _, baseline = primary['history'](event, 0, day, shift, magnitude, signals)
                assert (independent is None) == (baseline is None), event.lines
                if independent is not None:
                    assert all(isclose(a, b, abs_tol=1e-12)
                               for a, b in zip(independent[-1], baseline.fraction)), event.lines
            assert (len(set(spans)), n_edges, len(pairs), len(contrasts)) == (
                row['bouts'], row['edges'], row['matched'], row['complete']), (day, mode)
            primary_locs = {loc for kind, loc, *_ in reference_details[mode][day]
                            if kind in ('scored', 'missing_target')}
            assert set(ids) == primary_locs, (day, mode)
            if contrasts:
                assert all(isclose(x, y, abs_tol=1e-12)
                           for x, y in zip(map(mean, zip(*contrasts)), row['contrast'])), (day, mode)
            print(day, mode, 'linked', len(marks), 'with prior', len(cases),
                  'bouts', len(set(spans)), 'edges', n_edges, 'matched', len(pairs), 'complete', len(contrasts))
    print('Independent opportunity, bout, matching and contrast checks passed.')


if __name__ == '__main__':
    main(sys.argv[1:])

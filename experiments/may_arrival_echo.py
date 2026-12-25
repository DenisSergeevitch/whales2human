"""Delayed-copy positive control for the 52 unresolved #988 pairs."""
import argparse
import csv
import sys
from collections import Counter
from contextlib import ExitStack
from itertools import product
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import may_arrival_order as base  # noqa: E402

DELAYS = (180, 300, 420)
GAINS = (5, 8, 9, 10, -5, -8, -9, -10)  # signed tenths of PCM amplitude
GRID = [(0, 0), *product(DELAYS, GAINS)]
FLOOR = 172672249 / 216604069
DATES = ('sw140', 'sw143')


def mixture(context, delay, gain):
    """Last 1,201 samples, with the actual preceding waveform for causal delay."""
    assert 0 <= delay <= context.shape[1] - 1201
    x = context.astype(np.int64)
    start = x.shape[1] - 1201 - delay
    return 10*x[:, -1201:] + gain*x[:, start:start+1201]


def detect(windows):
    """The detector gets only mixed samples. Last two windows are the controls."""
    e = np.array([base.profile(x, 600) for x in windows])
    maxima = e[:3].max(axis=1)
    assert min(maxima) > 0
    later = np.minimum(e[1]/maxima[1], e[2]/maxima[2])
    picks = base.winners(np.minimum(e[0]/maxima[0], later))
    controls = [float(np.minimum(row/maxima[0], later).max()) for row in e[3:]]
    return picks, controls


def accepted(picks):
    return sorted(k for k, score in picks if score > FLOOR)


def outcome(choices, delay):
    if not all(choices):
        return 'incomplete'
    errors = [abs(v[1]-v[0]-delay) for v in choices if len(v) == 2]
    if not errors:
        return 'single'
    if min(errors) == 0:
        return 'exact'
    return 'near' if min(errors) <= 15 else 'other'


def test():
    # A 31-sample rectangular pulse has a unique maximum in the energy window.
    x = np.zeros((5, 1621), dtype=np.int16)
    x[:3, 1005:1036] = -32768
    x[3, -1] = 123
    for d, g in GRID + [(120, 10), (121, 10)]:
        y = mixture(x, d, g)
        assert y[3, 0] == 0 and y[0, 600] == -327680
        picks, _ = detect(y)
        if d == 120:
            # k=120 is forbidden. The neighboring window retains 30/31 of the energy.
            assert accepted(picks) == [0, 121]
            assert outcome((accepted(picks), [0]), d) == 'near'
        else:
            assert accepted(picks) == ([0, d] if abs(g) >= 9 else [0])
    assert outcome(([0], [20, 320]), 300) == 'exact'
    assert outcome(([0], [20, 305]), 300) == 'near'
    assert outcome(([0], [20, 304]), 300) == 'other'
    assert outcome(([], [20, 320]), 300) == 'incomplete'
    assert accepted([(1, FLOOR)]) == []
    print('synthetic tests passed')


def cohort(root, sheets):
    others = {f: [r for r in rs if r.role == 0] for f, rs in sheets.items()}
    pairs = list(base.cases(base.intervals(sheets, False), others))
    assert len(pairs) == 53
    raw, blocked = {}, {}
    for day in DATES:
        peaks, missing, ctrl = base.measure(root, sheets, day)
        if day == 'sw140':
            assert len(ctrl) == 604 and sorted(ctrl)[573] == FLOOR
        assert set(missing.values()) == {'collision'}
        raw.update(peaks)
        blocked.update(missing)
    groups = {}
    for a, b in pairs:
        if a in blocked or b in blocked:
            groups[a, b] = 'blocked'
            continue
        x, y = accepted(raw[a]), accepted(raw[b])
        if len(x)*len(y) > 1:
            assert (a.file, a.line, b.line) == ('sw140b_Coda_11', 15, 16)
            continue
        groups[a, b] = 'single' if x and y else 'empty'
    assert Counter(groups.values()) == {'blocked': 15, 'empty': 26, 'single': 11}
    assert Counter(a.file[:5] for a, _ in groups) == {'sw140': 36, 'sw143': 16}
    return groups, raw


def measure(root, sheets, raw):
    results = {key: {} for key in GRID}
    guard = {key: Counter() for key in GRID}
    for file, rows in sheets.items():
        if not any(r in raw for r in rows):
            continue
        audio, hz = sf.read(root / 'S04' / (file+'.flac'), dtype='int16')
        assert hz == 60000 and audio.ndim == 1
        for r in rows:
            if r not in raw:
                continue
            centers = [base.sample(t) for t in r.times[:3]]
            centers += [centers[0]-1800, centers[0]+1800]
            assert min(centers) >= 1020 and max(centers)+600 < len(audio)
            context = np.stack([audio[c-1020:c+601] for c in centers])
            for key in GRID:
                picks, ctrl = detect(mixture(context, *key))
                results[key][r] = picks
                if key == (0, 0):
                    assert picks == raw[r]
                if file.startswith('sw143'):
                    guard[key]['rows'] += 1
                    guard[key]['best'] += int(bool(accepted(picks)))
                    guard[key]['decoy'] += sum(z > FLOOR for z in ctrl)
    return results, guard


def score(groups, results, guard, details, pick_file):
    ids = {r for pair in groups for r in pair}
    if details:
        details.writerow(['file', 'other', 'wearer', 'original', 'samples', 'gain10',
                          'other_offsets', 'wearer_offsets', 'outcome', 'exact_roles',
                          'anchored_roles', 'wrong_delays', 'class_change'])
    print('D gain10 day blocked incomplete single exact near_only other | '
          'other_exact wearer_exact both_exact anchored_pairs wrong_D:pair_counts '
          '| guard_best guard_decoys guard_ok n_challenged | incomplete_exact')
    for (d, g), calls in results.items():
        if pick_file:
            for r in sorted(ids & set(calls), key=lambda q: (q.file, q.line)):
                (k, u), (j, v) = calls[r]
                pick_file.writerow([r.file, r.line, d, g, k, f'{u:.12f}', j, f'{v:.12f}'])
        for day in DATES:
            counts = Counter()
            for (a, b), group in groups.items():
                if not a.file.startswith(day):
                    continue
                choices = [accepted(calls.get(r, [])) for r in (a, b)]
                state = 'blocked' if group == 'blocked' else outcome(choices, d)
                counts[state] += 1
                # Post-score loss accounting only. No credit without the partner.
                if state == 'incomplete':
                    counts['incomplete_exact'] += any(
                        len(v) == 2 and v[1]-v[0] == d for v in choices)
                exact, anchored, wrong, flip = [], [], [], ''
                if state in ('exact', 'near', 'other'):
                    for r, offsets in zip((a, b), choices):
                        if len(offsets) != 2 or offsets[1]-offsets[0] != d:
                            continue
                        exact.append(str(r.role))
                        old = results[0, 0][r][0]
                        if old[1] > FLOOR and abs(offsets[0]-old[0]) <= 15:
                            anchored.append(str(r.role))
                    for z in DELAYS:
                        if z != d and outcome(choices, z) == 'exact':
                            counts[z] += 1
                            wrong.append(str(z))
                    counts['cue'] += '0' in exact
                    counts['wearer'] += '1' in exact
                    counts['both'] += len(exact) == 2
                    counts['anchor'] += bool(anchored)
                    delta = base.sample(b.start) - base.sample(a.start)
                    label = base.classes(b.start-a.start)
                    flip = int(any(base.classes((delta+j-i)*base.S) != label
                                   for i, j in product(*choices)))
                if details:
                    details.writerow([a.file, a.line, b.line, group, d, g,
                                      *[','.join(map(str, v)) for v in choices],
                                      state, ','.join(exact), ','.join(anchored),
                                      ','.join(wrong), flip])
            n = counts['exact'] + counts['near'] + counts['other']
            assert counts['exact'] == counts['cue'] + counts['wearer'] - counts['both']
            if not g:
                assert n == 0
            c = guard[d, g]
            assert c['rows'] == 169
            print(d, g, day, *(counts[k] for k in ('blocked', 'incomplete', 'single',
                  'exact', 'near', 'other')), '|', counts['cue'], counts['wearer'],
                  counts['both'], counts['anchor'],
                  *(f'{z}:{counts[z]}' for z in DELAYS if z != d), '|',
                  c['best'], c['decoy'], c['decoy'] < 2*c['best'], n, '|', counts['incomplete_exact'])


def writer(stack, path):
    if path:
        f = stack.enter_context(path.open('w', newline=''))
        return csv.writer(f, delimiter='\t', lineterminator='\n')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path, nargs='?')
    parser.add_argument('--tsv', type=Path)
    parser.add_argument('--picks', type=Path)
    test()
    args = parser.parse_args()
    if args.root:
        sheets = base.read(args.root)
        groups, raw = cohort(args.root, sheets)
        results, guard = measure(args.root, sheets, raw)
        with ExitStack() as stack:
            score(groups, results, guard, writer(stack, args.tsv), writer(stack, args.picks))

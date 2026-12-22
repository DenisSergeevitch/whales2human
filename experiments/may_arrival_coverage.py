"""Post-score coverage audit of #988. Reopen raw audio without changing selection."""
import argparse
import csv
import json
import math
import sys
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path

import numpy as np
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import may_arrival_order as original  # noqa: E402


def loc(r):
    return f'{r.file}:{r.line}'


def coverage(root, sheets):
    """Keep all original marks for the collision and displacement diagnostics."""
    energies, blocks, controls = {}, {}, []
    for file, rows in sheets.items():
        if file in original.VIEWS or rows[0].role is None:
            continue
        audio, hz = sf.read(root / 'S04' / (file + '.flac'), dtype='int16')
        assert hz == 60000 and audio.ndim == 1
        marks = [(t, q.line, j) for q in rows for j, t in enumerate(q.times, 1)]
        for r in rows:
            times = r.times[:3]
            centers = [original.sample(t) for t in times]
            assert len(times) == 3 and centers[0] >= 2400
            assert max(centers[0]+1800, centers[2])+600 < len(audio)
            # Check physical coverage even for screened rows. Do not score those rows.
            assert all(np.any(audio[c-600:c+601]) for c in centers)
            close = [(i, line, j) for i, t in enumerate(times, 1)
                     for other, line, j in marks if (line, j) != (r.line, i)
                     and abs(other-t) <= 2*original.R]
            if close:
                blocks[r] = ','.join(f'{i}~{line}.{j}' for i, line, j in close)
                continue
            raw = np.array([original.profile(audio, c) for c in centers])
            energies[r] = raw
            maxima = raw.max(axis=1)
            for shift in (-1800, 1800):
                c = centers[0] + shift
                overlap = any(abs(original.sample(t)-c) <= 600 for t, _, _ in marks)
                e = raw.copy()
                e[0] = original.profile(audio, c)
                ratios = e / maxima[:, None]
                k = int(ratios.min(axis=0).argmax())
                m = int(ratios[:, k].argmin())
                value = Fraction(int(e[m, k]), int(maxima[m]))
                controls.append((value, r, shift, overlap))
    return energies, blocks, controls


def passing(raw, floor):
    """Integer cross-products at every offset, without int64 multiplication overflow."""
    p, q = floor.numerator, floor.denominator
    return [{i-585 for i, v in enumerate(row) if int(v)*q > p*int(row_max)}
            for row, row_max in zip(raw, raw.max(axis=1))]


def width(a):
    return max(a)-min(a) if a else -1


@dataclass
class Evidence:
    status: str
    collision: str = ''
    clicks: tuple = ()
    common: tuple = ()
    best: tuple = ()
    rival: tuple = ()


def describe(row, energies, blocks, floor):
    if row in blocks:
        return Evidence('collision', blocks[row])
    raw = energies[row]
    clicks = passing(raw, floor)
    common = set.intersection(*clicks)
    scores = (raw / raw.max(axis=1)[:, None]).min(axis=0)
    assert common == set(np.flatnonzero(scores > float(floor)) - 585)
    best, rival = original.winners(scores)
    assert (best[0] in common) == bool(common)
    assert (rival[0] in common) == any(abs(v-best[0]) > 120 for v in common)
    status = 'empty' if not common else 'two' if rival[0] in common else 'single'
    return Evidence(status, '', tuple(clicks), tuple(sorted(common)), best, rival)


def test():
    x = np.array([[2**34, 2**33, 2**33 + 1]] * 3)
    assert all(a == {-585, -583} for a in passing(x, Fraction(1, 2)))
    assert width(set()) == -1 and width({-60, 60}) == 120
    assert width({-60, 0, 61}) == 121
    assert set.intersection({1, 2}, {2, 3}, {1, 3}) == set()


def ranges(offsets):
    spans = []
    for k in sorted(offsets):
        if spans and k == spans[-1][1]+1:
            spans[-1][1] = k
        else:
            spans.append([k, k])
    return ','.join(str(a) if a == b else f'{a}..{b}' for a, b in spans)


def export(path, pairs, data):
    with path.open('w', newline='') as out:
        writer = csv.writer(out, delimiter='\t')
        writer.writerow(['file', 'other', 'wearer', 'role', 'status', 'collisions',
                         'best_k', 'best', 'rival_k', 'rival', 'click1', 'click2',
                         'click3', 'joint'])
        for a, b in pairs:
            for r in (a, b):
                z = data[r]
                tail = [*z.best, *z.rival, *map(ranges, z.clicks), ranges(z.common)]
                writer.writerow([a.file, a.line, b.line, r.role, z.status, z.collision,
                                 *(tail if z.clicks else ['']*8)])


def report(day, controls, pairs, data, floor):
    decoys = [(v > floor, flag) for v, r, _, flag in controls if r.file.startswith(day)]
    print(day, '(passes, mark in shifted search)', dict(Counter(decoys)))
    eligible = {r: z for r, z in data.items() if r.file.startswith(day) and z.clicks}
    narrowest = [min(map(width, z.clicks)) for z in eligible.values()]
    print(day, 'eligible rows', len(eligible), 'individual click blocks',
          sum(w <= 120 for w in narrowest), 'largest minimum span', max(narrowest))
    used = {r for pair in pairs for r in pair}
    for r, z in eligible.items():
        if width(z.common) > 120 and z.status != 'two':
            print('separated without winner', loc(r), min(z.common), z.best[0],
                  max(z.common), 'in target pairs', r in used)
    reasons, by_role, blockers = Counter(), Counter(), Counter()
    single, complete = [], []
    for a, b in pairs:
        if not a.file.startswith(day):
            continue
        x, y = data[a], data[b]
        states = (x.status, y.status)
        by_role[states] += 1
        if 'collision' in states:
            hits = [int(mark.split('~')[0]) for z in (x, y) if z.collision
                    for mark in z.collision.split(',')]
            reasons['collision'] += 1
            blockers['first click involved'] += int(1 in hits)
        elif 'empty' in states:
            reasons['empty'] += 1
            for z in (x, y):
                if not z.common:
                    blockers['empty rows'] += 1
                    blockers['two disjoint clicks suffice'] += any(
                        not u & v for u, v in combinations(z.clicks, 2))
        else:
            complete.append((a, b))
            if 'two' in states:
                reasons['two'] += 1
            else:
                reasons['single'] += 1
                single.append((a, b))
    print(day, 'pair partition', dict(reasons), 'other/wearer', dict(by_role))
    print(day, dict(blockers))
    rows = [data[r] for pair in single for r in pair]
    print(day, 'single-pair rows', len(rows), 'max joint span',
          max(width(z.common) for z in rows), 'max individual span',
          max(width(m) for z in rows for m in z.clicks))
    runner = max((data[r].rival[1], loc(r)) for pair in single for r in pair)
    print(day, 'nearest rejected rival among single pairs', runner)
    checks = Counter()
    for a, b in complete:
        x, y = data[a], data[b]
        d0 = original.sample(b.start) - original.sample(a.start)
        label = original.classes(b.start-a.start)
        best = d0 + y.best[0] - x.best[0]
        checks['best agrees'] += original.classes(best*original.S) == label
        if (a, b) in single:
            for i, j in product(x.common, y.common):
                checks['grid combinations'] += 1
                checks['grid disagreements'] += original.classes((d0+j-i)*original.S) != label
    print(day, 'complete', len(complete), dict(checks))


def run(args):
    test()
    sheets = original.read(args.root)
    others = {f: [r for r in rows if r.role == 0] for f, rows in sheets.items()}
    pairs = list(original.cases(original.intervals(sheets, False), others))
    assert len(pairs) == 53
    energies, blocks, controls = coverage(args.root, sheets)
    dev = sorted(v for v, r, _, _ in controls if r.file.startswith('sw140'))
    assert len(dev) == 604
    floor = max(Fraction(1, 20), dev[math.ceil(.95*len(dev))-1])
    assert float(floor) == 0.7971791564081836
    print('frozen floor', floor, float(floor))
    for v, r, shift, overlap in controls:
        if v == floor:
            print('floor control', loc(r), shift, 'other mark in search', overlap)
    print('distinct pair rows', len({r for p in pairs for r in p}),
          'files', len({r.file for p in pairs for r in p}))
    data = {r: describe(r, energies, blocks, floor) for r in [*energies, *blocks]}
    if args.tsv:
        export(args.tsv, pairs, data)
    if args.sets:
        values = {loc(r): z.common if z.clicks else z.status for r, z in data.items()}
        args.sets.write_text(json.dumps(values, sort_keys=True) + '\n')
    for day in ('sw140', 'sw143'):
        report(day, controls, pairs, data, floor)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root', type=Path)
    parser.add_argument('--tsv', type=Path)
    parser.add_argument('--sets', type=Path)
    run(parser.parse_args())

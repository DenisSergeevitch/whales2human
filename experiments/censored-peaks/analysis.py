"""Worst-case local time shifts under a finite signed clipping model."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import product
from pathlib import Path
import subprocess
import sys
from typing import NamedTuple

import numpy as np
import xlrd

MANIFEST = Path(__file__).resolve().parents[1] / 'sensor-shape.sha256'
DIGEST = 'bf967176bb164c1a0a5417f8783483c2d13f7b7dca2a13dedde3c06201a6baac'
LENGTH = {'a15': 10143647, 'b19': 13445304, 'a16': 8552487, 'b21': 7292818}
H = 32760
CHECKS = defaultdict(int)


class Trial(NamedTuple):
    tag: str
    row: int
    column: int
    mark: int
    before: int
    capped: int
    stable: bool
    shift: int
    challenger: int | None
    boosts: tuple[int, ...]


def inputs(folder):
    assert sha256(MANIFEST.read_bytes()).hexdigest() == DIGEST
    pins = {name: sha for sha, name in map(str.split, MANIFEST.read_text().splitlines())}
    for tag, length in LENGTH.items():
        stem = 'sw140' + tag[0] + '_Coda_' + tag[1:]
        flac, xls = (folder / (stem + ext) for ext in ('.flac', '.xls'))
        for path in (flac, xls):
            assert sha256(path.read_bytes()).hexdigest() == pins[path.name]
        data = subprocess.check_output(['ffmpeg', '-nostdin', '-v', 'error',
                                        '-i', str(flac), '-f', 's16le', '-'])
        sound = np.frombuffer(data, dtype='<i2')
        assert sound.size == length
        table = xlrd.open_workbook(str(xls)).sheet_by_index(0)
        marks = [(row+1, col+1, round(float(v)*60000))
                 for row in range(1, table.nrows)
                 for col, v in enumerate(table.row_values(row)[4:], 4) if v != '']
        yield tag, sound, marks


def energy(x):
    # Support starts at m-193. The first 25 samples span differences
    # m-192 to m-169, i.e. the window centred on m-180.
    assert len(x) == 385 and x.dtype == np.int64
    s = np.r_[0, np.cumsum(np.diff(x)**2)]
    return s[24::6] - s[:-24:6]


def highest(x, h, factor, verify):
    """Exact maximum along a chain of pairwise convex edge costs."""
    choices = [(i, factor * i) if abs(i) == h else (i,) for i in map(int, x)]
    dp = [(0, [value]) for value in choices[0]]
    for allowed in choices[1:]:
        dp = [max((total + (value - path[-1])**2, path + [value])
                  for total, path in dp) for value in allowed]
    peak, witness = max(dp)
    if verify:
        n = sum(len(c) == 2 for c in choices)
        if n <= 10:
            CHECKS['enumerated'] += 1
            alt = max(sum((a-b)**2 for a, b in zip(z, z[1:])) for z in product(*choices))
            assert alt == peak
        else:
            CHECKS['more_than_10'] += 1
    return peak, witness


def trial(key, x, h, factor=2, verify=True):
    assert h > 0
    clipped = np.clip(x, -h, h)
    scores = energy(clipped)
    before = int(np.argmax(energy(x)))
    winner = int(np.argmax(scores))
    stable, worst, rival, boosts = True, 0, None, ()
    for i in range(len(scores)):
        if abs(i-winner) * 6 <= 30:
            continue
        start = i * 6
        section = clipped[start:start+25]
        top, path = highest(section, h, factor, verify)
        if (top, -i) <= (int(scores[winner]), -winner):
            continue
        stable = False
        # The challenger and reference never share samples.
        z = clipped.copy()
        z[start:start+25] = path
        whole = energy(z)
        assert whole[i] == top and whole[winner] == scores[winner]
        jump = (int(np.argmax(whole)) - winner) * 6
        if abs(jump) > abs(worst):
            worst, rival = jump, start - 180
            boosts = tuple(int(j)-193 for j in np.flatnonzero(z != clipped))
    if factor >= 2:
        assert np.max(np.abs(x)) <= factor * h
        assert not stable or abs(before-winner)*6 <= 30
    return Trial(*key, before*6-180, winner*6-180, stable, worst, rival, boosts)


def controls():
    x = np.zeros(385, dtype=np.int64)
    x[100] = 10
    key = 'toy', 1, 5, 0
    assert trial(key, x, 10, verify=False).stable
    x[250] = -10
    t = trial(key, x, 10, verify=False)
    assert not t.stable and abs(t.shift) > 30
    print('Synthetic stable and switching cases passed')


def summary(name, panel):
    stable = sum(r.stable for r in panel)
    displaced = sum(abs(r.shift) > 30 for r in panel)
    byrow = defaultdict(list)
    for r in panel:
        byrow[r.tag, r.row].append(r.stable)
    weighted = sum(Fraction(sum(x), len(x)) for x in byrow.values())
    row_rate = f'{float(weighted/len(byrow)):.5f}' if byrow else '-'
    n = len(panel)
    print(name, n, len({(r.tag, r.mark) for r in panel}), len(byrow), stable,
          displaced, n-stable-displaced, row_rate,
          sum(t.before != t.capped for t in panel),
          max((abs(t.before-t.capped) for t in panel), default=0),
          max((abs(r.shift) for r in panel), default=0))
    return n, stable


def report(factor, panel):
    print('Cap multiple', factor)
    print('group, marks, distinct, rows, certified, witnessed, unresolved,',
          'row_mean_certified, changed_by_cap, max_cap_change, max_witness_shift (samples)')
    a = summary('all', panel)
    b = summary('pair1', [r for r in panel if r.tag in ('a15', 'b19')])
    c = summary('pair2', [r for r in panel if r.tag in ('a16', 'b21')])
    for tag in LENGTH:
        summary(tag, [r for r in panel if r.tag == tag])
        summary('without_' + tag, [r for r in panel if r.tag != tag])
    summary('E_to_G', [r for r in panel if r.column <= 7])
    if factor == 2:
        if a[0] < 20 or b[0] < 5 or c[0] < 5:
            print('Primary withheld')
        else:
            print('Primary passes', all(4*s >= 3*n for n, s in [a, b, c]))
    print('Uncertified marks: file, sheet row and column, mark sample, raw and capped',
          'offsets, signed shift, rival offset, samples boosted relative to mark')
    for t in panel:
        if not t.stable:
            print(t.tag, t.row, t.column, t.mark, t.before, t.capped, t.shift, t.challenger, *t.boosts)


def unlimited(key, x):
    """Post hoc. All windows touching any censored sample are potential
    winners. Test individual doubled samples for actual changes as well.
    """
    indices = [j for j, v in enumerate(x) if abs(int(v)) >= H]
    z = [max(-H, min(H, int(v))) for v in x]

    def pick(values):
        # Independent direct sum without the cumulative array.
        def score(i):
            return sum((values[j+1]-values[j])**2 for j in range(i, i+24))
        return max(range(0, 361, 6), key=score)

    base = pick(z)
    assert base == 6*int(np.argmax(energy(np.asarray(z, dtype=np.int64))))
    radius = max(abs(i-base) for i in range(0, 361, 6)
                 if any(i <= j <= i+24 for j in indices))
    change = 0
    for j in indices:
        example = z.copy()
        example[j] *= 2
        delta = pick(example)-base
        assert abs(delta) <= radius
        if abs(delta) > abs(change):
            change = delta
            example_index = j-193
    return (radius, change, *key, base-180, example_index if change else None)


def main(folder):
    controls()
    panels = {2: [], 4: []}
    extra = []
    print('File, marks, unique samples, distinct rows, incomplete, zero, affected,',
          'induced, induced certified, actual jumps, jumps among certified')
    for tag, sound, marks in inputs(folder):
        forced = []
        missing = zero = affected = 0
        for row, col, m in marks:
            if m-193 < 0 or m+192 > len(sound):
                missing += 1
                continue
            x = sound[m-193:m+192].astype(np.int64)
            bound = int(np.max(np.abs(x)))
            key = tag, row, col, m
            if bound >= H:
                affected += 1
                extra.append(unlimited(key, x))
                for factor, panel in panels.items():
                    panel.append(trial(key, x, H, factor))
            elif bound:
                forced.append(trial(key, x, (bound+1)//2, verify=False))
            else:
                zero += 1
        jumps = [t for t in forced if abs(t.before - t.capped) > 30]
        print(tag, len(marks), len({m for _, _, m in marks}), len({r for r, _, _ in marks}),
              missing, zero, affected, len(forced), sum(t.stable for t in forced),
              len(jumps), sum(t.stable for t in jumps))
        assert not any(t.stable for t in jumps)
    for factor, panel in panels.items():
        report(factor, panel)
    print('Real-panel rival windows', sorted(CHECKS.items()))
    print('Post hoc unbounded radius, single-boost shift, file, row, column, mark,',
          'capped offset, example doubled sample relative to mark')
    for r in extra:
        print(*r)
    for n in (0, 6, 12, 18, 24, 30):
        print('Tolerance', n, 'certified without ceiling', sum(r[0] <= n for r in extra),
              'witnessed shift larger', sum(abs(r[1]) > n for r in extra))



if __name__ == '__main__':
    main(Path(sys.argv[1]))

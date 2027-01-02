"""Which #1857 measurements does #2231 retain? Fractions throughout."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import groupby
from pathlib import Path
from typing import NamedTuple

ROOT = Path(__file__).resolve().parents[1] / 'adeon-spacing'
PINS = {'spacing.csv': 'ce07f6fa73036da578b43906437c2d2b60a55311a9213961dda3d656daa58a05',
        'pairs.csv': 'ad0d48efe32a4d050bb08bbb2091cf1e55c98a713614302a2e548638b4c1dd88'}
KEEP = F(4, 5)
THRESHOLDS = (F('.30'), F('.15'))


def read(name):
    file = ROOT/name
    assert sha256(file.read_bytes()).hexdigest() == PINS[name]
    with file.open(newline='') as f:
        return list(csv.DictReader(f))


class Record(NamedTuple):
    site: str
    name: str
    day: str
    spacing: F | None
    rounded: F | None
    gap: F | None
    clicks: int


def inputs():
    rows = {}
    for r in read('spacing.csv'):
        key = int(r['row'])
        assert key not in rows
        val = r['spacing_ms']
        spacing = diff = rounded = None
        if val:
            rounded = F(val)
            a, b = F(r['first_ms']), F(r['second_ms'])
            spacing, diff = (a+b)/2, abs(a-b)
        name = r['file']
        rows[key] = Record(r['recorder'], name, name.split('.')[1][:8], spacing,
                           rounded, diff, int(r['clicks_used']))
    pairs = [(int(r['first_recorder']), int(r['second_recorder'])) for r in read('pairs.csv')]
    assert len(pairs) == len(set(pairs)) == 448
    assert all(rows[a].site == 'BLE3' and rows[b].site == 'BLE4' for a, b in pairs)
    coverage = Counter((rows[a].spacing is not None, rows[b].spacing is not None)
                       for a, b in pairs)
    assert coverage[True, True] == 57
    print('links by readability (BLE3, BLE4)', sorted(coverage.items()))
    print('cross-date links', sum(rows[a].day != rows[b].day for a, b in pairs))
    return rows, pairs


def allocate(values):
    """Smallest values first. Retain a common fraction in a tied group."""
    want = len(values)*KEEP
    out = {}
    for _, it in groupby(sorted(values, key=values.get), key=values.get):
        block = list(it)
        w = min(F(1), want/len(block))
        out.update(dict.fromkeys(block, w))
        want -= w*len(block)
    assert sum(out.values()) == KEEP*len(values)
    for i, x in values.items():
        available = KEEP*len(values)-sum(v < x for v in values.values())
        assert out[i] == min(1, max(0, available/sum(v == x for v in values.values())))
    return out


def weights(rows, ids, split=False):
    cells = defaultdict(list)
    for i in ids:
        cells[rows[i].day if split else '*'].append(i)
    ag, ct = {}, {}
    for cell in cells.values():
        ag.update(allocate({i: rows[i].gap for i in cell}))
        ct.update(allocate({i: -rows[i].clicks for i in cell}))
    return ag, ct, dict.fromkeys(ids, KEEP)


def panel(rows, pairs, rounded=False, trim=False):
    result = defaultdict(list)

    def value(k):
        return rows[k].rounded if rounded else rows[k].spacing

    for a, b in pairs:
        if value(a) is None or (trim and value(a) >= 5):
            continue
        ref = result[a]
        if value(b) is not None and (not trim or value(b) < 5):
            ref.append((b, abs(value(a)-value(b))))
    return result


def losses(data, threshold):
    return {i: F(sum(diff > threshold for _, diff in ref), len(ref))
            for i, ref in data.items() if ref}


def total(w, observed):
    return sum((w[i]*y for i, y in observed.items()), F(0))


def conditional(rows, pairs, split=False, **kw):
    data = panel(rows, pairs, **kw)
    y = losses(data, THRESHOLDS[0])
    w = weights(rows, y, split)
    vals = tuple(total(q, losses(data, cut)) for cut in THRESHOLDS for q in w)
    return len(y), len({rows[i].day for i in y}), sum(y.values()), vals


def interval(ag, rival, y):
    diff = {i: ag[i]-rival[i] for i in ag}
    missing = sorted(set(ag)-set(y))
    obs = total(diff, y)
    low = obs + sum(min(0, diff[i]) for i in missing)
    high = obs + sum(max(0, diff[i]) for i in missing)
    for bound, sign in [(low, -1), (high, 1)]:
        filled = y | {i: int(diff[i]*sign > 0) for i in missing}
        assert total(ag, filled)-total(rival, filled) == bound
    return low, high


def fmt(x):
    return ' '.join(f'{float(v):.5f}' for v in x)


def show(title, report):
    n, days, errors, vals = report
    print(title, n, days, str(errors), fmt(vals))


def secondary(rows, pairs):
    """After scoring: ask whether consensus hides a discrepancy one method reports."""
    methods = {int(r['row']): r for r in read('spacing.csv')}
    for key in ('first_ms', 'second_ms'):
        levels = Counter()
        for a, b in pairs:
            if rows[a].spacing is None or not methods[b][key]:
                continue
            delta = abs(F(methods[a][key])-F(methods[b][key]))
            available = rows[b].spacing is not None
            levels[available, delta > THRESHOLDS[0]] += 1
            if delta > THRESHOLDS[0]:
                print('  mismatch', key, a, b, 'partner consensus', available, fmt([delta]))
        print('post hoc', key, '(partner consensus, discrepancy >0.30)', sorted(levels.items()))


def main():
    assert set(allocate(dict.fromkeys(range(5), 2)).values()) == {KEEP}
    assert interval({0: KEEP, 1: 1}, {0: 1, 1: KEEP}, {}) == (-F(1, 5), F(1, 5))
    rows, pairs = inputs()
    print('panel | queries days primary discrepancies | agreement count uniform (>0.30, >0.15)')
    show('base', conditional(rows, pairs))
    show('day quotas', conditional(rows, pairs, split=True))
    show('reverse', conditional(rows, [(b, a) for a, b in pairs]))
    show('rounded', conditional(rows, pairs, rounded=True))
    show('below 5', conditional(rows, pairs, trim=True))
    degree = Counter(i for pair in pairs for i in pair)
    show('1:1', conditional(rows, [(a, b) for a, b in pairs if degree[a] == degree[b] == 1]))
    days = sorted({rows[i].day for pair in pairs for i in pair})
    for day in days:
        show('only '+day, conditional(rows, [(a, b) for a, b in pairs if rows[a].day == day]))
        keep = [(a, b) for a, b in pairs if day not in (rows[a].day, rows[b].day)]
        show('omit '+day, conditional(rows, keep))

    def files(pair):
        return tuple(rows[i].name for i in pair)

    names = sorted(set(map(files, pairs)))
    print('recording pairs', len(names))
    comparisons = Counter()
    changes = defaultdict(list)
    for which in names:
        kept = [p for p in pairs if files(p) != which]
        n, _, _, scores = conditional(rows, kept)
        a, b, c = scores[:3]
        comparisons[(a < b, a < c)] += 1
        changes['vs count'].append((a-b, which))
        changes['vs uniform'].append((a-c, which))
    print('omit pair, better than (count, uniform)', sorted(comparisons.items()))
    for label, effects in changes.items():
        for sign, f in (('min', min), ('max', max)):
            x, which = f(effects)
            print(label, sign, str(x), which)
    data = panel(rows, pairs)
    observed = losses(data, THRESHOLDS[0])
    w = weights(rows, observed)
    for i in sorted(observed):
        if any(d > THRESHOLDS[1] for _, d in data[i]):
            print('query', i, 'partners and discrepancies',
                  [(j, f'{float(d):.5f}') for j, d in data[i]], 'retained', fmt([v[i] for v in w]))
    all_w = weights(rows, data)
    print('all readable queries', len(data), 'unverified', len(data)-len(observed))
    print('largest joint mean difference', fmt([max(d for r in data.values() for _, d in r)]))
    secondary(rows, pairs)
    for cut in THRESHOLDS:
        y = losses(data, cut)
        for label, v in zip(('agreement', 'count', 'uniform'), all_w):
            lost = sum(v[i] for i in data if i not in y)
            value = total(v, y)
            print(cut, label, 'unverified low high', fmt([lost, value, value+lost]))
            if label != 'agreement':
                print('  paired difference vs', label, fmt(interval(all_w[0], v, y)))


if __name__ == '__main__':
    main()

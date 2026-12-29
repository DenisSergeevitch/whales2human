"""Check compulsory first-interval delays. Print anonymous totals and ranges."""
import argparse
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from fractions import Fraction as F
from hashlib import sha256
from io import StringIO
from pathlib import Path


SOURCE = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
LIMITS = 'a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee'
PAIRS = '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
B = F(3, 10)


def arguments():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('source', type=Path, help='S19A retagged CSV')
    p.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[2])
    return p.parse_args()


def table(path, digest):
    data = path.read_bytes()
    if all(sha256(d).hexdigest() != digest for d in (data, data.replace(b'\r\n', b'\n'))):
        raise ValueError('Check input release')
    return list(csv.DictReader(StringIO(data.decode('utf-8-sig'))))


def number(s):
    try:
        return F(s)
    except (ValueError, ZeroDivisionError):
        return None


def ms(s):
    value = number(s)
    return 1000 * value if value is not None else None


@dataclass(frozen=True)
class Pair:
    day: str
    view: str
    d: F             # difference of first clicks, ms
    D: F             # difference of second clicks, ms
    clearance: F     # shortest required separation
    restricted: bool
    x: F = F(0)
    y: F = F(0)


def same_click_or_echo(a, b):
    trains = []
    for row in (a, b):
        train = [ms(row['TsTo'])]
        for i in range(1, int(F(row['nClicks']))):
            step = ms(row.get(f'ICI{i}', ''))
            if step is None or step < 15:
                return True
            train.append(train[-1] + step)
        trains.append(train)
    if any(abs(u-v) <= 2 for u in trains[0] for v in trains[1]):
        return True
    return min(map(len, trains)) >= 3 and all(
        abs(ms(a[k]) - ms(b[k])) <= 2 for k in ('ICI1', 'ICI2'))


def select(args, verbose=True):
    rows = table(args.source, SOURCE)
    limits = table(args.root / 'experiments/behaviour-labels/deployments.csv', LIMITS)
    links = table(args.root / 'tools/coda-pairs.csv', PAIRS)
    repeated = {int(r[k]) for r in links if r['table'] == 'S19A'
                for k in ('line', 'other_line')}
    bounds = defaultdict(list)
    for r in limits:
        key = r['tag']
        bounds[key[:2]+key[-4:]].append((key[2:8], ms(r['on_whale_s']), ms(r['off_whale_s'])))
    seq, freq = defaultdict(list), Counter()
    counts = Counter(rows=len(rows))
    for i, r in enumerate(rows, 2):
        key = tuple(r[k].strip() for k in ('Tag', 'REC', 'Bout'))
        stamp = ms(r['TsTo'])
        freq[key[0], stamp] += 1
        if all(key):
            seq[key].append((stamp, i, r))
            counts['keyed'] += 1
    kept = []
    for key, block in seq.items():
        tag = key[0]
        if len(bounds[tag]) != 1 or any(s is None for s, _, _ in block):
            continue
        day, start, end = bounds[tag][0]
        if start is None or end is None:
            continue
        block.sort()
        for (u, i, a), (v, j, b) in zip(block, block[1:]):
            counts['adjacent'] += 1
            if freq[tag, u] != 1 or freq[tag, v] != 1:
                continue
            counts['unique'] += 1
            if number(a['Focal']) != 0 or number(b['Focal']) != 1:
                continue
            counts['assigned'] += 1
            n = [number(r['nClicks']) for r in (a, b)]
            x, y = ms(a['ICI1']), ms(b['ICI1'])
            if (any(k is None or k < 2 or k.denominator != 1 for k in n)
                    or not x or not y or min(x, y) <= 0):
                continue
            counts['two'] += 1
            if not start <= u or max(u+x, v+y) > end:
                continue
            counts['attached'] += 1
            d, D = v-u, v+y-u-x
            if not 0 < d < x:
                continue
            counts['overlapping'] += 1
            repeated_view = i in repeated or j in repeated
            bad = same_click_or_echo(a, b)
            counts['linked'] += int(repeated_view)
            counts['train_flags'] += int(bad)
            clean = not (repeated_view or bad)
            counts['restricted'] += int(clean)
            kept.append(Pair(day, tag, d, D, min(d, x-d, x, y), clean, x, y))
    if verbose:
        print(' '.join(f'{k}={v}' for k, v in counts.items()))
        print('dates', len({p.day for p in kept}), 'views', len({p.view for p in kept}))
    return kept


def eligible(rows, restricted, e):
    return [p for p in rows if (not restricted or p.restricted) and p.clearance > 2*e]


def bounds(p, e):
    return p.d - 2*e, p.D - 2*e, p.D + 2*e


def clashes(rows, b, e, top):
    return sweep([bounds(p, e) for p in rows], b, top)


def sweep(boxes, b, top):
    """Closed right, open left. Count at 0, then apply all changes just to the right."""
    at_zero = flexible = 0
    jump = Counter()
    for d, low, high in boxes:
        if low < 0 or high >= d or not b:
            continue
        left = (high - b*d) / (1-b) if b < 1 else F(-1)
        if left >= min(low, top):
            continue
        at_zero += int(left < 0)
        flexible += int(left < 0 and low >= top)
        if left >= 0:
            jump[left] += 1
        if low < top:
            jump[low] -= 1
    now = mn = mx = at_zero
    for t in sorted(jump):
        now += jump[t]
        mn, mx = min(mn, now), max(mx, now)
    return mn, mx, flexible


def fixed(rows, b, e, t):
    return sum(low >= t and high < t + b*(d-t)
               for d, low, high in (bounds(p, e) for p in rows))


def cap(rows, e, top):
    return ceiling([bounds(p, e) for p in rows], top)


def ceiling(box, top):
    """Supremum over common latency, whether attained, max over free latencies."""
    live = [(d, lo, hi) for d, lo, hi in box if lo >= 0 and hi < d]
    at_zero = min((hi/d for d, lo, hi in live), default=F(1))
    best = at_zero
    for t in {lo for d, lo, hi in live if lo < top}:
        best = max(best, min(((hi-t)/(d-t) for d, lo, hi in live if lo > t), default=F(1)))
    free = min((hi/d for d, lo, hi in live if lo >= top), default=F(1))
    return best, best == at_zero or best == 1, free


def summary(rows, e, top):
    c, attained, free = cap(rows, e, top)
    return f'{float(c):.9f} {"max" if attained else "sup"} {float(free):.9f}'


def audit(rows):
    days = sorted({p.day for p in rows})
    print('primary exact common cap, attained, free cap', *cap(rows, 1, 50))
    if not days:
        return
    by_date = [[p for p in rows if p.day == day] for day in days]
    print('date size range', min(map(len, by_date)), max(map(len, by_date)),
          'dates forcing an exception', sum(clashes(v, B, 1, 50)[0] > 0 for v in by_date))
    if len(days) > 1:
        omitted = [[p for p in rows if p.day != day] for day in days]
        minima = [clashes(v, B, 1, 50)[0] for v in omitted]
        maxima = [float(cap(v, 1, 50)[0]) for v in omitted]
        print('omit one date, minimum count range', min(minima), max(minima),
              'common cap range', f'{min(maxima):.9f}', f'{max(maxima):.9f}')


def main():
    rows = select(arguments())
    for restricted in (False, True):
        print('restricted' if restricted else 'all views')
        audit(eligible(rows, restricted, 1))
        print('e N dates fixed(0,25,50,100) at .30')
        for e in (0, 1, 5, 10):
            v = eligible(rows, restricted, e)
            print(e, len(v), len({p.day for p in v}), *(fixed(v, B, e, t) for t in (0, 25, 50, 100)))
        print('e max_t min/max/free at .15 .30 .50 1.00, common cap and free cap')
        for e in (0, 1, 5, 10):
            v = eligible(rows, restricted, e)
            for top in (50, 100):
                print(e, top, *('/'.join(map(str, clashes(v, b, e, top)))
                                for b in (B/2, B, F(1, 2), F(1))), summary(v, e, top))


if __name__ == '__main__':
    main()

import hashlib
import math
import sys
from collections import Counter, defaultdict


def read(path, days):
    """S429C. Use the first listed depth at equal elapsed times."""
    with open(path, 'rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2':
            raise ValueError('check clall.txt revision')
    data, total = defaultdict(dict), 0
    with open(path, 'rb') as f:
        next(f)
        for line in f:
            _, t, name, z = line.split()
            tag = name[1:-1].decode()
            if tag[:8] in days:
                total += 1
                data[tag].setdefault(float(t), math.nan if z == b'NA' else float(z))
    print('input', total, 'unique', sum(map(len, data.values())))
    return {tag: sorted(rows.items()) for tag, rows in data.items()}


from bisect import bisect_left, bisect_right
from statistics import median, pstdev

PAIRS = [('sw14_119a', 'b', 1870.17), ('sw15_061b', 'c', 3833.84),
         ('sw15_090a', 'b', 1449.72), ('sw18_140a', 'b', 2093.46),
         ('sw21_215a', 'b', 13570.05), ('sw19_241a', 'b', 4230)]
SHIFTS = [0, -90, -60, -30, 30, 60, 90]


def minute(rows, offset):
    t = [x+offset for x, _ in rows]

    def at(end, history=False):
        ix = [bisect_right(t, end-s) for s in range(60, -1, -10)]
        x = t[ix[0]:ix[-1]]
        if not history:
            return x
        z = []
        for l, r in zip(ix, ix[1:]):
            vals = [d for _, d in rows[l:r] if math.isfinite(d)]
            if len(vals) < 3:
                return None
            z.append(median(vals))
        return x, z, median(b-a for a, b in zip(x, x[1:]))
    return at


def trains(t, a=False):
    for i, start in enumerate(t[:-7]):
        gaps = [y-x for x, y in zip(t[i:i+7], t[i+1:i+8])]
        if min(gaps) >= .2 and max(gaps) <= 1.5 and (not a or pstdev(gaps) >= .01):
            yield start, gaps, i


def witness(left, right):
    candidates = list(trains(right))
    starts = [c[0] for c in candidates]
    for x, g, i in left:
        for y, h, j in candidates[bisect_left(starts, x-3):bisect_right(starts, x+3)]:
            err = max(abs(v-w) for v, w in zip(g, h))
            if err <= .002:
                return i, j, round(1000*err, 5)
    return None


def audit(data, first, suffix, lag):
    a = minute(data[first], 0)
    b = minute(data[first[:-1]+suffix], lag)
    counts, matches, hours = Counter(), Counter(), set()
    for m in range(1, int(data[first][-1][0]//60)+1):
        end = 60*m
        p, q = a(end, True), b(end, True)
        if p is None or q is None or min(p[1][-1], q[1][-1]) < 100:
            counts['sparse or shallow'] += 1
        elif abs(p[2]-q[2]) < .1*min(p[2], q[2]):
            counts['similar'] += 1
        elif sum(abs(x-y) >= 20 for x, y in zip(p[1], q[1])) < 5:
            counts['depth veto'] += 1
        else:
            counts['kept'] += 1
            hours.add(m//60)
            left = list(trains(p[0], True))
            hits = {}
            for s in SHIFTS:
                hit = witness(left, [t+s for t in b(end-s)])
                if hit:
                    hits[s] = hit
                    matches[s] += 1
            if set(hits) == {0}:
                counts['isolated'] += 1
            if hits or '--rows' in sys.argv:
                print(first, m, 'shift: (A and B index within minute, max error ms)', hits)
    print(first, 'hours', len(hours), dict(counts), 'matched minutes', dict(matches))
    return counts['isolated']


if __name__ == '__main__':
    data = read(sys.argv[1], {a[:-1] for a, _, _ in PAIRS})
    values = [audit(data, *spec) for spec in PAIRS]
    print('omitting one date', [sum(values)-n for n in values])

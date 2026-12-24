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


from bisect import bisect_right
from statistics import median


def history(rows, offset):
    times = [t+offset for t, _ in rows]
    def profile(t):
        edge = [bisect_right(times, t-k) for k in range(60, -1, -10)]
        depths = []
        for lo, hi in zip(edge, edge[1:]):
            z = [v for _, v in rows[lo:hi] if math.isfinite(v)]
            if len(z) < 3:
                return None
            depths.append(median(z))
        gaps = [times[i]-times[i-1] for i in range(edge[0]+1, edge[-1])]
        return median(gaps), depths
    return profile


def test(data, date, shift):
    left, right = data[date+'a'], data[date+'b']
    a, b = history(left, 0), history(right, shift)
    count, hours = Counter(), defaultdict(Counter)
    examples = set()
    for minute in range(1, int(left[-1][0]//60)+1):
        p, q = a(minute*60), b(minute*60)
        if p is None or q is None:
            count['sparse'] += 1
            continue
        if min(p[1][-1], q[1][-1]) < 100:
            count['shallow'] += 1
            continue
        if abs(p[0]-q[0]) < .1*min(p[0], q[0]):
            count['similar'] += 1
            continue
        n = sum(abs(x-y) >= 20 for x, y in zip(p[1], q[1]))
        decision = 'keep' if n >= 5 else 'veto'
        count[decision] += 1
        hours[minute//60][decision] += 1
        if decision not in examples or '--rows' in sys.argv:
            print(date, shift, minute, decision, 'bins', n, 'median spacings', p[0], q[0])
            examples.add(decision)
    k = count['keep']
    issued = k+count['veto']
    omit = [(k-c['keep'])/(issued-c.total()) for c in hours.values() if issued > c.total()]
    print(date, shift, dict(count), 'hours', len(hours), 'retained', k, issued,
          'omit', (min(omit), max(omit)) if omit else None)


if __name__ == '__main__':
    dates = {'sw19_248': 6586, 'sw19_241': 4230}
    data = read(sys.argv[1], dates)
    for date, origin in dates.items():
        for delta in (0, -3, 3):
            test(data, date, origin+delta)

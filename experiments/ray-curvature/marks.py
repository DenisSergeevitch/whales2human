"""Rebuild both T-3350 paired masks from printed decimal times, in ms."""
import csv
from bisect import bisect_left, bisect_right
from collections import Counter
from decimal import Decimal
from fractions import Fraction as F
from hashlib import sha256

S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
LINKS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
TAGS = ("sw090a", "sw090b")


def checked(path, expected):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Unexpected input version for {path.name}")
    return path


def marks(row):
    t = 1000 * F(row['TsTo'])
    yield t
    for j in range(1, int(row['nClicks'])):
        try:
            step = Decimal(row[f'ICI{j}'])
        except (ArithmeticError, KeyError, ValueError):
            break
        if not step.is_finite() or step <= 0:
            break
        t += 1000 * F(step)
        yield t


def rebuild(folder):
    with checked(folder/'s19a.csv', S19A).open(newline='') as f:
        rows = {k: r for k, r in enumerate(csv.DictReader(f), 2) if r['Tag'] in TAGS}
    with checked(folder/'pairs.csv', LINKS).open(newline='') as f:
        links = [(int(r['line']), int(r['other_line'])) for r in csv.DictReader(f)
                 if r['table'] == 'S19A' and (r['tag'], r['other_tag']) == TAGS]
    degree = Counter(k for p in links for k in p)
    unique = [(a, b) for a, b in links if degree[a] == degree[b] == 1]
    streams = {k: list(marks(r)) for k, r in rows.items()}
    pool = [sorted((t, k, j) for k, seq in streams.items() if rows[k]['Tag'] == tag
                   for j, t in enumerate(seq)) for tag in TAGS]

    def clean(side, line, t):
        arr = pool[side]
        lo = bisect_left(arr, (t - 1,))
        hi = bisect_right(arr, (t + 1, float('inf')))
        return all(k == line for _, k, _ in arr[lo:hi])

    def key(k):
        return tuple(rows[k][name] for name in ('Tag', 'REC', 'Bout'))

    for u, v, expected in [(2092, 2377, (34, 156)), (2173, 2460, (42, 226))]:
        paired, counts = [], Counter()
        for a, b in unique:
            if key(a) != key(u) or key(b) != key(v):
                continue
            counts['links'] += 1
            x, y = streams[a], streams[b]
            matches = [(i, j) for i, s in enumerate(x) for j, t in enumerate(y)
                       if abs((s - x[0]) - (t - y[0])) <= 1]
            left, right = (Counter(p[k] for p in matches) for k in (0, 1))
            for i, j in matches:
                counts['candidates'] += 1
                if left[i] != 1 or right[j] != 1:
                    counts['ambiguous'] += 1
                elif not (clean(0, a, x[i]) and clean(1, b, y[j])):
                    counts['masked'] += 1
                else:
                    paired.append(((a, i, b, j), x[i], y[j]))
        actual = len({p[0][::2] for p in paired}), len(paired)
        if actual != expected:
            raise ValueError((expected, actual))
        yield sorted(paired), pool, dict(counts)

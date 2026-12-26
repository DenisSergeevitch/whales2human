"""Alternative, dependency-free replay with direct time differences and deques."""
from collections import deque
import csv
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
import sys


U = 10**16  # time units in 1 ms
SHIFT = -14496740074 * 10**12
ORIGIN = 15500 * U
SPAN = 10**6


def load(location):
    path = Path(location)
    if path.is_dir():
        path = path/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv'
    digest = sha256(path.read_bytes()).hexdigest()
    assert digest == '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream)
        header = next(reader)
        columns = {key: header.index(key) for key in set(header)}
        rows = dict(enumerate(reader, 2))

    def take(line, isolated):
        index = columns['Tag']
        tag = rows[line][index]
        out = []
        for num, row in rows.items():
            if row[index] != tag:
                continue
            in_bout = all(row[columns[k]] == rows[line][columns[k]] for k in ('REC','Bout'))
            t = Fraction(row[columns['TsTo']])
            for j in range(int(row[columns['nClicks']])):
                if j:
                    text = row[columns['ICI'+str(j)]]
                    if not text or Fraction(text) <= 0:
                        break
                    t += Fraction(text)
                stamp = t*10**19
                assert stamp.denominator == 1
                out.append((int(stamp), num, j, in_bout))
        stamps = []
        for x, i, _, keep in sorted(out):
            if keep and (not isolated or all(i == k or abs(x-y) > U for y,k,_,_ in out)):
                stamps.append(x)
        return stamps

    for name, restricted in [('2173_full', False), ('2173_isolated', True)]:
        yield name, take(2173,restricted), take(2460,restricted)


def feasible(a, b, path):
    # Midpoint doubled. Lag scaled by 1000. Propagate a reachable interval.
    events = sorted((a[i]+b[j], 1000*(b[j]-a[i])) for i,j in path)
    previous = None
    for t, y in events:
        if previous is None:
            low, high = y-1000*U, y+1000*U
        else:
            drift = 3*(t-previous)
            low = max(low-drift, y-1000*U)
            high = min(high+drift, y+1000*U)
        if high < low:
            return False
        previous = t
    return True


def maximum(a, b, weights, eligible):
    """Sliding maximum across feasible previous columns, using raw differences."""
    past = []
    answer = 0
    for i, x in enumerate(a):
        current = []
        for j, y in enumerate(b):
            amount = weights[i] + weights[len(a)+j]
            if amount > 0 and eligible(i,j):
                current.append((j, amount))
        if not current:
            continue
        prior = [0]*len(current)
        for old_x, endpoints in past:
            # Necessary adjacent test with dx and dy both nonnegative.
            # 997*dy <= upper, 1003*dy >= lower.
            upper = 1003*(x-old_x)+2000*U
            lower = 997*(x-old_x)-2000*U
            queue = deque()
            start = 0
            for k,(j,_) in enumerate(current):
                while start < len(endpoints):
                    q, value = endpoints[start]
                    if q >= j or 1003*(b[j]-b[q]) < lower:
                        break
                    while queue and queue[-1][1] <= value:
                        queue.pop()
                    queue.append((b[q],value))
                    start += 1
                while queue and 997*(b[j]-queue[0][0]) > upper:
                    queue.popleft()
                if queue and prior[k] < queue[0][1]:
                    prior[k] = queue[0][1]
        done = [(j, v+c) for (j,v),c in zip(current,prior)]
        past.append((x, done))
        answer = max(answer,max(v for _,v in done))
    return answer


def replay(name, a, b, groups, proof):
    n, m, expected = {'2173_full': (311,311,308), '2173_isolated': (295,291,286)}[name]
    assert (len(a),len(b)) == (n,m)
    assert len(groups) == 3
    pairs = [p for group in groups for p in group]
    assert len(pairs) == len(set(i for i,j in pairs)) == len(set(j for i,j in pairs)) == expected
    assert all(type(i) is type(j) is int and 0 <= i < n and 0 <= j < m for i,j in pairs)
    assert all(feasible(a,b,group) for group in groups)

    radius, first, branches = proof
    assert radius == 30 and type(radius) is int
    # The local coordinate is in units of 10^-3 of a raw time unit.
    X = [x-a[0]-ORIGIN for x in a]
    Y = [y-a[0]-SHIFT-ORIGIN for y in b]
    limits = []
    unit = 1000*U
    for x in X:
        row = []
        for y in Y:
            d = 1000*(y-x)
            z = unit+3*abs(y+x)
            assert abs(d)+z <= SPAN*unit
            row.append((d-z,d+z))
        limits.append(row)

    def far(i,j):
        low, high = limits[i][j]
        return low <= -radius*unit or high >= radius*unit

    def near(i,j):
        low, high = limits[i][j]
        return low <= radius*unit and high >= -radius*unit

    def account(weights, category, cell1, cell2):
        assert len(weights) == n+m and all(type(w) is int for w in weights)
        # Any larger matching can be thinned to exactly this many pairs.
        target = expected+1
        minimum = sum(sorted(weights[:n])[:target])+sum(sorted(weights[n:])[:target])
        one = maximum(a,b,weights,cell1)
        two = maximum(a,b,weights,cell2)
        slack = minimum-one-2*two
        assert slack > 0
        print(name, category, minimum, one, two, slack, sep='\t')

    account(first, 'two_far', lambda i,j: True, far)
    edge = -SPAN
    for lo, hi, prices in branches:
        assert type(lo) is type(hi) is int and lo == edge < hi

        def strip(i,j):
            low, high = limits[i][j]
            return low <= hi*unit and high >= lo*unit

        account(prices, f'[{lo},{hi}]', strip, near)
        edge = hi
    assert edge == SPAN


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Enable Python assertions')
    here = Path(__file__).resolve().parent
    lower = json.loads((here/'pairs.json').read_text())
    upper = json.loads((here/'triple.json').read_text())
    print('case', 'branch_ms', 'minimum', 'once', 'twice_per_path', 'slack', sep='\t')
    for tag,A,B in load(sys.argv[1]):
        replay(tag,A,B,lower[tag],upper[tag])

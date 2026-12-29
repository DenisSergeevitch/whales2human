"""Separate full-panel check for one insertion per internal gap."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D, getcontext
from hashlib import sha256
from pathlib import Path
import sys
import numpy as np

getcontext().prec = 80
UNIT = 10**9
# Chosen after the first run to cover the thresholds under test.
LIMIT = 400


def inputs(path, tools):
    table = defaultdict(list)
    assert sha256(Path(path).read_bytes()).hexdigest() == (
        '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    with open(path, newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            value = D(r['Focal']) if r['Focal'] else None
            table[r['Tag']].append((D(r['TsTo']), r['REC'], value))

    (key,) = [t for t, rows in table.items() if sum(x == 1 for _, _, x in rows) == 50
              and Counter(x for v, _, x in rows if v >= 30625) == {0: 34, 1: 25}]
    register = Path(tools)/'encounters.csv'
    assert sha256(register.read_bytes().replace(b'\r\n', b'\n')).hexdigest() == (
        '16a38e8f5d8e0ef949f0e34f414115845ad055e6be3b91fde8ac12c2fe9fea21')
    parts, sizes = {}, {}
    with register.open(newline='', encoding='utf-8-sig') as f:
        for r in csv.DictReader(f):
            targets = [a.split(':')[1] for a in r['views'].split() if a.startswith('S19A:')]
            if not targets:
                continue
            (tag,) = [t for t in table if t.endswith(targets[0])]
            freq = Counter(t for t, _, _ in table[tag])
            day = r['date']
            data = parts[day] = []
            sizes[day] = 0
            prev = None
            for t, rec, x in sorted(table[tag], key=lambda z: z[0]):
                usable = freq[t] == 1 and x in (D(0), D(1))
                sizes[day] += int(usable)
                if not usable or (tag == key and x == 1 and t >= 30625):
                    prev = None
                    continue
                if prev is None or rec != prev or t-last > 10:
                    data.append([])
                data[-1].append((t, int(x)))
                prev, last = rec, t
    assert len(parts) == 14 and sum(sizes.values()) == 2888
    return parts, max(sorted(parts), key=sizes.get)


def block(rows, allowance, delay, fixed=False):
    """Sweep all order ideals, without enforcing order within a role.

    Keep both output-bit counts via (m, b), where m is the number of
    insertions and b the total ones emitted. No endpoint formula,
    complement reduction or bound on how many insertions may help.
    """
    n = len(rows)
    assert 1 <= n <= 120
    # Impossible switch count 240 exceeds 2n-2, and 240+2 fits uint8.
    state = {(1 << n)-1: np.zeros((2, 1, 1, 1), dtype=np.uint8)}

    def offer(dst, src, charge, extra, ones):
        view = dst[charge:, extra:, ones:]
        view = view[:src.shape[0], :src.shape[1], :src.shape[2]]
        np.minimum(view, src[:view.shape[0], :view.shape[1], :view.shape[2]], out=view)

    for k in range(n):
        later = {}
        for pending, values in state.items():
            first = (pending & -pending).bit_length()-1
            base = [np.minimum(values[x], values[1-x]+1) for x in (0, 1)]
            for j in range(first, n):
                if j != first and rows[j][0]-rows[first][0] >= delay:
                    break
                if fixed and ((j == 0) != (k == 0) or (j == n-1) != (k == n-1)):
                    continue
                if not pending & (1 << j):
                    continue
                new = pending ^ (1 << j)
                if new not in later:
                    shape = (2, min(k+1, allowance)+1, k+1, 2*k+2)
                    later[new] = np.full(shape, 240, np.uint8)
                for x in (0, 1):
                    cost = int(x != rows[j][1])
                    dest = later[new][x]
                    offer(dest, base[x], cost, 0, x)
                    if k:
                        offer(dest, base[x], cost, 1, 2*x)
                        offer(dest, base[1-x]+1, cost, 1, 1)
        state = later
    s = state[0].min(axis=0).astype(np.int64)
    assert np.all(s.min(axis=2) < 240)
    b = np.arange(2*n, dtype=np.int64)
    total = np.arange(n, 2*n, dtype=np.int64)[:, None]
    num = (s*total-2*b*(total-b)).min(axis=2)
    return (num*UNIT)//total[:, 0]


def combine(profiles, n, limit=LIMIT, boundary=False):
    # Round S-U down, opposite to the primary program.
    e, m = n//100, n//20
    best = np.zeros((e+1, limit+1), dtype=np.int64)
    for p in profiles:
        width = p.shape[1]
        z = np.pad(best, ((0, 0), (width-1, 0)), constant_values=10**15)
        shifted = np.lib.stride_tricks.sliding_window_view(z, width, axis=1)
        new = np.full_like(best, 10**15)
        for i, row in enumerate(p[:e+1]):
            result = (shifted[:e+1-i]+row[::-1]).min(axis=2)
            np.minimum(new[i:], result, out=new[i:])
        best = new
    if boundary:
        assert best[e, m] > 0 or best[e, m]+len(profiles) <= 0
        return best[e, m]
    for i in (0, e):
        (k, *rest) = np.flatnonzero(best[i] < 0)
        assert k and best[i, k-1] > 0 and best[i, k]+len(profiles) <= 0
        for j in (0, m):
            assert best[i, j] > 0 or best[i, j]+len(profiles) <= 0
        print(n, i, m, *(f'{best[i,j]/UNIT:.7f}' for j in (0, m)),
              k, *(f'{best[i,j]/UNIT:.7f}' for j in (k-1, k)))


def main(source, tools='tools'):
    data, omit = inputs(source, tools)
    full = sum(len(g) for day in data.values() for g in day)
    assert full == 2863
    for d, anchor in [(D('0'), False), (D('0.2'), False), (D('0.2'), True)]:
        print('D', d, 'fixed ends', anchor, 'N E M minimum_at_0 minimum_at_M threshold before at')
        profiles = {day: [block(g, full//100, d, anchor) for g in blocks]
                    for day, blocks in data.items()}
        for ignore in (None, omit):
            selected = [z for day in data if day != ignore for z in profiles[day]]
            n = sum(p.shape[1] for p in selected)
            combine(selected, n)

    # Check the four reported strict boundaries in the alternative solver.
    for anchor, edge_pair in [(False, ('0.1297', '0.1256')), (True, ('0.1447', '0.1532'))]:
        for ignored, edge in zip((None, omit), map(D, edge_pair)):
            rows = [g for d in data if d != ignored for g in data[d]]
            n = sum(map(len, rows))
            next_gap = min(v-t for g in rows for (t, _) in g for (v, _) in g if v-t > edge)
            values = []
            for delta in (edge, (edge+next_gap)/2):
                series = [block(g, n//100, delta, anchor) for g in rows]
                values.append(combine(series, n, n//20, True))
            assert values[0] > 0 and values[1] < 0
            print('Edge, N, fixed ends, before, after', edge, n, anchor,
                  *(f'{x/UNIT:.7f}' for x in values))


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run with checks enabled')
    main(*sys.argv[1:])

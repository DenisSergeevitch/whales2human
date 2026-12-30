"""Count the overlap and calculate the outer contrast from the two published tables.
Python 3.11+ standard library. Run in a fresh checkout with no external tables.
"""
from collections import defaultdict
import csv
import gzip
from math import isfinite, sqrt
from pathlib import Path
from statistics import mean, pstdev

HERE = Path(__file__).resolve().parent


def support(path):
    bouts = defaultdict(list)
    seen = set()
    with path.open(newline='') as f:
        for r in csv.DictReader(f):
            k = r['encounter'], int(r['row_line'])
            u = k, int(r['direction'])
            if u in seen:
                raise ValueError('Repeated direction')
            seen.add(u)
            xs = []
            for status, key in [('earlier','X'), ('later','Y')]:
                s = r[status]
                x = None if r[key]=='' else float(r[key])
                if (s not in ('ok','sparse','edge','jump') or (s=='ok') != (x is not None)
                        or x is not None and not abs(x)<=.3):
                    raise ValueError((k, key))
                xs.append(x)
            bouts[k].append(xs)
    earlier, later, common = set(), set(), {}
    nx = ny = both = 0
    for k, rows in bouts.items():
        for x, y in rows:
            if x is not None:
                nx += 1
                earlier.add(k)
            if y is not None:
                ny += 1
                later.add(k)
        pairs = [(x,y) for x,y in rows if x is not None and y is not None]
        if pairs:
            common[k] = tuple(map(mean, zip(*pairs)))
            both += len(pairs)
    return (nx, ny, both), (len(earlier), len(later), len(earlier & later), len(common)), common


def scores(path, actual):
    moves = [dict() for _ in range(1000)]
    with gzip.open(path, 'rt', newline='') as f:
        for r in csv.DictReader(f):
            k, e, n = int(r['shift']), r['encounter'], int(r['bouts'])
            x, y = float(r['sum_X']), float(r['sum_Y'])
            if not (0<=k<1000 and n>0 and isfinite(x+y)) or e in moves[k]:
                raise ValueError((k, e))
            moves[k][e] = n, x, y
    if not all(moves) or set(moves[0]) != {e for e,_ in actual}:
        raise ValueError('Missing placement or actual encounter')
    for e, (n, x, y) in moves[0].items():
        raw = [pair for (g, _), pair in actual.items() if g==e]
        if n != len(raw) or any(abs(s-sum(z))>1e-10 for s,z in zip((x,y), zip(*raw))):
            raise ValueError('Direction totals differ at '+e)
    return moves


def contrast(moves, index):
    def rates(rows):
        sums = defaultdict(float)
        counts = defaultdict(int)
        for row in rows:
            for e, col in row.items():
                sums[e] += sum(col[j] for j in index)
                counts[e] += col[0]
        return {e: total/counts[e] for e,total in sums.items()}

    def relative(row, ref):
        return (sum(sum(col[j] for j in index) - col[0]*ref[e] for e,col in row.items())
                / sum(c[0] for c in row.values()))

    ref = rates(moves[1:])
    obs = relative(moves[0], dict.fromkeys(moves[0],0.))
    x = relative(moves[0],ref)
    left = [relative({a:v for a,v in moves[0].items() if a!=e},ref) for e in moves[0]]
    if len(left) != 13:
        raise ValueError('Check degrees of freedom')
    # Student 97.5th percentile, 12 degrees of freedom.
    half = 2.1788128296634177*max(sqrt(len(left)-1)*pstdev(left),
                                 pstdev(relative(row,ref) for row in moves[1:]))
    centre = rates(moves)
    ranks = [abs(relative(row,centre)) for row in moves]
    return obs, obs-x, x, x-half, x+half, sum(y>=ranks[0]-1e-12 for y in ranks)


def summary():
    directions, bouts, actual = support(HERE/'support.csv')
    moves = scores(HERE/'outer.csv.gz', actual)
    return directions, bouts, [contrast(moves, k) for k in [(1,), (2,), (1,2)]]


if __name__ == '__main__':
    dirs, bouts, stats = summary()
    print('directions earlier / later / both', *dirs)
    print('bouts earlier / later / both / both on the same direction', *bouts)
    print('same directions, observed / shifted / excess / low / high / rank of 1000')
    for name, r in zip(('B-A', 'C-B', 'C-A'), stats):
        print(name, *(f'{x:+.6f}' for x in r[:-1]), r[-1])

"""Post-score tests. No catalogue values enter detection or window choice."""
import csv
from functools import cache
from hashlib import sha256
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import paths as p


def disjoint(rows, rate):
    # List of mark triples independently in conflict in both views.
    both = set.intersection(*[{tri for tri, r in p.triangles(rows, k) if r > rate}
                              for k in (0, 1)])
    edges = [sum(1 << i for i in tri) for tri in sorted(both)]

    @cache
    def pack(used):
        return max(((edge,)+pack(used | edge) for edge in edges if not edge & used),
                   key=len, default=())
    return [[x.t/p.HZ for i, (x, _) in enumerate(rows) if mask >> i & 1] for mask in pack(0)]


def span(groups):
    return min(g[-1][0].t for g in groups)-max(g[0][0].t for g in groups)


def diagnostics(w):
    rows = sum(w.groups, [])
    print('window', w.time, 'span ms', span(w.groups)/p.MS)
    for pair in rows:
        without = [[r for r in g if r != pair] for g in w.groups]
        if span(without) <= 0:
            print('erase overlap', pair[0].t/p.HZ, 'remaining costs', p.costs(sum(without, [])))
    for rate in (6, 12):
        print('disjoint', rate, disjoint(rows, rate))
    for k in (0, 1):
        tri, limit = max(p.triangles(rows, k), key=lambda x: x[1])
        print('critical', 'AB'[k], limit, sorted((rows[i][k].t/p.HZ, rows[i][k].lag/p.MS) for i in tri))
        for error in (.15, .30):
            # Inflate each lag interval for 1 ms of near-time uncertainty.
            slack = (error+42.25/1000)*p.MS
            loss = p.bounds(rows, k, 42.25, slack)[0]
            options = []
            if loss == 1:
                options = [r[0].t/p.HZ for r in rows
                           if p.bounds([x for x in rows if x != r], k, 42.25, slack)[0] == 0]
            print('speed cap', 'AB'[k], error, loss, 'pivots by A time', options)


def compare(folder):
    src = Path(__file__).resolve().parents[1] / 'hawaii-codas.csv'
    assert sha256(src.read_bytes()).hexdigest() == '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0'
    with src.open() as f:
        calls = dict(enumerate(csv.DictReader(f), 2))
    references = ((2446, [419, 420, 421, 422, 429, 430, 431]),
                  (2866, [524, 525]), (5686, [805, 806]), (73460, [1314, 1315]))
    for name, (start, numbers) in zip(p.FILES, references, strict=True):
        a, b = p.inputs(folder, name)
        links = p.join(a, b, p.config(name), 0)
        selected = [w for w in p.scan(links) if min(w.costs) >= 2]
        for part in p.components(selected):
            diagnostics(min(part, key=p.rank))
        used = []
        for line in numbers:
            r = calls[line]
            t = round((float(r['start'])-start)*p.HZ)
            d = float(r['delay_ms'])
            hits = []
            for gap in [0., *map(float, r['gaps_ms'].split())]:
                t += round(gap*p.MS)
                pairs = [x.t/p.HZ for x, y in links if abs(t-y.t) <= 3*p.MS and abs(d-y.d) <= .25]
                hits.append(pairs)
                used.extend(pairs)
            print('catalogue', line, 'A times', hits)
        print('reused matches', sorted({x for x in used if used.count(x) > 1}))


if __name__ == '__main__':
    compare(Path(sys.argv[1]))

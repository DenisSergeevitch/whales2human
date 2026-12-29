"""Independent Gulf audit. Supply clall.txt as sole argument. Python 3.10+, stdlib.

Feasibility via negative cycles on scaled times of threshold crossings.
No reconstruction or assignment to an exposure.
"""
import hashlib
import sys
from collections import Counter
from decimal import Decimal, Inexact, getcontext
from itertools import groupby

getcontext().prec = 60
getcontext().traps[Inexact] = True
ROSTER = '235c 237a 238a 238b 239a 239b 240a 240c 248a 249a 253a 254a 254b 254c'.split()
DIGEST = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
WINDOWS = [(2400, 2400), (2370, 2430), (2100, 2700)]


def read(path):
    tracks = {tag: {} for tag in ROSTER}
    stats = Counter(rows=0, missing=0, nonfinite=0, repeats=0)
    digest = hashlib.sha256()
    with open(path, 'rb') as f:
        header = next(f)
        digest.update(header)
        assert header.strip() == b'"sss" "tag" "z"'
        for line in f:
            digest.update(line)
            if b'"sw02_' not in line:
                continue
            _, t, name, z = line.split()
            name = name[6:-1].decode()
            if name not in tracks:
                continue
            stats['rows'] += 1
            if any(x.strip(b'"') in (b'NA', b'') for x in [t, z]):
                stats['missing'] += 1
                continue
            t, z = Decimal(t.decode()), Decimal(z.decode())
            if not t.is_finite() or not z.is_finite():
                stats['nonfinite'] += 1
                continue
            if t in tracks[name]:
                if tracks[name][t] != z:
                    raise ValueError('conflicting depths')
                stats['repeats'] += 1
            tracks[name][t] = z
    assert digest.hexdigest() == DIGEST and all(tracks.values())
    print('sha256', digest.hexdigest(), 'tags', len(tracks), 'date codes', len({x[:3] for x in tracks}))
    print(dict(stats), 'unique', sum(map(len, tracks.values())))
    # Post hoc check of the coverage statement in the report.
    assert all(z > 20 for obs in tracks.values() for z in obs.values())
    return {name: sorted(obs.items()) for name, obs in tracks.items()}


def feasible(edges):
    # An edge i -> j of weight c requires x[j] - x[i] <= c.
    # Initialize all nodes to zero to allow a source at every node.
    x = [0, 0, 0]
    for _ in x:
        changed = False
        for i, j, cost in edges:
            if x[j] > x[i] + cost:
                x[j] = x[i] + cost
                changed = True
        if not changed:
            assert all(x[j] - x[i] <= c for i, j, c in edges)
            return True
    return False


def runs(series, h, v):
    for deep, chunk in groupby(range(len(series)), lambda i: series[i][1] > h):
        if not deep:
            continue
        ix = list(chunk)
        if max(series[i][1] for i in ix) <= 200:
            continue
        a, b = ix[0], ix[-1]
        bracketed = a > 0 and b + 1 < len(series)
        for i in ix[1:]:
            if abs(series[i][1] - series[i-1][1]) > v * (series[i][0] - series[i-1][0]):
                yield bracketed, 'interior', None
                break
        else:
            # Nodes are zero, v*down-crossing, v*up-crossing.
            edges = [(0, 1, v*series[a][0] - series[a][1] + h),
                     (2, 0, -v*series[b][0] - series[b][1] + h)]
            if a > 0:
                t, z = series[a-1]
                edges.append((1, 0, -v*t - h + z))
            if b+1 < len(series):
                t, z = series[b+1]
                edges.append((0, 2, v*t - h + z))
            if not feasible(edges):
                yield bracketed, 'edge', None
                continue
            span = [(1, 0, -v*series[0][0]), (0, 2, v*series[-1][0])]
            fits = []
            for lo, hi in WINDOWS:
                trial = edges + [(1, 2, hi*v), (2, 1, -lo*v)]
                any_fit = feasible(trial)
                span_fit = feasible(trial + span)
                assert (any_fit and bracketed) == span_fit
                fits.append((any_fit, span_fit))
            yield bracketed, 'ok', fits


def selftest():
    # A triangular dive with both slopes exactly at the cap.
    assert list(runs([(0,10),(1200,2410),(2400,10)], 10, 2)) == [
        (True, 'ok', [(True, True)]*3)]
    assert list(runs([(0,10),(1200,2410),(2399,10)], 10, 2)) == [
        (True, 'edge', None)]
    assert list(runs([(0,250),(1,254)], 10, 3)) == [(False, 'interior', None)]
    assert not list(runs([(0,200)], 10, 3))
    assert list(runs([(0,2411)], 10, 2)) == [
        (False, 'ok', [(False,False), (True,False), (True,False)])]
    assert list(runs([(0,250),(80,10)], 10, 3)) == [
        (False, 'ok', [(True,False)]*3)]
    assert list(runs([(0,10),(1200,2410),(2399,12),(2400,10)], 10, 2)) == [
        (True, 'ok', [(True,True)]*3)]
    assert list(runs([(0,10),(1200,2410),(2400,10),(3600,2410),(4800,10)], 10, 2)) == [
        (True, 'ok', [(True,True)]*3)]*2


def evaluate(tracks, h, v):
    hits = [[[], [], []] for _ in WINDOWS]
    counts = Counter()
    for name, obs in tracks.items():
        for br, status, fits in runs(obs, h, v):
            counts['bracketed' if br else 'unbracketed', status] += 1
            if fits is None:
                continue
            for keep, (any_fit, span_fit) in zip(hits, fits):
                for bucket, test in zip(keep, (any_fit, any_fit and br, span_fit)):
                    if test:
                        bucket.append(name)
    print('h,v', h, v, 'n', sum(counts.values()), sorted(counts.items()))
    dates = sorted({x[:3] for x in tracks})
    for win, groups in zip(WINDOWS, hits):
        for label, names in zip(('any','bracket','span'), groups):
            omitted = []
            for d in dates:
                left = [x for x in names if x[:3] != d]
                omitted.append((len(left), len(set(left)), len({x[:3] for x in left})))
            print(win, label, len(names), len(set(names)), len({x[:3] for x in names}),
                  'delete min,max', [(min(a), max(a)) for a in zip(*omitted)],
                  sorted(Counter(names).items()))


if __name__ == '__main__':
    selftest()
    data = read(sys.argv[1])
    for level, cap in [(10,3),(10,2),(10,5),(5,3),(20,3)]:
        evaluate(data, level, cap)

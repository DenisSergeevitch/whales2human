"""Second, scalar implementation and the post-score depth challenge."""
from pathlib import Path
from statistics import median, mean
from math import log, isfinite
from bisect import bisect_left as left, bisect_right as right
import csv
import hashlib
import sys
import rdata

HERE = Path(__file__).resolve().parent


def rebuild(file, movement):
    for path, digest in zip([file, movement], [
        '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2',
        'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8']):
        with open(path, 'rb') as f:
            assert hashlib.file_digest(f, 'sha256').hexdigest() == digest
    lists = [set(), set()]
    with open(file, 'rb') as f:
        for line in f:
            if b'sw19_241' not in line:
                continue
            _, t, name, z = line.decode().replace('"', '').split()
            if z != 'NA' and isfinite(float(z)) and isfinite(float(t)):
                b = ['sw19_241a', 'sw19_241b'].index(name)
                lists[b].add(float(t)+4230*b)
    x, y = map(sorted, lists)
    marked = set()
    for i in range(len(x)-4):
        dx = [x[u+1]-x[u] for u in range(i, i+4)]
        if min(dx) <= .2:
            continue
        for j in range(left(y, x[i]-3), min(len(y)-4, left(y, x[i]+3))):
            if all(abs(y[j+k+1]-y[j+k]-d) < .002 for k, d in enumerate(dx)):
                marked.update((i+k, j+k) for k in range(5))
    trains = []
    for i, j in sorted(marked):
        for run in trains[::-1]:
            u, v = run[-1]
            if x[i]-x[u] <= 60 and abs(y[j]-x[i]-(y[v]-x[u])) < .02:
                run.append((i, j))
                break
        else:
            trains.append([(i, j)])
    trains = [r for r in trains if len(r) >= 12]
    assert len(trains) == 50
    obj = rdata.read_rda(movement)
    grids = []
    for tag in ('sw19_241a', 'sw19_241b'):
        g = []
        for pos, (r, flag) in enumerate(zip(obj['mtab'].itertuples(),
                                            obj['fitBool_baseline'].flatten()), 1):
            if r.ind == tag:
                g.append((r.datetime-1567036800, r.depth_first, int(r.fluken),
                          bool(flag), pos, r.state == 'Surface'))
        grids.append(sorted(g))
    return [[t+30765.4 for t in s] for s in (x, y)], marked, trains, grids


def gap(t, i):
    delta = [t[j+1]-t[j] for j in range(i, i+4)]
    p = median(delta[:3])
    return log((t[i]-t[i-1])/p), log(p), min(delta)


def select(t, blocked, A, B, i, wait):
    ta, tb = [[r[0] for r in series] for series in (A, B)]

    def get(j):
        k = left(tb, t[j]+wait)
        h = left(tb, t[j]-3)-2
        if h < 1 or k >= len(tb) or t[j+4] >= tb[k]:
            return
        a = right(ta, tb[h])-1
        if a < 0 or tb[h]-ta[a] >= 60:
            return
        g, pace, minimum = gap(t, j)
        if minimum <= .198:
            return
        z, f = B[h][1:3]
        v = z-B[h-1][1]
        flags = A[a][3] and B[h][3] and B[h-1][3]
        return (flags, (v > 0)-(v < 0)), (z, v, A[a][1], f, f-B[h-1][2],
                                         pace, tb[k]-t[j], g), h, k

    key, real, h, k = get(i)
    choices = {name: [] for name in ['b', 'c', 'depth', 'twelve']}
    for j in range(max(1, left(t, t[i]-3600)), min(len(t)-4, right(t, t[i]+3600))):
        if left(blocked, t[j]-120) < right(blocked, t[j]+120):
            continue
        comp = get(j)
        if not comp or comp[0] != key:
            continue
        _, v, ref, target = comp
        loss = [abs(a-b)/s for a, b, s in zip(v, real, (100, 20, 200, 2, 2, .2, 30, 1))]
        tie = (abs(t[j]-t[i]), j, ref, target)
        if abs(v[-1]) < .1:
            choices['c'].append((sum(loss[:-1]), *tie))
        elif abs(v[-1]) > .2 and v[-1]*real[-1] > 0:
            row = (sum(loss), *tie)
            choices['b'].append(row)
            if target-ref == k-h and max(loss[:2]) <= 1:
                choices['depth'].append(row)
                if j+11 < len(t) and t[j+11] < tb[target]:
                    choices['twelve'].append(row)
    winners = {name: min(rows)[-2:] for name, rows in choices.items() if rows}
    return {'real': (h, k), **winners}


def main():
    times, marked, trains, grids = rebuild(*sys.argv[1:])
    banned = [sorted({times[b][pair[b]] for pair in marked}) for b in (0, 1)]
    with (HERE / 'cases.csv').open() as f:
        cases = list(csv.DictReader(f))
    out = []
    for case in cases:
        train = trains[int(case['run'])-1]
        g = [abs(gap(times[q], train[0][q])[0]) for q in (0, 1)]
        b = int(g[1] > .2)
        assert g[b] > .2 and g[1-b] < .1 and 'ab'[1-b] == case['A']
        i = train[0][b]
        B = grids[b]
        wait = max(times[q][train[11][q]] for q in (0, 1))+10-times[b][i]
        matches = select(times[b], banned[b], grids[1-b], B, i, wait)
        row = dict(run=case['run'])
        for arm, (h, k) in matches.items():
            f = B[h][2]
            d = B[k][2]-f
            if arm in ('real', 'b', 'c'):
                prefix = '' if arm == 'real' else arm+'_'
                for key, value in dict(ref=B[h][4], row=B[k][4], D=d, P=f-B[h-1][2],
                                       submerged=int(not any(r[5] for r in B[h-1:k+1])),
                                       gain=abs(d)-abs(B[k][2]-max(0, f-1))).items():
                    assert value == int(case[prefix+key]), (case['run'], arm, key)
            row[arm+'_row'] = B[k][4]
            row[arm+'_D'] = d
            row[arm+'_last'] = B[k][2]-B[k-1][2]
        out.append(row)
    assert len(out) == 26
    print('Verified 26 triplets. Controls share a target', sum(
        r['b_row'] == r['c_row'] for r in out))
    for arm in ['b', 'depth', 'twelve']:
        rows = [r for r in out if arm+'_D' in r]
        print(arm, len(rows), 'runs', [r['run'] for r in rows])
        for col in ['_D', '_last']:
            if rows:
                print(col, 'real, original, new, real minus new',
                      *[round(mean(r[key+col] for r in rows), 5) for key in ['real', 'b', arm]],
                      round(mean(r['real'+col]-r[arm+col] for r in rows), 5))
    with (HERE / 'challenge.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in out for k in r),
                                lineterminator='\n')
        writer.writeheader()
        writer.writerows(out)


if __name__ == '__main__':
    main()

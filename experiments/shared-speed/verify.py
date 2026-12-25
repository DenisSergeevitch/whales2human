"""Second calculation of T-2888 from the pinned files plus the post-hoc check."""
from bisect import bisect_left as left, bisect_right as right
import csv
import hashlib
from math import ceil, floor, isfinite, log
from pathlib import Path
from statistics import median, mean
import sys
import pymupdf
import rdata

HERE = Path(__file__).resolve().parent


def rebuild(file, movement, appendix):
    for path, digest in zip([file, movement, appendix], [
        '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2',
        'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8',
        '2cfbbfaf3ab2542139d7bcd93977c110463ae1442be606290e8c674a20178c19']):
        with open(path, 'rb') as f:
            if not __debug__ or hashlib.file_digest(f, 'sha256').hexdigest() != digest:
                raise ValueError('Check files and enable assertions')
    tags = ('sw19_241a', 'sw19_241b')
    sets = [set(), set()]
    with open(file, 'rb') as f:
        for line in f:
            if b'sw19_241' in line:
                _, t, name, z = line.decode().replace('"', '').split()
                if name in tags and z != 'NA' and isfinite(float(z)) and isfinite(float(t)):
                    b = tags.index(name)
                    sets[b].add(float(t)+4230*b)
    x, y = map(sorted, sets)
    hits = set()
    for i in range(len(x)-4):
        dx = [x[u+1]-x[u] for u in range(i, i+4)]
        if min(dx) <= .2:
            continue
        for j in range(left(y, x[i]-3), min(len(y)-4, left(y, x[i]+3))):
            if all(abs(y[j+k+1]-y[j+k]-d) < .002 for k, d in enumerate(dx)):
                hits.update((i+k, j+k) for k in range(5))
    trains = []
    for i, j in sorted(hits):
        for run in trains[::-1]:
            u, v = run[-1]
            if x[i]-x[u] <= 60 and abs(y[j]-x[i]-(y[v]-x[u])) < .02:
                run.append((i, j))
                break
        else:
            trains.append([(i, j)])
    trains = [r for r in trains if len(r) >= 12]
    assert len(trains) == 50
    times = [[t+30765.4 for t in s] for s in (x, y)]
    banned = [sorted({times[b][pair[b]] for pair in hits}) for b in (0, 1)]
    table = rdata.read_rda(movement)['mtab']
    grids = [sorted((r.datetime-1567036800, r.depth_first, r.fluken)
                    for r in table.itertuples() if r.ind == tag) for tag in tags]
    events = {}
    for n, run in enumerate(trains, 1):
        votes = []
        for t, i in zip(times, run[0]):
            p = median(t[j+1]-t[j] for j in range(i, i+3))
            votes.append(abs(log((t[i]-t[i-1])/p)) if i else float('nan'))
        b = int(votes[1] > .2)
        if not (votes[b] > .2 and votes[1-b] < .1):
            continue
        t = times[b][run[0][b]]
        start = min(times[q][run[0][q]] for q in (0, 1))
        boundary = max(times[q][run[11][q]] for q in (0, 1))+10
        g = grids[b]
        u = left(g, (boundary,))
        if u < 3 or u == len(g) or left(g, (start,))-2 < 3:
            continue
        k = g[u][0]
        a = grids[1-b]
        j = right(a, (k, float('inf')))-1
        if j < 3 or k-a[j][0] >= 60:
            continue
        h = left(g, (t-3,))-2
        events[n] = (b, t, k, int(g[u][2] < g[h][2]))
    assert len(events) == len({int(e[2]//60) for e in events.values()}) == 26
    tracks = [{}, {}]
    with pymupdf.open(appendix) as doc:
        for b, page in enumerate((182, 195)):
            for idx, d in enumerate(doc[page-1].get_drawings()):
                if d.get('color') != (0, 0, 1) or not 139 <= d['rect'].y0 <= 213:
                    continue
                pts = [s[1] for s in d['items']]+[d['items'][-1][-1]]
                # Tick coordinates on both pages, checked independently of the grid reader.
                tx = [39600+(p.x-63.215999603271484)*61200/(1083-63.215999603271484)
                      for p in pts]
                tracks[b][idx] = tx, [(212-p.y)/24 for p in pts]
    assert [len(t) for t in tracks] == [31, 22]
    return events, banned, grids, tracks


def integral(path, a, end):
    x, v = path
    area = 0.
    assert x[0] <= a < end <= x[-1]
    for j in range(max(1, right(x, a)), left(x, end)+1):
        u, w = max(x[j-1], a), min(x[j], end)
        slope = (v[j]-v[j-1])/(x[j]-x[j-1])
        area += (w-u)*(v[j-1]+slope*((w+u)/2-x[j-1]))
    return area/(end-a)


def score(path, k, f):
    actual = integral(path, k, k+60)
    d = actual-f[0]
    return d, f[1], abs(d)-abs(actual-max(0, f[0]-.1)), actual-integral(path, k-30, k)


def margin(x, t, k):
    lo, hi = t-78-x[0], x[-1]-k-60
    return lo <= hi, min(lo, hi)


def verify(rows, events, banned, grids, tracks):
    results = []
    for row in rows:
        n, clock = int(row['run']), int(row['clock'])
        b, t, k, fall = events[n]
        t, k = t-clock, k-clock
        assert 'ab'[b] == row['B'] and int(row['fall']) == fall
        relevant = [(i, p) for i, p in tracks[b].items() if margin(p[0], t, k)[1] >= 0]
        if not relevant:
            assert row['status'] == 'gap'
            continue
        (i, path), = relevant
        assert int(row['path']) == i
        g = grids[b]

        def context(p, at):
            v = integral(p, at-48, at-18)
            j = right(g, (at+clock-18, float('inf')))-1
            assert j >= 1
            return v, v-integral(p, at-78, at-48), g[j][1], g[j][1]-g[j-1][1]

        real = context(path, t)
        side, distance = margin(path[0], t, k)
        pools = {'control': [], 'edge': [], 'depth': []}
        for j, p in tracks[b].items():
            if j != i and clock:
                continue
            bound = 20 if i == j else 1080
            x = p[0]
            lo = max(-bound, ceil((x[0]+78-t)/60))
            hi = min(bound, floor((x[-1]-60-k)/60))
            for m in range(lo, hi+1):
                u, w = t+60*m, k+60*m
                if abs(m) < 4 or left(banned[b], u+clock-78) < right(banned[b], w+clock+60):
                    continue
                alt, gap = margin(x, u, w)
                if i != j and (side != alt or abs(gap-distance) > 60):
                    continue
                f = context(p, u)
                loss = [abs(a-c)/s for a, c, s in zip(real, f, (.2, .2, 100, 20))]
                item = (sum(loss), abs(m), m, j, f)
                pools['control' if i == j else 'edge'].append(item)
                if i != j and max(loss[2:]) <= 1:
                    pools['depth'].append(item)
        assert pools['control']
        out = dict(run=n, near=int(distance <= 120))
        for key in ('real', 'control', 'edge', 'depth'):
            if key == 'real':
                m, j, f = 0, i, real
            elif pools[key]:
                _, _, m, j, f = min(pools[key])
            else:
                continue
            d, trend, gain, recent = score(tracks[b][j], k+60*m, f)
            if key in ('real', 'control'):
                pre = '' if key == 'real' else 'control_'
                for col, value in zip(['D', 'P', 'gain'], (d, trend, gain)):
                    assert abs(float(row[pre+col])-value) < 1e-7
                if pre:
                    assert int(row['shift']) == m
            out.update({key+'_D': d, key+'_last': recent, key+'_gain': gain})
            if key in ('edge', 'depth'):
                out[key+'_shift'] = m
        if not clock:
            results.append(out)
    return results


def main():
    with (HERE/'cases.csv').open() as f:
        rows = list(csv.DictReader(f))
    source = rebuild(*sys.argv[1:])
    assert {(c, n) for c in (-5, 0, 5) for n in source[0]} == {
        (int(r['clock']), int(r['run'])) for r in rows}
    out = verify(rows, *source)
    print('Checked', len(rows), 'rows.')
    for label, subset in [('near', [r for r in out if r['near']]),
                          ('far', [r for r in out if not r['near']]),
                          ('drop three', [r for r in out if r['run'] not in (10, 23, 25)])]:
        print(label, len(subset), mean(r['real_D']-r['control_D'] for r in subset))
    for arm in ['edge', 'depth']:
        use = [r for r in out if arm+'_D' in r]
        print(arm, len(use), 'runs', [r['run'] for r in use])
        if use:
            for key in ['D', 'gain', 'last']:
                a, b, c = [mean(r[z+'_'+key] for r in use) for z in ('real', 'control', arm)]
                print(key, 'real, original, new, real-original, real-new', a, b, c, a-b, a-c)
    with (HERE/'edge.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=dict.fromkeys(k for r in out for k in r),
                           lineterminator='\n')
        w.writeheader()
        for row in out:
            w.writerow({k: round(v, 7) for k, v in row.items()})


if __name__ == '__main__':
    main()

"""Matched vertical displacement on four Norwegian deployments."""
import hashlib
import sys
from pathlib import Path
from statistics import mean
from math import isfinite
from datetime import datetime, timezone
import numpy as np
import rdata

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != 'aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8':
    raise ValueError("Wrong S160W supplement")
raw = rdata.read_rda(path)
m = raw['mtab']
m['base'] = raw['fitBool_baseline']


def tag(name):
    f = m[m.ind == 'sw19_'+name].sort_values('datetime')
    times = np.rint(f.datetime.to_numpy()*1000).astype(int)
    assert np.all(np.diff(times) == 60000)
    print(name, len(times), *(datetime.fromtimestamp(t/1000, timezone.utc).isoformat()
                              for t in (times[0], times[-1])))
    return times[0], f[['depth_first','BUZZ_pres','base']].to_numpy(float, na_value=np.nan)


def matches(A, B, shift):
    ta, a = A
    tb, b = B
    offset = (tb-ta)//60000 - 2 + shift
    groups = [[], []]
    lost = [0, 0]
    for i in range(2, len(b)):
        j = i+offset
        if j < 3 or j >= len(a):
            continue
        x, y = a[j-3:j+1], b[i-2:i+1]
        if not all(r[2] == 1 and isfinite(r[0]) for r in (*x, *y)):
            continue
        if min(x[-1,0], y[-1,0]) < 100:
            continue
        if not set([*x[:,1], *y[:-1,1]]) <= {0, 1} or sum(x[:,1]) != 2:
            continue
        spaced = int(np.diff(np.flatnonzero(x[:,1]))[0] > 1)
        if i+2 >= len(b) or not isfinite(b[i+2,0]):
            lost[spaced] += 1
            continue
        features = [x[-1,0], y[-1,0], *np.diff(x[-2:,0]), *np.diff(y[:,0]),
                    sum(y[:-1,1]), i]
        groups[spaced].append((i, np.array(features)))
    controls, cases = groups
    print('adj spaced missing-by-class', len(controls), len(cases), *lost)
    pairs = []
    for i, f in cases:
        if not controls:
            break
        k = min(range(len(controls)), key=lambda n:
                sum(abs(controls[n][1]-f)/[100,100,30,30,30,1,30]))
        h, _ = controls.pop(k)
        def travel(t, step):
            return abs(b[t+step,0]-b[t,0])
        pairs.append((i, h, travel(i,2), travel(h,2), travel(i,-2)-travel(h,-2)))
    return pairs


def report(rows):
    if rows:
        print(len(rows), 'spaced adjacent delta prior', *np.round([
            mean(r[2] for r in rows), mean(r[3] for r in rows),
            mean(r[2]-r[3] for r in rows), mean(r[4] for r in rows)], 3))


for left, right in [('241a','241b'), ('244a','245a'), ('255b','255c'), ('259a','259b')]:
    tags = {n:tag(n) for n in (left,right)}
    original = {}
    for shift in (0,8,-1,1):
        all_rows = []
        primary = []
        for a,b in [(left,right),(right,left)]:
            print('B', b, shift, end=' ')
            rows = matches(tags[a], tags[b], shift)
            links = {(i,h) for i,h,*_ in rows}
            if shift == 0:
                original[b] = links
                primary.append((b, rows))
            else:
                print('unchanged matches', len(original[b] & links))
            report(rows)
            if shift == 0:
                print('misses (B zero-based spaced/adjacent rows)',
                      ' '.join(f'{i}/{h}' for i,h,x,y,_ in rows if x <= y))
            all_rows.extend(rows)
        print('combined', shift)
        report(all_rows)
        if shift == 0 and left == '241a':
            # Post hoc diagnostics only. Work on the original matches.
            gaps = []
            timed = []
            for name, subset in primary:
                start, series = tags[name]
                depth = series[:, 0]
                for i, h, x, y, _ in subset:
                    gaps.append((abs(i-h), abs(depth[i]-depth[h]),
                                 abs((depth[i]-depth[i-1])-(depth[h]-depth[h-1]))))
                    hours = {(start + k*60000)//3600000 for k in (i, h)}
                    timed.append((hours, x-y))
            print('median mismatch (min, m, m/min)', np.median(gaps, axis=0))
            print('within one scale on all three',
                  sum(dt <= 30 and dz <= 100 and dv <= 30 for dt, dz, dv in gaps))
            omitted = [mean(delta for hours, delta in timed if hour not in hours)
                       for hour in set.union(*(hours for hours, _ in timed))]
            print('omit common UTC hour', min(omitted), max(omitted))
            # The planned prior overlaps A. End a second check before
            # the earliest possible A bin start (strictly after t-6).
            before = []
            for name, subset in primary:
                _, series = tags[name]
                for i, h, *_ in subset:
                    assert min(i, h) >= 8
                    past = [series[k-8:k-5] for k in (i, h)]
                    assert all(np.all(s[:, 2] == 1) and np.isfinite(s[:, 0]).all()
                               for s in past)
                    u, v = [abs(s[-1, 0] - s[0, 0]) for s in past]
                    before.append(u - v)
            print('before cue window', len(before), mean(before))
            drops = [mean(x-y for i,h,x,y,_ in all_rows if hour not in (i//60,h//60))
                     for hour in {t//60 for r in all_rows for t in r[:2]}
                     if any(hour not in (r[0]//60,r[1]//60) for r in all_rows)]
            if drops:
                print('omit elapsed hour', min(drops), max(drops))


def recount(sender, receiver):
    """Independent timestamp join and enumeration of the six strings."""
    def records(letter):
        frame = m[m.ind == 'sw19_241'+letter].sort_values('datetime')
        return list(frame[['datetime','depth_first','BUZZ_pres','base']].itertuples(
            index=False, name=None))

    a, b = records(sender), records(receiver)
    pool = {}
    test = {}
    for i in range(2,len(b)-2):
        t, z, _, _ = b[i]
        window = [r for r in a if t-360 < r[0] <= t-120]
        if len(window) != 4 or not all(r[3] and isfinite(r[1])
                                       for r in window+b[i-2:i+1]):
            continue
        if min(z,window[-1][1]) < 100 or not isfinite(b[i+2][1]):
            continue
        marks = tuple(r[2] for r in window)
        if marks in [(1,1,0,0),(0,1,1,0),(0,0,1,1)]:
            group = pool
        elif marks in [(1,0,1,0),(1,0,0,1),(0,1,0,1)]:
            group = test
        else:
            continue
        if all(r[2] in (0,1) for r in b[i-2:i]):
            p,q = b[i-2:i]
            u,v = window[-2:]
            group[i] = (v[1],z,v[1]-u[1],q[1]-p[1],z-q[1],p[2]+q[2],i)
    differences = []
    for i,row in test.items():
        h = min(pool,key=lambda j:sum(abs(x-y)/s for x,y,s in
                zip(row,pool[j],(100,100,30,30,30,1,30))))
        del pool[h]
        differences.append(abs(b[i+2][1]-b[i][1])-abs(b[h+2][1]-b[h][1]))
    return differences


check = recount('a','b') + recount('b','a')
print('recount',len(check),round(mean(check),3),sum(d <= 0 for d in check))

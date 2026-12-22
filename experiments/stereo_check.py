"""Recount from individual peaks. Audit lag estimates against the original stereo channels."""
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from itertools import combinations
from pathlib import Path
from statistics import median
import csv
import hashlib
import sys

import numpy as np
from scipy import signal
import soundfile as sf


def inventory(manifest, markerfile, survey):
    assert hashlib.sha256(markerfile.read_bytes()).hexdigest() == (
        '4722f87af5fb01470adfab5a3a988a8ac84a95f44df38029fee2d720b0698386')
    clocks = defaultdict(list)
    with markerfile.open() as f:
        for v in csv.DictReader(f):
            if v['species'] == 'Pm' and v['DriftName'].startswith(survey.upper()+'_'):
                clocks[int(v['DriftName'].split('_')[1])].append(datetime.fromisoformat(v['UTC']))
    for stamps in clocks.values():
        stamps.sort()
    roster = {}
    counts = []
    for line in manifest.read_text().splitlines():
        s, d, name, *_ = line.split()
        if s != survey:
            continue
        stamp = (datetime.strptime(name[-20:-5], '%Y%m%d_%H%M%S') if '_' in name
                 else datetime.strptime(name[-17:-5], '%y%m%d%H%M%S'))
        ts = clocks[int(d)]
        counts.append(bisect_left(ts, stamp+timedelta(minutes=1))-bisect_left(ts, stamp))
        assert Path(name).stem not in roster
        roster[Path(name).stem] = stamp.date()
    print('selection', survey, len(counts), len(set(roster.values())), min(counts), max(counts))
    assert min(counts) >= 25
    return roster


def reject(a, b):
    ds = sorted(x-y for x in a for y in b)
    if min(map(abs, ds)) < 2880 or any(y-x <= 1152 for x, y in zip(ds, ds[2:])):
        return True
    for p in combinations(a, 3):
        for q in combinations(b, 3):
            limits = [(.98, 1.02)]
            for (x, y), (u, v) in zip(combinations(p, 2), combinations(q, 2)):
                limits.append(((v-u-288)/(y-x), (v-u+288)/(y-x)))
            if max(l for l, h in limits) <= min(h for l, h in limits):
                return True
    return False


def rebuild(t, stop):
    live, allpaths, valid = {}, {}, {}
    for z, row in t.items():
        live = {k: v for k, v in live.items() if z-k <= 144000}
        matches = [k for k in live if abs(t[k][1]-row[1]) <= 16]
        if matches and z-max(matches) < 1920:
            continue
        prior = [live.pop(k) for k in matches]
        h = (prior[0][-3:] if len(prior) == 1 else [])+[z]
        live[z] = allpaths[z] = h
        gaps = [u-v for u, v in zip(h[1:], h)]
        if (len(h) == 4 and min(gaps) >= 28800 and max(gaps) <= 134400
                and 2*max(gaps) <= 3*min(gaps) and all(t[k][-1] == 0 and t[k][2]*row[2] > 0 for k in h)):
            valid[z] = h
    for z, b in valid.items():
        if z < 5760000 or stop-z < 148800:
            continue
        for now, a in valid.items():
            if now > z+48000:
                break
            if (now >= z+4800 and min(abs(t[x][1]-t[y][1]) for x in a for y in b) >= 48
                    and not reject(a, b)):
                hit = next((i for i in allpaths if z < i <= z+144000 and abs(t[i][1]-t[z][1]) <= 16), -1)
                if hit < 0:
                    label = 'missing'
                elif hit-now <= 4800:
                    label = 'underway'
                elif allpaths[hit][-2:-1] != [z] or t[z][2]*t[hit][2] < 0:
                    label = 'competing'
                else:
                    label = 'clipped' if t[hit][3] else 'scored'
                yield a, b, hit, label
                break


def estimates(a, b, lag):
    scale = median(v-u for u, v in zip(b, b[1:]))

    def rates(h):
        return [(lag[v]-lag[u])*scale/(v-u) for u, v in zip(h, h[1:])]

    x, y = rates(a), rates(b)
    ref = sorted(x[:2]+y)[2]
    dx = (2*x[-1]-sum(x[:2]))/8
    dy = (2*y[-1]-sum(y[:2]))/8
    return np.array([ref, ref+dx, ref-dx, 0, median(y), ref+dy, (lag[a[-1]]-lag[a[-2]])/4])


def native(f, t):
    rate = f.samplerate
    mid, h, k = [round(w*rate) for w in (.020, .0005, .0069)]
    f.seek(round(t*rate/96000)-mid)
    coeff = signal.butter(4, [6000, 18000], fs=rate, btype='bandpass', output='sos')
    x, y = signal.sosfiltfilt(coeff, f.read(2*mid), axis=0).T
    v = y[mid-h-k:mid+h+k]
    c = abs(np.correlate(v, x[mid-h:mid+h]))/np.maximum(np.sqrt(np.correlate(v*v, np.ones(2*h))), 1e-14)
    m = np.argmax(c)
    step = 0.
    if 0 < m < 2*k:
        left, top, right = c[m-1:m+2]
        if 2*top > left+right:
            step = .5*(left-right)/(left-2*top+right)
    return 1e6*(m-k+step)/rate


def verify(cache, folder, log, roster):
    printed, counts, totals = defaultdict(list), Counter(), Counter()
    daily = defaultdict(lambda: defaultdict(list))
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] == 'file':
            printed[p[1]]
        elif p[0] == 'trial':
            printed[p[1]].append(p)
    assert printed.keys() == roster.keys()
    for name, date in roster.items():
        with np.load(cache/(name+'.npz')) as dump:
            stop = round(float(dump['hi'])*96000)
            pulses, ac = dump['pulses'], dump['ac']
        t = {int(r[0]): r for r in pulses}
        assert len(t) == len(pulses)
        index = {x: i for i, x in enumerate(t)}
        lag = {x: t[x][1]*125/12 for x in t}

        def peak(q):
            pool = sum(ac[index[i]] for i in q)
            return 288+np.argmax(pool[:, 288:961], axis=1)

        needed, used = [], set()
        for (a, b, hit, label), row in zip(rebuild(t, stop), printed[name], strict=True):
            ids = [index[i] for i in a+b]+[index.get(hit, -1)]
            assert list(map(int, row[2:11])) == ids and row[11] == label
            u, v = peak(a), peak(b)
            strong = int(max(abs(u[1]-u[0]), abs(v[1]-v[0])) <= 19 and min(abs(u-v)) >= 48)
            assert list(map(int, row[12:17])) == [strong, *u, *v]
            pred = estimates(a, b, lag)
            assert np.allclose(pred, list(map(float, row[18:])), rtol=0, atol=1e-9)
            counts[label, strong] += 1
            if label == 'scored':
                y = lag[hit]-lag[b[-1]]
                assert abs(float(row[17])-y) < 1e-9
                loss = abs(pred-y)
                daily['all'][date].append(loss)
                if hit-a[-1] > 7680:
                    daily['extra30ms'][date].append(loss)
                if strong:
                    daily['shape'][date].append(loss)
                if used.isdisjoint(ids):
                    daily['disjoint'][date].append(loss)
                    used.update(ids)
                needed.append((a, b, hit, loss))
        if not needed:
            continue
        with sf.SoundFile(folder/(name+'.flac')) as f:
            marks = sorted({i for a, b, hit, _ in needed for i in a+b+[hit]})
            alt = {i: native(f, i) for i in marks}
        ok = {i for i in marks if abs(lag[i]-alt[i]) <= 25}
        totals.update(marks=len(marks), confirmed=len(ok), files=1)
        for a, b, h, loss in needed:
            if ok.issuperset(a+b+[h]):
                daily['confirmed'][date].append(loss)
                daily['remeasured'][date].append(abs(estimates(a, b, alt)-(alt[h]-alt[b[-1]])))
    print('checked', counts, totals)
    for k, dates in daily.items():
        print('audit', k, sum(map(len, dates.values())), len(dates),
              *np.mean([np.mean(group, axis=0) for group in dates.values()], axis=0))


if __name__ == '__main__':
    cache, folder, log, manifest, markerfile = map(Path, sys.argv[1:6])
    verify(cache, folder, log, inventory(manifest, markerfile, sys.argv[6]))

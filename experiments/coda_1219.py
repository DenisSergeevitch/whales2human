"""T-1219. Input checks, history and timing adapted from T-1189."""
import csv
import hashlib
import math
import sys
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.spatial.distance import cdist

S = 10**9
TAGS = {
    'sw14_119a': ('SALLY','1b7cfcc18195c63bcd6e800f76269859ed84606be88e7f3a7a2a66c3b5648f48'),
    'sw14_119b': ('TBB','782295a97a144402a26f8b107704b21247c3b68ade1e96912a7e33f5c5942c4e'),
    'sw15_078b': ('NALGENE','d72d1eebd2433a8ec2594ce3c06d864895f837611302fbe4b8da32d82c13d2ef'),
    'sw15_078c': ('TWEAK','88f7fb43f9a8c70a68f669f66cdd297755e5afd86631bfeb2da7005da54e9704'),
    'sw15_090a': ('PINCHY','3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371'),
    'sw15_090b': ('FORK','277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8')}
CLICKS = '266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2'
NAMES = '17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
PAIRS = {'sw14_119': ('a','b',187017), 'sw15_078': ('b','c',124262), 'sw15_090': ('a','b',144972)}


def verify(p, digest):
    with p.open('rb') as f:
        if hashlib.file_digest(f,'sha256').hexdigest() != digest:
            raise ValueError('Source mismatch '+p.name)


def load(clicks, names, motion):
    verify(clicks,CLICKS)
    verify(names,NAMES)
    with names.open() as f:
        rows = list(csv.DictReader(f))
    raw = {k: [] for k in TAGS}
    identifiers = {('"'+k+'"').encode():k for k in raw}
    with clicks.open('rb') as f:
        next(f)
        for line in f:
            _,ts,name,z = line.split()
            if name in identifiers:
                time = round(Decimal(ts.decode())*S)
                raw[identifiers[name]].append((time,float(z) if z != b'NA' else math.nan))
    result = {}
    for tag,(wearer,digest) in TAGS.items():
        assert {r['Name'] for r in rows if r['Tag']=='sw'+tag[5:]} == {wearer}
        mat = motion/(tag+'prh10.mat')
        verify(mat,digest)
        data = loadmat(mat,squeeze_me=True,variable_names=['p','pitch','roll','head','fs'])
        assert data['fs'] == 10
        t,z = map(np.array,zip(*raw[tag]))
        i = t//(S//10)
        ok = (i>=0)&(i<len(data['p']))&np.isfinite(z)
        discrepancy = np.nanmedian(abs(z[ok]-data['p'][i[ok]]))
        print('input',tag,wearer,len(t),len(np.unique(t)),int(ok.sum()),f'{discrepancy:.3f}')
        # Check the sign convention against the tag's own pressure. The two
        # channels may share a source and cannot establish absolute time.
        if tag[-1] == PAIRS[tag[:-1]][1]:
            delay = PAIRS[tag[:-1]][2]*(S//100)
            for sign in (-1, 1):
                j = (t+delay-sign*delay)//(S//10)
                use = ok & (j < len(data['p']))
                wrong = np.nanmedian(abs(z[use]-data['p'][j[use]]))
                print('depth',tag,sign,int(use.sum()),f'{wrong:.3f}')
        result[tag] = np.unique(t),data
    return result


def signals(t, cut):
    last = t.searchsorted(cut*S, side='right') - 1
    gaps = np.diff(t[np.maximum(last[:, None] + np.arange(-4, 1), 0)])
    age = cut*S - t[np.maximum(last, 0)]
    good = (last >= 4) & (age < 7*S) & ((gaps >= S//5) & (gaps <= 3*S//2)).all(1)
    gap = good & (age >= 2*S)
    fast = good & ~gap & (20*gaps[:, 2:].sum(1) <= 17*gaps[:, :2].sum(1))
    return good, fast, gap


def copies(a, b, q):
    x, y = [t[t.searchsorted((q-20)*S, 'right'):t.searchsorted(q*S, 'right')]
            for t in (a, b)]
    d = (x[:, None]-y).ravel()
    d = np.sort(d[abs(d) <= 3*S])
    n = max(d.searchsorted(d+S//250, 'right')-np.arange(len(d)), default=0)
    return n >= 4 and 5*n >= min(len(x), len(y))


def bins(m, offset, q):
    # ceil(10*(q-offset)) is the first 10 Hz index inside a common second.
    start = q[0]-20
    seconds = np.arange(start, q[-1]+16)
    samples = 10*seconds[:, None] - offset//(S//10) + np.arange(10)
    inside = (samples[:, 0] >= 0) & (samples[:, -1] < len(m['p']))
    samples[~inside] = 0
    columns = []
    for key in ('p', 'pitch', 'head', 'roll'):
        v = m[key][samples]
        if key in ('head', 'roll'):
            x = np.angle(np.exp(1j*v).mean(1), deg=True)
        else:
            x = v.mean(1) if key == 'p' else np.rad2deg(v.mean(1))
        x[~inside] = np.nan
        columns.append(x[q[:, None] - start + np.arange(-20, 16)])
    return columns


def history(series):
    z, p, h, r = series
    turn = (np.diff(h[:, :20])+180) % 360 - 180
    features = [z[:, 19]/500, (z[:, 19]-z[:, 14])/10, p[:, 19]/45,
                np.sin(np.deg2rad(r[:, 19])), turn[:, -1]/10, turn[:, -2]/10]
    valid = (z[:, 19] >= 100) & np.isfinite([v[:, :20] for v in series]).all((0, 2))
    return features, valid



def difference(n, outside):
    return (n*outside).sum(1)/np.maximum(1, n.sum(1)) - outside.mean(1)


def cases(data, day, shift, b):
    left, right, cs = PAIRS[day]
    offsets = {day+left: 0, day+right: cs*(S//100) + shift*S}
    a, = offsets.keys() - {b}
    ta, tb = [data[k][0]+offsets[k] for k in (a, b)]
    q = np.arange((max(ta[0], tb[0])+S-1)//S+60, min(ta[-1], tb[-1])//S-19)
    total = len(q)
    q = q[signals(ta, q-1)[0]]
    regular = len(q)
    q = q[[not copies(ta, tb, t) for t in q]]
    a_motion, va = history(bins(data[a][1], offsets[a], q))
    series = bins(data[b][1], offsets[b], q)
    own, vb = history(series)
    p, h = series[1:3]
    path = np.unwrap(h[:, :35], period=360, axis=1)
    recent = path[:, :20]
    lo, hi = recent.min(1), recent.max(1)
    spread = hi-lo
    steps = np.diff(recent[:, -3:])
    turn = (steps.prod(1) > 0) & (abs(steps.sum(1)) >= 2)
    now, sham = [signals(ta, q-lag)[1] for lag in (1, 31)]
    bounds = (q[:, None]+np.arange(-20, 16))*S
    counts = np.diff(tb.searchsorted(bounds, 'right'), axis=1)
    eligible = (va & vb & turn & (abs(p[:, :20]).max(1) <= 60) &
                (spread >= 10) & (counts[:, :20].sum(1) >= 4))
    valid = ((abs(p[:, 20:35]).max(1) <= 60) &
             np.isfinite(path[:, 20:]).all(1))
    nonempty = counts[:, 20:].sum(1) > 0
    keep = eligible & valid & nonempty
    print('flow',shift,b,total,regular,len(q),int((va&vb).sum()),int(eligible.sum()),
          *[int((selector & subset).sum()) for selector in
            (eligible & ~valid, eligible & valid & ~nonempty, keep) for subset in (now,~now)])
    outside = abs(2*path-(lo+hi)[:, None]) > spread[:, None]/2
    prior = difference(counts[:, :20], outside[:, :20])
    own += [counts[:, 10:20].sum(1)/10, (recent[:, -1]-lo)/30,
            (hi-recent[:, -1])/30, prior, outside[:, :20].mean(1)]
    x = np.column_stack(own+a_motion)[keep]
    h1, h2 = (counts[:, :10], counts[:, 10:20])
    # Compare two 10-second differences by integer cross products.
    n1, n2 = h1.sum(1), h2.sum(1)
    d1 = 10*(h1*outside[:, :10]).sum(1)-n1*outside[:, :10].sum(1)
    d2 = 10*(h2*outside[:, 10:20]).sum(1)-n2*outside[:, 10:20].sum(1)
    earlier = np.where(n1*n2 > 0, np.sign(d2*n1-d1*n2), -2)
    n, beyond = counts[keep, 20:], outside[keep, 20:]
    y = np.stack([difference(np.roll(n, -d, axis=1), beyond)
                  for d in range(15)], axis=1)
    meta = np.column_stack((q[keep], now[keep], sham[keep], earlier[keep],
                            n.sum(1), beyond.sum(1), (n*beyond).sum(1))).astype(int)
    return meta, x, y


def estimate(test, train):
    values = []
    for x, y in train:
        result = []
        for start in range(0, len(test), 256):
            d = cdist(test[start:start+256], x, 'cityblock')
            threshold = np.partition(d, 11, axis=1)[:, 11, None]
            tied = d == threshold
            room = 12-(d < threshold).sum(1, keepdims=True)
            chosen = (d < threshold) | (tied & (np.cumsum(tied, axis=1) <= room))
            result.append(y[np.nonzero(chosen)[1]].reshape(len(d), 12).mean(1))
        values.append(np.concatenate(result))
    return np.mean(values, axis=0)


def run(data, build, predict):
    for shift in (0, -1, 1):
        dates = {day: [(day+t, *build(data, day, shift, day+t)) for t in pair[:2]]
                 for day, pair in PAIRS.items()}
        for day, directions in dates.items():
            train = [(np.vstack([x for _, _, x, _ in values]),
                      np.concatenate([y[:, 0] for _, _, _, y in values]))
                     for d, values in dates.items() if d != day]
            for b, meta, x, y in directions:
                own = predict(x[:, :-6], [(u[:, :-6], v) for u, v in train])
                shared = predict(x, train)
                for m, outcomes, h, g in zip(meta, y, own, shared):
                    print('case', shift, b, *m,
                          *(f'{v:.10f}' for v in [h, g, *outcomes]))


def summary(stream):
    records = {}
    for line in stream:
        fields = line.split()
        if fields and fields[0] == 'case':
            records.setdefault(int(fields[1]), []).append((fields[2], list(map(float, fields[3:]))))
    original = None
    for shift, rows in records.items():
        names = np.array([b for b, _ in rows])
        x = np.array([v for _, v in rows])
        q, cue, sham, prior, count, outside, hits, own, shared, y = x[:, :10].T
        trigger = cue > 0
        date = np.array([s[:-1] for s in names])
        ticks = set(zip(names[trigger], q[trigger]))
        if shift == 0:
            original = ticks
        else:
            print('timing', shift, len(ticks-original), len(original-ticks))
        errors = [((v-y)**2) for v in (shared+.02*cue, shared, own, 0, shared+.02*sham)]
        shifted = x[:, 10:]
        gains = ((shared[:, None]-shifted)**2-
                 (shared[:, None]+.02*cue[:, None]-shifted)**2)
        data = np.column_stack([*errors, gains.mean(1), y, errors[1]-errors[0],
                                errors[4]-errors[0]])
        def show(label, mask):
            pieces = [data[mask & (date == d)].mean(0) for d in PAIRS if any(mask & (date == d))]
            print('score', shift, label, mask.sum(),
                  (mask & (outside > 0) & (outside < 15)).sum(),
                  *(f'{v:.9f}' for v in np.mean(pieces, axis=0)))
        spaced = np.zeros(len(x), bool)
        last = {}
        for i in np.flatnonzero(trigger):
            if q[i]-last.get(names[i], -100) >= 20:
                spaced[i] = True
                last[names[i]] = q[i]
        show('all', trigger)
        show('spaced', spaced)
        show('union', trigger | (sham > 0))
        if shift == 0:
            for day in PAIRS:
                show(day, trigger & (date == day))
                show('omit'+day, trigger & (date != day))
            for b in sorted(set(names)):
                show(b, trigger & (names == b))
            for u in (-2, -1, 0, 1):
                if any(trigger & (prior == u)):
                    show('prior'+str(u), trigger & (prior == u))
            for j in (np.argmin, np.argmax):
                i = j(data[:, -2])
                print('example', names[i], x[i, :10].tolist())
            stable = trigger & (outside > 0) & (outside < 15)
            show('mixed', stable)
            print('wins', (data[:, -2] > 0).sum(), 'losses', (data[:, -2] < 0).sum())


if __name__ == '__main__':
    if sys.argv[1:] == ['--summary']:
        summary(sys.stdin)
    else:
        run(load(*map(Path, sys.argv[1:])), cases, estimate)

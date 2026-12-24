"""Forecast three outcomes after motion has begun. Input checks follow T-1146."""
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
        result[tag] = np.unique(t),data
    return result


def probabilities(test, train):
    counts = np.ones((len(test), 3))
    for data, labels in train:
        k = min(12, len(data))
        if not k:
            continue
        for start in range(0, len(test), 256):
            d = cdist(test[start:start+256], data, 'cityblock')
            threshold = np.partition(d, k-1, axis=1)[:, k-1, None]
            tied = d == threshold
            room = k - (d < threshold).sum(1, keepdims=True)
            chosen = (d < threshold) | (tied & (np.cumsum(tied, axis=1) <= room))
            nearest = labels[np.nonzero(chosen)[1]].reshape(len(d), k)
            counts[start:start+len(d)] += np.column_stack([(nearest == i).sum(1) for i in range(3)])
    return counts/counts.sum(1, keepdims=True)


def forecast(test, train, meta):
    own = probabilities(test[:, :-6], [(x[:, :-6], y) for x, y in train])
    shared = probabilities(test, train)
    target = np.array([1., 0., 0.])
    true, false = [shared + .04*mask[:, None]*(target-shared) for mask in meta[:, 1:3].T]
    observed = np.eye(3)[meta[:, 3]]
    return np.column_stack([((x-observed)**2).sum(1) for x in (true, shared, own, false)])


def run(data, build, score):
    for shift in (0, -1, 1):
        records = {}
        for day, (l, r, _) in PAIRS.items():
            for b in (day+l, day+r):
                for key, (meta, x) in build(data, day, shift, b).items():
                    records.setdefault(key, {}).setdefault(day, []).append((b, meta, x))
        for key, dates in records.items():
            for day, parts in dates.items():
                train = [(np.vstack([x for _, _, x in rows]),
                          np.concatenate([m[:, 3] for _, m, _ in rows]))
                         for d, rows in dates.items() if d != day]
                for b, meta, x in parts:
                    loss = score(x, train, meta)
                    for row, scores in zip(meta, loss):
                        print('case', shift, key, b, *row, *(f'{v:.9f}' for v in scores))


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


def arm_rows(data, day, shift, b):
    left, right, cs = PAIRS[day]
    offsets = {day+left: 0, day+right: cs*(S//100) + shift*S}
    a, = offsets.keys() - {b}
    ta, tb = [data[k][0]+offsets[k] for k in (a, b)]
    q = np.arange((max(ta[0], tb[0])+S-1)//S+60, min(ta[-1], tb[-1])//S-19)
    total = len(q)
    q = q[signals(ta, q-1)[0]]
    regular = len(q)
    q = q[[not copies(ta, tb, t) for t in q]]
    motion = bins(data[b][1], offsets[b], q)
    own, valid = history(motion)
    context, other = history(bins(data[a][1], offsets[a], q))
    keep = valid & other
    print('flow', shift, b, total, regular, len(q), keep.sum())
    q = q[keep]
    z, p, h, r = [x[keep] for x in motion]
    own, context = [[x[keep] for x in parts] for parts in (own, context)]
    own += [(tb.searchsorted(q*S, 'right')-tb.searchsorted((q-10)*S, 'right'))/10]
    _, fast, gap = signals(ta, q-1)
    _, false_fast, false_gap = signals(ta, q-31)

    def pack(key, eligible, complete, extra, y, prior, direction, north):
        cue, sham = (fast, false_fast) if key == 'sector' else (gap, false_gap)
        use = eligible & complete
        print('arm', shift, b, key, eligible.sum(), (eligible & ~complete).sum(),
              (eligible & ~complete & cue).sum(), use.sum(), (use & cue).sum())
        meta = np.column_stack([q, cue, sham, y, prior, direction, north])
        return meta[use].astype(int), np.column_stack(own + extra + context)[use]

    # Heading measured clockwise. Preserve crossings through zero degrees.
    d = (np.diff(h)+180) % 360 - 180
    track = np.cumsum(np.column_stack([np.zeros(len(q)), d]), axis=1)
    x = track[:, :20]
    end, low, high = x[:, -1], x.min(1), x.max(1)
    north = (abs(np.diff(h[:, :20] % 360)) > 180).any(1)
    ok = (abs(p[:, :20]) <= 60).all(1)

    def complete(n):
        return (np.isfinite(h[:, 20:20+n]).all(1) &
                (abs(p[:, 20:20+n]) <= 60).all(1))

    def turning(i):
        v, w = d[:, i-1], d[:, i-2]
        return (v*w > 0) & (abs(v+w) >= 2)

    side = np.sign(d[:, 18])
    future = track[:, 20:30]
    exit_side = ((future >= high[:, None]+10).astype(int) -
                 (future <= low[:, None]-10).astype(int))
    first = exit_side[np.arange(len(q)), np.argmax(abs(exit_side), axis=1)]
    result = {}
    result['sector'] = pack('sector', ok & turning(19), complete(10),
                            [(end-low)/30, (high-end)/30, side],
                            np.where(first == 0, 2, first != side),
                            turning(17), side, north)

    centre = x[:, :3].mean(1)
    y = track - centre[:, None]
    direction = np.sign(y[:, 19])
    distance = y * direction[:, None]

    def recovery(i):
        return ((np.ptp(x[:, :3], axis=1) <= 5) & (distance[:, i] > 0) &
                (distance[:, :i+1].max(1) >= 30) & (distance[:, i] < distance[:, i-1]))

    far = distance[:, 20:35] <= -10
    passed = (far[:, 1:] & far[:, :-1]).any(1)
    reached = (distance[:, 20:35] <= 0).any(1)
    result['overshoot'] = pack('overshoot', ok & recovery(19), complete(15),
                               [y[:, 19]/30, (distance[:, :20].max(1)-distance[:, 19])/30],
                               np.where(passed, 0, np.where(reached, 1, 2)),
                               recovery(17), direction, north)

    dz = np.diff(z)
    for key, sign, lag in [('pressure', 1, 0), ('inverted', -1, 0),
                           ('earlier', 1, -1), ('later', 1, 1)]:
        if shift and key != 'pressure':
            continue
        pitch = p*sign

        def down(i):
            return ((dz[:, i-2:i] > 0).all(1) & (pitch[:, i-2:i+1] < 0).all(1))

        f = pitch[:, 20+lag:35+lag]
        observed = np.isfinite(z[:, 20:35]).all(1) & np.isfinite(f).all(1)
        rise = dz[:, 19:34] < 0
        sustained = (rise[:, :-1] & rise[:, 1:] & np.logical_and.accumulate(f < 0, 1)[:, 1:])
        outcome = np.where(sustained.any(1), 0, np.where((f >= 0).any(1), 1, 2))
        dp = np.diff(pitch[:, :20])
        reversals = (dp[:, 1:]*dp[:, :-1] < 0).sum(1)
        result[key] = pack(key, down(19), observed,
                           [dz[:, 18], dz[:, 17], dp[:, -1]/10, reversals/10],
                           outcome, down(17), np.zeros(len(q)), north)
    return result


def summarise(lines):
    # Read either implementation's compact text rows in the fixed replay order.
    groups = {}
    for line in lines:
        if line.startswith('case '):
            _, shift, key, tag, *fields = line.split()
            code = list(TAGS).index(tag)
            groups.setdefault((int(shift), key), []).append([code, *map(float, fields)])
    primary = {}
    for (shift, key), values in groups.items():
        data = np.array(values)
        tag, q, cue, sham, outcome, prior, direction, north = data[:, :8].astype(int).T
        date = tag//2
        loss = data[:, 8:]
        gain = loss[:, 1]-loss[:, 0]
        active = cue == 1
        union = active | (sham == 1)
        spaced = np.zeros(len(q), bool)
        last = {}
        for i in np.flatnonzero(active):
            if q[i]-last.get(tag[i], -100) >= 20:
                spaced[i] = True
                last[tag[i]] = q[i]

        def show(label, mask):
            indices = np.flatnonzero(mask)
            counts = np.bincount(outcome[mask], minlength=3)
            by_date = [loss[mask & (date == ix)].mean(0) for ix in np.unique(date[mask])]
            scores = np.mean(by_date, 0) if by_date else np.full(4, np.nan)
            print('scores', shift, key, label, len(indices), *counts,
                  *(f'{v:.7f}' for v in (*scores, scores[1]-scores[0],
                                        scores[2]-scores[0], scores[3]-scores[0])))

        show('all', active)
        ids = {(tag[i], q[i]): outcome[i] for i in np.flatnonzero(active)}
        if shift:
            overlap = ids.keys() & primary[key].keys()
            print('overlap', shift, key, len(overlap),
                  sum(ids[point] != primary[key][point] for point in overlap))
            continue
        primary[key] = ids
        if key not in ('sector', 'overshoot', 'pressure'):
            continue
        n = np.bincount(date[active], minlength=3)
        for i in range(3):
            test = date == i
            print('windows', key, i, test.sum(), (test & union).sum(), (test & active & (sham == 1)).sum())
            show('date'+str(i), active & test)
            show('omit'+str(i), active & ~test)
        for i, name in enumerate(TAGS):
            show(name, active & (tag == i))
        show('union', union)
        show('spaced', spaced)
        show('already', active & (prior == 1))
        show('other', active & (prior == 0))
        if key == 'sector':
            show('noNorth', active & (north == 0))
            side = direction[active]*np.choose(outcome[active], [1, -1, 0])
            print('lower upper none', *np.bincount(side+1, minlength=3)[[0, 2, 1]])
        influence = np.where(active, gain/(3*np.maximum(1, n[date])), 0.)
        for i in (influence.argmax(), influence.argmin()):
            print('example', key, list(TAGS)[tag[i]], q[i], outcome[i], *loss[i], influence[i])
        worst = np.argmax(abs(influence))
        show('dropLargest', active & (np.arange(len(q)) != worst))


if __name__ == '__main__' and sys.argv[1:2] == ['--summary']:
    summarise(sys.stdin)
elif __name__ == '__main__':
    sensors = load(*map(Path, sys.argv[1:4]))
    for tag, (_, m) in sensors.items():
        change = m['p'][10:] - m['p'][:-10]
        pitch = m['pitch'][5:-5]
        use = np.isfinite(change + pitch)
        print('pitch', tag, use.sum(), np.corrcoef(pitch[use], change[use])[0, 1])
    run(sensors, arm_rows, forecast)

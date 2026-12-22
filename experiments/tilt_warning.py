"""One-second tilt alarms, support gate and optional cross-date Brier comparison.

Use python3 -I -B tilt_warning.py [DATA [AFTER_TAGGING_MANIFEST [--scores] [--sensitivity]]].
The S06 v2 pressure and pitch files are credited to Jacobs et al. (2024).
"""
from argparse import ArgumentParser
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from typing import NamedTuple

from collections import defaultdict
from fractions import Fraction

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as windows
from scipy.io import loadmat

MANIFEST = '760f888253b08ed913292264147f28a837d188f730019059662a85372587cda0'
PAIRS = [('119a', '119b'), ('061b', '061c'), ('078a', '078c'),
         ('090a', '090b'), ('091a', '091b'), ('133a', '133b')]
EXTRA = [('078a', '078b'), ('078b', '078c')]
OFFSET = dict(zip('119b 061c 078b 078c 090b 091b 133b'.split(),
                  [1870.17, 3833.84, 1224.22, 2466.84, 1449.72, 2011.47, 109.28]))
STOP = dict(zip('119a 119b 061b 078a 090b 078c'.split(),
                [33440, 31590, 26800, 35570, 32455, 16316]))


class Stream(NamedTuple):
    start: float
    end: float
    time: np.ndarray
    raw: np.ndarray


def read(data, manifest):
    if manifest.is_symlink() or not manifest.is_file() or manifest.stat().st_size>4096:
        raise ValueError('Check manifest')
    buf = manifest.read_bytes()
    if sha256(buf).hexdigest() != MANIFEST:
        raise ValueError('Check after-tagging manifest')
    streams = {}
    for line in buf.decode('ascii').splitlines():
        pin, name = line.split()
        path = data/name
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 250_000_000:
            raise ValueError('Check S06 file')
        raw = path.read_bytes()
        if sha256(raw).hexdigest() != pin:
            raise ValueError('Wrong S06 version')
        tag = name[9:13]
        m = loadmat(BytesIO(raw), squeeze_me=True, variable_names=['p', 'pitch', 'fs'])
        rate = float(m['fs'])
        assert rate == (12.5 if tag == '133b' else 10)
        values = np.column_stack((m['p'], np.degrees(m['pitch'])))
        assert np.nanmax(np.abs(values[:, 1])) <= 180
        u = np.arange(len(values))/rate
        end = min(len(values)/rate, STOP.get(tag, np.inf))
        start = OFFSET.get(tag, 0)
        valid = u < end
        time = u + start
        if tag == '091a':
            valid &= np.abs(u - 6432) > 30
            time += (u > 6432)*11.23
            end += 11.23
        values[~valid] = np.nan
        streams[tag] = Stream(start, start + end, time, values)
        print('checked', tag, rate, 'Hz')
    assert set(streams) == {s for pair in PAIRS+EXTRA for s in pair}
    return streams


def seconds(stream, grid, shift=0, ppm=0, mid=0):
    """Complete common seconds. Round off floating clock noise at ties."""
    def clock(t):
        return np.round(t + shift + (t-mid)*ppm/1e6, 9)
    first, end, times, raw = stream
    ix = np.searchsorted(clock(times), grid)
    counts = np.diff(ix, prepend=0)
    valid = (grid-1 >= clock(first)) & (grid <= clock(end)) & (counts > 0)
    rows = np.full((len(grid), 2), np.nan)
    for k in np.unique(counts[valid]):
        i = np.flatnonzero(valid & (counts == k))
        rows[i] = np.median(raw[ix[i, None]-np.arange(1, k+1)], axis=1)
    return rows.T


def held(mask):
    """All candidates, first allowed after a gap of thirty full seconds."""
    pick = np.zeros_like(mask)
    last = -31
    for j in np.flatnonzero(mask):
        if j-last > 30:
            pick[j] = True
            last = j
    return pick


def prior(x, n):
    return np.r_[np.zeros(n, dtype=x.dtype), x[:-n]]


def run(x):
    i = np.arange(len(x))
    return i-np.maximum.accumulate(np.where(x, -1, i))


class State(NamedTuple):
    z: np.ndarray
    pitch: np.ndarray
    available: np.ndarray
    above: np.ndarray
    age: np.ndarray
    shallow: np.ndarray
    down: np.ndarray
    tilt: np.ndarray
    pressure: np.ndarray
    moving: np.ndarray


def state(series, rank=6, angle=20):
    z, pitch = series
    valid = np.isfinite(z) & np.isfinite(pitch)
    ref = np.full_like(z, np.nan)
    ref[119:] = np.partition(windows(z, 120), rank-1, axis=1)[:, rank-1]
    d = z-ref
    age = run((run(valid) >= 120) & (ref >= -3) & (ref <= 5) &
              (z <= 8) & (d >= -3) & (d <= 5))
    shallow = (age >= 30) & (run(np.abs(d) <= 3) >= 5)
    drop = np.full_like(z, np.nan)
    drop[12:] = np.median(windows(pitch[:-4], 9), axis=1) - pitch[12:]
    down = drop >= angle
    tilt = held(shallow & down & prior(down, 1) & (prior(run(drop < angle), 2) >= 10))
    depth_change = z-prior(z, 3)
    pressure = held(shallow & (depth_change >= 1))
    moving = (run(~(down | tilt)) < 5) | (np.abs(depth_change) > .5)
    return State(z, pitch, valid, d, age, shallow, down, tilt, pressure, moving)


def issues(a, b):
    # At t, both sensors are present over [t-214,t+10] in second indices.
    # No later values enter the support decision beyond availability.
    span = run(a.available & b.available)
    coverage = np.r_[span[10:], np.zeros(10, int)]
    eligible = prior(a.shallow, 2) & b.shallow & ~b.moving
    cue = prior(a.tilt, 2)
    return coverage, eligible, cue


def summary(a, b):
    coverage, eligible, cue = issues(a, b)
    full = coverage >= 225
    candidates = full & cue
    return (int((full & eligible).sum()), int(candidates.sum()),
            int((candidates & ~b.shallow).sum()),
            int((candidates & b.shallow & b.moving).sum()),
            int((candidates & eligible).sum()),
            int(((coverage >= 162) & ~full & eligible & cue).sum()))


def synthetic():
    # A pulse at second k is first in [k,k+1), available only at k+1.
    def toy(k, pitch_bias=0, depth_bias=0):
        time = np.arange(5000)/10
        raw = np.column_stack((np.clip(time-k-2, 0, 7)+1+depth_bias,
                               pitch_bias - 30.*(time >= k)))
        return Stream(0, 500, time, raw)

    def evaluate(a, b):
        _, good, alarm = issues(a, b)
        count = 0
        for t in np.flatnonzero(good & alarm):
            hit = b.z[t+1:t+11] >= b.z[t]+3
            count += int(np.any(hit[1:] & hit[:-1]))
        return count

    grid = np.arange(501)
    x, y = toy(300), toy(305)
    a, b = [state(seconds(s, grid)) for s in (x, y)]
    assert np.flatnonzero(a.tilt).tolist() == [302]
    assert evaluate(a, b) == 1 and evaluate(b, a) == 0
    assert evaluate(a, a) == evaluate(b, b) == 0
    assert evaluate(state(seconds(toy(300, 10, 2), grid)), b) == 1
    assert not state(seconds(toy(800), grid)).tilt.any()
    step = toy(300)
    step.raw[:, 0] = 1
    assert state(seconds(step, grid)).tilt.sum() == 1  # artifact possible
    assert not state(seconds(step, grid)).pressure.any()
    shifted = [state(seconds(x, grid, d)).tilt.argmax() for d in (-1, 0, 1)]
    assert shifted == [301, 302, 303]
    for original in (x, y):
        changed = original.raw.copy()
        changed[original.time >= 304] = np.nan
        cut = original._replace(raw=changed)
        left = state(seconds(original, grid))
        right = state(seconds(cut, grid))
        assert all(np.array_equal(u[:305], v[:305], equal_nan=True)
                   for u, v in zip(left, right, strict=True))
    assert np.flatnonzero(held(np.ones(64, bool))).tolist() == [0, 31, 62]
    # Prediction invariance for the primary cue, excluding t+8 placebo.
    at = np.array([304])
    assert np.array_equal(predictors(a, left, at, 0), predictors(a, right, at, 0))
    assert issues(a, left)[1][304] == issues(a, right)[1][304]
    rows = extract('119a', '119b', a, b, 0)
    assert rows.hit[rows.cues[:, 0]].sum() == 1
    assert not extract('119b', '119a', b, a, 0).cues[:, 0].any()
    rep = Rows('090a','090b',np.arange(9000),np.zeros((9000,14)),
               np.zeros((9000,4), bool),np.zeros(9000, bool))
    gain = change([rep],rows)
    assert gain[0] > 0
    assert np.isclose(adjusted((50*.01+1)/52, .01), .01)
    assert np.array_equal(neighbors(np.arange(100),np.zeros(100),np.arange(100)),
                          np.arange(0,100,15))
    print('Synthetic checks passed')


def align(streams, pair, shift=0, ppm=0, rank=6, angle=20):
    a, b = [streams[x] for x in pair]
    end = min(a.end, b.end)
    mid = (max(a.start, b.start)+end)/2
    grid = np.arange(int(max(a.end,b.end))+6)
    return (state(seconds(a, grid), rank, angle),
            state(seconds(b, grid, shift, ppm, mid), rank, angle))


def census(streams, pairs, shift=0, ppm=0, rank=6, angle=20):
    print('clock', shift, ppm, 'reference rank', rank, 'drop', angle)
    print('A B grid alerts B_not_shallow B_shallow_moving eligible_alerts extra_short')
    forward = reverse = 0
    dates = set()
    for pair in pairs:
        x, y = pair
        a, b = align(streams, pair, shift, ppm, rank, angle)
        f, r = summary(a, b), summary(b, a)
        for label, totals in [(pair, f), ((y, x), r)]:
            assert sum(totals[2:5]) == totals[1]
            print(*label, *totals)
        forward += f[4]
        reverse += r[4]
        if f[4]+r[4]:
            dates.add(x[:3])
    passes = forward+reverse >= 20 and len(dates) >= 3 and min(forward, reverse) >= 5
    print('alerts, forward, reverse, dates, gate', forward+reverse, forward, reverse,
          len(dates), passes, flush=True)


class Rows(NamedTuple):
    a: str
    b: str
    t: np.ndarray
    x: np.ndarray
    cues: np.ndarray
    hit: np.ndarray


def predictors(a, b, t, start):
    u = t-2

    def depth(s, i):
        return s.above[i], s.z[i]-s.z[i-3], s.z[i]-s.z[i-10], np.log1p(s.age[i])

    def recent(s):
        count = np.cumsum(s.tilt)
        return count[t-5]-count[t-65]

    # Pressure-only comparison retains first 9 columns.
    return np.column_stack((*depth(b, t), *depth(a, u), t-start, b.pitch[t],
                            b.pitch[t]-b.pitch[t-3], a.pitch[t-6], recent(a), recent(b)))


def extract(x, y, a, b, start, detail=False):
    span, usable, cue = issues(a, b)
    t = np.flatnonzero((span >= 225) & usable)
    features = predictors(a, b, t, start)
    assert np.isfinite(features).all()
    cues = np.column_stack((cue[t], a.tilt[t+8], a.tilt[t-12], a.pressure[t-2]))
    high = b.z[t[:, None]+np.arange(1, 11)] >= b.z[t, None]+3
    pairs = high[:, 1:] & high[:, :-1]
    hit = pairs.any(axis=1)
    if detail:
        first = cues[:, 0]
        groups = np.cumsum(np.diff(t[hit], prepend=-10) >= 10)
        alerts = np.flatnonzero((span >= 225) & cue)-2
        aborts, abort_hits, missing, deep, censor = 0, 0, 0, np.zeros(2, int), 0
        for i in np.flatnonzero(first):
            u = t[i]-2
            later = a.z[u+1:u+31]
            if len(later) < 30 or not np.isfinite(later).all():
                missing += 1
            elif later.max() <= 10 and np.min(abs(later-np.median(a.z[u-12:u-3]))) <= 1:
                aborts += 1
                abort_hits += int(hit[i])
        for i in np.flatnonzero(hit & first):
            j = t[i]
            k = j+2+int(pairs[i].argmax())
            while k < len(b.z) and b.available[k] and b.z[k] > b.z[j]:
                k += 1
            censor += int(k == len(b.z) or not b.available[k])
            deep += b.z[j+1:k].max() >= np.array([10, 200])
        moving = sum(b.shallow[alerts] & b.moving[alerts])
        print('detail', x, y, len(t), len(alerts), moving, int(first.sum()),
              aborts, missing, int((first & hit).sum()), *deep, censor, hit.sum(),
              len(set(groups)), len(set(groups[first[hit]])), abort_hits)
    return Rows(x, y, t, features, cues, hit)


def neighbors(order, day, time):
    # All directed pairs on any date use two of at most three tags.
    # Therefore any two rows on one date share a tag.
    picked = []
    used = set()
    for i in order:
        d, t = day[i], time[i]
        if (d, t) in used:
            continue
        picked.append(i)
        if len(picked) == 50:
            break
        used.update((d, k) for k in range(t-14, t+15))
    return np.array(picked, dtype=int)


def change(train, test, pressure=False, calibrate=False, weights=None, compare=None):
    # Sort lexically by the full date index, issue time, then directed tags.
    labels = [p[0][:3] for p in PAIRS]
    tags = sorted({s for pair in PAIRS+EXTRA for s in pair})
    groups = np.concatenate([np.tile([labels.index(r.a[:3]), tags.index(r.a),
                                      tags.index(r.b)], (len(r.t), 1)) for r in train])
    times = np.concatenate([r.t for r in train])
    day, source, receiver = groups.T
    ix = np.lexsort((receiver, source, times, day))
    day, times = day[ix], times[ix]
    y = np.concatenate([r.hit for r in train])[ix]
    prevalence = y.mean()
    z = np.vstack([r.x for r in train])[ix]
    if pressure:
        z = z[:, :9]
    mask = z.std(axis=0) > 0
    z = z[:, mask]
    scale = z.std(axis=0)
    # A greedy pick rules out at most 29 integer ticks x 6 directions.
    # This proves even rows whose predicted change is zero never abstain.
    assert len(z) > 49*29*6
    cols = [3] if pressure else [0, 1, 2, 3]
    x = test.x[:, :len(mask)][:, mask]
    cues = test.cues[:, cols]
    gain = np.zeros(len(cols))
    for j in np.flatnonzero(cues.any(axis=1)):
        d = (z-x[j])/scale
        dist = np.einsum('ij,ij->i', d, d)
        # Stabilize distance ties before selecting the 15 s spaced rows.
        limit = min(512, len(z))
        while True:
            threshold = np.partition(dist, limit-1)[limit-1]
            close = np.flatnonzero(dist <= threshold)
            near = neighbors(close[np.argsort(dist[close], kind='stable')], day, times)
            if len(near) >= 50:
                break
            assert limit < len(z)
            limit = min(len(z), limit*2)
        p = (1+y[near].sum())/(len(near)+2)
        if weights is not None and not pressure and cues[j, 0]:
            from fractions import Fraction as F
            r = F(1+int(y[near].sum()), 52)
            weights.setdefault(r, [F(0), F(0)])[int(test.hit[j])] += F(1, 12*len(test.t))
        if compare is not None and cues[j, 0] != cues[j, 2]:
            index = int(y[near].sum())
            odds = Fraction(index+1, 51-index)
            pi = Fraction(int(y.sum()), len(y))
            reference = (1+50*pi)/52
            corrected = odds*pi*(1-reference)/((1-pi)*reference)
            weight = Fraction(int(cues[j, 2])-int(cues[j, 0]), 12*len(test.t))
            for dest, odd in zip(compare, [odds,corrected]):
                dest.append((odd,int(test.hit[j]),weight))
        if calibrate:
            p = adjusted(p, prevalence)
        q = 3*p/(1+2*p)
        v = float(test.hit[j])
        gain += cues[j]*((v-p)**2-(v-q)**2)
    return gain/len(test.t)


def fit(rows, omit_shared=False, detail=False, block=False, calibrate=False, compare=None):
    # With all 078 pairs, average first within each recipient.
    by_tag = {}
    weights = {} if detail and not calibrate else None
    for test in rows:
        day = test.a[:3]
        excluded = {day}
        if block:
            if day not in ('090', '091'):
                continue
            excluded.update(('090', '091'))
        if omit_shared:
            for pair in [('119', '091'), ('078', '090')]:
                if day in pair:
                    excluded.update(pair)
        train = [r for r in rows if r.a[:3] not in excluded]
        score = np.r_[change(train, test, False, calibrate, weights, compare),
                      change(train, test, True, calibrate)]
        if detail:
            print('gain', test.a, test.b, *score)
        by_tag.setdefault(test.b, []).append(score)
    if weights:
        envelope(weights)
    by_day = {}
    for tag, values in by_tag.items():
        by_day.setdefault(tag[:3], []).append(np.mean(values, axis=0))
    per_date = np.stack([np.mean(values, axis=0) for values in by_day.values()])
    if detail:
        for day, vector in zip(by_day, per_date):
            print('day', day, *vector)
        print('omit-one-date fixed predictions', *((per_date.sum(axis=0)-per_date)[:, 0]/(len(by_day)-1)))
    print('gain per issue', *np.mean(per_date, axis=0), flush=True)


def score(data, pairs=PAIRS, shift=0, ppm=0, rank=6, angle=20, detail=False):
    print('score', len(pairs), shift, ppm, rank, angle)
    aligned = [align(data, pair, shift, ppm, rank, angle) for pair in pairs]
    counts = np.asarray([[summary(a, b)[4], summary(b, a)[4]] for a, b in aligned])
    days = {p[0][:3] for p, n in zip(pairs, counts.sum(axis=1)) if n}
    if counts.sum() < 20 or len(days) < 3 or counts.sum(axis=0).min() < 5:
        print('insufficient alerts')
        return
    if detail:
        print('detail columns: A B issues A-alerts B-shallow-moving-at-A-alert',
              'eligible-alerts aborts missing-A hits cross10 cross200 censored-B',
              'positive-issues episodes episodes-hit hits-after-abort')
    rows = []
    for (x, y), (a, b) in zip(pairs, aligned):
        start = data[y].start
        mid = (start+min(data[x].end, data[y].end))/2
        start += shift+(start-mid)*ppm/1e6
        rows.extend([extract(x, y, a, b, start, detail), extract(y, x, b, a, start, detail)])
    print('eligible issues, alerts, hits', sum(len(r.t) for r in rows),
          sum(int(r.cues[:, 0].sum()) for r in rows),
          sum(int((r.hit & r.cues[:, 0]).sum()) for r in rows))
    if detail:
        print('gain order: tilt future stale pressure pressure-only-history')
        print('all positive issues', sum(int(r.hit.sum()) for r in rows))
        print('alerts', np.vstack([r.cues.sum(axis=0) for r in rows]).sum(axis=0))
        print('hits', np.vstack([r.cues[r.hit].sum(axis=0) for r in rows]).sum(axis=0))
    if shift==-1 and pairs==PAIRS and rank==6 and angle==20:
        compare = [[],[]]
        fit(rows, compare=compare)
        for label, inputs in zip(['original','adjusted'],compare):
            coef = derivative(inputs)
            print('stale minus fresh derivative',ppm,label,len(coef),
                  'all positive',all(x>0 for x in coef))
            assert all(x>0 for x in coef)
    else:
        fit(rows, detail=detail)
    if detail:
        cases = [(r.a, r.b, int(t)) for r in rows for t in r.t[r.hit & r.cues[:, 0]]]
        onset_checks(data, cases)
        # #210 and S19A positive IDs agree on these four dates. The two
        # omitted dates lack verified identities on one of the two tags.
        print('known shared wearer exclusion')
        fit([r for r in rows if r.a[:3] not in ('061','133')], omit_shared=True)
        print('without 090')
        fit([r for r in rows if r.a[:3] != '090'])
        print('post hoc 090 and 091 held out jointly')
        fit(rows, block=True)
        print('post hoc baseline correction')
        fit(rows, detail=True, calibrate=True)
        print('post hoc baseline correction on 090 and 091 block')
        fit(rows, block=True, calibrate=True)


def onset_checks(data, cases):
    """Retrospective timing at the eligible hits on the primary clock."""
    for x, y, issue in cases:
        order = tuple(sorted((x, y)))
        print('timing', x, y)
        marks = []
        for shift in (-3, -1, 0, 1, 3):
            for ppm in (-10, 0, 10):
                a, b = align(data, order, shift, ppm)
                if x != order[0]:
                    a, b = b, a
                lo, hi = issue-12, issue+10

                def drop(s, angle):
                    t = np.arange(lo, hi+1)
                    before = np.median(s.pitch[t[:, None]-np.arange(4, 13)], axis=1)
                    raw = before-s.pitch[t] >= angle
                    onsets = np.flatnonzero(raw[1:] & raw[:-1])
                    return lo+onsets[0] if onsets.size and onsets[0] else None

                pressure = np.flatnonzero(
                    b.z[lo:hi+1]-b.z[lo-3:hi-2] > .5)
                j = lo+pressure[0] if pressure.size and pressure[0] else None
                for angle in (15, 20, 25):
                    i, k = drop(a, angle), drop(b, angle)
                    if None in (i, k, j):
                        state = 'unresolved'
                    else:
                        state = 'after' if i+1 < min(j, k) else 'earlier-or-tied'
                    marks.append((shift, angle, state))
                    if shift == ppm == 0:
                        print('onsets relative to issue', angle,
                              *(t-issue if t is not None else '?' for t in (i, k, j)))
        for limit in (1, 3):
            print('clock limit', limit, 'after earlier-or-tied unresolved',
                  *(sum(s == key and abs(d) <= limit for d, angle, s in marks)
                    for key in ('after', 'earlier-or-tied', 'unresolved')))


def adjusted(p, rate):
    """Plug-in intercept. Smoothed prediction at 50*rate votes maps to rate."""
    ref = (1+50*rate)/52
    a = p*rate*(1-ref)
    return a/(a+(1-p)*(1-rate)*ref)


def envelope(weights):
    """Brier gain numerator for every common odds multiplier 1+u, u>=0."""
    from fractions import Fraction as F
    numerator = np.array([F(0)], dtype=object)
    denominator = np.array([F(1)], dtype=object)
    for r, (negative, positive) in sorted(weights.items()):
        # q-r = r(1-r)u/(1+ru).  Gain is 2(q-r)(y-r) - (q-r)^2.
        a = 2*r*(1-r)*(positive-r*(negative+positive))
        b = a*r-(r*(1-r))**2*(negative+positive)
        factor = [F(1), 2*r, r*r]
        numerator = np.convolve(numerator, factor) + np.convolve(denominator, [F(0), a, b])
        denominator = np.convolve(denominator, factor)
        print('risk', r, 'weighted misses, hits', float(negative), float(positive))
    assert numerator[0] == 0 and all(x < 0 for x in numerator[1:])
    print('gain numerator signs', ''.join('+' if x > 0 else '-' if x < 0 else '0'
                                          for x in numerator))
    exact = sum(x*2**i for i, x in enumerate(numerator))
    divisor = sum(x*2**i for i, x in enumerate(denominator))
    print('exact triple-odds gain', exact/divisor, float(exact/divisor))
    print('weighted fraction positive among alerts',
          float(sum(w[1] for w in weights.values())/sum(map(sum, weights.values()))))


def derivative(rows, floor=0):
    """Rows are (baseline odds, 0/1 outcome, signed clock weight), exact rationals.

    Positive weights favor the first rule on hits, negative weights favor the
    second. With s = floor + u, the return value gives ascending coefficients
    of half the derivative of the gain difference times a positive denominator.
    """
    totals = defaultdict(Fraction)
    for x, y, weight in rows:
        assert x > 0 and y in (0, 1)
        totals[x, y] += weight
    numerator, denominator = [0], [1]

    def product(a, b):
        out = [0]*(len(a)+len(b)-1)
        for i, v in enumerate(a):
            for j, w in enumerate(b):
                out[i+j] += v*w
        return out

    for x in sorted({x for x,y in totals if totals[x,y]}):
        slope = -x*x*totals[x,0]
        term = [x*totals[x,1] + floor*slope, slope]
        linear = [1+floor*x, x]
        cube = product(linear, product(linear, linear))
        num = product(numerator, cube)
        for i, v in enumerate(product(denominator, term)):
            num[i] += v
        numerator, denominator = num, product(denominator, cube)
    while len(numerator) > 1 and not numerator[-1]:
        numerator.pop()
    return numerator


def derivative_checks():
    r = Fraction(1,3)
    # A hit and a miss at the same odds. The sign changes at s=3.
    a = [(r, 1, 1), (r, 0, 1)]
    assert derivative(a) == [r, -r*r]
    assert derivative(a,3) == [0, -r*r]
    assert derivative([(r,0,1),(r,0,-1)]) == [0]
    b = [(r,1,1), (2*r,0,-1)]
    assert all(v>=0 for v in derivative(b))
    assert derivative(b)==[-v for v in derivative((x,y,-w) for x,y,w in b)]


if __name__ == '__main__':
    if not __debug__:
        raise ValueError('Run without -O')
    derivative_checks()
    synthetic()
    parser = ArgumentParser()
    parser.add_argument('data', nargs='?', type=Path)
    parser.add_argument('manifest', nargs='?', type=Path,
                        default=Path(__file__).parent/'after-tagging'/'inputs.sha256')
    parser.add_argument('--scores', action='store_true')
    parser.add_argument('--sensitivity', action='store_true')
    args = parser.parse_args()
    if args.data:
        data = read(args.data, args.manifest)
        census(data, PAIRS)
        if args.scores:
            score(data, detail=True)
        if args.sensitivity:
            changes = [dict(pairs=PAIRS+EXTRA), dict(rank=12),
                       dict(angle=15), dict(angle=25)]
            changes += [dict(shift=s, ppm=p) for s in (-3, -1, 0, 1, 3)
                        for p in (-10, 0, 10) if s or p]
            for setting in changes:
                census(data, **(dict(pairs=PAIRS) | setting))
                if args.scores:
                    score(data, **setting)

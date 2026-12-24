"""Issue a forecast from two previous trains. Score on the first observed return."""
from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import sys
import numpy as np


def moving(a, b, fs):
    for x in combinations(a, 3):
        for y in combinations(b, 3):
            lower, upper = .98, 1.02
            for i, j in ((0, 1), (1, 2), (0, 2)):
                dt, du = x[j]-x[i], y[j]-y[i]
                lower = max(lower, (du-.003*fs)/dt)
                upper = min(upper, (du+.003*fs)/dt)
            if lower <= upper:
                return True
    return False


def histories(times, lags, fs, radius, count):
    recent = []
    for i, t in enumerate(times):
        recent = [h for h in recent if t-times[h[-1]] <= 1.5*fs]
        links = [h for h in recent if abs(lags[i]-lags[h[-1]]) <= radius]
        if any(t-times[h[-1]] < .020*fs for h in links):
            count['subpulse'] += 1
            continue
        if len(links) == 1:
            h, = links
            h.append(i)
        else:
            if links:
                count['ambiguous'] += 1
                recent = [h for h in recent if h not in links]
            h = [i]
            recent.append(h)
        yield tuple(h[-4:])


def distinct(a, b, times, lags, fs, radius):
    if any(abs(lags[i]-lags[j]) < 3*radius for i in a for j in b):
        return False
    diffs = sorted(times[i]-times[j] for i in a for j in b)
    if min(map(abs, diffs)) < .030*fs:
        return False
    if any(y-x <= .012*fs for x, y in zip(diffs, diffs[2:])):
        return False
    return not moving(times[list(a)], times[list(b)], fs)


def rise(level):
    return int(np.all(level[-1]-np.median(level[:-1], axis=0) >= 6))


def forecast(a, b, times, levels, fs):
    aa, bb = times[list(a)], times[list(b)]
    last = bb[-1]-bb[-2]
    base = last+(aa[2]-2*aa[1]+aa[0]+bb[2]-2*bb[1]+bb[0])/8
    move = .02*last
    warn = rise(levels[list(a)])
    own = rise(levels[list(b)])
    old = rise(levels[list(a[:-1])])
    pred = [last, np.median(np.diff(bb)), base, base-move*warn,
            base+move*warn, base-move*own, base-move*old, last-move*warn, base-move]
    return warn, own, old, np.array(pred)*1000/fs


def measure(path):
    with np.load(path) as data:
        fs, end, drift = (int(data[k]) for k in ('fs', 'hi', 'drift'))
        pulses, ac = data['pulses'], data['ac']
    name = path.stem
    t = pulses[:, 0].astype(int)
    lag, sign, clip = pulses[:, 1], np.sign(pulses[:, 2]), pulses[:, 5]
    radius = {44100: 5, 50000: 6, 96000: 16}[fs]
    start = {44100: 0, 50000: 20, 96000: 60}[fs]
    counts = Counter()
    seq = list(histories(t, lag, fs, radius, counts))

    @lru_cache(maxsize=None)
    def peaks(hist):
        lo, hi = int(np.ceil(.003*fs)), round(.010*fs)
        values = ac[list(hist)].mean(axis=0)
        return (values[:, lo:hi+1].argmax(axis=1)+lo)*1000/fs

    valid = []
    for k, h in enumerate(seq):
        if len(h) != 4 or any(sign[i] != sign[h[0]] for i in h):
            continue
        gaps = np.diff(t[list(h)])
        if .30*fs <= min(gaps) <= max(gaps) <= 1.40*fs and 2*max(gaps) <= 3*min(gaps):
            counts['regular'] += 1
            if any(clip[i] for i in h):
                counts['clipped history'] += 1
            else:
                valid.append(k)
    steps = [t[seq[k][-1]] for k in valid]
    for k in valid:
        b = seq[k]
        i = b[-1]
        if t[i] < start*fs or t[i] > (end-1.55)*fs:
            counts['edge'] += 1
            continue
        left = bisect_left(steps, t[i]-1.25*fs)
        a = next((seq[m] for m in reversed(valid[left:bisect_left(valid, k)])
                  if t[i]-t[seq[m][-1]] >= .05*fs and distinct(seq[m], b, t, lag, fs, radius)), None)
        if a is None:
            counts['no A'] += 1
            continue
        pa, pb = peaks(a), peaks(b)
        strong = int(max(abs(pa[1]-pa[0]), abs(pb[1]-pb[0])) <= .20+1e-10
                     and min(abs(pa-pb)) >= .50-1e-10)
        warn, own, old, forecast_ms = forecast(a, b, t, pulses[:, 3:5], fs)
        state, hit = 'missing', -1
        for m in range(k+1, len(seq)):
            j = seq[m][-1]
            if t[j]-t[i] > 1.5*fs:
                break
            if abs(lag[j]-lag[i]) <= radius:
                hit = t[j]
                if hit-t[i] <= .05*fs:
                    state = 'underway'
                elif len(seq[m]) < 2 or seq[m][-2] != i or sign[i] != sign[j]:
                    state = 'competing'
                elif clip[j]:
                    state = 'clipped'
                else:
                    state = 'scored'
                break
        counts[state] += 1
        print('trial', name, strong, state, warn, own, old, *t[list(a+b)], hit, *pa, *pb, *forecast_ms)
        if state != 'underway':
            yield strong, warn, forecast_ms, (hit-t[i])*1000/fs if state == 'scored' else None
    print('file', name, drift, dict(counts))


def aggregate(rows, strict):
    rng = np.random.default_rng(423)
    results, bounds, nulls = [], [], []
    for day, files in sorted(rows.items()):
        errors, null = [], np.zeros(999)
        warned = missing = unknown = 0
        risk = 0.
        for name, group in sorted(files.items()):
            ok = []
            for check, flag, predicted, actual in group:
                if strict and not check:
                    continue
                if actual is None:
                    missing += 1
                    unknown += flag
                    risk += flag*.02*predicted[0]
                    continue
                warned += flag
                ok.append((flag, predicted, actual))
            if not ok:
                continue
            tags, pred, obs = map(np.array, zip(*ok))
            loss = abs(pred-obs[:, None])
            errors.extend(loss)
            rot = rng.integers(len(tags), size=999)
            masks = tags[(np.arange(len(tags))[None, :]-rot[:, None]) % len(tags)]
            null += masks@(loss[:, 2]-loss[:, 8])
        n = len(errors)
        print('support', strict, day, n, warned, missing, unknown)
        if not n:
            if missing:
                bounds.append([-risk/missing, risk/missing])
            continue
        gains = np.array(errors)[:, 2]-np.array(errors)[:, 3]
        avg = np.mean(errors, axis=0)
        results.append(avg)
        bounds.append([(sum(gains)+s*risk)/(n+missing) for s in (-1, 1)])
        nulls.append(null/n)
        print('date', strict, day, *avg.round(5), sum(gains > 0), sum(gains < 0),
              *np.round(bounds[-1], 5))
    if results:
        mean = np.mean(results, axis=0)
        diff = np.array(results)[:, 2]-np.array(results)[:, 3]
        omit = (sum(diff)-diff)/(len(diff)-1) if len(diff)>1 else np.array([np.nan])
        print('mean', strict, len(results), *mean.round(6), 'saving', round(np.mean(diff), 6),
              'tail', (1+sum(np.mean(nulls, axis=0) >= np.mean(diff)-1e-9))/1000,
              'omit', round(min(omit), 6), round(max(omit), 6),
              'bounds', *np.mean(bounds, axis=0).round(6))


def main(cache, sample):
    if sample == "challenge":
        assert len(list(cache.glob("SM3*.npz"))) == 117
        sample = "cces"
        expected = 117
    else:
        expected = 102
    groups = defaultdict(dict)
    drifts = defaultdict(set)
    masks = {'cces': 'SM3*.npz', 'bombyx': 'clip*.npz'}
    for path in sorted(cache.glob(masks.get(sample, sample+'.npz'))):
        date = path.stem[10:18] if sample == 'cces' else path.stem
        groups[date][path.stem] = list(measure(path))
        with np.load(path) as data:
            drifts[date].add(int(data["drift"]))
    assert sum(map(len, groups.values())) == {'cces': expected, 'bombyx': 2}.get(sample, 1)
    for strict in (0, 1):
        aggregate(groups, strict)
        if sample == 'cces':
            assert all(len(s) == 1 for s in drifts.values())
            for label, fn in [
                    ('4', lambda d: drifts[d] == {4}), ('17', lambda d: drifts[d] == {17}),
                    ('new', lambda d: d[4:] in ('0731','0811','0815','0817','1003','1008','1111','1115'))]:
                if expected == 117 and label == "new":
                    continue
                print('subset', strict, label)
                aggregate({d: v for d, v in groups.items() if fn(d)}, strict)


if __name__ == '__main__':
    main(Path(sys.argv[1]), sys.argv[2])

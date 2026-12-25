"""T02 / #443. One fresh change in relative arrival time. Errors in microseconds."""
from bisect import bisect_left
from collections import Counter, defaultdict
from datetime import datetime
from itertools import combinations
from pathlib import Path
import sys

import numpy as np

from .shared_audio import FS

US = 1e6/FS


def day(stem):
    form = stem.split('.')[-1] if '.' in stem else stem[-15:]
    return datetime.strptime(form, '%y%m%d%H%M%S' if '.' in stem else '%Y%m%d_%H%M%S').date()


def series(t, lag, counts):
    active = []
    for i, now in enumerate(t):
        active = [h for h in active if now-t[h[-1]] <= 1.5*FS]
        linked = [h for h in active if abs(lag[i]-lag[h[-1]]) <= 16]
        if any(now-t[h[-1]] < .020*FS for h in linked):
            counts['subpulse'] += 1
            continue
        if len(linked) == 1:
            h, = linked
            h.append(i)
        else:
            if linked:
                counts['ambiguous'] += 1
                active = [h for h in active if h not in linked]
            h = [i]
            active.append(h)
        yield tuple(h[-4:])


def distinct(a, b, t, lag):
    if any(abs(lag[i]-lag[j]) < 48 for i in a for j in b):
        return False
    diffs = sorted(t[i]-t[j] for i in a for j in b)
    if min(map(abs, diffs)) < .030*FS or any(y-x <= .012*FS for x, y in zip(diffs, diffs[2:])):
        return False
    # Reject if a single affine time map could connect any two triples.
    for x in combinations(a, 3):
        for y in combinations(b, 3):
            lower, upper = .98, 1.02
            for i, j in combinations(range(3), 2):
                dt, du = t[x[j]]-t[x[i]], t[y[j]]-t[y[i]]
                lower = max(lower, (du-.003*FS)/dt)
                upper = min(upper, (du+.003*FS)/dt)
            if lower <= upper:
                return False
    return True


def forecast(a, b, t, lag):
    ta, tb = np.diff(t[list(a)]), np.diff(t[list(b)])
    scale = US*np.median(tb)
    da, db = np.diff(lag[list(a)]), np.diff(lag[list(b)])
    va, vb = scale*da/ta, scale*db/tb
    base = np.median(np.r_[va[:2], vb])
    delta = (va[2]-va[:2].mean())/4
    own = (vb[2]-vb[:2].mean())/4
    return np.array([base, base+delta, base-delta, 0., np.median(vb), base+own, US*da[2]/4])


def measure(path):
    with np.load(path) as data:
        pulses, ac, end = data['pulses'], data['ac'], float(data['hi'])
    t = pulses[:, 0].astype(int)
    lag, sign, clip = pulses[:, 1], np.sign(pulses[:, 2]), pulses[:, 3]
    counts = Counter(pulses=len(t))
    seq = list(series(t, lag, counts))

    def peak(hist):
        return ac[list(hist)].mean(axis=0)[:, 288:961].argmax(axis=1)+288

    valid = []
    for k, h in enumerate(seq):
        if len(h) != 4 or any(sign[i] != sign[h[0]] for i in h):
            continue
        g = np.diff(t[list(h)])
        if .30*FS <= min(g) and max(g) <= 1.40*FS and 2*max(g) <= 3*min(g):
            counts['regular'] += 1
            if any(clip[i] for i in h):
                counts['saturated'] += 1
            else:
                valid.append(k)
    steps = [t[seq[k][-1]] for k in valid]
    for k in valid:
        b = seq[k]
        i = b[-1]
        if t[i] < 60*FS or t[i] > (end-1.55)*FS:
            counts['edge'] += 1
            continue
        left = bisect_left(steps, t[i]+.05*FS)
        right = bisect_left(steps, t[i]+.50*FS+1)
        a = next((seq[m] for m in valid[left:right] if distinct(seq[m], b, t, lag)), None)
        if a is None:
            counts['alone'] += 1
            continue
        issue = t[a[-1]]+.05*FS
        pa, pb = peak(a), peak(b)
        strong = int(max(abs(pa[1]-pa[0]), abs(pb[1]-pb[0])) <= 19 and min(abs(pa-pb)) >= 48)
        predicted = forecast(a, b, t, lag)
        state, hit = 'missing', -1
        for nxt in seq[k+1:]:
            j = nxt[-1]
            if t[j]-t[i] > 1.5*FS:
                break
            if abs(lag[j]-lag[i]) <= 16:
                hit = j
                if t[j] <= issue:
                    state = 'underway'
                elif len(nxt) < 2 or nxt[-2] != i or sign[i] != sign[j]:
                    state = 'competing'
                elif clip[j]:
                    state = 'clipped'
                else:
                    state = 'scored'
                break
        counts[state] += 1
        actual = (lag[hit]-lag[i])*US if state == 'scored' else None
        print('trial', path.stem, *a, *b, hit, state, strong, *pa, *pb, actual, *predicted)
        if state != 'underway':
            yield strong, predicted, actual
    print('file', path.stem, dict(counts))


def aggregate(rows, strict):
    rng = np.random.default_rng(285)
    bounds, errors, nulls = [], [], []
    total = missed = wins = losses = 0
    for date, files in sorted(rows.items()):
        scores, shifts = [], np.zeros(999)
        unknown = 0
        risk = 0.
        for _, group in sorted(files.items()):
            ok = []
            for shape, pred, actual in group:
                if strict and not shape:
                    continue
                if actual is None:
                    unknown += 1
                    risk += abs(pred[1]-pred[0])
                else:
                    ok.append((pred, actual))
            if not ok:
                continue
            p, y = map(np.array, zip(*ok))
            diff = y-p[:, 0]
            offsets = rng.integers(len(p), size=999)
            rotated = (p[:, 1]-p[:, 0])[(np.arange(len(p))[None, :]-offsets[:, None]) % len(p)]
            shifts += (abs(diff)-abs(diff-rotated)).sum(axis=1)
            scores.extend(abs(p-y[:, None]))
        n = len(scores)
        total += n
        missed += unknown
        arr = np.asarray(scores).reshape(-1, 7)
        gain = arr[:, 0]-arr[:, 1]
        wins += int((gain > 0).sum())
        losses += int((gain < 0).sum())
        if n+unknown:
            bounds.append((gain.sum()+risk*np.array([-1, 1]))/(n+unknown))
        if n:
            errors.append(arr.mean(axis=0))
            nulls.append(shifts/n)
        print('date', strict, date, len(files), n, unknown, gain.sum(), risk,
              *(arr.mean(axis=0) if n else []))
    if not errors:
        print('empty', strict, missed, np.mean(bounds, axis=0) if bounds else None)
        return
    mae = np.mean(errors, axis=0)
    gains = np.subtract(*np.array(errors).T[:2])
    tail = (1+np.sum(np.mean(nulls, axis=0) >= gains.mean()-1e-10))/1000
    print('summary', strict, total, missed, wins, losses, len(gains), (gains > 0).sum(),
          *mae, 'saved', gains.mean(), 'tail', tail, 'bounds', *np.mean(bounds, axis=0))
    if len(gains) > 1:
        omit = (gains.sum()-gains)/(len(gains)-1)
        print('omit', strict, omit.min(), omit.max())


def synthetic():
    # Fixed sources at +/-25 degrees from broadside. Only the receiver rotates.
    # B4 is t=0. Hold timing fixed. Change receiver phase, not caller behaviour.
    a, b = tuple(range(4)), tuple(range(4, 8))
    t = np.rint(FS*np.array([-1.87, -1.16, -.45, .26, -2.40, -1.60, -.80, 0., .80]))
    for period in (5, 10, 20, 40):
        error = []
        for phase in np.arange(360):
            tilt = np.sin(2*np.pi*t/(period*FS)+np.deg2rad(phase))
            lag = FS*9.1/1500*np.sin(np.deg2rad(np.repeat([25, -25], [4, 5])-tilt))
            assert distinct(a, b, t, lag) and max(abs(np.diff(lag[4:]))) <= 16
            assert max(abs(np.diff(lag[:4]))) <= 16
            error.append(abs(forecast(a, b, t, lag)-US*(lag[8]-lag[7])))
        print('synthetic', period, *np.mean(error, axis=0))


if __name__ == '__main__':
    cache, manifest, survey = sys.argv[1:]
    rows = defaultdict(dict)
    for line in Path(manifest).read_text().splitlines():
        s, _, name, *_ = line.split()
        if s == survey:
            stem = Path(name).stem
            rows[day(stem)][stem] = list(measure(Path(cache)/(stem+'.npz')))
    assert rows
    for strict in (False, True):
        aggregate(rows, strict)
    synthetic()

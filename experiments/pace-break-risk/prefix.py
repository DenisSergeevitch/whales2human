"""Pair the two directions before the target step, bound uncovered labels."""
from collections import Counter
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import reverse
import score

EPS = 1e-7


def cohort():
    raw, orig = score.load()
    backwards, inbound = reverse.reverse(raw, orig)
    observations = backwards | raw
    keys, rows, y, provenance = [], [], [], []
    for (d, s, b), (p, _, change) in sorted(raw.items()):
        t = s + 1
        group = sorted(orig[d, s, b].keys() & inbound.get((d, s, b), {}).keys())
        if not group:
            continue
        now = p + change
        near = [raw[d, s, a] for a in group]
        vals = [1., now, change, abs(change), len(group),
                sum(v[0]+v[2] for v in near)/len(group),
                max(abs(v[2]) for v in near)]
        here, one, two = [observations.get((d, t+j, b)) for j in range(3)]
        if here:
            assert abs(here[0]-now) < EPS and abs(here[1]-change) < EPS
        if one:
            assert abs(one[0]-one[1]-now) < EPS
        if two and one:
            assert abs(two[0]-two[1]-one[0]) < EPS
        if here and (one or two):
            later = one[1] if one else two[0]-two[1]-now
            if here[2] is None:
                assert abs(later) >= .3-EPS
            else:
                assert abs(here[2]-later) < EPS
        if here:
            src = 'blank' if here[2] is None else 'direct'
            label = here[2] is None or abs(here[2]) >= .1
        elif one:
            src, label = 'next', abs(one[1]) >= .1
        elif two:
            mag = abs(two[0]-two[1]-now)
            src, label = ('border', np.nan) if abs(mag-.1) <= EPS else ('later', mag >= .1)
        else:
            src, label = 'unseen', np.nan
        keys.append((d, t, b))
        rows.append(vals)
        y.append(label)
        provenance.append(src)
    print('sources', sorted(Counter(provenance).items()))
    return keys, np.array(rows), np.array(y, dtype=float)


def fit(days, x, y):
    out = np.empty((len(y), 3))
    slopes = {}
    for day in np.unique(days):
        test = days == day
        train = ~test & np.isfinite(y)
        for j, n in enumerate((4, 6, 7)):
            c = np.linalg.lstsq(x[train, :n], y[train], rcond=None)[0]
            out[test, j] = np.clip(x[test, :n] @ c, 0, 1)
        slopes[day] = c[-1]
    return out, slopes


def bounds(y, p, col=1, weight=1.):
    labels = np.where(np.isfinite(y), y, np.array([[0.], [1.]]))
    gains = weight*(p[:, col]-labels)**2 - (p[:, 2]-labels)**2
    return np.min(gains, axis=0).mean(), np.max(gains, axis=0).mean()


def line(name, y, p):
    seen = np.isfinite(y)
    loss = (np.mean((p[seen]-y[seen, None])**2, axis=0)
            if seen.any() else np.full(3, np.nan))
    vals = [*loss, *bounds(y, p), *bounds(y, p, 1, .99), *bounds(y, p, 0, .99)]
    print(name, len(y), seen.sum(), int(np.nansum(y)), *(f'{v:.8f}' for v in vals))


if __name__ == '__main__':
    keys, x, y = cohort()
    days = np.array([d for d, t, b in keys])
    p, slopes = fit(days, x, y)
    print('set all known events B control cue gain[lo hi] .99control-cue[lo hi] .99B-cue[lo hi]')
    line('pooled', y, p)
    for day in np.unique(days):
        m = days == day
        line(day, y[m], p[m])
        delta = (p[:, 2]-y)**2 - (p[:, 1]-y)**2
        if not np.any(m & np.isfinite(y)):
            print('slope', f'{slopes[day]:+.6f}', 'no known cases')
            continue
        i = np.nanargmax(np.where(m, delta, np.nan))
        print('slope worst_bin B outcome base cue', f'{slopes[day]:+.6f}', *keys[i][1:],
              int(y[i]), *(f'{v:.6f}' for v in p[i, 1:]))
    for day in np.unique(days):
        m = days != day
        line('omit-'+day, y[m], fit(days[m], x[m], y[m])[0])
    for value in (0, 1):
        labels = np.nan_to_num(y, nan=value)
        line('fill-'+str(value), labels, fit(days, x, labels)[0])

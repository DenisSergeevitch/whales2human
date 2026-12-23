"""Post-score comparison with the #285 rival and a receiver rotating under fixed sources."""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

from .stereo_drift import day, FS, US


def errors(a, b, j, t, lag):
    def cosine(i):
        s = 1500*lag[i]/(9.1*FS)
        return np.sqrt(max(.01, 1-s*s))
    ratio = (t[b[-1]]-t[b[-2]])/(t[a[-1]]-t[a[-2]])*cosine(b[-1])/cosine(a[-1])
    last, now = np.diff(lag[list(a[-3:])])/4
    own = (lag[b[-1]]-lag[b[-2]])/4
    return US*abs(lag[j]-lag[b[-1]]-np.array([0, now, own, last, -now, ratio*now]))


def report(cache, log):
    scores = defaultdict(lambda: defaultdict(list))
    used = defaultdict(set)
    prev = None
    for line in log.read_text().splitlines():
        p = line.split()
        if p[0] != 'trial' or p[11] != 'scored':
            continue
        name = p[1]
        if prev != name:
            with np.load(cache/(name+'.npz')) as dump:
                t, lag = dump['pulses'][:, :2].T
            prev = name
        ids = list(map(int, p[2:11]))
        loss = errors(ids[:4], ids[4:8], ids[8], t, lag)
        assert abs(loss[1]-abs(float(p[17])-float(p[-1]))) < 1e-8
        date = day(name)
        scores['all'][date].append(loss)
        if p[12] == '1' and used[name].isdisjoint(ids):
            used[name].update(ids)
            scores['separate'][date].append(loss)
    for k, dates in scores.items():
        by_date = []
        for d, group in sorted(dates.items()):
            by_date.append(np.mean(group, axis=0))
            print('rival', k, d, len(group), *by_date[-1])
        gain = np.subtract(*np.array(by_date).T[:2])
        print('quarter', k, sum(map(len, dates.values())), len(dates), (gain > 0).sum(),
              *np.mean(by_date, axis=0), 'minimum date gain', min(gain))
    t = FS*np.array([-1.87, -1.16, -.45, .26, -2.40, -1.60, -.80, 0., .80])
    for period in (5, 10, 20, 40):
        trial = []
        for phase in np.arange(360):
            tilt = np.sin(2*np.pi*t/(period*FS)+np.deg2rad(phase))
            lag = FS*9.1/1500*np.sin(np.deg2rad(np.repeat([25, -25], [4, 5])-tilt))
            trial.append(errors(range(4), range(4, 8), 8, t, lag))
        print('rotation only', period, *np.mean(trial, axis=0))


if __name__ == '__main__':
    report(*map(Path, sys.argv[1:]))

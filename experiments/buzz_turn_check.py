"""Recount the Gulf comparison from PDF rectangle operators and the #174 detector."""
import re
import sys
from pathlib import Path

import numpy as np
from pypdf import PdfReader
from scipy.spatial.distance import cdist

from .gulf_ascent import gulf


def recover(folder):
    page = PdfReader(folder/'latte.pdf').pages[378]
    form = page['/Resources']['/XObject']['/Fm0'].get_object().get_data()
    # Three runs of points before the distance panel. Read original coordinates.
    tracks = {}
    rects = re.findall(rb'([.\d]+) ([.\d]+) ([.\d]+) ([.\d]+) re\nf', form)
    for name, count in [('low', 13739), ('top', 13749), ('mid', 13743)]:
        x, y, w, h = np.asarray(rects[:5851], float).T
        seconds = 10000 + (x+w/2-583.449)*30000/(1668.46-583.449)
        np.testing.assert_allclose(seconds, np.arange(2450, 20001, 3), atol=1.5, rtol=0)
        tracks[name] = (1829.88-y-h/2)*800/(1829.88-1029.55)
        rects = rects[count:]
    signals = {k: set(tag.source[tag.buzz == 1])
               for k, tag in zip(('top', 'mid', 'low'), gulf(folder/'swss.pdf'))}
    return tracks, signals


def rebuild(folder):
    depths, flags = recover(folder)
    selected, pairs = {}, set()
    for name, p in depths.items():
        other = [k for k in depths if k != name]
        mean = (depths[other[0]]+depths[other[1]])/2
        features, trials = [], []
        for t in range(674, 938):
            i = 20*t-13394  # first sample at local second 40182
            a, b, c = p[i-40:i+1:20]
            if c < 100:
                continue
            if a+20 <= b <= c-20:
                turn = max(p[i:i+21]) >= p[i+20]+10 and p[i+15] >= p[i+20]+3
                valid = p[i-5]+3 <= c and max(p[i-5:i+1]) <= c+2
            elif a-20 >= b >= c+20:
                turn = min(p[i:i+21]) <= p[i+20]-10 and p[i+15] <= p[i+20]-3
                valid = p[i-5]-3 >= c and min(p[i-5:i+1]) >= c-2
            else:
                continue
            if not valid:
                continue
            z = sum(t-3 in flags[k] for k in other)
            selected[name, t] = (z, int(turn))
            if z < 2:
                trials.append((t, z, b < c, 736 <= t < 860, c))
                features.append([c/100, (b-a)/40, (c-b)/40, (c-p[i-5])/10, t/60, mean[i-40]/200,
                                 (mean[i-40]-mean[i-60])/60, bool(flags[name] & {t-3, t-2}),
                                 any(t-4 in flags[k] for k in other)])
        times, z, down, during, depth = np.array(trials).T
        dist = cdist(features, features, 'cityblock')
        for v in (down, during):
            dist[v[:, None] != v] = np.inf
        dist[abs(depth[:, None]-depth) > 150] = np.inf
        dist[z == 0, :] = np.inf
        dist[:, z == 1] = np.inf
        while np.isfinite(dist).any():
            i, j = np.unravel_index(dist.argmin(), dist.shape)
            pairs.add((name, int(times[i]), int(times[j])))
            dist[i, :], dist[:, j] = np.inf, np.inf
    return selected, pairs


if __name__ == '__main__':
    folder, log = map(Path, sys.argv[1:])
    rows, matches = rebuild(folder)
    lines = [s.split() for s in log.read_text().splitlines() if s.startswith(('gulf ', 'match '))]
    assert rows == {(k, int(t)): (0 if mark == '-' else 1+mark.count('+'), int(y))
                    for label, mark, k, t, y, *_ in lines if label == 'gulf'}
    assert matches == {(k, int(t), int(u)) for label, k, t, u, *_ in lines if label == 'match'}
    print('checked trials, matches, marked turns, control turns', len(rows), len(matches),
          sum(rows[k, t][1] for k, t, _ in matches), sum(rows[k, u][1] for k, _, u in matches))

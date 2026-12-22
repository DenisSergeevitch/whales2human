"""Study 2. Compare time-matched spectral neighbors in the same recording."""

import numpy as np
from scipy.optimize import linear_sum_assignment

from spectral_entry import S


def neighbors(cues):
    probes = (cues[1691], cues[1721])
    ref = sorted((c for c in cues.values() if c.rec == probes[0].rec
                  and c.name == probes[0].name and c.rhythm == '1+1+3'
                  and c.row not in (1683, 1717, 1691, 1721)), key=lambda c: (c.time, c.row))
    print('references', len(ref), 'a', sum(r.label == 'a' for r in ref),
          'no overlap', sum(r.isolated for r in ref))

    def test(c, labels, mode='all', drop=None, show=False):
        delta = np.array([r.time-c.time for r in ref])/S
        dist = np.array([np.sqrt(np.mean((c.spectrum-r.spectrum)**2)) for r in ref])
        use = (abs(delta) >= 10) & np.array([r.row != drop for r in ref])
        if mode == 'isolated':
            use &= np.array([r.isolated for r in ref])
        if show and mode == 'all' and use.any():
            for measure in (dist, abs(delta)):
                k = np.argmin(np.where(use, measure, np.inf))
                print(c.row, 'nearest spectral' if measure is dist else 'nearest time',
                      ref[k].row, labels[k], delta[k], dist[k])
        pairs = []
        for side in ([delta < 0, delta > 0] if mode == 'side' else [use]):
            own = np.flatnonzero(use & side & (labels == c.label))
            other = np.flatnonzero(use & side & (labels != c.label))
            cost = abs(abs(delta[own, None])-abs(delta[other]))
            ii, jj = linear_sum_assignment(cost)
            for i, j in zip(ii, jj):
                if cost[i, j] <= 30:
                    u, v = own[i], other[j]
                    pairs.append((ref[u].row, ref[v].row, float(cost[i, j]),
                                  float(dist[u]), float(dist[v])))
        wins = sum(1 if a < b else .5 if a == b else 0 for _, _, _, a, b in pairs)
        if show:
            print(mode, c.row, 'wins', wins, '/', len(pairs), 'pairs', pairs)
        return len(pairs), wins/len(pairs) if pairs else None

    labels = np.array([r.label for r in ref])
    for c in probes:
        for mode in ('all', 'side', 'isolated'):
            test(c, labels, mode, show=True)
        omissions = [test(c, labels, drop=r.row) for r in ref]
        scores = [p for n, p in omissions if n]
        print('omit and rematch', c.row, 'minimum n', min(n for n, _ in omissions),
              'range', (min(scores), max(scores)) if scores else None)
    supported = {}
    for shift in range(len(ref)):
        results = [test(c, np.roll(labels, shift)) for c in probes]
        if all(n >= 2 for n, _ in results):
            supported[shift] = min(p for _, p in results)
    print('rotations supported', len(supported), 'of', len(ref),
          'at least observed', sum(p >= supported[0] for p in supported.values())
          if 0 in supported else 'unsupported')

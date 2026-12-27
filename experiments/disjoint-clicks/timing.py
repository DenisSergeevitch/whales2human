"""Local clock differences. No claim of calibrated times or source positions."""
from itertools import pairwise
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
from paired import prepare


def gaps(keys, seq, detailed=False):
    if any(not seq[i] for i in keys):
        return None
    lags = [[(y[0]-x[0])*1000 for x, y in seq[i]] for i in keys]
    if detailed:
        start = min(map(min, lags))
        for i, g in zip(keys, lags):
            print('   series, n, min-max relative to window minimum, ms', i, len(g),
                  min(g)-start, max(g)-start)
    out = []
    for k in (1, 2, 3):
        x = lags[0]+lags[k]
        y = [z for j, g in enumerate(lags) if j not in (0, k) for z in g]
        out.append(max(min(x)-max(y), min(y)-max(x)))
    return out


def run(directory):
    for radius in (1, 10):
        for first, pairs, seq in prepare(directory, radius):
            print('collision ms', radius, 'quartet', first, 'AABB ABAB ABBA')
            q = list(range(first, first+4))
            result = gaps(q, seq, True)
            print('  separation ms', *(result or ['abstain']))
            other = []
            ids = list(seq)
            for j in range(len(ids)-3):
                w = ids[j:j+4]
                if set(w).isdisjoint(q) and all(b-a == pairs[b]-pairs[a] == 1
                                                for a, b in pairwise(w)):
                    other.append(gaps(w, seq))
            keep = [g for g in other if g is not None]
            print('  controls, complete, positive counts', len(other), len(keep),
                  *(sum(x > 0 for x in group) for group in zip(*keep)))


if __name__ == '__main__':
    run(sys.argv[1])

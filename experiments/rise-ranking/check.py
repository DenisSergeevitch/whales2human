"""Independent reconstruction via #5480's audit reader and BFGS solver."""
import sys
from collections import Counter
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'rise-clock'
sys.path.insert(0, str(PARENT))
from audit import records, solve


def check(folder):
    ticks = records(folder)
    tags = np.array([tag for tag, k in ticks])
    days = np.array([t[:-1] for t in tags])
    x = np.array([v[:15] for v, side in ticks.values()], float)
    y = np.array([int(side == 1) for v, side in ticks.values()])
    revealed, hidden = np.empty(len(y)), np.empty(len(y))
    for day in np.unique(days):
        test = days == day
        revealed[test] = solve(x, y, ~test, tags)
        z = x.copy()
        z[test, 14] = 0
        hidden[test] = solve(z, y, ~test, tags)

    saved = {}
    for line in (PARENT/'results.txt').read_text().splitlines():
        if line.startswith('case sw'):
            s = line.split()
            key = s[1], int(s[2])
            assert (int(s[3]), int(s[4])) == (ticks[key][0][14], ticks[key][1])
            saved[key] = list(map(float, s[7:10]))
    assert ticks.keys() == saved.keys() and len(saved) == 194
    probs = np.c_[[saved[k] for k in ticks], hidden]
    np.testing.assert_allclose(probs[:, 1], revealed, atol=2e-7, rtol=0)
    np.testing.assert_allclose(revealed[x[:, 14] == 0], hidden[x[:, 14] == 0])

    # Cross the rise list with the non-rise list instead of filtering combinations.
    times = np.array([k for tag, k in ticks])
    rows = {}
    for i in np.flatnonzero(y):
        use = ((tags == tags[i]) & (y == 0) & (x[:, 14] != x[i, 14])
               & (abs(times-times[i]) >= 3))
        for j in np.flatnonzero(use):
            key = tags[i], times[i], times[j], int(x[i, 14])
            assert (probs[i, 1] > probs[j, 1]) == (revealed[i] > revealed[j])
            assert np.all(probs[i] != probs[j])
            rows[key] = (probs[i] > probs[j]).astype(int)

    output = (HERE/'results.txt').read_text().splitlines()
    pairs = [s.split() for s in output if s.startswith('pair sw')]
    assert len(rows) == len(pairs)
    for s in pairs:
        key = (s[1], *map(int, s[2:5]))
        np.testing.assert_array_equal(rows[key], list(map(float, s[5:])))
    assert len({tuple(s[1:5]) for s in pairs}) == len(rows)
    counts = Counter(k[0] for k in rows)
    n = Counter(tag[:-1] for tag in counts)
    weights = [1/(counts[k[0]]*n[k[0][:-1]]*len(n)) for k in rows]
    scores = np.array(list(rows.values()))
    means = np.array(weights) @ scores
    header, = [s.split() for s in output if s.startswith('main ')]
    np.testing.assert_allclose(means, list(map(float, header[4:8])), atol=5e-7, rtol=0)
    np.testing.assert_array_equal(scores.sum(axis=0), list(map(int, header[8:12])))
    print('Verified', len(saved), 'ticks and', len(rows), 'rankings across', len(n), 'dates')
    print('B C L M', *(f'{p:.6f}' for p in means))
    print('fixes and breaks against M by cue on the rise')
    print(sorted(Counter((k[3], 'fix' if v[1] else 'break')
                         for k, v in rows.items() if v[1] != v[3]).items()))


if __name__ == '__main__':
    check(Path(sys.argv[1]))

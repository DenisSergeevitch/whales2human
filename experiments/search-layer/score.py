"""One-minute forecasts on the three previously studied S148M deployments."""
from collections import Counter
from datetime import datetime, timezone
from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys

import numpy as np
import rdata

DIGEST = "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb"
GROUPS = (("sw05_199", "abc"), ("sw17_182", "ab"), ("sw17_186", "ab"))
FIELDS = ["depth_first", "depth_mean", "pitch_mean", "fl_rate", "nBUZZ", "RC_prop"]


def utc(t):
    return datetime.fromtimestamp(t/1000, timezone.utc).isoformat()


def read(frame, name):
    rows = frame[frame.Tag_ID == name]
    times = np.rint(rows.Start_UTC.to_numpy()*1000).astype(np.int64)
    assert np.all(np.diff(times) == 60000)
    assert np.ptp(times - rows.sfromtot.to_numpy()*1000) <= 1
    print(name, len(rows), utc(times[0]), utc(times[-1]+60000))
    x = rows[FIELDS].to_numpy(dtype=float, na_value=np.nan)
    return times, np.where((rows.Session == "Baseline").to_numpy()[:, None], x, np.nan)


def history(x):
    z = x[-1, 1]
    return [*x[-1], z-x[-6, 1], abs(z-x[-2, 1]), *x[-5:, 4:].mean(0)]


def marked(x):
    return x[(x[:, 1] >= 100) & (x[:, 4] > 0), 1]


def layer(x):
    if not len(x):
        return [0, 0, 0]
    m = np.median(x)
    return [len(x), m, np.median(abs(x-m))]


def issue(a, b):
    """Only the eleven A rows through u and thirteen B rows before t."""
    if len(b) != 13 or not np.isfinite(b).all():
        return "B history"
    if b[-1, 1] < 100 or b[-1, 5] <= 0:
        return "B activity"
    if a is None:
        return "clock"
    if len(a) != 11 or not np.isfinite(a[:-1]).all() or not np.isfinite(a[-1, [1, 4]]).all():
        return "A history"
    if a[-1, 1] < 100 or a[-2, 5] <= 0:
        return "A activity"
    za, zb = a[-1, 1], b[-1, 1]
    da, db = marked(a[:-1]), marked(b[:10])
    pool = layer(np.r_[da, db])
    gaps = [abs(za-pool[1]), abs(zb-pool[1])] if pool[0] else [0, 0]
    x = history(b) + history(a[:-1]) + [za, abs(za-zb)] + layer(da) + layer(db) + pool + gaps
    return x, int(a[-1, 4] > 0), int(a[-6, 4] > 0), b[-4, 5]


def window(a, b, i, j):
    return issue(None if i < 0 else a[max(0, i-10):i+1], b[max(0, j-13):j])


def cases(data, group, shift, nominal):
    prefix, letters = group
    rows, counts = [], Counter()
    issued = {}
    for sender, receiver in permutations(letters, 2):
        ta, a = data[prefix+sender]
        tb, b = data[prefix+receiver]
        delayed = ta + shift*1000
        for j, t in enumerate(tb):
            i = np.searchsorted(delayed, t-100000, side="right")-1
            if i >= 0 and t-delayed[i] >= 160000:
                i = -1
            result = window(a, b, i, j)
            if isinstance(result, str):
                counts[result] += 1
                continue
            x, cue, old, pre = result
            issued[sender+receiver, t] = (i, cue)
            if shift == 0:
                # A changed suffix and a new mark exactly at B's cutoff.
                am, bm = a.copy(), b.copy()
                am[i+1:], bm[j:] = 999, 999
                am[i, [0, 2, 3, 5]] = 999
                assert window(am, bm, i, j) == result
            y = b[j, 5]
            if not np.isfinite(y):
                counts[f"ungraded {cue}"] += 1
                continue
            assert 0 <= y <= 60.000001
            counts[f"graded {cue}"] += 1
            rows.append((sender+receiver, t, x, cue, old, pre, y))
    rows.sort(key=lambda r: (r[0][0], r[1], r[0][1]))
    print(prefix, shift, sum(counts.values()), dict(counts),
          "unique B", len({(r[0][1], r[1]) for r in rows}))
    if not shift:
        nominal[prefix] = issued
    else:
        original = nominal[prefix]
        shared = issued.keys() & original.keys()
        print("issues lost/new, changed A row/mark on common issues",
              len(original)-len(shared), len(issued)-len(shared),
              *(sum(original[k][j] != issued[k][j] for k in shared) for j in (0, 1)))
    return list(zip(*rows))


def predict(train, test, n):
    x, y = np.array(train[2])[:, :n], np.array(train[-1])
    mu, sd = x.mean(0), x.std(0)
    sd[sd == 0] = 1
    z = (x-mu)/sd
    beta = np.linalg.solve(z.T@z+20*np.eye(n), z.T@(y-y.mean()))
    return np.clip((np.array(test[2])[:, :n]-mu)/sd@beta + y.mean(), 0, 60)


def evaluate(train, test):
    direction, time, x, cue, old, pre, y = map(np.array, test)
    both = (x[:, 22] > 0) & (x[:, 25] > 0)
    print("both", both.sum(), "marked", cue[both].sum(), "cue/lag differ", sum(cue != old))
    print("pre unmarked/marked", *(round(pre[cue == c].mean(), 5) for c in (0, 1)))
    for name, n in (("own", 10), ("context", 22), ("layer", 33)):
        p = predict(train, test, n)
        losses = (np.clip([p, p-cue, p-old, p+cue], 0, 60)-y)**2
        print(name, "base fresh older plus", losses.mean(1).round(6))
        if n != 33:
            continue
        if both.any():
            print("both", losses[:, both].mean(1).round(6))
        for c in (0, 1):
            print("cue", c, losses[:, cue == c].mean(1).round(6))
        gain = losses[0]-losses[1]
        k = gain.argmin()
        print("wins losses ties", sum(gain > 0), sum(gain < 0), sum(gain == 0))
        print("worst", direction[k], utc(time[k]), "prediction actual", round(p[k], 4), round(y[k], 4))
        grid = np.arange(51)/10
        mse = ((np.maximum(p-grid[:, None]*cue, 0)-y)**2).mean(1)
        print("hindsight", grid[mse.argmin()], round(mse.min(), 6))


if __name__ == "__main__":
    path = Path(sys.argv[1])
    assert sha256(path.read_bytes()).hexdigest() == DIGEST
    mtab = rdata.read_rda(path)["mtab"]
    data = {g+l: read(mtab, g+l) for g, letters in GROUPS for l in letters}
    nominal = {}
    for shift in (0, -20, 20):
        train = cases(data, GROUPS[0], shift, nominal)
        for group in GROUPS[1:]:
            evaluate(train, cases(data, group, shift, nominal))

"""Post hoc, after the score. Read backwards, long codas of others stood before the wearer's first coda after a silence.
Does a long coda, heard by a wearer that has been silent for 60 s, forecast that it now starts to call?
break_silence.py retag.csv
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
import closing_word as C  # noqa: E402


def rows(D, horizon, fresh):
    out = []
    for tag, v in D.items():
        hole = np.flatnonzero(np.diff(v[:, 4]) > 1)
        own, last = v[v[:, 2] == 1], -np.inf
        for x in v[v[:, 2] == 0]:
            a, b = x[0], x[1]
            before, start = v[v[:, 0] <= a - 60], own[(own[:, 0] > a - 60) & (own[:, 0] <= b)]
            after = np.flatnonzero(v[:, 0] > b + horizon)
            near, last = a - last, a
            if len(start) or not len(before) or not len(after) or v[after[0], 0] > b + 600 or a - before[-1, 0] > 600:
                continue
            if ((hole >= len(before) - 1) & (hole < after[0])).any() or fresh and near < 10:
                continue
            nxt = own[(own[:, 0] > b) & (own[:, 0] <= b + horizon)]
            if len(nxt) and nxt[0, 5]:
                continue
            busy = ((v[:, 2] == 0) & (v[:, 0] > a - 60) & (v[:, 0] < a)).sum()
            out.append((tag, a, int(x[3]), 0, int(len(nxt) > 0), [np.log1p(busy), np.log(min(near, 60.0) + .1)], a))
    return out


def main():
    D, rng = C.load(sys.argv[1]), np.random.default_rng(11)
    for horizon in (10, 30, 60):
        for fresh in (0, 1):
            R = rows(D, horizon, fresh)
            S = C.Score(R)
            z, p, r = S.test(rng, n=4999)
            n = [f"{int(S.y[S.k == c].sum())}/{(S.k == c).sum()}" for c in range(4)]
            print(f"starts within {horizon} s, {'only codas after 10 s without others' if fresh else 'every heard coda'}: {len(R)} codas, {len(S.days)} dates, {int(S.y.sum())} starts, any kind p {p:.3f}; 6 or more {n[3]}, 1+1+3 {n[0]}, 5R {n[1]}, other {n[2]}; 6 or more {100 * S.points(r)[3]:+.1f} points, z {z[3]:+.2f}; gain {S.gain()[1]:+.4f}")


if __name__ == "__main__":
    main()

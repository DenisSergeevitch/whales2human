"""The rank score against whales that never met. Asked for in review, written after the scores.

    python3 strangers.py tracks.pkl [tracks.pkl ...]

Random courses keep where whales are. They do not keep where whales are heard relative to their own course, and a whale may be easier to hear,
or a course easier to see, from some sides. So each whale is paired with one from another day. Both are placed relative to the course
of their own group, which now points the same way."""
import sys

import numpy as np

from formation import DEPTH, place
from heading import read
from others import fields


def main():
    files = [f for p in sys.argv[1:] for f in read(p)]
    rows = []
    for n, f in enumerate(files):
        for a, b in np.argwhere(np.triu(f["apart"])):
            for k in range(0, len(f["v"][0]), 2):
                p, q = (place(f["whales"][z], k, DEPTH[f["station"]]) for z in (a, b))
                if p and q and max(p[3], q[3]) <= 2500:
                    rows.append((n, a, b, p[0] + 1j * p[1], q[0] + 1j * q[1]))
    keys, speeds, rng = sorted({r[:3] for r in rows}), [f["v"] for f in files], np.random.default_rng(0)
    for how in ("everyone in the recording", "other recordings only"):
        u = fields(files, speeds, keys, how)
        use = [r for r in rows if u[r[:3]] is not None]
        c = np.array([complex(*u[r[:3]]) for r in use])
        w, day = abs(c) ** 2, np.array([files[r[0]]["day"] for r in use])
        z = np.array([r[3:] for r in use]) * np.exp(-1j * np.angle(c))[:, None]
        days = sorted(set(day))
        rank = lambda line: np.cos(2 * np.angle(line))
        real, met = rank(z[:, 0] - z[:, 1]), np.zeros(len(use))
        for d in days:                                                      # expected score with a whale of any other day, by strength of its course
            m = day != d
            for i in np.flatnonzero(~m):
                met[i] = np.mean([(w[m] * rank(z[i, s] - z[m, t])).sum() / w[m].sum() for s in (0, 1) for t in (0, 1)])
        weight = np.array([w[day == d].sum() for d in days])
        draws = []
        for _ in range(2000):                                               # one other day for each day, which keeps days together
            total = 0.0
            for j, d in enumerate(days):
                p = np.where(np.arange(len(days)) == j, 0, weight)
                here, there = np.flatnonzero(day == d), np.flatnonzero(day == days[rng.choice(len(days), p=p / p.sum())])
                pick = rng.choice(there, len(here), p=w[there] / w[there].sum())
                total += (w[here] * rank(z[here, rng.integers(0, 2, len(here))] - z[pick, rng.integers(0, 2, len(here))])).sum()
            draws.append(total / w.sum())
        value = (w * real).sum() / w.sum()
        gap = np.array([(w * (real - met))[day == d].sum() for d in days])
        k = rng.integers(len(days), size=(4000, len(days)))
        lo, hi = np.percentile(gap[k].sum(1) / weight[k].sum(1), [2.5, 97.5])
        print(f"{how:26s} real {value:+.3f}, strangers {(w * met).sum() / w.sum():+.3f} (sd {np.std(draws):.3f} over whole days, "
              f"one-sided p {(1 + (np.array(draws) <= value).sum()) / 2001:.4f}), real - strangers {gap.sum() / w.sum():+.3f} [{lo:+.3f}, {hi:+.3f}], "
              f"{len(use)} pair-minutes, {len(days)} station-days")


if __name__ == "__main__":
    main()

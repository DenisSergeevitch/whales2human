"""Which part of a day is best read, if not all of it can be? From the development half, by counts and weights only. Products of drifts are never signed.

    python3 spread.py WORK          # spread.txt

Worth: so many runs of dates of equal weight. Later pairs: a whale that begins 1 to 45 minutes after another one ended, for the second question of the plan, one whale or two."""
import collections
import datetime as dt
import sys
from pathlib import Path

import numpy as np

import together as T

far, DAY = T.far, 144
WAYS = ((12, 1), (6, 2), (4, 3), (3, 4), (2, 6), (1, 12), (24, 1), (6, 4), (4, 6), (999, 1))


def date(day):
    return dt.date(int(day[-8:-4]), int(day[-4:-2]), int(day[-2:])).toordinal()


def pick(v, pieces, long):
    if len(v) <= pieces * long:
        return v
    return sorted({b for a in np.linspace(0, len(v) - long, pieces).round().astype(int) for b in v[a:a + long]})


def main(work):
    files = {int(T.begin(k[0].split(".")[1][:15] + ".000Z") // 600): (k, v) for k, v in T.together([work]).items()}
    n = collections.Counter(int(T.begin(p.stem) // 600) for p in (work / "clicks").glob("*.npz") if ".tmp" not in p.name)
    days = collections.defaultdict(list)
    for b in sorted(b for b, k in n.items() if k == 2):
        days[b // DAY].append(b)
    for pieces, long in WAYS:
        keep = [b for v in days.values() for b in pick(v, pieces, long)]
        sub = dict(files[b] for b in keep if b in files)
        day, x = far.pairs(sub)
        w, o = abs(x[:, 0] * x[:, 1] * x[:, 2]), sorted(set(map(date, day)))
        run, c = dict(zip(o, np.cumsum(np.r_[0, np.diff(o) > 1]))), collections.Counter()
        for d, a in zip(day, w):
            c[run[date(d)]] += a
        v = np.array(list(c.values()))
        ends = np.array([(b * 600 + q[0, 0], b * 600 + q[-1, 0]) for b in keep if b in files for q in files[b][1]])
        gap = ends[:, 0][None] - ends[:, 1][:, None]
        print(f"{pieces:4d} x {long * 10:3d} min a day: {len(keep):5d} stretches read, {len(sub):4d} with a whale, {len(w):4d} pairs at once, {len(v):2d} runs of dates worth {v.sum() ** 2 / (v ** 2).sum():.1f}, "
              f"heaviest {v.max() / v.sum():.0%}, later pairs {((gap >= 60) & (gap <= 2700)).sum():5d}")


if __name__ == "__main__":
    main(Path(sys.argv[1]))

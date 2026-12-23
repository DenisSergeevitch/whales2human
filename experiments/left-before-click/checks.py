"""Chosen after the score: does the companion leave with the first whale, or with its first click? checks.py clall.txt S06"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import left_before_click as m  # noqa: E402

clicks, tags = m.cs.read(sys.argv[1]), m.pressure(Path(sys.argv[2]))
dives = {t: m.departures(*v) for t, v in tags.items()}


def waits(moves=None):
    """For each dive of a whale whose companion is above 10 m: seconds to its first click, and until the companion leaves."""
    out = []
    for d in m.DATES:
        for number, g in enumerate(m.cs.SHARED_CLICKS[d]):
            g = {t: o + (moves(k) if moves else 0) for k, (t, o) in enumerate(g.items())}
            for x in g:
                for y in g:
                    if x == y or x not in tags or y not in tags:
                        continue
                    own, (py, fy) = clicks[x][0], tags[y]
                    lo, hi = m.cs.SPAN.get((d, number, x), (0, np.inf))
                    for leave, nxt in zip(dives[x], np.r_[dives[x][1:], np.inf]):
                        k = np.searchsorted(own, leave)
                        if k == len(own) or own[k] >= nxt or not lo <= leave <= own[k] <= hi:
                            continue
                        j = int((leave + g[x] - g[y]) * fy)
                        if not 0 <= j < len(py) - 600 * fy or py[j] >= m.SURFACE or j / fy > m.cs.SPAN.get((d, number, y), (0, np.inf))[1]:
                            continue
                        later = dives[y][dives[y] >= j / fy] - (leave + g[x] - g[y])
                        out.append((own[k] - leave, later[0] if len(later) else np.inf))
    return np.array(out).reshape(-1, 2)


def cut(w):
    click, wait = w.T
    return [len(w), (wait < 60).sum(), ((wait >= 60) & (wait < click)).sum(), ((wait >= click) & (wait < click + 120)).sum(),
            ((wait >= click + 120) & (wait < 600)).sum()]


rng = np.random.default_rng(20261222)
got = cut(waits())
null = np.array([cut(waits(lambda k: rng.choice([-1, 1]) * rng.uniform(1200, 5400) if k else 0)) for _ in range(999)])
for name, g, n in zip(("dives with the companion above 10 m", "companion leaves within 1 min", "later, before the first click",
                       "within 2 min after the first click", "later, within 10 min"), got, null.T):
    print(f"  {name:36s} {g:3d}, by luck {n.mean():4.1f}, as many in {(1 + (n >= g).sum()) / 1000:.3f}")

# The planned chance compares counts, but moved days also have fewer joint starts. So here the share.
share = []
for _ in range(999):
    r = [q for q in m.joint(clicks, lambda k: rng.choice([-1, 1]) * rng.uniform(1200, 5400) if k else 0) if q[3] in tags]
    share.append(m.gone(r, tags).mean() if r else 0)
real = m.gone([q for q in m.joint(clicks) if q[3] in tags], tags).mean()
print(f"  share gone before the first click    {real:.0%}, by luck {np.mean(share):.0%}, as high in {(1 + (np.array(share) >= real).sum()) / 1000:.3f}")

# The planned second reading, with dives left out when the companion is 078c after its clock skip. It was scored without this.
skip = m.cs.SPAN["sw15_078", 0, "sw15_078c"][1]
whole = tags["sw15_078c"]
tags["sw15_078c"] = whole[0][:int(skip * whole[1])], whole[1]
f = m.followers(clicks, tags)
wait, lag = np.array([r[1] for r in f]), np.array([r[2] for r in f])
print(f"  second reading without 078c after its skip: {len(f)} dives, {((lag < 0) & (lag >= -np.minimum(m.WINDOW, wait))).sum()} leave in the {m.WINDOW} s before the click, "
      f"{((lag >= 0) & (lag < m.WINDOW)).sum()} in the {m.WINDOW} s after it; first click after a median of {np.median(wait):.0f} s")

# After the review of #1362: was a third tagged whale of the group already clicking in the minute before an early departure?
tags["sw15_078c"] = whole
clock = {t: o for g in m.cs.SHARED_CLICKS["sw15_078"] for t, o in g.items()}        # the only date with more than two tags on one clock; 061a and 090c have none
third = 0
rows = [q for q in m.joint(clicks) if q[3] in tags]
for q, early in zip(rows, m.gone(rows, tags)):
    if early and q[0] == "sw15_078":
        at = m.left(*tags[q[3]], q[5] - q[4]) + q[4]
        third += any(((clicks[t][0] + o >= at - 60) & (clicks[t][0] + o < at)).any() for t, o in clock.items() if t not in q[1])
print(f"  gone with no tag on a known clock clicking in the minute before: {int(m.gone(rows, tags).sum()) - third} of {len(rows)}")

"""Chosen after the score: how large an effect is still possible, and does the verdict hang on our choices? checks.py D"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stay_for_food as s  # noqa: E402

folder, rng = Path(sys.argv[1]), np.random.default_rng(1)
clicks, minutes = s.cs.read(folder / "clall.txt"), s.ss.baseline(folder)
near = s.load(clicks, s.NEAR, minutes)
rows = s.stack(near)
who, sd = rows[:, 1], s.centred(rows[:, 2], rows[:, 1]).std()


def upper(rows):
    """Largest slope not rejected at 5%, one-sided: take the slope out and ask if what is left leans too far down."""
    flip = rows.copy()
    for b in np.arange(0, 8, .05):
        flip[:, 4] = -(rows[:, 4] - b * rows[:, 2])
        if s.score(flip, np.random.default_rng(2), 1999)[1] <= .05:
            return b
    return np.inf


b = upper(rows)
print(f"  slopes above {b:.2f} min per extra buzz are excluded, {b * sd:.1f} min per spread of the news")
s.tell("near dates, as scored", rows, rng)
for n in np.unique(who):
    s.tell(f"without listener {int(n)}", rows[who != n], rng)
alone = rows.copy()
alone[:, 3] = rng.normal(size=len(rows))
s.tell("own buzzes left out of the model", alone, rng)

news, stay = s.centred(rows[:, 2], who), s.centred(rows[:, 4], who)
print(f"  more news than usual: stayed longer than usual in {((news > 0) & (stay > 0)).sum()} of {(news > 0).sum()} hunts;"
      f" less news: in {((news <= 0) & (stay > 0)).sum()} of {(news <= 0).sum()}")
far = np.argsort(-np.abs(news * stay))[:3]
s.tell("without the 3 hunts that weigh most", np.delete(rows, far, 0), rng)

raw = s.load(clicks, s.NEAR, minutes)
for g in raw.values():
    for t, _ in g.values():
        t.count = t.count * 0                    # nothing is usual: plain buzzes per ten minutes
s.tell("plain buzz rate, phase not taken out", s.stack(raw), rng)
old = s.buzzes
for low, apart in ((.05, 1), (.2, 1), (.1, 0), (.05, 0), (.2, 0)):    # first version changed both at once, found by @sergey-nechaev
    def other(t, limit=low, apart=apart):
        edge = np.diff(np.r_[0, np.diff(t) < limit, 0].astype(int))
        a, c = np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)
        a, c = a[c - a >= 10], c[c - a >= 10]
        if len(a) == 0:
            return np.zeros((0, 2))
        new = np.r_[True, t[a[1:]] - t[c[:-1]] > apart]
        return np.c_[t[a[new]], t[c[np.r_[new[1:], True]]]]
    s.buzzes = other
    s.tell(f"gaps under {low} s, {'joined' if apart else 'not joined'}", s.stack(s.load(clicks, s.NEAR, minutes)), rng)
s.buzzes = old
cut = s.load(clicks, s.NEAR, minutes)
for g in cut.values():
    for t, _ in g.values():                      # the usual number counts buzzes up to the last usual click only
        edges = t.start[:, None] + s.BIN * np.arange(t.steps + 1)
        t.count = np.array([np.histogram(t.event[t.event[:, 0] <= e, 0], q)[0] for q, e in zip(edges, t.end)]) * (t.time > 0)
s.tell("usual buzzes up to the last usual click", s.stack(cut), rng)

moved = []
for _ in range(60):                              # companions' clocks moved by 1 to 2 hours: hunts, food of the day and habits stay
    world = {d: {k: (t, o + (i > 0) * rng.choice([-1, 1]) * rng.uniform(3600, 7200) * (1 + (i > 1)))
                 for i, (k, (t, o)) in enumerate(g.items())} for d, g in near.items()}
    r = s.stack(world)
    if len(r) >= 30:
        moved.append(s.slope(*(s.centred(x, r[:, 1]) for x in r[:, 2:].T)))
got = s.slope(news, s.centred(rows[:, 3], who), stay)
print(f"  clocks moved 1 to 4 h, {len(moved)} worlds with 30 cases: slope {np.mean(moved):+.2f}, {np.mean(np.array(moved) >= got):.0%} at or above the true clock's {got:+.2f}")

"""Chosen after the score: how large an effect is still possible, and does the verdict hang on our choices? checks.py D"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import down_again as d  # noqa: E402

s = d.s
folder, rng = Path(sys.argv[1]), np.random.default_rng(1)
clicks, minutes = s.cs.read(folder / "clall.txt"), s.ss.baseline(folder)
near = d.load(clicks, s.NEAR, minutes)
r = d.cases(near)
sd = d.parts(r)[0].std()


def excluded(sign):
    """Smallest true change of the pause, per usual spread of news, that the data reject at 5% one-sided."""
    for cut in np.arange(0, .6, .005):
        w = r.copy()
        w[:, 5] = sign * (r[:, 5] - sign * cut * r[:, 2] / sd)
        if d.score(w, np.random.default_rng(2), 1999)[1] <= .05:
            return np.exp(sign * cut) - 1


print(f"  excluded at 5% one-sided: pauses changed by {excluded(-1):+.1%} or more, and by {excluded(1):+.1%} or more, per usual spread of news")
print("the score with other choices")
d.tell("as planned", r, rng)
short = r[:, 5] < np.log(d.CAP / 60)
d.tell("without the pauses cut at an hour", r[short], rng)
w = r.copy()
w[:, 4] = 0
d.tell("hunt length not in the model", w, rng)
w[:, 3] = 0
d.tell("nor the listener's own buzzes", w, rng)
w = r.copy()
for c in (2, 3, 4, 5):
    w[:, c] = s.ranked(r[:, c], r[:, 1])
w[:, 5] *= r[:, 5].std() / w[:, 5].std()
d.tell("ranks within each listener", w, rng)
d.tell("whole hunt, no limit of 40 min", d.cases(near, window=1e9), rng)

news = s.Tag.news


def plain(self, low, high):
    """Buzzes per ten minutes of hunting, without taking out the phase of the hunt."""
    k = np.flatnonzero(self.hunt & (self.start < high) & (self.end > low))
    spans = [(max(low, self.start[i]), min(high, self.end[i])) for i in k]
    seconds = sum(b - a for a, b in spans)
    n = sum(((self.event[:, 0] >= a) & (self.event[:, 1] <= b)).sum() for a, b in spans)
    return n / seconds * 600 if seconds >= s.LEAST else np.nan


s.Tag.news = plain
d.tell("buzz rate, phase not taken out", d.cases(near), rng)
s.Tag.news = news
print("without one listener")
names = [k for g in near.values() for k in g]
ids = [10 * i + n for i, g in enumerate(near.values()) for n in range(len(g))]
for k, i in zip(names, ids):
    if (r[:, 1] == i).any():
        d.tell(f"without {k} ({(r[:, 1] == i).sum()} hunts)", r[r[:, 1] != i], rng)
print("listeners one by one: slope of the log pause per usual spread, two numbers of the model held")
c, rest = d.parts(r)
for k, i in zip(names, ids):
    q = r[:, 1] == i
    if q.sum() >= 6:
        x = np.c_[c[q], rest[q, :2]]
        print(f"  {k}: {np.exp(np.linalg.lstsq(x, rest[q, 2], rcond=None)[0][0] * sd) - 1:+.0%}")
true, worlds = d.fit(r, *(lambda n, z: (n, z[None]))(*d.parts(r)))[0][0], []
for hours in np.r_[-4:-.9:.25, 1:4.1:.25]:
    moved = {day: {k: (t, o + (n * hours * 3600)) for n, (k, (t, o)) in enumerate(g.items())} for day, g in near.items()}
    q = d.cases(moved)
    if len(q) >= 30:
        n, z = d.parts(q)
        worlds.append(d.fit(q, n, z[None])[0][0])
print(f"companion's clock moved by 1 to 4 hours: {len(worlds)} worlds, mean {np.mean(worlds) * sd:+.3f}, middle 90% {np.percentile(worlds, 5) * sd:+.3f} to"
      f" {np.percentile(worlds, 95) * sd:+.3f}, true {true * sd:+.3f} log units per usual spread")
own = r[:, [0, 1, 3, 2, 4, 5]]
print("the listener's own buzzes: a longer pause?")
flip = own.copy()
flip[:, 5] *= -1
for label, q in (("all, two-sided", flip), *((f"without {k}", flip[r[:, 0] != i]) for i, k in enumerate(near))):
    b, p, _ = d.score(q, rng)
    print(f"  {label:20s} pause {np.exp(-b * d.parts(q)[0].std()) - 1:+.0%} per usual spread, {'p ' + format(min(1, 2 * p), '.3f') if label[0] == 'a' else 'one-sided p ' + format(p, '.3f')}")

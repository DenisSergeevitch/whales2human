"""Which of two tagged whales made the clicks that both tags list?

click_maker.py clall.txt --develop   what the cue says on the seven close pairs, where nothing can check it
click_maker.py clall.txt --plan      power on sw19_241a/b, without looking at what the cue says there
click_maker.py clall.txt             the cue on sw19_241a/b against the order of arrival

Prints no click times: the source is link only.

Rules: plan.md
"""
import hashlib
import sys
from collections import defaultdict

import numpy as np

SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
# Seconds to add to the second tag's time. From #429 and #1229. For 241, depth tables and tag-on log (#505).
CLOSE = [("sw14_119a", "sw14_119b", 1870.17), ("sw15_061b", "sw15_061c", 3833.84), ("sw15_078c", "sw15_078d", 586.55),
         ("sw15_090a", "sw15_090b", 1449.72), ("sw15_091a", "sw15_091b", 2011.47), ("sw18_140a", "sw18_140b", 2093.46),
         ("sw21_215a", "sw21_215b", 13570.05)]
TEST = ("sw19_241a", "sw19_241b", 4230.0)
KEEPS, BREAKS = .1, .2   # change of pace, in log units


def read(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA256, "a different clall.txt"
    want, rows = {t for p in [*CLOSE, TEST] for t in p[:2]}, defaultdict(dict)
    with open(path) as f:
        next(f)
        for line in f:
            _, t, tag, z = line.split()
            if (tag := tag[1:-1]) in want:
                rows[tag].setdefault(float(t), float(z))
    return {k: np.array(sorted(v.items())).T for k, v in rows.items()}


def bouts(ta, tb):
    """Stretches of clicks on both lists: runs of four gaps equal to 2 ms, chained over 60 s and 20 ms of delay.

    Each is an array of (time on a, delay of b)."""
    ga, gb = np.diff(ta), np.diff(tb)
    low, high = np.searchsorted(tb, ta - 3), np.searchsorted(tb, ta + 3)
    runs = []
    for i in range(len(ga) - 3):
        j = np.arange(low[i], min(high[i], len(gb) - 3))
        if len(j) and ga[i:i + 4].min() > .2:
            same = np.all([np.abs(ga[i + q] - gb[j + q]) < .002 for q in range(4)], 0)
            runs += [(ta[i + q], tb[k + q] - ta[i + q]) for k in j[same] for q in range(5)]
    out = []
    for t, d in sorted(set(runs)):
        for b in reversed(out):
            if t - b[-1][0] <= 60 and abs(d - b[-1][1]) < .02:
                b.append((t, d))
                break
        else:
            out.append([(t, d)])
    return [np.array(b) for b in out if len(b) >= 12]


def breaks(t, first, last):
    """How far the gap just outside a shared stretch departs from the pace just inside it, at its start and its end."""
    i, j = np.argmin(np.abs(t - first)), np.argmin(np.abs(t - last))
    out = [np.nan, np.nan]
    if i >= 1 and i + 3 < len(t):
        out[0] = abs(np.log((t[i] - t[i - 1]) / np.median(np.diff(t[i:i + 4]))))
    if j >= 3 and j + 1 < len(t):
        out[1] = abs(np.log((t[j + 1] - t[j]) / np.median(np.diff(t[j - 3:j + 1]))))
    return out


def maker(ta, tb, bout):
    """The whale whose list keeps the pace where the other list breaks off. None if no edge tells, or the edges disagree."""
    (t0, d0), (t1, d1) = bout[0], bout[-1]
    votes = set()
    for a, b in zip(breaks(ta, t0, t1), breaks(tb, t0 + d0, t1 + d1)):
        if a < KEEPS and b > BREAKS:
            votes.add("a")
        if b < KEEPS and a > BREAKS:
            votes.add("b")
    return votes.pop() if len(votes) == 1 else None


def stretches(clicks, a, b, offset):
    ta, tb = clicks[a][0], clicks[b][0] + offset
    found = bouts(ta, tb)
    return [maker(ta, tb, x) for x in found], np.array([np.median(x, 0) for x in found])


def signs(when, delay):
    """+1 where b hears the click after a does, for every clock allowed. One row per clock."""
    clocks = [(o, p) for o in np.arange(-1, 1.001, .02) for p in np.arange(-50, 51, 5) * 1e-6]
    middle = (when.min() + when.max()) / 2
    return np.array([np.sign(delay - o - p * (when - middle)) for o, p in clocks])


def score(label, when, order, rng, n=9999):
    """Best share of stretches where the named maker heard the click first, over all clocks, and its p.

    Null: the names are swapped at random, together within a block of stretches less than ten minutes apart."""
    block = np.r_[0, np.cumsum(np.diff(when) > 600)]
    best = (order @ label == (order @ label).max()).nonzero()[0]
    got = (order @ label).max()
    flip = rng.choice([-1, 1], (n, block[-1] + 1))[:, block]
    null = (order @ (flip * label).T).max(0)
    return (got / len(label) + 1) / 2, (1 + (null >= got - 1e-9).sum()) / (n + 1), block[-1] + 1, best


def verdict(share, p):
    return "the cue names the maker" if p <= .05 and share >= .8 else "not shown"


def develop(clicks):
    for a, b, offset in CLOSE:
        names, _ = stretches(clicks, a, b, offset)
        print(f"  {a} {b[-1]}: {len(names)} shared stretches, maker " + ", ".join(
            {"a": a[-1], "b": b[-1], None: "not told"}[x] for x in names))


def usable(clicks):
    names, x = stretches(clicks, *TEST)
    told = np.array([n is not None for n in names])
    return np.array([{"a": 1, "b": -1, None: 0}[n] for n in names]), told, x[:, 0], x[:, 1]


def plan(clicks, rng):
    """Uses the delays and how many stretches the cue decides, not what it says."""
    _, told, when, delay = usable(clicks)
    when, delay = when[told], delay[told]
    order = signs(when, delay)
    print(f"  {told.sum()} of {len(told)} stretches decided")
    for right in (.5, .8, .9, 1):
        hits = []
        for _ in range(200):
            truth = order[rng.integers(len(order))]
            label = np.where(rng.random(len(when)) < right, truth, -truth)
            label[label == 0] = 1
            hits.append(verdict(*score(label, when, order, rng, 499)[:2]) != "not shown")
        print(f"  cue right {right:.0%} of the time: passes in {np.mean(hits):.0%} of 200 made-up pairs")


def result(clicks, rng):
    label, told, when, delay = usable(clicks)
    label, when, delay = label[told], when[told], delay[told]
    order = signs(when, delay)
    share, p, blocks, best = score(label, when, order, rng)
    print(f"  {told.sum()} of {len(told)} stretches decided, in {blocks} blocks. Named a {(label > 0).sum()}, b {(label < 0).sum()}")
    print(f"  best clock: the named maker heard it first in {share:.1%}, p {p:.4f}  -> {verdict(share, p)}")
    print(f"  clock from the depth tables, no drift: {np.mean(np.sign(delay) == label):.1%}")


if __name__ == "__main__":
    data, rng = read(sys.argv[1]), np.random.default_rng(20261222)
    {"--develop": develop, "--plan": lambda c: plan(c, rng)}.get(sys.argv[2] if sys.argv[2:] else "", lambda c: result(c, rng))(data)

"""Is a coda from another whale "twice as fast", or are two rhythms overlaid? See turn-speed-plan.md.

  python -I turn_speed.py sperm-whale-dialogues.csv --control quick    planted replies, real score not shown
                                            (chorus, quick or normal; can run side by side)
  python -I turn_speed.py sperm-whale-dialogues.csv --score
"""
import csv
import itertools
import re
import sys

import numpy as np

CAP, SEED = 30.0, 20261222


class Table:
    """Codas ordered by voice within bout, with bout, voice, day, onset and duration."""

    def __init__(self, rows):
        rows = sorted(rows, key=lambda r: (r[0], r[2]))
        rec = np.array([r[0] for r in rows])
        t = np.array([r[2] for r in rows])
        bout = np.r_[0, np.cumsum((rec[1:] != rec[:-1]) | (np.diff(t) > CAP))]
        voice = np.array([r[1] for r in rows])
        order = np.lexsort((t, voice, bout))
        self.bout, self.voice, self.t = bout[order], voice[order], t[order]
        self.dur = np.array([r[3] for r in rows])[order]
        self.days, self.day = np.unique([re.match(r"sw(\d+)", r)[1] for r in rec[order]], return_inverse=True)
        self.first = np.r_[True, (self.bout[1:] != self.bout[:-1]) | (self.voice[1:] != self.voice[:-1])]
        self.group = np.cumsum(self.first) - 1
        self.starts = np.flatnonzero(self.first)
        self.gap = np.where(self.first, 0, np.diff(self.t, prepend=0))
        many = {b for b in set(self.bout) if len(set(self.voice[self.bout == b])) > 1}
        self.many = np.array([b in many for b in self.bout])
        self.low = np.array([self.t[self.bout == b].min() for b in range(bout[-1] + 1)])
        self.high = np.array([self.t[self.bout == b].max() for b in range(bout[-1] + 1)])


def shuffle(x, rng):
    order = np.lexsort((rng.random(len(x.t)), ~x.first, x.group))  # first coda of a voice stays first
    total = np.cumsum(x.gap[order])
    return x.t[x.starts][x.group] + total - total[x.starts][x.group]


def rotate(x, rng):
    low, width = x.low[x.bout], (x.high - x.low + 4.0)[x.bout]
    return low + (x.t - low + (rng.random(len(x.starts))[x.group]) * width) % width


def slide(x, rng):
    return x.t + rng.uniform(-10, 10, len(x.starts))[x.group]


def gaps(x, t, clear=False, keep=None):
    order = np.lexsort((t, x.bout))
    a, b = order[:-1], order[1:]
    d = t[b] - t[a]
    ok = (x.bout[a] == x.bout[b]) & (d > 0) & (d <= CAP)
    if clear:
        ok &= d > x.dur[a]
    if keep is not None:
        ok &= keep[a]
    return d[ok], (x.voice[a] == x.voice[b])[ok], x.day[a][ok]


def ratio(d, same, day, size):
    """L for the whole table and for each day."""
    with np.errstate(invalid="ignore", divide="ignore"):
        s = np.bincount(day, d * same, size) / np.bincount(day, same, size)
        o = np.bincount(day, d * ~same, size) / np.bincount(day, ~same, size)
        return np.r_[np.log(d[same].mean() / d[~same].mean()), np.log(s / o)]


def flip(e):
    signs = np.array(list(itertools.product((1, -1), repeat=len(e))))
    m = signs @ e
    return float((m >= e.sum() - 1e-9).mean()), float((m <= e.sum() + 1e-9).mean())


def test(x, t, rng, n, null=shuffle, **kw):
    size = len(x.days)
    d, same, day = gaps(x, t, **kw)
    real = ratio(d, same, day, size)
    y = x
    if t is not x.t:  # planted table: rebuild the intervals
        y = Table.__new__(Table)
        y.__dict__.update(x.__dict__)
        y.t = t
        y.gap = np.where(x.first, 0, np.diff(t, prepend=0))
    sims = np.array([ratio(*gaps(y, null(y, rng), **kw), size) for _ in range(n)])
    counted = (np.bincount(day, ~same, size) >= 20) & (np.bincount(day, same, size) >= 5)
    counted &= np.isfinite(sims[:, 1:]).all(0)
    e = real[1:] - sims[:, 1:].mean(0)
    up = (1 + (sims[:, 0] >= real[0]).sum()) / (n + 1)
    down = (1 + (sims[:, 0] <= real[0]).sum()) / (n + 1)
    fu, fd = flip(e[counted])
    return dict(real=real[0], null=sims[:, 0].mean(), range=np.quantile(sims[:, 0], [.025, .975]), up=up, down=down, days=x.days[counted],
                excess=e[counted], mean=e[counted].mean(), flip_up=fu, flip_down=fd,
                n=(int(same.sum()), int((~same).sum())), means=(d[same].mean(), d[~same].mean()))


def verdict(r):
    if r["up"] <= .025 and r["mean"] > 0 and r["flip_up"] <= .025:
        return "answers"
    if r["down"] <= .025 and r["mean"] < 0 and r["flip_down"] <= .025:
        return "holding back"
    return "rhythm is enough" if r["null"] >= .9 * r["real"] else "unresolved"


KINDS = {"chorus": (0, .1, .5), "quick": (1, 0, .5), "normal": (1, .5, 1.5)}  # after end (1) or start (0), seconds


def plant(x, t, share, rng, kind):
    """Move a share of codas to shortly after another voice's last coda, keeping each voice in order."""
    after_end, low, high = KINDS[kind]
    t = t.copy()
    source = t.copy()
    for b in np.unique(x.bout[x.many]):
        idx = np.flatnonzero(x.bout == b)
        for i in idx:
            if x.first[i] or rng.random() >= share:
                continue
            other = idx[(x.voice[idx] != x.voice[i]) & (source[idx] < source[i])]
            if len(other):
                j = other[np.argmax(source[other])]
                new = source[j] + after_end * x.dur[j] + rng.uniform(low, high)
                last = i + 1 == len(t) or x.first[i + 1]
                if new > t[i - 1] + x.dur[i - 1] and (last or new < source[i + 1]):
                    t[i] = new
    return t


def main():
    with open(sys.argv[1], newline="") as f:
        rows = [(r["REC"], r["Whale"], float(r["TsTo"]), float(r["Duration"])) for r in csv.DictReader(f)]
    x, rng = Table(rows), np.random.default_rng(SEED)
    if "--control" in sys.argv:
        kind = sys.argv[-1]
        for share in (0, .1, .3):
            seen, shift = [], []
            for _ in range(40):
                t = shuffle(x, rng)
                r = test(x, plant(x, t, share, rng, kind), rng, 200)
                seen.append(verdict(r))
                before = ratio(*gaps(x, t), len(x.days))[0]
                shift.append(np.exp(r["real"] - before) - 1)  # change of the ratio made by planting
            print(f"{kind} replies, {share:.0%} of codas:", {v: seen.count(v) for v in sorted(set(seen))},
                  f"ratio changed by {np.mean(shift):+.1%}", flush=True)
    if "--score" not in sys.argv:
        return

    def show(name, r):
        print(f"{name}\n  same {r['means'][0]:.2f} s (n={r['n'][0]}), other {r['means'][1]:.2f} s (n={r['n'][1]}), ratio {np.exp(r['real']):.3f}"
              f"\n  without replies {np.exp(r['null']):.3f} (95% of shuffles {np.exp(r['range'][0]):.3f} to {np.exp(r['range'][1]):.3f}),"
              f" share of ln ratio {r['null'] / r['real']:.1%}, p larger {r['up']:.4f}, p smaller {r['down']:.4f}"
              f"\n  {len(r['days'])} days, equal-day excess {r['mean']:+.3f}, flip p larger {r['flip_up']:.4f}, smaller {r['flip_down']:.4f}"
              f"  -> {verdict(r)}", flush=True)
        return r

    r = show("MAIN", test(x, x.t, rng, 2000))
    print("  " + ", ".join(f"{d} {e:+.2f}" for d, e in zip(r["days"], r["excess"])))
    for name, null in (("rotated voices", rotate), ("voices moved up to 10 s", slide)):
        show(name, test(x, x.t, rng, 1000, null))
    show("later coda starts after the earlier ended", test(x, x.t, rng, 1000, clear=True))
    show("bouts with two or more voices", test(x, x.t, rng, 1000, keep=x.many))
    y = Table([q for q in rows if not q[0].startswith("sw091b")])
    show("without 091b", test(y, y.t, rng, 1000))
    for day in r["days"]:
        y = Table([q for q in rows if not q[0].startswith("sw" + day)])
        s = test(y, y.t, rng, 500)
        print(f"  without {day}: ratio {np.exp(s['real']):.3f} vs {np.exp(s['null']):.3f}, days {s['mean']:+.3f} -> {verdict(s)}", flush=True)


if __name__ == "__main__":
    main()

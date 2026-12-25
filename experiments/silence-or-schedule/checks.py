"""Checks chosen after the score of silence_or_schedule.py. They decide nothing.

checks.py D
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import silence_or_schedule as s  # noqa: E402

cs = s.cs
BANDS = {"began 3-15 min later": (180, 900), "began 0-3 min later": (0, 180),
         "began 0-3 min earlier": (-179.999, 0), "began 3-15 min earlier": (-899.999, -179.999)}


def surfaced(folder, clicks):
    """Runs of clicks during which the whale came within 20 m of the surface at least 5 min from either end."""
    print("complete runs of clicks with a visit above 20 m in the middle, so more than one dive")
    out = {}
    for date in [*s.REUSED, *s.NORWAY]:
        for g in (cs.DEPTH | cs.SHARED_CLICKS | s.NORWAY)[date]:
            for tag in g:
                w, (t, z) = cs.Whale(*clicks[tag]), clicks[tag]
                bad = [a for a, b in zip(w.start[w.whole], w.end[w.whole])
                       if (z[(t > a + 300) & (t < b - 300)] < 20).any()]
                long = [(e - a) / 60 for a, e in zip(w.start[w.whole], w.end[w.whole]) if a in bad]
                out[tag] = bad
                if bad:
                    print(f"  {tag}: {len(bad)} of {w.whole.sum()}, minutes", " ".join(f"{x:.0f}" for x in long))
    return out


def shared_starts(clicks):
    """Dives that begin within 60 s of a click both tags list, so the start may be the other whale's. After #1284.

    The scorer, like T-1229, checks only the end of a dive for this."""
    print("complete dives that begin beside a shared click")
    out = {}
    for date in [*s.REUSED, *s.NORWAY]:
        for g in (cs.DEPTH | cs.SHARED_CLICKS | s.NORWAY)[date]:
            whale = {t: cs.Whale(*clicks[t]) for t in g}
            for a in g:
                w, hit = whale[a], np.zeros(len(whale[a].start), bool)
                for b in g:
                    if b != a:
                        hit |= cs.beside(w.start, cs.shared(w.t + g[a], whale[b].t + g[b]) - g[a])
                out[a] = [*out.get(a, []), *w.start[w.whole & hit]]
    print("  " + ", ".join(f"{t} {len(set(v))}" for t, v in out.items() if v))
    return out


def without_merged(date, bad):
    """The same date with the runs in bad removed as listener's dives, as companion's dives and from the comparison."""
    for tag in list(date.start):
        keep = ~np.isin(date.start[tag], bad[tag])
        number = np.cumsum(keep) - 1
        merged = {round(x, 3) for t in date.start for x in date.length[t][np.isin(date.start[t], bad[t])] if t != tag}
        date.link[tag] = [(number[d], lag, age) for d, lag, age in date.link[tag]
                          if keep[d] and round(age + lag, 3) not in merged]
        date.clean = getattr(date, "clean", {}) | {tag: keep}
    for tag, keep in date.clean.items():
        date.start[tag], date.length[tag] = date.start[tag][keep], date.length[tag][keep]
    date.tags = [t for t in date.start if len(date.start[t]) > 1]
    return date


def after(dates, rng, n=9999):
    """Ends in the 10 min after the stop for every gap between the starts, and the best gap against the best by chance."""
    def tally(lengths=None):
        return np.array([sum(d.tally(x, near=a, far=b) for d, x in zip(dates, lengths or [None] * len(dates)))
                         for a, b in BANDS.values()])
    true, null = tally(), np.array([tally([d.dealt(rng) for d in dates]) for _ in range(n)])
    gain, chance = true[:, 1] - true[:, 3], null[:, :, 1] - null[:, :, 3]
    for name, row, x, c in zip(BANDS, true, gain, chance.T):
        print(f"    {name:24s} {row[1]:3.0f} vs {row[3]:5.2f}  p {(1 + (c >= x - 1e-9).sum()) / (1 + n):.3f}")
    print(f"    {'every listener together':24s} {true[:, 1].sum():3.0f} vs {true[:, 3].sum():5.2f}  "
          f"p {(1 + (chance.sum(1) >= gain.sum() - 1e-9).sum()) / (1 + n):.3f}")
    z, z0 = gain / chance.std(0), chance / chance.std(0)
    print(f"    best of the four gaps, against the best by chance: p {(1 + (z0.max(1) >= z.max() - 1e-9).sum()) / (1 + n):.3f}")


def aims(days, observed, rng, n=2000):
    """How often shuffled dives aimed at a point near the companion's stop give as few ends before and as many after."""
    print("  a schedule that aims at the companion's stop plus some minutes, give or take 5: extra ends before and after,")
    print("  and worlds with no more before and no fewer after than observed")
    for name, share, shift in [("nothing", 0, 0)] + [("aim", q, m) for q in (.4, .7) for m in (0, 3, 5)]:
        rows = []
        for _ in range(n):
            t = np.zeros(4)
            for d in days:
                x = d.dealt(rng)
                for tag in d.tags:
                    for k, lag, age in d.link[tag]:
                        if s.NEAR <= lag < s.FAR and rng.random() < share:
                            aim = age + 60 * shift + rng.normal(0, 300)
                            if x[tag][k] > aim > 300:
                                x[tag][k] = aim
                t += d.tally(x)
            rows.append(s.excess(t))
        b, a = np.array(rows)[:, 0], np.array(rows)[:, 1]
        print(f"    {name:8s} {share:.1f} {shift:+d} min  {b.mean():+5.1f} {a.mean():+5.1f}   "
              f"{((b <= observed[0]) & (a >= observed[1])).mean():.1%}")


def main():
    folder, rng = Path(sys.argv[1]), np.random.default_rng(3)
    clicks = cs.read(folder / "clall.txt")
    bad = surfaced(folder, clicks)
    dates = s.load(folder)
    near = [*s.REUSED, "sw19_241"]
    for name, days in (("reused dates", s.REUSED), ("nine near dates", near)):
        print(f"{name}: does the excess after the stop belong to listeners in general?")
        after([dates[d] for d in days], rng)
    print("reused dates: could a schedule look like this?")
    aims([dates[d] for d in s.REUSED], s.excess(sum(dates[d].tally() for d in s.REUSED)), rng)
    print("merged runs removed")
    dates = {k: without_merged(v, bad) for k, v in dates.items()}
    for name, days in s.SETS.items():
        s.tell(name, [dates[d] for d in days], rng, 4999)
    print("  nine near dates, every gap")
    after([dates[d] for d in near], rng, 4999)
    begin = shared_starts(clicks)
    dates = {k: without_merged(v, begin) for k, v in s.load(folder).items()}
    print("those dives removed. Later starts left:",
          ", ".join(f"{d} {sum(s.NEAR <= x[1] < s.FAR for t in v.tags for x in v.link[t])}" for d, v in dates.items()))
    for name, days in s.SETS.items():
        s.tell(name, [dates[d] for d in days], rng, 4999)
    for name, days in (("reused dates", s.REUSED), ("nine near dates", near)):
        print(f"  {name}, every gap")
        after([dates[d] for d in days], rng, 4999)


if __name__ == "__main__":
    main()

"""Does a whale stay down longer when the companion it can hear is feeding a lot?

stay_for_food.py D --plan   who qualifies and power in shuffled worlds; the true pairing of cue and stay is never scored
stay_for_food.py D          the same counts, then the score and its checks

D holds clall.txt (S429C), Manuscript_mtab_etab.Rd (S148M) and Supplementary_data.Rdata (S160W).
Hunts follow ../companion-stop (T-1229), baseline minutes ../silence-or-schedule (T-1328). Rules: plan.md
"""
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE / "companion-stop"), str(HERE / "silence-or-schedule")]
import companion_stop as cs  # noqa: E402
import silence_or_schedule as ss  # noqa: E402

# Seconds to add to each tag's clock. sw03_253 from T-1284, the others from T-1229 and T-1328.
NEAR = {"sw03_253": {"sw03_253a": 0, "sw03_253b": 582.55, "sw03_253c": 2363.91},
        "sw18_140": cs.SHARED_CLICKS["sw18_140"][0], "sw19_241": ss.NORWAY["sw19_241"][0],
        "sw21_215": cs.SHARED_CLICKS["sw21_215"][0]}
FAR = {"sw17_186": ss.NORWAY["sw17_186"][0]}
AGE, LEAST, LONGEST, TRAVEL, BIN = 1200, 600, 4200, 5, 300


def buzzes(t):
    """Start and end of runs of ten gaps under 0.1 s, joined when less than 1 s apart (as in #1387)."""
    edge = np.diff(np.r_[0, np.diff(t) < .1, 0].astype(int))
    a, b = np.flatnonzero(edge == 1), np.flatnonzero(edge == -1)
    a, b = a[b - a >= 10], b[b - a >= 10]
    if len(a) == 0:
        return np.zeros((0, 2))
    new = np.r_[True, t[a[1:]] - t[b[:-1]] > 1]
    return np.c_[t[a[new]], t[b[np.r_[new[1:], True]]]]


def pauses(whale):
    """Gaps of 5 to 60 s in the usual clicks, a rough stand-in where a list holds no buzzes."""
    gap = np.diff(whale.t)
    k = np.flatnonzero((gap >= 5) & (gap <= 60))
    return np.c_[whale.t[k], whale.t[k + 1]]


class Tag:
    def __init__(self, tag, t, z, mark, twice, ok):
        w = cs.Whale(t, z)
        self.tag, self.start, self.end, self.hunt = tag, w.start, w.end, w.hunt
        self.event = pauses(w) if mark == "pause" else buzzes(t)
        length = w.end - w.start
        self.length = length
        self.whole = w.whole & (length <= LONGEST) & ~cs.beside(w.end, twice)
        self.doubtful = cs.beside(w.start, twice)
        if ok is not None:                      # Norway: only hunts wholly in baseline minutes
            m, base = ok
            self.whole &= [base[(m > s - 60) & (m < e)].all() and ((m > s - 60) & (m < e)).any()
                           for s, e in zip(w.start, w.end)]
        # buzzes and seconds by hunt and by five-minute step of the hunt, to know what is usual at each phase
        steps = int(np.ceil(length.max() / BIN))
        edges = w.start[:, None] + BIN * np.arange(steps + 1)
        self.steps = steps
        self.time = np.clip(np.minimum(edges[:, 1:], w.end[:, None]) - edges[:, :-1], 0, None) * w.hunt[:, None]
        self.count = np.array([np.histogram(self.event[:, 0], e)[0] for e in edges]) * (self.time > 0)

    def news(self, low, high):
        """Extra events per ten minutes of this whale's hunting between two times, over its other hunts at the same phase.

        Only events that ended by `high` count. NaN if it hunted for less than LEAST seconds."""
        seconds = extra = 0.
        for k in np.flatnonzero(self.hunt & (self.start < high) & (self.end > low)):
            a, b = max(low, self.start[k]), min(high, self.end[k])
            others = np.arange(len(self.start)) != k
            usual = self.count[others].sum(0) / np.maximum(self.time[others].sum(0), 1)
            whole = self.count[others].sum() / max(self.time[others].sum(), 1)
            usual = np.where(self.time[others].sum(0) >= BIN, usual, whole)
            edge = self.start[k] + BIN * np.arange(self.steps + 1)
            stay = np.clip(np.minimum(edge[1:], b) - np.maximum(edge[:-1], a), 0, None)
            extra += ((self.event[:, 0] >= a) & (self.event[:, 1] <= b)).sum() - (stay * usual).sum()
            seconds += b - a
        return extra / seconds * 600 if seconds >= LEAST else np.nan


def load(clicks, dates, minutes, mark="buzz"):
    out = {}
    for date, offset in dates.items():
        usual = {k: cs.Whale(*clicks[k]).t for k in offset}
        out[date] = {}
        for k in offset:
            twice = np.concatenate([cs.shared(usual[k] + offset[k], usual[j] + offset[j]) - offset[k]
                                    for j in offset if j != k])
            out[date][k] = Tag(k, *clicks[k], mark, twice, minutes.get(k)), offset[k]
    return out


def cases(group, age=AGE, future=False, sure=False):
    """One row per hunt of a listener still going at `age`: listener number, news from companions, own news, minutes left."""
    rows = []
    for n, (b, ob) in enumerate(group.values()):
        for k in np.flatnonzero(b.whole & (b.length > age) & ~(b.doubtful & sure)):
            low, high = b.start[k], b.start[k] + age
            if future:
                low, high = high, high + age
            heard = [a.news(low + ob - oa, high + ob - oa - TRAVEL) for a, oa in group.values() if a is not b]
            heard = [x for x in heard if np.isfinite(x)]
            if heard:
                rows.append((n, np.mean(heard), b.news(b.start[k], b.start[k] + age), (b.length[k] - age) / 60))
    rows = np.array(rows).reshape(-1, 4)
    keep = [(rows[:, 0] == n).sum() >= 3 for n in rows[:, 0]]
    return rows[np.array(keep, bool)]


def stack(groups, **how):
    """Cases of several dates with one number per listener."""
    out = []
    for i, g in enumerate(groups.values()):
        r = cases(g, **how)
        out.append(np.c_[np.full(len(r), i), r[:, 0] + 10 * i, r[:, 1:]])
    return np.concatenate(out)


def centred(x, who):
    x = np.array(x, float)
    for n in np.unique(who):
        x[..., who == n] -= x[..., who == n].mean(-1, keepdims=True)
    return x


def slope(news, own, left):
    """Minutes of further stay per extra companion event in ten minutes, given the listener's own news. Rows are worlds."""
    a, b, c = (news * news).sum(-1), (own * own).sum(-1), (news * own).sum(-1)
    return ((news * left).sum(-1) * b - (own * left).sum(-1) * c) / (a * b - c * c)


def deal(who, n, rng):
    """Orders that shuffle hunts within each listener."""
    order = np.tile(np.arange(len(who)), (n, 1))
    for w in np.unique(who):
        k = np.flatnonzero(who == w)
        order[:, k] = k[np.argsort(rng.random((n, len(k))), 1)]
    return order


def score(rows, rng, n=9999, rank=False):
    """Slope, one-sided p for longer stays, and the middle 90% of slopes by chance."""
    who, news, own, left = rows[:, 1], *(centred(x, rows[:, 1]) for x in rows[:, 2:].T)
    if rank:
        news, own, left = (centred(ranked(x, who), who) for x in rows[:, 2:].T)
    got, order = slope(news, own, left), deal(who, n, rng)
    null = slope(news, own[order], left[order])
    return got, (1 + (null >= got - 1e-12).sum()) / (n + 1), np.percentile(null, [5, 95])


def ranked(x, who):
    out = np.zeros(len(x))
    for n in np.unique(who):
        k = who == n
        out[k] = (np.argsort(np.argsort(x[k])) + .5) / k.sum()
    return out


def tell(name, rows, rng, **how):
    if len(rows) < 5:
        return print(f"  {name:44s} {len(rows):3d} hunts, too few")
    got, p, (low, high) = score(rows, rng, **how)
    print(f"  {name:44s} {len(rows):3d} hunts {got:+7.2f}  chance {low:+.2f} to {high:+.2f}  p {p:.4f}")
    return got, p


def power(rows, rng, worlds=400, n=499):
    """Hunts shuffled within each listener, then a stay lengthened by `per` minutes for each extra buzz in ten minutes."""
    who, sd = rows[:, 1], centred(rows[:, 2], rows[:, 1]).std()
    print(f"  spread of the news: {sd:.2f} extra buzzes per ten minutes; of the minutes left: {centred(rows[:, 4], who).std():.2f}")
    for minutes in (0, 1, 1.5, 2, 3, 4):
        hit = 0
        for order in deal(who, worlds, rng):
            world = rows.copy()
            world[:, 3:] = rows[order, 3:]
            world[:, 4] += minutes / sd * rows[:, 2]
            hit += score(world, rng, n)[1] <= .05
        print(f"  {minutes:3.1f} min longer per spread of news ({minutes / sd:.2f} per buzz): found in {hit / worlds:.0%}")


def main():
    folder, plan, rng = Path(sys.argv[1]), sys.argv[2:] == ["--plan"], np.random.default_rng(20261222)
    clicks, minutes = cs.read(folder / "clall.txt"), ss.baseline(folder)
    near, far = load(clicks, NEAR, minutes), load(clicks, FAR, minutes)
    # The other near dates of T-1229 with one clock per tag, by pauses instead of buzzes.
    other = {d: g[0] for d, g in (cs.DEPTH | cs.SHARED_CLICKS | cs.NOMINAL).items() if d not in NEAR and d != "sw15_078"}
    other["sw15_078"] = cs.SHARED_CLICKS["sw15_078"][0] | {}
    paused = load(clicks, other, {}, "pause")
    quiet = cs.QUIET["sw02_254"]
    for t, o in paused["sw02_254"].values():
        t.whole &= t.start >= quiet - o
    t, _ = paused["sw15_078"]["sw15_078c"]      # its clock jumps at 16,346 s
    t.whole &= t.end <= 16316
    t.hunt = t.hunt & (t.end <= 16316)
    main_rows = stack(near)
    print("hunts that count")
    for i, (date, g) in enumerate(near.items()):
        r = main_rows[main_rows[:, 0] == i]
        print(f"  {date}: {sum(a.whole.sum() for a, _ in g.values())} whole hunts, {len(r)} cases of {len(np.unique(r[:, 1]))} listeners,"
              f" {len(stack({date: g}, sure=True))} with a sure start, {len(stack({date: g}, future=True))} for the unheard check")
    print(f"  far pair {len(stack(far))} cases; pauses on {len(other)} other dates {len(stack(paused))} cases")
    if plan:
        print("power, near dates")
        power(main_rows, rng)
        print("power, pauses on the other dates (per pause)")
        power(stack(paused), rng)
        return
    print("minutes stayed after minute 20, per extra companion buzz in ten minutes")
    got, p = tell("near dates (decides)", main_rows, rng)
    for i, date in enumerate(near):
        tell(date, main_rows[main_rows[:, 0] == i], rng)
    left = [tell("without " + date, main_rows[main_rows[:, 0] != i], rng)[0] for i, date in enumerate(near)]
    later, _ = tell("companion's next 20 min, not yet heard", stack(near, future=True), rng)
    swap = main_rows[:, [0, 1, 3, 2, 4]]
    tell("the listener's own buzzes instead", swap, rng)
    tell("far pair, 40 to 54 km", stack(far), rng)
    tell("pauses, the other dates", stack(paused), rng)
    tell("ranks", main_rows, rng, rank=True)
    tell("sure starts only", stack(near, sure=True), rng)
    for m in (15, 25, 30):
        tell(f"decision at minute {m}", stack(near, age=60 * m), rng)
    ok = p <= .05, min(left) > 0, got > later
    print("rule: p at most .05", bool(ok[0]), "| above zero without any one date", bool(ok[1]), "| above the unheard buzzes", bool(ok[2]))
    print("verdict:", "supported on reused recordings" if all(ok) else "inconclusive" if ok[0] else "not supported")


if __name__ == "__main__":
    main()

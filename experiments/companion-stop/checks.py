"""Checks chosen after the score of companion_stop.py. They decide nothing.

checks.py clall.txt [dealt | own | lead | power | moved | events | settings | twice]   without a part, all of them
"""
import contextlib
import io
import sys
from itertools import combinations, permutations
from pathlib import Path
from types import SimpleNamespace

import numpy as np
from scipy.spatial import cKDTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import companion_stop as cs  # noqa: E402

MEASURED = [d for d in cs.DEPTH | cs.SHARED_CLICKS if d != "sw15_090"]
SETS = {"measured clocks": MEASURED, "dates D3 did not score": cs.OUTSIDE, "both sets": MEASURED + list(cs.NOMINAL)}
TRUE = {n: np.zeros((1, n)) for n in (2, 3)}
APART = {"all": {}, "dives begun 3+ min apart": {"near": 180}, "  under 3 min apart": {"far": 180},
         "  3 to 15 min apart": {"near": 180, "far": 900}, "  15+ min apart": {"near": 900}}


def build(clicks):
    with contextlib.redirect_stdout(io.StringIO()):
        pool, bias = cs.reference(clicks)
    groups = {d: [cs.Group(d, i, g, clicks) for i, g in enumerate(gs)]
              for d, gs in (cs.DEPTH | cs.SHARED_CLICKS | cs.NOMINAL).items()}
    return pool, bias, groups, {d: [g.tables(pool, bias) for g in gs] for d, gs in groups.items()}


def joined(groups, tables):
    """One date's scores with all dives of a whale that is in two groups because its clock jumps (sw15_078c).

    The jump matters between two tags. A whale's own dives can be compared across it."""
    return [[np.fmax.reduce([u[h.tags.index(tag)] for h, u in zip(groups, tables) if tag in h.tags]) for tag in g.tags]
            for g in groups]


def find(g, tables, shift, event="end", near=0, far=np.inf, ends=None):
    """Per ordered pair: listener, its dive and age column at the companion's events, their times, which are cases.

    near, far: seconds between the first clicks of the two dives."""
    for i, j in permutations(range(len(g.tags)), 2):
        w, p, end = g.whale[i], g.whale[j], (ends or g.ends)[j]
        move = (g.offset[j] - g.offset[i] + shift[:, j] - shift[:, i])[:, None]
        use = g.useful[j] & (p.seen_start | (event == "end" and near == 0 and far == np.inf))
        when = {"end": end, "start": p.start, "middle": (p.start + end) / 2}[event][use] + move
        dive = np.searchsorted(w.start, when, "right") - 1
        age = np.floor(when - w.start[dive]).astype(int)
        column = np.clip(age - cs.AGE[0], 0, len(cs.AGE) - 1)
        gap = np.abs(w.start[dive] - p.start[use] - move)
        ok = (dive >= 0) & (age == column + cs.AGE[0]) & (gap >= near) & (gap < far)
        yield i, dive, column, when, ok & ~np.isnan(tables[i][dive, column])


def same_minute(groups, tables, own, rng, n, shift=TRUE, ends=None, **how):
    """Mean over a date's cases of the dive's value minus that of the whale's other dives alive at that age, the same
    for a dive drawn at random among all of them, and the number of cases that have another dive.

    tables say what is a case, own holds the values of all dives."""
    dives = {}
    for k, (g, t) in enumerate(zip(groups, tables)):
        for i, dive, column, _, ok in find(g, t, shift[len(g.tags)], ends=ends and ends[k], **how):
            for d, c in zip(dive[ok], column[ok]):
                dives.setdefault((k, i, d), []).append(c)
    real, drawn, cases = 0, np.zeros(n), 0
    for (k, i, d), c in dives.items():
        c = [a for a in c if (~np.isnan(own[k][i][:, a])).sum() > 1]
        values = own[k][i][:, c].sum(1)
        alive = (~np.isnan(values)).sum()
        if c and alive > 1:
            gap = (alive * values - np.nansum(values)) / (alive - 1)
            real, drawn, cases = real + gap[d], drawn + rng.choice(gap[~np.isnan(gap)], n), cases + len(c)
    return (real / cases, drawn / cases, cases) if cases else None


def compare(rows):
    s, s0 = np.mean([r[0] for r in rows]), np.mean([r[1] for r in rows], 0)
    return s, s0.mean(), (1 + (s0 <= s).sum()) / (1 + len(s0))


def fitted(start, length, free, n, rng):
    """Uniform orders subject to a gap before each next fixed start.

    The longest remaining hunt picks first. Every shorter hunt can use any
    slot it could pick, so this choice leaves the same number of completions.
    """
    order = np.tile(np.arange(len(start)), (n, 1))
    room = np.diff(start)[free] - cs.SILENCE + 1e-6
    vacant = np.ones((n, len(free)), bool)
    rows = np.arange(n)
    for dive in free[np.argsort(-length[free], kind="stable")]:
        allowed = vacant & (room >= length[dive])
        if not allowed.any(axis=1).all():
            raise ValueError("no admissible slot for a hunt")
        place = np.where(allowed, rng.random(vacant.shape), -1).argmax(axis=1)
        order[rows, free[place]] = dive
        vacant[rows, place] = False
    return order


class Deals:
    """One date with each whale's complete hunting dives in another order on its true dive starts: nobody can respond.

    Length, depths and a doubtful end travel with the dive. What belongs to a moment stays. Orders are arrays with one
    row per world, naming the dive that comes at each start."""

    def __init__(self, date, groups, pool, bias):
        self.groups, self.pool, self.bias = groups, pool, bias
        self.whale, self.start, self.free, self.dives = [], {}, {}, {}
        doubt = {}
        for number, g in enumerate(groups):
            self.whale.append([])
            for w, o, tag in zip(g.whale, g.offset, g.tags):
                twice = np.concatenate([cs.shared(w.t + o, v.t + q) - o for v, q in zip(g.whale, g.offset)
                                        if v is not w and date in cs.SHARED_CLICKS] or [[]])
                quiet, when = cs.QUIET[date] - o if date in cs.QUIET else -np.inf, w.start[:, None] + cs.AGE
                length, alive = cs.going(w, w.end)
                low, high = cs.SPAN.get((date, number, tag), (0, np.inf))
                sure = doubt.setdefault(tag, np.ones(len(w.start), bool))  # one array for a tag in two groups
                sure &= ~cs.beside(w.end, twice)
                self.whale[-1].append(SimpleNamespace(
                    start=w.start, length=length, alive=alive, stops=w.stops, seen=w.seen_start, deep=w.last_depth >= 100,
                    sure=sure, blocked=cs.beside(when, twice) | (when < quiet),
                    low=low, high=high, quiet=quiet))
                self.dives[tag] = w.start, length
                self.start[tag], self.free[tag] = np.arange(len(w.start)), np.flatnonzero(w.whole & (w.end >= quiet))

    def cases(self, order, shift, near=0, far=np.inf):
        """Scores at the companions' stops, one row per world and clock shift."""
        out = []
        for g, whale, s in zip(self.groups, self.whale, shift):
            for i, j in permutations(range(len(whale)), 2):
                w, p, a = whale[i], whale[j], order[g.tags[i]]
                k = np.flatnonzero(p.stops & (p.start >= p.low) & (p.seen | (near == 0 and far == np.inf)))
                b, move = order[g.tags[j]][:, k], (g.offset[j] - g.offset[i] + s[:, j] - s[:, i])[:, None]
                end = p.start[k] + p.length[b]
                at = np.searchsorted(w.start, end + move, "right") - 1
                age = np.floor(end + move - w.start[at]).astype(int)
                c, dive = np.clip(age - cs.AGE[0], 0, len(cs.AGE) - 1), np.take_along_axis(a, np.maximum(at, 0), 1)
                past = w.alive[a[:, None], c[:, :, None]] & (np.arange(len(w.start)) < at[:, :, None])
                mean = (self.pool[c] + (past * w.length[a][:, None]).sum(2)) / (1 + past.sum(2)) + self.bias[c]
                gap = np.abs(w.start[at] - p.start[k] - move)
                ok = (p.deep[b] & p.sure[b] & (end <= p.high) & (end >= p.quiet) & (at >= 0) & (age == c + cs.AGE[0])
                      & w.alive[dive, c] & w.sure[dive] & ~w.blocked[at, c] & (w.start[at] >= w.low)
                      & (w.start[at] + w.length[dive] <= w.high) & (gap >= near) & (gap < far))
                out.append(np.where(ok, (w.length[dive] - mean) / 60, np.nan))
        return np.concatenate(out, 1)

    def true(self, order, **how):
        """Each world's mean score at the true clock, NaN with fewer than three cases."""
        n = len(next(iter(order.values())))
        return cs.mean(self.cases(order, [np.zeros((n, len(g.tags))) for g in self.groups], **how))

    def real(self):
        return {k: v[None] for k, v in self.start.items()}

    def worlds(self, n, rng, **how):
        """n orders that keep the required case count, and their means at the true clock."""
        kept, means = [], np.zeros(0)
        while len(means) < n:
            order = {k: fitted(*self.dives[k], free, n, rng) for k, free in self.free.items()}
            m = self.true(order, **how)
            kept.append({k: v[~np.isnan(m)] for k, v in order.items()})
            means = np.r_[means, m[~np.isnan(m)]]
        return {k: np.concatenate([x[k] for x in kept])[:n] for k in order}, means[:n]

    def moved(self, order, draws, rng, **how):
        """Each world's means at moved clocks. A draw with fewer than three cases is drawn again."""
        n = len(next(iter(order.values())))
        out, have = np.zeros((n, draws)), np.zeros(n, int)
        while (have < draws).any():
            world = np.repeat(np.flatnonzero(have < draws), 100)
            shift = [cs.shifts(len(g.tags), len(world), rng) for g in self.groups]
            m = cs.mean(self.cases({k: v[world] for k, v in order.items()}, shift, **how))
            world, m = world[~np.isnan(m)], m[~np.isnan(m)]
            slot = have[world] + np.arange(len(world)) - np.searchsorted(world, world)
            out[world[slot < draws], slot[slot < draws]] = m[slot < draws]
            have = np.minimum(have + np.bincount(world, minlength=n), draws)
        return out


def dealt(pool, bias, groups, tables):
    print("each whale's own dives in random order on its true dive starts, each ending at least 480 s before the next run")
    rng, deck = np.random.default_rng(12), {d: Deals(d, groups[d], pool, bias) for d in SETS["both sets"]}
    for d, x in deck.items():
        assert np.isclose(x.true(x.real())[0], cs.true_cases(groups[d], tables[d]).mean()), "the real order must give the score"
    for name, label in (("measured clocks", "all"), ("measured clocks", "dives begun 3+ min apart"),
                        ("dates D3 did not score", "all"), ("both sets", "all"), ("both sets", "dives begun 3+ min apart")):
        how = APART[label]
        rows = [(s, deck[d].worlds(9999, rng, **how)[1]) for d in SETS[name]
                if not np.isnan(s := deck[d].true(deck[d].real(), **how)[0])]
        s, other, p = compare(rows)
        print(f"  {name:23s} {label:26s} {len(rows)} dates  true {s:+.2f}  dealt {other:+.2f}  "
              f"effect {s - other:+.2f}  p {p:.3f}")

    n, draws, score, chance, apart, apart_chance = 2000, 199, {}, {}, {}, {}
    for d, x in deck.items():
        order, score[d] = x.worlds(n, rng)
        chance[d], apart[d] = x.moved(order, draws, rng), x.true(order, near=180)
        some = ~np.isnan(apart[d])
        apart_chance[d] = np.full((n, draws), np.nan)
        apart_chance[d][some] = x.moved({k: v[some] for k, v in order.items()}, draws, rng, near=180)

    def step(s, s0, dates):
        s, s0 = np.nanmean([s[d] for d in dates], 0), np.nanmean([s0[d] for d in dates], 0)
        return s - s0.mean(1), (1 + (s0 <= s[:, None]).sum(1)) / (1 + draws)

    effect, p = step(score, chance, MEASURED)
    third, p_third = step(apart, apart_chance, MEASURED)
    rule = (p <= .05) & (step(score, chance, cs.OUTSIDE)[0] < 0) & (third < 0) & (p_third <= .1) & np.all(
        [step(score, chance, [x for x in MEASURED if x != d])[0] < 0 for d in MEASURED], 0)
    here = np.mean([x.true(x.real())[0] - x.moved(x.real(), 9999, rng).mean() for x in (deck[d] for d in MEASURED)])
    print(f"  the plan's own test in {n} such worlds, measured clocks: mean effect {effect.mean():+.2f}, p at most .05 in "
          f"{np.mean(p <= .05):.1%},\n    all four steps in {rule.mean():.1%}, as strong as the real {here:+.2f} in "
          f"{np.mean(effect <= here):.1%}")


def shortest(dates, groups, tables, length, **how):
    """One uniform choice per listener dive, shared by all its eligible stops."""
    dives = {}
    for date in dates:
        for g, t, x in zip(groups[date], tables[date], length[date]):
            for i, dive, column, _, ok in find(g, t, TRUE[len(g.tags)], **how):
                for d, a in zip(dive[ok], column[ok]):
                    options = x[i][:, a]
                    if np.isfinite(options).sum() > 1:
                        dives.setdefault((date, g.tags[i], d), []).append(options)
    observed, cases, mass = 0, 0, np.array([1.])
    for (_, _, d), stops in dives.items():
        values = np.stack(stops)
        eligible = np.isfinite(values).all(axis=0)
        hits = (values == np.nanmin(values, axis=1, keepdims=True)).sum(axis=0)
        assert eligible[d], "the actual listener dive must qualify at every retained stop"
        observed += hits[d]
        cases += len(stops)
        mass = np.convolve(mass, np.bincount(hits[eligible]) / eligible.sum())
    return observed, cases, len(dives), mass @ np.arange(len(mass)), mass[observed:].sum()


def own(groups, tables):
    print("same whale, same minute: the dive with the stop against its other dives still going, if it has one")
    rng, others = np.random.default_rng(6), {d: joined(gs, tables[d]) for d, gs in groups.items()}
    length = {d: [[np.where(np.isnan(x), x, (w.end - w.start)[:, None] / 60) for w, x in zip(g.whale, t)]
                  for g, t in zip(gs, others[d])] for d, gs in groups.items()}
    for value, source in (("minutes against the forecast", others), ("minutes of dive", length)):
        print(" ", value)
        for name, dates in SETS.items():
            for label, how in APART.items():
                rows = [r for d in dates if (r := same_minute(groups[d], tables[d], source[d], rng, 9999, **how))]
                s, _, p = compare(rows)
                print(f"    {name:23s} {label:26s} {len(rows)} dates {sum(r[2] for r in rows):2d} cases  "
                      f"effect {s:+.2f}  p {p:.3f}")
    print("shortest among eligible dives still going, one draw per listener dive")
    for name, dates in SETS.items():
        for label, how in APART.items():
            hits, n, dives, expected, p = shortest(dates, groups, tables, length, **how)
            print(f"  {name:23s} {label:26s} {hits} of {n} stops on {dives} dives, expected {expected:.2f}, p {p:.5f}")
    print("listeners that end within 130 s, against the lengths of their other dives (three or more still going)")
    for name, dates in SETS.items():
        seen = expected = cases = 0
        for g, t in ((g, t) for d in dates for g, t in zip(groups[d], tables[d])):
            for i, dive, column, _, ok in find(g, t, TRUE[len(g.tags)]):
                last = np.where(g.whale[i].whole, g.whale[i].end - g.whale[i].start, 0)
                for d, a in zip(dive[ok], column[ok] + cs.AGE[0]):
                    going, soon = last > a + 10, (last > a + 10) & (last <= a + 130)
                    if going.sum() > 3:
                        cases, seen = cases + 1, seen + soon[d]
                        expected += (soon.sum() - soon[d]) / (going.sum() - 1)
        print(f"  {name:23s} {seen} of {cases}, expected {expected:.1f}")


def lead(pool, bias, groups, tables):
    print("a lead: dives begun 3 to 15 min apart, measured clocks, every date with a case")
    rng, deck, cs.LEAST = np.random.default_rng(14), {d: Deals(d, groups[d], pool, bias) for d in MEASURED}, 1
    orders, parts = {d: x.worlds(9999, rng)[0] for d, x in deck.items()}, []
    for label, how in APART.items():
        s, other, p = compare([(s, deck[d].worlds(9999, rng, **how)[1]) for d in MEASURED
                               if not np.isnan(s := deck[d].true(deck[d].real(), **how)[0])])
        n = sum(ok.sum() for d in MEASURED for g, t in zip(groups[d], tables[d])
                for *_, ok in find(g, t, TRUE[len(g.tags)], **how))
        print(f"  shuffled dives, {label.strip():25s} {n:2d} cases  effect {s - other:+.2f}  p {p:.3f}")
        if label.startswith("  "):
            m = [np.nanmean([x.true(o, **how) for x, o in zip(deck.values(), os)], 0)
                 for os in ([x.real() for x in deck.values()], orders.values())]
            parts.append((np.concatenate(m) - m[1].mean()) / m[1].std())
    cs.LEAST = 3
    best = np.min(parts, 0)
    print(f"  shuffled dives, the best of the last three splits is as strong in {np.mean(best[1:] <= best[0]):.1%} of worlds")

    def spread(name, results):
        effect, _, p = np.array(results).T
        print(f"  own other dives, {name}: effect {effect.min():+.1f} to {effect.max():+.1f}, p {p.min():.3f} to {p.max():.3f}")

    def split(near, far, n=4999):
        return {d: r for d in MEASURED
                if (r := same_minute(groups[d], tables[d], joined(groups[d], tables[d]), rng, n, near=near, far=far))}

    rows = split(180, 900, 9999)
    spread("without one date", [compare([r for k, r in rows.items() if k != d]) for d in rows])
    spread("borders of 1 to 5 and 10 to 20 min",
           [compare(list(split(60 * a, 60 * b).values())) for a in (1, 2, 3, 4, 5) for b in (10, 12, 15, 18, 20)])

    means = []
    for d in MEASURED:
        extra = []
        for g, t in zip(groups[d], tables[d]):
            for (_, _, _, _, ok), (_, j) in zip(find(g, t, TRUE[len(g.tags)], near=180, far=900),
                                                permutations(range(len(g.tags)), 2)):
                p = g.whale[j]
                length = (p.end - p.start) / 60
                extra += [length[k] - np.delete(length, k)[np.delete(p.whole, k)].mean()
                          for k in np.flatnonzero(g.useful[j] & p.seen_start)[ok[0]]]
        means += [np.mean(extra)] if extra else []
    print(f"  the companion's own dive against its other dives: {np.mean(means):+.1f} min")


def power(pool, bias, groups, tables):
    print("same whale, same minute: how often a planted effect is found on the measured clocks (moved clocks only)")
    rng = np.random.default_rng(9)
    for share in (0, .1, .2, .3):
        found = []
        for _ in range(200):
            rows = []
            for d in MEASURED:
                cases = 0
                while cases < cs.LEAST:
                    base = [cs.shifts(len(g.tags), 1, rng) for g in groups[d]]
                    hits = [list(find(g, t, b)) for g, t, b in zip(groups[d], tables[d], base)]
                    cases = sum(ok.sum() for h in hits for *_, ok in h)
                ends = [[e.copy() for e in g.ends] for g in groups[d]]
                for new, h in zip(ends, hits):
                    for i, dive, _, when, ok in h:
                        for k, w in zip(dive[ok], when[ok]):
                            if rng.random() < share:
                                new[i][k] = min(new[i][k], w + rng.uniform(15, 120))
                planted = [g.tables(pool, bias, ends=e) for g, e in zip(groups[d], ends)]
                parts = [same_minute([g], [t], [o], rng, 199, {len(g.tags): b}, [e])
                         for g, t, o, b, e in zip(groups[d], planted, joined(groups[d], planted), base, ends)]
                parts = [r for r in parts if r]
                if parts:
                    n = sum(r[2] for r in parts)
                    rows.append((sum(r[0] * r[2] for r in parts) / n, sum(r[1] * r[2] for r in parts) / n))
            found.append(compare(rows)[2] <= .05)
        print(f"  {share:.0%} of listeners follow: found in {np.mean(found):.0%}")


def enough(m, k):
    return m >= cs.LEAST


def moved(name, dates, groups, tables, keep=enough, change=lambda x: x, weigh=False, n=1999, **how):
    """As the score of companion_stop.py, with one thing changed."""
    rng, rows, size = np.random.default_rng(5), [], []
    for d in dates:
        def values(n):
            shift = [cs.shifts(len(g.tags), n, rng) if n else TRUE[len(g.tags)] for g in groups[d]]
            return change(np.concatenate([np.where(ok, t[i][dive, c], np.nan)
                                          for g, t, s in zip(groups[d], tables[d], shift)
                                          for i, dive, c, _, ok in find(g, t, s, **how)], 1))
        real, chance = values(0), np.zeros(0)
        k = (~np.isnan(real)).sum()
        if k < cs.LEAST:
            continue
        while len(chance) < n:
            v = values(n)
            m = (~np.isnan(v)).sum(1)
            fits = keep(m, k) & (m > 0)
            chance = np.r_[chance, np.nansum(v[fits], 1) / m[fits]]
        rows.append((np.nanmean(real), chance[:n]))
        size.append(k)
    if weigh:
        rows = [(s * k * len(size) / sum(size), s0 * k * len(size) / sum(size)) for (s, s0), k in zip(rows, size)]
    s, other, p = compare(rows)
    print(f"  {name:62s} {len(rows)} dates {sum(size):2d} cases  true {s:+.2f}  moved {other:+.2f}  "
          f"effect {s - other:+.2f}  p {p:.3f}")


def clocks(groups, tables):
    print("moved clocks, one thing changed")
    for name in ("measured clocks", "both sets"):
        for label, how in (("as scored", {}), ("moved clocks with one or two cases count", {"keep": lambda m, k: m > 0}),
                           ("moved clocks within one of the true number", {"keep": lambda m, k: abs(m - k) <= 1}),
                           ("every case weighs the same", {"weigh": True}),
                           ("minutes capped at 5 either way", {"change": lambda x: np.clip(x, -5, 5)}),
                           ("-1 for sooner than forecast, else 0", {"change": lambda x: np.where(x < 0, -1, 0 * x)})):
            moved(f"{name}, {label}", SETS[name], groups, tables, **how)
        known = {d: [[np.where((~np.isnan(y)).sum(0) > 1, x, np.nan) for x, y in zip(*t)]
                     for t in zip(tables[d], joined(gs, tables[d]))] for d, gs in groups.items()}
        moved(f"{name}, listeners with another dive at that minute", SETS[name], groups, known)

    rng = np.random.default_rng(5)
    real = [cs.true_cases(groups[d], tables[d]) for d in MEASURED]
    chance = np.mean([cs.null(groups[d], tables[d], 9999, rng) for d in MEASURED], 0)
    left = [np.mean([np.delete(w, k).mean() if w is v else w.mean() for w in real]) for v in real for k in range(len(v))]
    left = [(1 + (chance <= s).sum()) / 10000 for s in left]
    print(f"  measured clocks, without one case: p {min(left):.3f} to {max(left):.3f}, above .05 for "
          f"{sum(p > .05 for p in left)} of {len(left)}")

    print("score at moved clocks by how far the listener is into its dive at the stop, measured clocks")
    far, here = [], []
    for g, t in ((g, t) for d in MEASURED for g, t in zip(groups[d], tables[d])):
        for shift, out in ((cs.shifts(len(g.tags), 5000, rng), far), (TRUE[len(g.tags)], here)):
            out += [np.c_[cs.AGE[c[ok]] / 60, t[i][dive[ok], c[ok]]] for i, dive, c, _, ok in find(g, t, shift)]
    (age, value), (true_age, _) = np.concatenate(far).T, np.concatenate(here).T
    for low, high in ((5, 25), (25, 35), (35, 60)):
        a, b = (age >= low) & (age < high), (true_age >= low) & (true_age < high)
        print(f"  {low:2d} to {high} min: {value[a].mean():+.2f}, {a.mean():.0%} of cases there, "
              f"{b.mean():.0%} at the true clock")

    print("how far into its dive the listener is at the stop, in minutes (p for earlier)")
    age = {d: [[np.where(np.isnan(x), x, cs.AGE / 60) for x in t] for t in ts] for d, ts in tables.items()}
    for name in SETS:
        moved(name, SETS[name], groups, age)


def events(groups, tables):
    print("another moment of the companion's dive in place of its stop")
    for name in ("measured clocks", "both sets"):
        for event in ("start", "middle"):
            moved(f"{name}, the {event} of its dive", SETS[name], groups, tables, event=event)


def by_whale(clicks):
    """As the reference of companion_stop.py, with every whale and not every dive weighing the same."""
    dates = [k[:8] for k in clicks]
    pool = [cs.Whale(*v) for k, v in clicks.items() if dates.count(k[:8]) == 1 and not k.startswith(cs.NORWAY)]
    pool = [cs.going(w, w.end) for w in pool if w.whole.any()]
    n = np.array([alive.sum(0) for _, alive in pool])
    weight = np.where(n > 0, 1 / np.maximum(n, 1), np.nan)
    mean = np.array([(alive * length[:, None]).sum(0) for length, alive in pool]) * weight
    few = n.sum(0) < 10
    mean[:, few] = np.nan
    error = []
    for k, (length, alive) in enumerate(pool):
        others = np.nansum(np.delete(mean, k, 0), 0) / np.maximum((np.delete(n, k, 0) > 0).sum(0), 1)
        error.append((alive * (length[:, None] - cs.forecast(length, alive, others))).sum(0) * weight[k])
    whales = np.where(few, np.nan, np.maximum((n > 0).sum(0), 1))
    return np.nansum(mean, 0) / whales, np.nansum(error, 0) / whales


def settings(clicks):
    print("other settings")
    usual = {k: getattr(cs, k) for k in ("forecast", "reference", "AGE", "SILENCE", "DEPTH")}

    def weight(k):
        def forecast(length, alive, pool):
            total = alive * length[:, None]
            return (k * pool + np.cumsum(total, 0) - total) / (k + np.cumsum(alive, 0) - alive)
        return forecast

    def gulf(late):
        return {"sw02_254": [{k: v + late * (k != "sw02_254a") for k, v in cs.DEPTH["sw02_254"][0].items()}]}

    for label, change in (("the average dive counts half", {"forecast": weight(.5)}),
                          ("the average dive counts three times", {"forecast": weight(3)}),
                          ("the average dive over whales, not over dives", {"reference": by_whale}),
                          ("a silence is 5 min", {"SILENCE": 300}), ("a silence is 12 min", {"SILENCE": 720}),
                          ("listener at least 10 min into its dive", {"AGE": np.arange(600, 3601)}),
                          ("2002 clocks of b and c a minute earlier", {"DEPTH": gulf(-60)}),
                          ("2002 clocks of b and c a minute later", {"DEPTH": gulf(60)})):
        for k, v in (usual | change).items():
            setattr(cs, k, v)
        _, _, groups, tables = build(clicks)
        for name in ("measured clocks", "both sets"):
            moved(f"{name}, {label}", SETS[name], groups, tables)
    for k, v in usual.items():
        setattr(cs, k, v)


def twice(clicks):
    print("runs of four gaps between usual clicks on both tags to 2 ms: most at one delay (0.1 s), within 90 s of the clock")
    for g in (g for groups in (cs.SHARED_CLICKS | cs.DEPTH | cs.NOMINAL).values() for g in groups):
        for (a, x), (b, y) in combinations(g.items(), 2):
            x, y = cs.Whale(*clicks[a]).t + x, cs.Whale(*clicks[b]).t + y
            runs = [cKDTree(np.lib.stride_tricks.sliding_window_view(np.diff(v), 4)) for v in (x, y)]
            pairs = runs[0].query_ball_tree(runs[1], .002, p=np.inf)
            lag = np.sort(np.concatenate([x[i] - y[h] for i, h in enumerate(pairs) if h]))
            lag = lag[np.abs(lag) < 90]
            count = np.searchsorted(lag, lag + .1, "right") - np.arange(len(lag))
            print(f"  {a} and {b[-1]}: {count.max()} at {lag[count.argmax()]:+.1f} s")


def main():
    clicks, chosen = cs.read(sys.argv[1]), sys.argv[2:]
    ready = build(clicks)
    for name, f, given in (("dealt", dealt, ready), ("own", own, ready[2:]), ("lead", lead, ready), ("power", power, ready),
                           ("moved", clocks, ready[2:]), ("events", events, ready[2:]),
                           ("settings", settings, (clicks,)), ("twice", twice, (clicks,))):
        if not chosen or name in chosen:
            f(*given)


if __name__ == "__main__":
    main()

"""Does a whale still hunting at depth end its clicking sooner once a tagged companion has stopped?

companion_stop.py clall.txt --plan   counts, forecast check and planted effects, no true score
companion_stop.py clall.txt          the same, then the score and its checks

Dates, rules and thresholds: plan.md
"""
import hashlib
import sys
from collections import defaultdict
from itertools import permutations

import numpy as np

SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
AGE = np.arange(300, 3601)
SILENCE, LEAST = 480, 3


def clock(hours, minutes, seconds=0):
    return hours * 3600 + minutes * 60 + seconds


# Groups of tags on one clock: seconds to add to each tag's own time.
SHARED_CLICKS = {
    "sw14_119": [{"sw14_119a": 0, "sw14_119b": 1870.17}],
    "sw15_061": [{"sw15_061b": 0, "sw15_061c": 3833.84}],
    "sw15_078": [{"sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84},
                 {"sw15_078c": 2466.84, "sw15_078d": 3053.39}],
    "sw15_090": [{"sw15_090a": 0, "sw15_090b": 1449.72}],
    "sw15_091": [{"sw15_091a": 0, "sw15_091b": 2011.47}],
    "sw18_140": [{"sw18_140a": 0, "sw18_140b": 2093.46}],
    "sw21_215": [{"sw21_215a": 0, "sw21_215b": 13570.05}],
}
DEPTH = {"sw02_254": [{"sw02_254a": clock(11, 9, 24), "sw02_254b": clock(10, 28, 51), "sw02_254c": clock(10, 34, 15)}]}
NOMINAL = {
    "pm10_222": [{"pm10_222a": clock(12, 20), "pm10_222b": clock(12, 36)}],
    "pm10_228": [{"pm10_228a": clock(10, 16), "pm10_228b": clock(12, 6)}],
}
OUTSIDE = ["sw02_254", "pm10_222", "pm10_228"]
# sw15_078c skips 9-17 s at 16,346 s: dives before it go with a and b, dives after it with d.
SPAN = {("sw15_078", 0, "sw15_078c"): (0, 16316), ("sw15_078", 1, "sw15_078c"): (16376, np.inf)}
# Air guns until 14:20 local time. Use what happens at least an hour later.
QUIET = {"sw02_254": clock(15, 20)}
NORWAY = ("sw05", "sw08", "sw09", "sw10", "sw16_126", "sw16_130", "sw16_131", "sw16_134", "sw16_135", "sw16_136",
          "sw17_18", "sw17_19", "sw19_24", "sw19_25")


def read(path):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == SHA256, "a different clall.txt"
    rows = defaultdict(list)
    with open(path) as f:
        next(f)
        for line in f:
            _, second, tag, depth = line.split()
            rows[tag.strip('"')].append((float(second), float("nan") if depth == "NA" else float(depth)))
    out = {}
    for tag, r in rows.items():
        t, z = np.array(r).T
        t, first = np.unique(t, return_index=True)
        out[tag] = t, z[first]
    return out


def middle(t, z, low, high):
    """Median depth of the clicks between two times, NaN for fewer than three."""
    a, b = np.searchsorted(t, low), np.searchsorted(t, high, "right")
    n, k = b - a, np.arange(max((b - a).max(), 1))
    v = np.sort(np.where(k < n[..., None], z[np.minimum(a[..., None] + k, len(z) - 1)], np.inf), -1)
    pick = [np.take_along_axis(v, np.maximum(q, 0)[..., None], -1)[..., 0] for q in ((n - 1) // 2, n // 2)]
    return np.where(n >= 3, sum(pick) / 2, np.nan)


class Whale:
    """Dives of one tag: runs with gaps under 480 s between listed usual clicks. Recording coverage is unknown."""

    def __init__(self, t, z):
        gap = np.r_[9, np.diff(t), 9]
        usual = (gap[:-1] > .2) & (gap[1:] > .2)
        self.t, z = t[usual], z[usual]
        cut = np.flatnonzero(np.diff(self.t) >= SILENCE)
        first, last = np.r_[0, cut + 1], np.r_[cut, len(self.t) - 1]
        self.start, self.end, self.last_depth = self.t[first], self.t[last], z[last]
        deep = np.array([np.median(z[a:b + 1]) >= 200 for a, b in zip(first, last)])
        self.hunt = deep & (self.end - self.start >= 600)
        self.seen_start = np.r_[self.t[0] >= SILENCE, np.ones(len(cut), bool)]
        self.stops = self.hunt & np.r_[np.ones(len(cut), bool), False]
        self.whole = self.stops & self.seen_start
        when = self.start[:, None] + AGE
        now, before = middle(self.t, z, when - 20, when), middle(self.t, z, when - 80, when - 60)
        self.at_depth = (now >= 200) & (now - before >= -30)


def going(whale, end):
    """Dive lengths, and by age whether the whale still hunts at depth with its end more than 10 s away."""
    length = end - whale.start
    return length, whale.at_depth & whale.whole[:, None] & (length[:, None] > AGE + 10)


def forecast(length, alive, pool):
    """Mean length of the whale's earlier dives alive at this age, with the pool's mean as one more dive."""
    total = np.cumsum(alive * length[:, None], 0) - alive * length[:, None]
    return (pool + total) / (1 + np.cumsum(alive, 0) - alive)


def reference(clicks):
    """By age, from whales without a tagged companion: mean dive length and the mean error of the forecast."""
    dates = [k[:8] for k in clicks]
    pool = [Whale(*v) for k, v in clicks.items() if dates.count(k[:8]) == 1 and not k.startswith(NORWAY)]
    pool = [going(w, w.end) for w in pool if w.whole.any()]
    total = [(alive * length[:, None]).sum(0) for length, alive in pool]
    count = [alive.sum(0) for _, alive in pool]
    n, s, error = sum(count), sum(total), 0
    for (length, alive), t, c in zip(pool, total, count):
        others = (s - t) / np.maximum(n - c, 1)
        error = error + (alive * (length[:, None] - forecast(length, alive, others))).sum(0)
    few = n < 10
    s, error = np.where(few, np.nan, s / np.maximum(n, 1)), np.where(few, np.nan, error / np.maximum(n, 1))
    print(f"reference: {len(pool)} whales without a tagged companion, {sum(a.any(1).sum() for _, a in pool)} dives")
    minutes = range(5, 50, 5)
    print("  minute of the dive   ", *(f"{m:6d}" for m in minutes))
    print("  dives still hunting  ", *(f"{n[60 * m - AGE[0]]:6d}" for m in minutes))
    print("  forecast error, min  ", *(f"{error[60 * m - AGE[0]] / 60:+6.2f}" for m in minutes))
    return s, error


def shared(x, y):
    """Clicks of x in a run of four gaps that y repeats to 2 ms within 2.5 s: one animal's clicks listed twice."""
    gx, gy, hit = np.diff(x), np.diff(y), np.zeros(len(x), bool)
    i = np.arange(len(gx) - 3)
    near = np.searchsorted(y, x[i])
    for step in range(-9, 10):
        j = near + step
        ok = (j >= 0) & (j + 4 <= len(gy))
        a, b = i[ok], j[ok]
        same = np.abs(x[a] - y[b]) < 2.5
        for q in range(4):
            same &= np.abs(gx[a + q] - gy[b + q]) < .002
        for q in range(5):
            hit[a[same] + q] = True
    return x[hit]


def beside(when, doubtful):
    """Within 60 s of a doubtful click."""
    edge = np.r_[-np.inf, np.unique(doubtful), np.inf]
    k = np.searchsorted(edge[1:-1], when)
    return np.minimum(when - edge[k], edge[k + 1] - when) < 60


class Group:
    """Tags on one clock."""

    def __init__(self, date, number, offsets, clicks):
        self.tags, self.offset = list(offsets), np.array(list(offsets.values()), float)
        self.whale = [Whale(*clicks[k]) for k in self.tags]
        self.ends = [w.end for w in self.whale]
        self.useful, self.blocked = [], []
        for w, o, tag in zip(self.whale, self.offset, self.tags):
            twice = np.concatenate([shared(w.t + o, v.t + q) - o for v, q in zip(self.whale, self.offset)
                                    if v is not w and date in SHARED_CLICKS] or [[]])
            low, high = SPAN.get((date, number, tag), (0, np.inf))
            quiet = QUIET.get(date, 0) - o if date in QUIET else 0
            good = (w.start >= low) & (w.end <= high) & ~beside(w.end, twice)
            self.useful.append(w.stops & good & (w.last_depth >= 100) & (w.end >= quiet))
            when = w.start[:, None] + AGE
            self.blocked.append(beside(when, twice) | (when < quiet) | ~good[:, None])

    def tables(self, pool, bias, near=False, ends=None):
        """For each listener, by dive and age: minutes from the forecast end to the real one. NaN where no case.

        With near: 1 if the dive ends within 130 s, else 0."""
        out = []
        for w, end, blocked in zip(self.whale, ends or self.ends, self.blocked):
            length, alive = going(w, end)
            value = (length[:, None] - forecast(length, alive, pool) - bias) / 60
            if near:
                value = np.where(np.isnan(value), np.nan, length[:, None] - AGE <= 130)
            out.append(np.where(alive & ~blocked, value, np.nan))
        return out

    def cases(self, tables, shift, ends=None, apart=False, without=None):
        """Values at the companions' stops, one row per row of clock shifts (seconds for each tag)."""
        rows = [np.full((len(shift), 1), np.nan)]
        for i, j in permutations(range(len(self.tags)), 2):
            if without in (self.tags[i], self.tags[j]):
                continue
            listener, partner = self.whale[i], self.whale[j]
            move = (self.offset[j] - self.offset[i] + shift[:, j] - shift[:, i])[:, None]
            use = self.useful[j] & (partner.seen_start | (not apart))
            when = (ends or self.ends)[j][use] + move
            dive = np.searchsorted(listener.start, when, "right") - 1
            age = np.floor(when - listener.start[dive]).astype(int) - AGE[0]
            ok = (dive >= 0) & (age >= 0) & (age < len(AGE))
            if apart:
                ok &= np.abs(listener.start[dive] - partner.start[use] - move) >= 180
            rows.append(np.where(ok, tables[i][dive, np.where(ok, age, 0)], np.nan))
        return np.concatenate(rows, 1)


def shifts(tags, n, rng):
    """Seconds added to each tag's clock so that every pair is 600 to 7,200 s away from its true alignment."""
    s, todo = np.zeros((n, tags)), np.ones(n, bool)
    while todo.any():
        s[todo, 1:] = rng.choice([-1, 1], (todo.sum(), tags - 1)) * rng.uniform(600, 7200, (todo.sum(), tags - 1))
        far = np.abs(s[:, :, None] - s[:, None, :])[:, *np.triu_indices(tags, 1)]
        todo = ((far < 600) | (far > 7200)).any(1)
    return s


def mean(rows):
    """Mean of the cases in each row that has at least three."""
    n = (~np.isnan(rows)).sum(1)
    return np.where(n >= LEAST, np.nansum(rows, 1) / np.maximum(n, 1), np.nan)


def null(groups, tables, n, rng, base=None, ends=None, **how):
    """Means of one date at shifted clocks. A shift that leaves fewer than three cases is drawn again."""
    out = np.zeros(0)
    base, ends = base or [0] * len(groups), ends or [None] * len(groups)
    for _ in range(200):
        m = mean(np.concatenate([g.cases(t, shifts(len(g.tags), n, rng) + b, e, **how)
                                 for g, t, b, e in zip(groups, tables, base, ends)], 1))
        out = np.r_[out, m[~np.isnan(m)]]
        if len(out) >= n:
            return out[:n]
    raise SystemExit("too few cases at shifted clocks")


def planted(dates, pool, bias, share, rng, worlds=200, draws=199):
    """Share of worlds with p <= .05, and the mean effect in minutes, if a listener ends 15-120 s after a
    companion's stop with this probability. A world is itself a shifted clock: the true one is never used."""
    found, size = [], []
    for _ in range(worlds):
        observed, chance = [], []
        for groups in dates.values():
            table, m = [g.tables(pool, bias) for g in groups], np.nan
            while np.isnan(m):
                base = [shifts(len(g.tags), 1, rng) for g in groups]
                m = mean(np.concatenate([g.cases(t, b) for g, t, b in zip(groups, table, base)], 1))[0]
            ends = [[e.copy() for e in g.ends] for g in groups]
            for g, t, b, new in zip(groups, table, base, ends):
                for i, j in permutations(range(len(g.tags)), 2):
                    start = g.whale[i].start
                    when = g.ends[j][g.useful[j]] + g.offset[j] - g.offset[i] + b[0, j] - b[0, i]
                    for w, d in zip(when, np.searchsorted(start, when, "right") - 1):
                        age = int(w - start[d]) - AGE[0]
                        if d >= 0 and 0 <= age < len(AGE) and not np.isnan(t[i][d, age]) and rng.random() < share:
                            new[i][d] = min(new[i][d], w + rng.uniform(15, 120))
            table = [g.tables(pool, bias, ends=e) for g, e in zip(groups, ends)]
            m = mean(np.concatenate([g.cases(t, b, e) for g, t, b, e in zip(groups, table, base, ends)], 1))[0]
            if not np.isnan(m):
                observed.append(m)
                chance.append(null(groups, table, draws, rng, base, ends))
        s, s0 = np.mean(observed), np.mean(chance, 0)
        found.append((1 + (s0 <= s).sum()) / (1 + draws) <= .05)
        size.append(s - s0.mean())
    return np.mean(found), np.mean(size)


def funnel(groups, tables):
    """What happens to every companion stop: the first rule its listener fails, or a case."""
    out, dives = np.zeros(6, int), set()
    for g, table in zip(groups, tables):
        for i, j in permutations(range(len(g.tags)), 2):
            w = g.whale[i]
            when = g.ends[j][g.useful[j]] + g.offset[j] - g.offset[i]
            d = np.searchsorted(w.start, when, "right") - 1
            age = np.floor(when - w.start[d]).astype(int)
            k = np.clip(age, AGE[0], AGE[-1]) - AGE[0]
            fails = [(d < 0) | (when > w.end[d]) | ~w.hunt[d], ~w.whole[d],
                     (age != k + AGE[0]) | (w.end[d] - w.start[d] <= age + 10), ~w.at_depth[d, k],
                     np.isnan(table[i][d, k])]
            first = np.argmax(np.array(fails + [np.ones(len(when), bool)]), 0)
            out += np.bincount(first, minlength=6)
            dives |= {(g.tags[i], x) for x in d[first == 5]}
    return out, len(dives)


def true_cases(groups, tables, **how):
    rows = np.concatenate([g.cases(t, np.zeros((1, len(g.tags))), **how) for g, t in zip(groups, tables)], 1)
    return rows[~np.isnan(rows)]


def score(dates, pool, bias, rng, n=9999, near=False, **how):
    """For each date with three cases: the cases at the true clock and the date's means at shifted clocks."""
    out = {}
    for date, groups in dates.items():
        table = [g.tables(pool, bias, near) for g in groups]
        cases = true_cases(groups, table, **how)
        if len(cases) >= LEAST:
            out[date] = cases, null(groups, table, n, rng, **how)
    return out


def tell(name, result, without=None, more=False):
    """Equal-date mean against shifted clocks. The effect is their difference; negative means sooner."""
    kept = [v for k, v in result.items() if k != without]
    s, s0 = np.mean([c.mean() for c, _ in kept]), np.mean([m for _, m in kept], 0)
    effect, p = s - s0.mean(), (1 + (s0 >= s if more else s0 <= s).sum()) / (1 + len(s0))
    low, high = np.percentile(s0 - s0.mean(), [5, 95])
    print(f"  {name:38s} {len(kept):2d} dates {sum(len(c) for c, _ in kept):3d} cases  true {s:+6.2f}  shifted "
          f"{s0.mean():+6.2f}  effect {effect:+6.2f}  chance {low:+.2f} to {high:+.2f}  p {p:.4f}")
    return effect, p


def main():
    clicks = read(sys.argv[1])
    print(len(clicks), "tags,", sum(len(t) for t, _ in clicks.values()), "distinct click times")
    pool, bias = reference(clicks)
    every = {date: [Group(date, i, g, clicks) for i, g in enumerate(groups)]
             for date, groups in (DEPTH | SHARED_CLICKS | NOMINAL).items()}

    print("hunting dives with a seen end, and how many end at 100 m or deeper")
    for name, days in (("dates used here", tuple(every)), ("Norway 2019", ("sw19_241", "sw19_255", "sw19_259"))):
        whales = [Whale(*v) for k, v in clicks.items() if k.startswith(days)]
        print(f"  {name:15s} {sum(w.stops.sum() for w in whales):3d}",
              f"{sum((w.stops & (w.last_depth >= 100)).sum() for w in whales):3d}")
    print("companion stops: listener not in a hunting dive, dive cut by the record, under 5 min in or 10 s left,")
    print("  shallow or climbing, doubtful click, left as cases (from this many dives of the listeners)")
    count = {}
    for date, groups in every.items():
        out, dives = funnel(groups, [g.tables(pool, bias) for g in groups])
        count[date] = out[5]
        print(f"  {date} {out.sum():3d}:", *(f"{x:3d}" for x in out), f"({dives})")

    measured = {d: g for d, g in every.items() if d not in NOMINAL and count[d] >= LEAST}
    outside = {d: every[d] for d in OUTSIDE if count[d] >= LEAST}
    if sys.argv[2:] == ["--plan"]:
        rng = np.random.default_rng(1)
        for name, dates in (("measured clocks", measured), ("dates D3 did not score", outside)):
            print(f"{name}: {len(dates)} dates, {sum(count[d] for d in dates)} cases. A listener follows with probability")
            for share in (0, .1, .2, .3, .4, .5):
                print("  %.1f: found in %.0f%% of worlds, mean effect %+.1f min" %
                      (share, *np.multiply(planted(dates, pool, bias, share, rng), (100, 1))))
        return

    rng = np.random.default_rng(2)
    print("minutes from the forecast end to the real one, negative = sooner")
    result, new = score(measured, pool, bias, rng), score(outside, pool, bias, rng)
    effect, p = tell("measured clocks (decides)", result)
    fresh, _ = tell("dates D3 did not score", new)
    tell("both sets", new | result)
    apart, p_apart = tell("measured, dives begun 3 min apart", score(measured, pool, bias, rng, apart=True))
    print("each date")
    for d, v in (new | result).items():
        tell(d, {d: v})
    print("measured clocks without one date or one tag")
    left = [tell("without " + d, result, d)[0] for d in result]
    for tag in sorted({k for g in measured.values() for x in g for k in x.tags}):
        tell("without " + tag, score(measured, pool, bias, rng, 1999, without=tag))
    print("share of listeners that end within 130 s")
    tell("measured clocks", score(measured, pool, bias, rng, near=True), more=True)
    tell("dates D3 did not score", score(outside, pool, bias, rng, near=True), more=True)
    print("dates D3 did not score, second Azores clock moved")
    for move in (-120, -60, 60, 120):
        moved = {d: [Group(d, 0, {k: o + move * n for n, (k, o) in enumerate(NOMINAL[d][0].items())}, clicks)]
                 for d in NOMINAL}
        tell(f"by {move:+d} s", score({"sw02_254": every["sw02_254"]} | moved, pool, bias, rng))
    for name, r in (("measured clocks", result), ("dates D3 did not score", new)):
        cases = np.concatenate([c for c, _ in r.values()])
        print(f"{name}: {(cases < 0).sum()} of {len(cases)} ended sooner than forecast, median {np.median(cases):+.1f} min")
    print("rule:", *(f"{k} {bool(v)}," for k, v in {
        "p at most .05": p <= .05, "dates outside D3 sooner": fresh < 0,
        "dives apart sooner with p at most .10": apart < 0 and p_apart <= .1,
        "sooner without any one date": max(left) < 0}.items()))


if __name__ == "__main__":
    main()

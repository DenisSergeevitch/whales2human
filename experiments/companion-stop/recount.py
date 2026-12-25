"""Independent recount of the companion-stop test, written from the frozen plan alone.

    uv run --no-project --with numpy --with pandas python -I recount.py clall.txt

Prints counts, minutes and p values. Takes about five seconds.
"""
import hashlib
import sys

import numpy as np
import pandas as pd

SHA256 = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
DRAWS, SEED = 9999, 1
AGES = np.arange(300, 3601)
NORWAY = ("sw05", "sw08", "sw09", "sw10", "sw16_126", "sw16_130", "sw16_131", "sw16_134", "sw16_135", "sw16_136",
          "sw17_18", "sw17_19", "sw19_24", "sw19_25")
# Seconds to add to each tag's own time. Tags in one dict share a clock.
DATES = {
    "2002-09-11": ("sw02_254", [dict(a=40164, b=37731, c=38055)]),
    "2014-04-29": ("sw14_119", [dict(a=0, b=1870.17)]),
    "2015-03-02": ("sw15_061", [dict(b=0, c=3833.84)]),
    "2015-03-19": ("sw15_078", [dict(a=0, b=1224.22, c=2466.84), dict(c=2466.84, d=3053.39)]),
    "2015-03-31": ("sw15_090", [dict(a=0, b=1449.72)]),
    "2015-04-01": ("sw15_091", [dict(a=0, b=2011.47)]),
    "2018-05-20": ("sw18_140", [dict(a=0, b=2093.46)]),
    "2021-08-03": ("sw21_215", [dict(a=0, b=13570.05)]),
    "2010-08-10": ("pm10_222", [dict(a=44400, b=45360)]),
    "2010-08-16": ("pm10_228", [dict(a=36960, b=43560)]),
}
GULF, NOMINAL = "2002-09-11", ["2010-08-10", "2010-08-16"]
GULF_FROM = 15 * 3600 + 20 * 60


def near(x, s, width):
    """True where a value of the sorted array x lies within width of s."""
    return np.searchsorted(x, s - width, "left") < np.searchsorted(x, s + width, "right")


def window(t, z, lo, hi):
    """Number and median depth of the clicks in each closed window [lo, hi]."""
    i, j = np.searchsorted(t, lo, "left"), np.searchsorted(t, hi, "right")
    n = j - i
    k = i[:, None] + np.arange(max(n.max(), 1))
    m = np.sort(np.where(k < j[:, None], z[np.minimum(k, len(z) - 1)], np.inf), axis=1)
    row = np.arange(len(n))
    return n, (m[row, np.maximum(n - 1, 0) // 2] + m[row, np.minimum(n // 2, m.shape[1] - 1)]) / 2


class Tag:
    """Usual clicks of one tag, the stops of its hunting dives, and its complete hunting dives.

    alive[dive, age] says whether the dive is still hunting at that age and lasts over 10 s more."""

    def __init__(self, sec, depth):
        sec, first = np.unique(sec, return_index=True)
        gap = np.diff(sec, prepend=-np.inf, append=np.inf)
        usual = (gap[:-1] > 0.2) & (gap[1:] > 0.2)
        self.t, self.z = t, z = sec[usual], depth[first][usual]
        cut = np.flatnonzero(np.diff(t) >= 480) + 1
        lo, hi = np.r_[0, cut], np.r_[cut, len(t)] - 1
        hunts = t[hi] - t[lo] >= 600
        hunts[hunts] = [np.median(z[i:j + 1]) >= 200 for i, j in zip(lo[hunts], hi[hunts])]
        run = np.arange(len(lo))
        start_seen, end_seen, deep = (run > 0) | (t[lo] >= 480), run < len(lo) - 1, z[hi] >= 100
        stop, full = hunts & end_seen & deep, hunts & end_seen & start_seen
        self.stop_start, self.stop_end = t[lo[stop]], t[hi[stop]]
        self.start, self.end, self.deep = t[lo[full]], t[hi[full]], deep[full]
        self.length = self.end - self.start
        self.alive = np.array([self.hunting(s + AGES) & (n > AGES + 10) for s, n in zip(self.start, self.length)])
        self.doubtful = np.array([])

    def hunting(self, s):
        n1, now = window(self.t, self.z, s - 20, s)
        n2, before = window(self.t, self.z, s - 80, s - 60)
        return (n1 >= 3) & (n2 >= 3) & (now >= 200) & (now >= before - 30)

    def rule(self, average):
        """Mean of one average dive and the whale's earlier dives still hunting at the same age."""
        w = self.alive * self.length[:, None]
        return (average + np.cumsum(w, 0) - w) / (1 + np.cumsum(self.alive, 0) - self.alive)

    def set_score(self, average, error, n):
        """Minutes the dive lasts beyond the forecast made at each age."""
        self.score = np.where(self.alive & (n >= 10), (self.length[:, None] - self.rule(average) - error) / 60, np.nan)


def reference(tags):
    """M(a), e(a) and the number of reference dives at every age."""
    n = sum(t.alive.sum(0) for t in tags)
    total = sum((t.alive * t.length[:, None]).sum(0) for t in tags)
    error = 0
    with np.errstate(divide="ignore", invalid="ignore"):
        for t in tags:
            others = (total - (t.alive * t.length[:, None]).sum(0)) / (n - t.alive.sum(0))
            error = error + np.where(t.alive, t.length[:, None] - t.rule(others), 0).sum(0)
        return total / n, error / n, n


def shared_clicks(x, y, offset):
    """Times on x of five usual clicks in a row whose four gaps y repeats within 2 ms, starting within 2.5 s."""
    gx, gy = (np.lib.stride_tricks.sliding_window_view(np.diff(v), 4) for v in (x, y))
    i0 = np.searchsorted(y[:-4] + offset, x[:-4] - 2.5, "left")
    i1 = np.searchsorted(y[:-4] + offset, x[:-4] + 2.5, "right")
    hit = np.zeros(len(gx), bool)
    for k in range((i1 - i0).max()):
        at = np.flatnonzero(i0 + k < i1)
        hit[at] |= (abs(gx[at] - gy[i0[at] + k]) <= 0.002).all(1)
    return x[np.unique(np.flatnonzero(hit)[:, None] + np.arange(5))]


def allowed(name, start, end, group):
    """sw15_078c counts before its clock jump with a and b, after it with d."""
    if name != "sw15_078c":
        return np.ones(len(start), bool)
    return start >= 16376 if "d" in group else end <= 16316


def evaluate(tags, date, shifts, apart=0):
    """Score, seconds left and dive age for every stop and listener (columns) at every set of clock moves (rows).

    The score is NaN where the stop is no case. apart asks for dives that began at least so many seconds apart."""
    prefix, groups = DATES[date]
    out = []
    for group, shift in zip(groups, shifts):
        for i, me in enumerate(group):
            for j, other in enumerate(group):
                if i == j:
                    continue
                tag, comp = tags[prefix + me], tags[prefix + other]
                use = allowed(prefix + other, comp.stop_start, comp.stop_end, group) & ~comp.stop_bad
                if date == GULF:
                    use &= comp.stop_end + group[other] >= GULF_FROM
                move = group[other] - group[me] + shift[:, [j]] - shift[:, [i]]
                s, began = comp.stop_end[use] + move, comp.stop_start[use] + move
                d = np.maximum(np.searchsorted(tag.start, s, "right") - 1, 0)
                age = s - tag.start[d]
                score = tag.score[d, np.clip(age, 300, 3600).astype(int) - 300]
                drop = (age < 300) | (age >= 3601) | tag.end_bad[d] | near(tag.doubtful, s, 60)
                drop |= ~allowed(prefix + me, tag.start, tag.end, group)[d] | (abs(began - tag.start[d]) < apart)
                if date == GULF:
                    drop |= s + group[me] < GULF_FROM
                out.append(np.array([np.where(drop, np.nan, score), tag.end[d] - s, age]))
    return np.concatenate(out, axis=2)


def moves(rng, n, k):
    """The first tag stays, the others move by 600-7,200 s either way, and so does every pair."""
    out, todo = np.zeros((n, k)), np.arange(n)
    i, j = np.triu_indices(k, 1)
    while len(todo):
        out[todo, 1:] = rng.choice([-1, 1], (len(todo), k - 1)) * rng.uniform(600, 7200, (len(todo), k - 1))
        gap = abs(out[todo][:, i] - out[todo][:, j])
        todo = todo[((gap < 600) | (gap > 7200)).any(1)]
    return out


CASES, SCORE, SOON, AGE = range(4)


def summary(table):
    """Cases, mean score, share ending within 130 s and mean dive age in minutes, for every row."""
    score, left, age = table
    case = np.isfinite(score)
    n = case.sum(1)
    with np.errstate(invalid="ignore"):
        return np.array([n, np.nansum(score, 1) / n, (case & (left <= 130)).sum(1) / n, (case * age).sum(1) / n / 60])


def at_true(tags, date, apart=0):
    return summary(evaluate(tags, date, [np.zeros((1, len(g))) for g in DATES[date][1]], apart))[:, 0]


def at_moved(tags, date, rng, draws=DRAWS, apart=0):
    """The summary at moved clocks, keeping draws with at least three cases."""
    out = np.empty((4, 0))
    while out.shape[1] < draws:
        row = summary(evaluate(tags, date, [moves(rng, draws, len(g)) for g in DATES[date][1]], apart))
        out = np.hstack([out, row[:, row[CASES] >= 3]])
    return out[:, :draws]


def load(path):
    with open(path, "rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != SHA256:
            sys.exit("clall.txt is not the version named in the plan")
    table = pd.read_csv(path, sep=" ", skiprows=1, header=None, names=["row", "sss", "tag", "z"],
                        usecols=["sss", "tag", "z"])
    return {name: Tag(g.sss.to_numpy(), g.z.to_numpy()) for name, g in table.groupby("tag")}


def prepare(tags):
    """Fill in doubtful clicks and scores; return the reference whales with M(a), e(a) and their number."""
    for date, (prefix, groups) in DATES.items():
        for group in groups if date != GULF and date not in NOMINAL else []:
            for x in group:
                for y in group:
                    if x != y:
                        a, b = tags[prefix + x], tags[prefix + y]
                        a.doubtful = np.union1d(a.doubtful, shared_clicks(a.t, b.t, group[y] - group[x]))
    day = pd.Series([name[:8] for name in tags]).value_counts()
    ref = {k: t for k, t in tags.items() if day[k[:8]] == 1 and not k.startswith(NORWAY) and len(t.length)}
    average, error, n = reference(ref.values())
    for prefix, groups in DATES.values():
        for t in (tags[name] for name in {prefix + x for g in groups for x in g}):
            t.stop_bad, t.end_bad = near(t.doubtful, t.stop_end, 60), near(t.doubtful, t.end, 60)
            t.set_score(average, error, n)
    return ref, average, error, n


def compare(true, null, dates, what=SCORE):
    """Mean over dates at the true clock and at moved ones, the effect and its one-sided p."""
    t, m = np.mean([true[d][what] for d in dates]), np.mean([null[d][what] for d in dates], axis=0)
    beyond = m >= t - 1e-12 if what == SOON else m <= t + 1e-12
    return t, m.mean(), t - m.mean(), (1 + beyond.sum()) / (1 + len(m))


def show(label, x, unit="min"):
    print(f"   {label:<36}{x[0]:>7.2f}{x[1]:>9.2f}{x[2]:>9.2f} {unit}   p = {x[3]:.4f}")


def main():
    tags, rng = load(sys.argv[1]), np.random.default_rng(SEED)
    ref, average, error, n = prepare(tags)
    print(f"1. Reference: {len(ref)} whales, {sum(len(t.length) for t in ref.values())} dives")
    for m in (5, 15, 25, 35, 45):
        k = m * 60 - 300
        print(f"   age {m:>2} min: {n[k]:>3} dives, M = {average[k] / 60:.2f} min, e = {error[k] / 60:+.2f} min")

    true = {d: at_true(tags, d) for d in DATES}
    kept = [d for d in DATES if true[d][CASES] >= 3]
    deciding = [d for d in kept if d not in NOMINAL]
    null = {d: at_moved(tags, d, rng) for d in kept}
    print("\n2. Date, stops (each with each listener), cases; mean dive age at the moment, true and moved clocks")
    for d, (_, groups) in DATES.items():
        stops = evaluate(tags, d, [np.zeros((1, len(g))) for g in groups]).shape[2]
        ages = f"{true[d][AGE]:.1f} {null[d][AGE].mean():.1f} min" if d in kept else ""
        print(f"   {d}  {stops:>3} {int(true[d][CASES]):>3}   {ages}")

    print(f"\n{'':<39}{'true':>7}{'moved':>9}{'effect':>9}\n3. Each date")
    for d in kept:
        show(d, compare(true, null, [d]))
    print("4. Sets of dates")
    show("deciding set, measured clocks", main_result := compare(true, null, deciding))
    show("dates D3 did not score", outside := compare(true, null, [GULF, *NOMINAL]))
    show("both sets", compare(true, null, kept))
    show("the two 2010 dates alone", compare(true, null, NOMINAL))

    print("5. Deciding set, dives that began at least 3 min apart")
    far = {d: at_true(tags, d, 180) for d in deciding}
    left = [d for d in deciding if far[d][CASES] >= 3]
    print("   cases: " + ", ".join(f"{d} {int(far[d][CASES])}" for d in deciding))
    apart = compare(far, {d: at_moved(tags, d, rng, apart=180) for d in left}, left)
    show(f"{len(left)} dates with at least three cases", apart)

    print("6. Deciding set without one date")
    without = {d: compare(true, null, [x for x in deciding if x != d]) for d in deciding}
    for d in deciding:
        show("without " + d, without[d])
    print("7. Share of listeners ending within 130 s, deciding set")
    share = compare(true, null, deciding, SOON)
    show("mean of the dates", [100 * x for x in share[:3]] + [share[3]], "%  ")

    steps = [main_result[3] <= .05, outside[2] < 0, apart[2] < 0 and apart[3] <= .10,
             all(w[2] < 0 for w in without.values())]
    verdict = "supported on reused recordings" if all(steps) else "inconclusive" if steps[0] else "not supported"
    print("8. Steps 1-4 hold: " + ", ".join("yes" if s else "no" for s in steps) + f". Verdict: {verdict}")


if __name__ == "__main__":
    main()

"""Does turning the other whales inside short blocks measure shared busy moments?

Implements experiments/busy-moments/plan.md.

    python3 -s -E experiments/busy-moments/score.py DIR --gate     # published numbers only
    python3 -s -E experiments/busy-moments/score.py DIR --power    # made-up tables only, rates only
    python3 -s -E experiments/busy-moments/score.py DIR --score    # the planned score, once

DIR holds S19A/dswp-2014-2016-retagged-maor-2025.csv, S01/DominicaCodas.csv and
S04/*.xls (27 launch sheets). The silences come from lead_placebo.py and
lead_placebo_may.py (T-865, @YevgeniyMovsesov), which check every SHA-256.
Needs numpy and xlrd==2.0.2.
"""
import argparse
import collections
import contextlib
import io
import sys
import zlib
from multiprocessing import get_context
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import lead_placebo as L  # noqa: E402
import lead_placebo_may as M  # noqa: E402

SEED = 20270102
NS = 10 ** 9                      # every time is a whole number of nanoseconds
APART = 200_000 * NS              # between the clocks of two units, a multiple of every block
BREAK = 30 * NS                   # without a listed click, ends a stretch
CUE = (0.2, 1.0)                  # age in s of the other start in the published control
GRIDS = {2: (0, 1), 4: (0, 1, 2, 3), 8: (0, 2, 4, 6)}
WIDTHS = tuple(GRIDS)
TURNS = {2: 24, 4: 12, 8: 12}     # turns per grid for a made-up table
REAL_TURNS = 20_000               # turns per grid for the recorded table
SETS = ("2014-16", "May 2018")
LESS = "2014-16 without sw061b"   # side reading
LINE = (0.02, 0.03)               # below: needed. From one to the other: on the line, undecided
PUBLISHED = {"2014-16": (1002, 959, 8.74, 5.49, 6.03), "May 2018": (258, 248, 9.97, 4.23, 3.07),
             LESS: (None, 581, 6.49, 4.55, 4.94)}
# Age bins of the other start at the wearer's start, in s. Negative: it begins after her.
AGES = ((0, .2), (.2, .5), (.5, 1), (1, 2), (2, 3), (-.2, 0), (-.5, -.2), (-1, -.5))
# Published starts seen and expected in these bins (T-737 and T-865). None: the May page counts
# only the latest other start at 1 to 3 s, which is another question.
SEEN = {
    "2014-16": ((82, 38.47), (81, 44.66), (106, 56.36), (69, 80.64), (61, 89.47),
                (82, 40.12), (117, 66.05), (78, 100.21)),
    "May 2018": ((7, 6.88), (19, 8.80), (27, 12.46), None, None,
                 (7, 6.18), (15, 11.18), (19, 16.93))}
MOVES = ("one start", "rest of the series")
CLOSE = 0.5                       # points: how well a made-up table must meet every bin on average


def ns(t, unit):
    """Exact clock of the source (unit per second) to the nearest nanosecond, halves up."""
    return (2 * t * NS + unit) // (2 * unit)


class Table:
    """One collection: weighted moments, other starts, wearer starts and stretches."""

    def __init__(self, name, folder):
        with contextlib.redirect_stdout(io.StringIO()):
            if name != "May 2018":
                L.U = L.SEC = 10 ** 22
                rows, date = L.load(str(folder))
            else:
                rows, date = M.load(str(folder)), M.DATES
            L.flag_duplicates(rows, date)
            ivs, _ = L.build_intervals([r for r in rows if name != LESS or r.tag != "sw061b"], date)
        sec = L.SEC
        used = sorted({v[0] for v in ivs})
        at = {u: k * APART for k, u in enumerate(used)}
        group = collections.defaultdict(list)
        for v in ivs:
            group[v[5]].append(v)
        when, control, self.n = [], [], 0
        for g in group.values():
            for v in g:
                if not v[3]:
                    continue
                risk = [x for x in g if x[2] >= v[2]]
                when.append([at[x[0]] + ns(x[1] + v[2], sec) for x in [v] + risk])
                control.append([0.0] + [1 / len(risk)] * len(risk))
                self.n += 1
        when = np.concatenate(when).astype(np.int64)
        control = np.concatenate(control)
        order = np.argsort(when, kind="stable")
        self.when, control = when[order], control[order]
        self.seen = np.r_[0.0, np.cumsum(control == 0)]
        self.due = np.r_[0.0, np.cumsum(control)]
        self.intervals = len(ivs)
        self.stretch = []          # [first start, latest known click, other starts, wearer starts]
        units = collections.defaultdict(list)
        for r in rows:
            if r.unit in at:
                units[r.unit].append(r)
        for u in used:
            cur = None
            for r in sorted(units[u], key=lambda r: (r.start, r.line)):
                a, b = at[u] + ns(r.start, sec), at[u] + ns(r.reach, sec)
                if cur is None or a > cur[1] + BREAK:
                    cur = [a, b, [], []]
                    self.stretch.append(cur)
                cur[1] = max(cur[1], b)
                if r.focal == 0:
                    cur[2].append(a)
                elif r.focal == 1:
                    cur[3].append(a)
        for s in self.stretch:
            s[2], s[3] = np.array(s[2], np.int64), np.array(sorted(s[3]), np.int64)
        self.others = np.concatenate([s[2] for s in self.stretch])
        self.table = [self.pair(self.others, *g) for g in AGES]

    def pair(self, x, young, old):
        """Percent of the wearer starts with another start of age young to under old, and the
        mean of that over the silences that reach the same length. x: (..., starts)."""
        x = np.sort(x, axis=-1)
        a, b = x + round(young * NS), x + round(old * NS)
        b[..., :-1] = np.minimum(b[..., :-1], a[..., 1:])
        i, j = (np.searchsorted(self.when, y.ravel()) for y in (b, a))
        return [100 / self.n * (c[i] - c[j]).reshape(x.shape).sum(-1) for c in (self.seen, self.due)]

    def excess(self, x, young=CUE[0], old=CUE[1]):
        seen, due = self.pair(x, young, old)
        return seen - due

    def turned(self, x, width, turns, rng):
        """Mean and standard error of the excess after turning inside blocks, for each grid."""
        out = []
        for origin in GRIDS[width]:
            origin, size = origin * NS, width * NS
            block = (x - origin) // size
            left = origin + block * size
            _, which = np.unique(block, return_inverse=True)
            val = []
            for k in range(0, turns, 50):
                turn = rng.integers(0, size, (min(50, turns - k), which.max() + 1))
                val.append(self.excess(left + (x - left + turn[:, which]) % size))
            val = np.concatenate(val)
            out.append((val.mean(), val.std(ddof=1) / len(val) ** .5))
        return out

    def kept(self, x, width, turns, rng):
        """Share of the excess that is still there after turning inside blocks."""
        return float(np.mean([m for m, _ in self.turned(x, width, turns, rng)]) / self.excess(x))


def world(table, made, rng):
    """Other starts of one made-up table. made: (moment in s, its chance, one dial for each age
    bin, move). A dial above 0 is the chance that a wearer start gets another start of that age,
    one below 0 the chance that another start of that age is sent elsewhere."""
    moment, chance, dial, move = made
    plant = np.cumsum(np.r_[chance, np.maximum(dial, 0)])
    thin = np.maximum(-np.asarray(dial), 0)
    out = []
    for a, b, other, wearer in table.stretch:
        if not len(other):
            continue
        span = max(b - a, 1)
        x = np.sort(a + (other - a + rng.integers(0, span)) % span)
        free, joined = np.ones(len(x), bool), np.zeros(len(x), bool)
        for t in wearer:
            what = int(np.searchsorted(plant, rng.random(), side="right"))
            if what == len(plant) or not free.any():
                continue
            if what == 0:                          # both starts lie at random in one moment
                goal = t + round((rng.random() - rng.random()) * moment * NS)
            else:
                young, old = AGES[what - 1]
                goal = t - round((young + (old - young) * rng.random()) * NS)
            if not a <= goal < b:
                continue
            k = np.flatnonzero(free)
            if what == 0:                          # a start from outside the moment
                k = k[np.abs(x[k] - t) >= moment * NS]
                if not len(k):
                    continue
                k = rng.choice(k)
            else:                                  # the nearest start joins
                k = k[np.argmin(np.abs(x[k] - goal))]
                if move == MOVES[1]:
                    later = free & (x > x[k])
                    x[later] = a + (x[later] + goal - x[k] - a) % span
            x[k], free[k], joined[k] = goal, False, what > 0
        if thin.any() and len(wearer):
            after = np.searchsorted(wearer, x)     # wearer starts before x
            to_next = np.where(after < len(wearer), wearer[np.minimum(after, len(wearer) - 1)] - x, -1)
            to_last = np.where(after > 0, x - wearer[np.maximum(after - 1, 0)], -1)
            odds = np.zeros(len(x))
            for h, (young, old) in zip(thin, AGES):
                if old > 0:
                    hit = (to_next >= round(young * NS)) & (to_next < round(old * NS))
                else:
                    hit = (to_last > round(-old * NS)) & (to_last <= round(-young * NS))
                odds[hit] = np.maximum(odds[hit], h)
            go = ~joined & (rng.random(len(x)) < odds)
            x[go] = a + rng.integers(0, span, go.sum())
        out.append(x)
    return np.concatenate(out)


TABLE = {}


def fill(tables):
    """Runs in every worker when it starts. A spawned worker begins with an empty TABLE."""
    TABLE.update(tables)


def workers(procs=1, method=None, prepare=fill):
    """Workers that are handed the tables when they start, so that it does not matter whether
    the system forks or spawns them."""
    return get_context(method).Pool(procs, initializer=prepare, initargs=(dict(TABLE),))


def one(job):
    name, made, seed, full = job
    t, rng = TABLE[name], np.random.default_rng(seed)
    x = world(t, made, rng)
    if full:
        return [t.kept(x, w, TURNS[w], rng) for w in WIDTHS]
    return [float(t.excess(x, *g)) for g in AGES] + [float(t.excess(x))]


def many(pool, name, made, n, full, label):
    seeds = [(SEED, zlib.crc32(f"{name} {label}".encode()), k) for k in range(n)]
    return np.array(pool.map(one, [(name, made, s, full) for s in seeds], chunksize=8))


def size(pool, name, moment, share, move, label, n=400, rounds=10):
    """Dials that give the recorded excess in every age bin on average, while moments of so many
    seconds make this share of the excess at the age of the cue. None if no dials do."""
    t = TABLE[name]
    want = np.array([s - d for s, d in t.table])
    due = np.array([d for _, d in t.table])
    dial, chance = np.zeros(len(AGES)), 0.0
    if share:
        base = many(pool, name, (moment, 0.0, dial, move), n, False, label + " base").mean(0)[-1]
        got = many(pool, name, (moment, .3, dial, move), n, False, label + " slope").mean(0)[-1]
        chance = share * (float(t.excess(t.others)) - base) / (got - base) * .3
    for k in range(rounds + 1):
        if chance + np.maximum(dial, 0).sum() > 1:
            return None, None
        made = (moment, chance, tuple(dial), move)
        got = many(pool, name, made, n, False, f"{label} fit {k}").mean(0)[:-1]
        miss = want - got
        if k == rounds or np.abs(miss).max() < .2:
            return (made if np.abs(miss).max() < CLOSE else None), got
        for i, m in enumerate(miss):
            up, down = 90.0, max(due[i] + got[i], 1.0)      # points for a dial of 1 and of -1
            point = dial[i] * (up if dial[i] > 0 else down) + m
            dial[i] = max(point / (up if point > 0 else down), -1.0)


def gate(name, turns):
    """Published numbers of the control, recomputed."""
    t, rng = TABLE[name], np.random.default_rng([SEED, 1])
    want, known = PUBLISHED[name], SEEN.get(name, (None,) * len(AGES))
    got = float(t.excess(t.others))
    edges = {round(e * NS) for g in AGES for e in g} | {NS}
    tie = sum(int(np.isin(t.when, t.others + e).sum()) for e in edges)
    print(f"{name}: {t.intervals} silences, {t.n} starts, {len(t.others)} other starts, "
          f"{sum(len(s[3]) for s in t.stretch)} wearer starts, {len(t.stretch)} stretches, "
          f"{len(t.when)} moments, {tie} exactly on an edge of a bin")
    grids = t.turned(t.others, 2, turns, rng)
    print(f"  excess {got:.4f}, published {want[2]}; after turning in blocks of 2 s "
          + " and ".join(f"{m:.3f} (error {e:.3f})" for m, e in grids)
          + f", published {want[3]} and {want[4]}")
    far = max([abs(x - 100 * y / t.n) for p, q in zip(t.table, known) if q for x, y in zip(p, q)] + [0])
    if any(known):
        print(f"  starts seen and expected by age: largest difference from the published tables {far:.3f} points")
    print("".join(f"  {a} to {b} s, not published: {p[0] * t.n / 100:.0f} seen, {p[1] * t.n / 100:.2f} expected\n"
                  for (a, b), p, q in zip(AGES, t.table, known) if not q), end="")
    ok = (want[0] in (None, t.intervals) and t.n == want[1] and abs(got - want[2]) < .011 and far < .011
          and all(abs(m - w) < .06 for (m, _), w in zip(grids, want[3:])))
    print("  gate", "passed" if ok else "FAILED", flush=True)
    if not ok:
        sys.exit("stop: the published control is not reproduced")


def power(pool, name, n):
    """Blinded: says how often made-up tables pass each reading, never a share that was kept."""
    t = TABLE[name]
    print(f"\n{name}, {n} tables in each row\n  excess by age, recorded: "
          + " ".join(f"{s - d:+.1f}" for s, d in t.table))
    say = lambda rows: ", ".join(f"{w} s {min(c):.2f} to {max(c):.2f}" for w, c in zip(WIDTHS, zip(*rows)))
    for moment, share in ((0, 0), (4, .25), (4, .5), (4, 1), (8, .25), (8, .5)):
        rows = []
        for move in MOVES:
            label = f"{moment} {share} {move}"
            made, got = size(pool, name, moment, share, move, label)
            print(f"  moments of {moment} s make {share:.0%}, {move}: "
                  + (f"chance of a moment {made[1]:.2f}, of joining {np.maximum(made[2], 0).sum():.2f}" if made
                     else "does not meet the recorded table")
                  + (", by age " + " ".join(f"{g:+.1f}" for g in got) if got is not None else
                     ", more than one placed start for each wearer start"), flush=True)
            if made:
                rows.append(many(pool, name, made, n, True, label + " power"))
        if not share:
            high = np.max([np.quantile(v, 1 - LINE[0], axis=0) for v in rows], 0)
        if rows:
            print("    'busy moments needed' in blocks of " + say([(v > high).mean(0) for v in rows]), flush=True)


def word(up, down, w):
    """Reading 1 for w = 2 and reading 2 for w = 8 from the p-values of the two ways to move."""
    if max(up) < LINE[0]:
        return "busy moments needed"
    if min(up) <= LINE[1]:
        return "undecided"
    if w == 2 and min(down) <= LINE[1]:
        return "undecided, the made-up whales keep more than the recorded ones"
    return "busy moments not needed" if w == 2 else "not shown"


def score(pool, name, n, keep=None):
    """The planned score. keep: folder outside the repository for the shares of every table."""
    t, rng = TABLE[name], np.random.default_rng([SEED, 2])
    grids = {w: t.turned(t.others, w, REAL_TURNS, rng) for w in WIDTHS}
    rec = np.array([np.mean([m for m, _ in grids[w]]) for w in WIDTHS]) / float(t.excess(t.others))
    print(f"\n{name}: share of the excess kept by turning inside blocks of 2, 4, 8 s: "
          + " ".join(f"{x:.3f}" for x in rec))
    p = {}
    for moment, share in ((0, 0), (4, .5), (8, .25)):
        for move in MOVES:
            label = f"{moment} {share} {move}"
            made, _ = size(pool, name, moment, share, move, label)
            what = f"  moments of {moment} s make {share:.0%}, {move}: "
            if not made:
                print(what + "does not meet the recorded table", flush=True)
                continue
            v = many(pool, name, made, n if not share else 1000, True, label + " score")
            up, down = ((1 + (v >= rec).sum(0)) / (1 + len(v)), (1 + (v <= rec).sum(0)) / (1 + len(v)))
            if not share:
                p[move] = up, down
                if keep:
                    np.savez(Path(keep) / f"{name}, {move}.npz", shares=v, dial=made[2])
            print(what + "; ".join(f"{w} s {a:.3f} ({b:.3f} to {c:.3f}), as high {x:.4f}, as low {y:.4f}"
                                   for w, a, b, c, x, y in zip(WIDTHS, *np.quantile(v, (.5, .025, .975), axis=0),
                                                               up, down)), flush=True)
    for w, what in ((0, "READING 1"), (2, "READING 2")):
        if len(p) < len(MOVES):
            print(f"  {what}: no reading, joining alone does not meet the recorded table")
            continue
        if w and name == "May 2018":
            print(f"  {what}: no reading, this collection could not show it")
            continue
        up, down = [p[m][0][w] for m in MOVES], [p[m][1][w] for m in MOVES]
        print(f"  {what}{', side' if name == LESS else ''} ({WIDTHS[w]} s blocks): {word(up, down, WIDTHS[w])}", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--power", action="store_true")
    ap.add_argument("--score", action="store_true")
    ap.add_argument("--tables", type=int, default=0, help="made-up tables in a row, for a trial")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--method", choices=("fork", "spawn", "forkserver"), help="how workers start")
    ap.add_argument("--only", choices=SETS + (LESS,))
    ap.add_argument("--keep", help="folder for the share kept of every made-up table")
    a = ap.parse_args()
    names = [n for n in (SETS if a.power else SETS + (LESS,)) if a.only in (None, n)]
    for name in names:
        TABLE[name] = Table(name, a.folder)
        gate(name, 2000 if a.power else REAL_TURNS)
    if a.power or a.score:
        with workers(a.procs, a.method) as pool:
            for name in names:
                if a.power:
                    power(pool, name, a.tables or 400)
                else:
                    score(pool, name, a.tables or 5000, a.keep)


if __name__ == "__main__":
    main()

"""How often does a chance comparison say "found" when nothing is there?

Python 3.11+ and NumPy. Run without arguments for the table (about ten
minutes on one core); --quick runs a tenth of the studies. No input files.

    from null_bench import false_alarm, exchanges
    false_alarm(my_test, exchanges)      # my_test(study, rng) -> p value

A study is a list of (date, x, y): one exchange each, x the caller's series
and y the listener's next step. In every world here x and y are drawn apart.
Every p value is one-sided, in the direction a reaction would take, except
for dates, where it is two-sided.
"""
import sys
from math import comb, sqrt

import numpy as np

SETS = 999                                              # chance sets per study
PER_DATE = (17, 10, 10, 7, 6, 6, 6, 4, 2, 2, 2, 2, 1)   # exchanges, S01
# dates per encounter, S02
GROUPS = (1,)*78 + (2,)*25 + (3,)*8 + (4, 5, 5, 7, 7, 7, 8)
LISTED = (.25, .80)  # chance that a call is listed, before and after leaving
FEW, SWAPS = 199, 40  # chance sets and tried swaps per file, for coda types


# ---------------------------------------------------------------- worlds
def ar(rng, n, phi):
    """A series in which each value resembles the last; variance 1."""
    e = rng.standard_normal(n) * sqrt(1 - phi * phi)
    e[0] = rng.standard_normal()
    for i in range(1, n):
        e[i] += phi * e[i - 1]
    return e


def exchanges(rng, effect=0., tempo=False, drift=True, per_date=PER_DATE):
    """Exchanges of two whales on few, unequal dates.

    tempo=False: is a call heard in each 5 s slot (1 or 0)?
    tempo=True: log length of successive codas.
    Constants imitate S01, see experiments/null-bench/measure.py.
    effect: share of silent slots after a call that become calls, or the
    share of the caller's own deviation that the listener copies."""
    out = []
    for date, count in enumerate(per_date):
        day = rng.normal(0, .38, 2)
        for _ in range(count):
            n = int(np.clip(rng.lognormal(np.log(14), .65), 6, 180)) + 1
            line = np.linspace(-.5, .5, n) * drift
            pair = []
            for who in (0, 1):
                if tempo:
                    pair.append(day[who] + rng.normal(0, .36) + .13 * line
                                + .22 * ar(rng, n, .65))
                else:
                    level = (1., .37)[who] + rng.normal(0, .4) - .3 * line
                    slow = ar(rng, n, .8) * sqrt(.9) \
                        + rng.standard_normal(n) * sqrt(.1)
                    pair.append((level + slow > 0).astype(float))
            x, y = pair[0][:-1], pair[1][1:].copy()
            if tempo:
                y += effect * (x - day[0])
            elif effect:
                y[(x > 0) & (rng.random(n - 1) < effect)] = 1
            out.append((date, x, y))
    return out


def tempo(rng, effect=0.):
    return exchanges(rng, effect, tempo=True)


def files(rng, effect=0., count=40, shared=0., smear=0., most=30):
    """Long recordings of unequal weight with 3 to 30 usable turns each.
    Gives (true lag, turned lags from near to far) per file.
    shared: a slow common change that lifts the true lag and fades over
    about four turns. smear: share of a reaction seen one turn away."""
    out = []
    for _ in range(count):
        turns = int(rng.choice((3, 4, 6, 8, 16, 30)))
        turns = min(turns, most)
        weight = rng.lognormal(0, .8)
        value = ar(rng, turns + 1, .3)      # neighbouring turns are alike
        away = np.abs(np.arange(turns + 1) - (turns + 1) // 2)
        order = np.argsort(away, kind="stable")
        value, away = value[order], away[order]
        value = value + shared * np.exp(-away / 4) \
            + effect * (float(smear) ** away)
        out.append((weight * value[0], weight * value[1:]))
    return out


def dives(rng, effect=0., dates=13, listed=LISTED):
    """Calls before and after a whale leaves, unequal dives per date.
    A call is made with chance .4 in either window, +effect after leaving,
    and is listed with a chance that depends on the depth of the tag.
    Gives rows (date, before, after, before2, after2); the last two are the
    same calls listed by a companion's tag that is under water throughout,
    which exists for half of the dives (else -1)."""
    rows = []
    for date in range(dates):
        mood = rng.normal(0, .15)
        for _ in range(int(rng.choice((1, 2, 4, 8)))):
            made = rng.random(2) < np.clip([.4 + mood, .4 + mood + effect],
                                           .02, .98)
            own = made & (rng.random(2) < listed)
            other = made & (rng.random(2) < listed[1])
            if rng.random() < .5:
                other = (-1, -1)
            rows.append((date, *own, *other))
    return np.array(rows, int)


def dated(rng, effect=0., groups=GROUPS):
    """One value per date; dates of one encounter share most of it, and lie
    on the same side of a split of the calendar.
    Gives (encounter, label, value) per date."""
    enc = np.repeat(np.arange(len(groups)), rng.permutation(groups))
    label = rng.permutation(len(groups)) < len(groups) // 2
    value = rng.normal(0, .94, len(groups))[enc] \
        + rng.normal(0, .34, len(enc))
    return enc, label[enc], value + effect * label[enc]


def type_files(rng, effect=0., count=60, kinds=8):
    """Types of successive codas in files, every repeat of a type cut.
    They come in random order; the k-th most common type has weight 1/k.
    Lengths and weights imitate the Balearic files of S782M.
    effect: share of codas that take the type listed after the last one."""
    weight = 1 / np.arange(1, kinds + 1)
    out = []
    while len(out) < count:
        n = int(np.clip(rng.lognormal(np.log(6.5), 1.1), 2, 110))
        x = rng.choice(kinds, n, p=weight / weight.sum())
        for i in np.flatnonzero(rng.random(n) < effect):
            if i:
                x[i] = (x[i - 1] + 1) % kinds
        x = x[np.append(True, x[1:] != x[:-1])]
        if len(x) > 1:
            out.append(x)
    return out


# ----------------------------------------------------------------- nulls
def above(seen, null):
    """The usual p value; ties count against a finding."""
    return (1 + int((null >= seen - 1e-9).sum())) / (len(null) + 1)


def pooled(seen, pools, rng):
    """Sum over units against sums of one random draw from each pool."""
    null = sum(p[rng.integers(len(p), size=SETS)] for p in pools)
    return above(sum(seen), null)


def turns(x, y):
    """Covariance of y with x at every circular shift; shift 0 first."""
    x, y = x - x.mean(), y - y.mean()
    n = len(x)
    return x[(np.arange(n)[:, None] + np.arange(n)) % n] @ y


def level(z):
    """Take a straight line out of a series."""
    t = np.arange(len(z)) - (len(z) - 1) / 2
    z = z - z.mean()
    return z - t * (t @ z) / (t @ t)


def rotate(study, rng, band=1, keep=False):
    """Turn x inside each exchange by a random shift, not nearer to the true
    position than band. keep=True puts the true position into the pool."""
    seen, pools = [], []
    for _, x, y in study:
        c = turns(x, y)
        shift = np.minimum(np.arange(len(c)), len(c) - np.arange(len(c)))
        far = c[shift >= band]
        seen.append(c[0])
        pools.append(np.append(far, c[0]) if keep or not len(far) else far)
    return pooled(seen, pools, rng)


def rotate_band(study, rng):
    """Leaves out shifts under 30 s (six slots)."""
    return rotate(study, rng, band=6)


def rotate_whole(study, rng):
    """All shifts, the true one included."""
    return rotate(study, rng, keep=True)


def by_date(study):
    for d in sorted({e[0] for e in study}):
        some = [e for e in study if e[0] == d]
        yield [e[1] for e in some], [e[2] for e in some]


def rotate_date(study, rng):
    c = [turns(np.concatenate(x), np.concatenate(y))
         for x, y in by_date(study)]
    return pooled([a[0] for a in c], [a[1:] for a in c], rng)


def flips(scores, rng):
    """Flip the sign of whole units; their sizes stay as they are."""
    scores = np.asarray(scores, float)
    return above(scores.sum(),
                 rng.choice((-1, 1), (SETS, len(scores))) @ scores)


def flip_exchanges(study, rng):
    """One score per exchange, slow change taken out of both series."""
    return flips([level(x) @ level(y) for _, x, y in study], rng)


def shuffles(x, y, rng):
    x, y = x - x.mean(), y - y.mean()
    order = rng.permuted(np.tile(np.arange(len(x)), (SETS, 1)), axis=1)
    return x @ y, x[order] @ y


def shuffle_date(study, rng):
    c = [shuffles(np.concatenate(x), np.concatenate(y), rng)
         for x, y in by_date(study)]
    return above(sum(a for a, _ in c), sum(b for _, b in c))


def shuffle_date_units(study, rng):
    """One number per exchange, shuffled inside the date."""
    c = [shuffles(np.array([a.mean() for a in x]),
                  np.array([a.mean() for a in y]), rng)
         for x, y in by_date(study)]
    return above(sum(a for a, _ in c), sum(b for _, b in c))


def shuffle_exchange(study, rng, block=1):
    """Shuffle x inside each exchange in blocks of so many codas."""
    seen, null = 0., np.zeros(SETS)
    for _, x, y in study:
        x, y, n = x - x.mean(), y - y.mean(), len(x)
        part = (np.arange(n) + rng.integers(block, size=(SETS, 1))) // block
        key = np.take_along_axis(rng.random((SETS, n // block + 2)), part, 1)
        null += x[np.argsort(key, axis=1, kind="stable")] @ y
        seen += x @ y
    return above(seen, null)


def turned_files(study, rng):
    return pooled([a for a, _ in study], [b for _, b in study], rng)


def turned_files_kept(study, rng):
    """The true lag goes into the pool it is compared with."""
    return pooled([a for a, _ in study],
                  [np.append(b, a) for a, b in study], rng)


def signs(up, down):
    """One-sided sign test on exact counts."""
    n = up + down
    return sum(comb(n, k) for k in range(up, n + 1)) / 2 ** n if n else 1.


def date_signs(rows, a, b):
    d = [(rows[rows[:, 0] == i][:, b] - rows[rows[:, 0] == i][:, a]).sum()
         for i in np.unique(rows[:, 0])]
    return signs(sum(v > 0 for v in d), sum(v < 0 for v in d))


def sign_dates(rows, rng):
    return date_signs(rows, 1, 2)


def sign_dates_even(rows, rng):
    """Only dives heard equally well before and after."""
    return date_signs(rows[rows[:, 3] >= 0], 3, 4)


def flip_dates_even(rows, rng):
    """The same dives; flip the sign of whole dates, keep their size."""
    rows = rows[rows[:, 3] >= 0]
    day = np.bincount(rows[:, 0], rows[:, 4] - rows[:, 3])
    return flips(day, rng)


def split(label, value, rng):
    label = label - label.mean()
    order = rng.permuted(np.tile(np.arange(len(label)), (SETS, 1)), axis=1)
    return above(abs(label @ value), abs(label[order] @ value))


def permute_dates(study, rng):
    _, label, value = study
    return split(label, value - value.mean(), rng)


def permute_encounters(study, rng):
    enc, label, value = study
    size = np.bincount(enc)
    mean = np.bincount(enc, value) / size
    return split(np.bincount(enc, label) / size, mean - mean.mean(), rng)


def in_a_row(study):
    """All files in one row, -1 around each; their first places and sizes."""
    size = np.array([len(x) for x in study])
    row = np.concatenate([[-1]] + [np.append(x, -1) for x in study])
    return row[None], np.cumsum(size + 1) - size, size


def told(rows):
    """Bits a type tells about the next one, for each row. Pairs of equal
    types and pairs across two files are left out."""
    a, b, k = rows[:, :-1], rows[:, 1:], rows.max() + 1
    use = (a != b) & (a >= 0) & (b >= 0)
    cell = (np.arange(len(rows))[:, None] * k + a) * k + b
    n = np.bincount(cell[use], minlength=len(rows) * k * k)
    n = n.reshape(-1, k, k)
    parts = [(v * np.log2(np.maximum(v, 1))).reshape(len(n), -1).sum(1)
             for v in (n, n.sum(1), n.sum(2), n.sum((1, 2)))]
    return (parts[0] - parts[1] - parts[2] + parts[3]) / n.sum((1, 2))


def shuffle_types(study, rng):
    """Shuffle each file. Equal types can meet; told() drops these pairs."""
    row, first, size = in_a_row(study)
    null = np.repeat(row, FEW, 0)
    for a, n in zip(first, size):
        null[:, a:a + n] = rng.permuted(null[:, a:a + n], axis=1)
    return above(told(row), told(null))


def swap(rows, first, size, rng):
    """Try to swap two places of every file; undo it where equal types meet."""
    rows = rows.copy()
    flat = rows.reshape(-1)
    first = first + np.arange(len(rows))[:, None] * rows.shape[1]
    for _ in range(SWAPS):
        i, j = (first + (rng.random(first.shape) * size).astype(int)
                for _ in range(2))
        a, b = flat[i], flat[j]
        flat[i], flat[j] = b, a
        bad = (flat[i - 1] == b) | (flat[i + 1] == b) \
            | (flat[j - 1] == a) | (flat[j + 1] == a)
        flat[i], flat[j] = np.where(bad, a, b), np.where(bad, b, a)
    return rows


def shuffle_apart(study, rng):
    """Shuffle each file so that equal types never meet. One walk of swaps
    leads away from the data and every chance set walks on from there. Then
    data and sets are exchangeable however few the swaps (Besag and Clifford
    1989); too few cost only power."""
    row, first, size = in_a_row(study)
    start = np.repeat(swap(row, first, size, rng), FEW, 0)
    return above(told(row), told(swap(start, first, size, rng)))


# ----------------------------------------------------------------- bench
def limits(k, n):
    """Wilson 95% limits of a share."""
    p, z = k / n, 1.96
    mid, half = p + z * z / 2 / n, z * sqrt(p * (1 - p) / n + (z / 2 / n)**2)
    return (mid - half) / (1 + z * z / n), (mid + half) / (1 + z * z / n)


def pvalues(test, world, studies=2000, seed=1, **knobs):
    rng = np.random.default_rng(seed)
    return np.array([test(world(rng, **knobs), rng) for _ in range(studies)])


def rates(p):
    """{level: (share of alarms, low, high)}"""
    out = {}
    for a in (.05, .10):
        k = int((p <= a + 1e-9).sum())
        out[a] = (k / len(p), *limits(k, len(p)))
    return out


def false_alarm(test, world, studies=2000, seed=1, **knobs):
    return rates(pvalues(test, world, studies, seed, **knobs))


def honest_power(none, planted):
    """Share of planted studies found at the cut-off that gives at most 5%
    alarms in studies without an effect; None if not even the smallest
    p value is strict enough."""
    cuts = [c for c in np.unique(none) if (none <= c + 1e-9).mean() <= .05]
    return float((planted <= cuts[-1] + 1e-9).mean()) if cuts else None


# name, world, usual null, repaired null, planted effect
BENCH = (
    ("rotation in an exchange, 30 s left out", exchanges,
     rotate_band, rotate_whole, .25),
    ("rotation inside a date", exchanges, rotate_date, rotate_whole, .25),
    ("rotation in an exchange, coda length", tempo,
     rotate, flip_exchanges, .12),
    ("shuffling codas inside an exchange", tempo,
     shuffle_exchange, flip_exchanges, .12),
    ("shuffling codas inside a date", tempo,
     shuffle_date, shuffle_date_units, .25),
    ("turned pairs, 3 to 30 turns a file", files,
     turned_files, turned_files_kept, .5),
    ("sign test over dates", dives, sign_dates, flip_dates_even, .3),
    ("shuffling dates", dated, permute_dates, permute_encounters, .5),
    ("shuffling coda types, repeats cut", type_files,
     shuffle_types, shuffle_apart, .1),
)


def line(name, world, usual, fixed, effect, studies):
    none = [pvalues(t, world, studies) for t in (usual, fixed)]
    some = [pvalues(t, world, studies, seed=2, effect=effect)
            for t in (usual, fixed)]
    cell = [f"{100*v[a][0]:5.1f} ({100*v[a][1]:4.1f}-{100*v[a][2]:4.1f})"
            for v in map(rates, none) for a in (.05, .10)]
    cost = [honest_power(n, s) for n, s in zip(none, some)]
    cost = ["  -" if c is None else f"{100*c:3.0f}" for c in cost]
    raw = [f"{100*rates(s)[.05][0]:3.0f}" for s in some]
    print(f"{name:39s}|" + " |".join(cell) + f" | {' to '.join(cost)}"
          f" | {' to '.join(raw)}", flush=True)


HEAD = (f"{'per cent (95% limits)':39s}|{'usual, .05':>18s} |"
        f"{'usual, .10':>17s} |{'repaired, .05':>17s} |"
        f"{'repaired, .10':>17s} | found at a true 5% | found at p <= .05")

if __name__ == "__main__":
    number = 200 if "--quick" in sys.argv else 2000
    print(f"Made-up worlds, {number} studies a cell\n{HEAD}")
    for row in BENCH:
        line(*row, number)

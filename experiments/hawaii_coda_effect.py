"""Usage: python3 -I experiments/hawaii_coda_effect.py TABLES [--held-out] [--gate | --power SIMS | --mix DATA_DIR | --test]
           [--moves N] [--procs N]

Does a sperm whale change its click pace after another whale's coda? Implements hawaii-coda-effect-plan.md. TABLES holds
one click table per recording, DATE*.npy, as beat_clicks.py makes them: time in 10 us and delay between the two ends of
the array in 0.1 us. Tables of one date are pooled.

Without --held-out only the development dates are read. --gate counts codas, bouts and tracks, and pairs only with the codas moved by minutes. --power plants changes of pace in
such moved pairs. --mix runs the added recordings of beat-pace-mix.sha256. --test runs the self-tests. No flag scores.
"""

import argparse
import multiprocessing
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import array_codas as ac
import beat_pace as bp

STRAY, END = 8, 0.4  # stray clicks at most; ms from the largest delay, straight ahead or astern (both from #1090)
QUIET = 30.0  # s without the start of a coda before a bout
WIDE, WAIT, LEAST = 15.0, 1.0, 8  # s per window, s between the coda's end and the second window, regular intervals
APART, JUMP = 1.0, 0.3  # ms between the directions of A and B; a change of log pace that means missed clicks
MOVE, MOVES, SEED = (60.0, 600.0), 999, 20261222  # s, either way
SMALL = 0.04  # log pace; under half the SD of a whale's own change between two such windows
USED = ("2017-07-16", "2017-07-18", "2017-07-19", "2017-07-31", "2017-08-01", "2017-09-18", "2017-10-28")  # development
DATES, EVENTS = 6, 60  # fewest dates and bouts for a reading


# ---------------------------------------------------------------- one recording


def read(path):
    time, delay = (np.load(path, allow_pickle=False) / (1e5, 1e4)).T
    return time, delay


def tracks(time, delay):
    out = []
    for n, i in enumerate(bp.follow(time, delay)):
        x = bp.Train(n, time[i], delay[i])
        x.z = delay[i][np.append(True, np.diff(time[i]) > bp.REPEAT)]
        out.append(x)
    return out


def runs(time, delay):
    """Runs of three or more clicks as #1090 sorts them; loudness and pitch are not in the table and not needed."""
    return ac.table(np.column_stack([time, np.zeros(len(time)), delay, np.zeros(len(time))]))


def codas(found, delay):
    edge = np.abs(delay).max() - END
    return [(r[0], r[1], r[3]) for r in found if r[5] == "coda" and r[6] <= STRAY and abs(r[3]) <= edge]


def first(some, quiet=QUIET):
    """The first of every bout: no other started in the QUIET s before it."""
    some = sorted(some)
    return [r for i, r in enumerate(some) if not i or r[0] - some[i - 1][0] > quiet]


def triggers(found, calls, what, least):
    """Other sounds, chosen like the codas: the first of a kind after QUIET s, with no coda from QUIET s before to WAIT + WIDE after."""
    starts, out = np.array([c[0] for c in calls]), []
    for r in found:
        if r[5] == what and r[2] >= least and (not out or r[0] - out[-1][0] > QUIET):
            if not ((starts > r[0] - QUIET) & (starts < r[1] + WAIT + WIDE)).any():
                out.append((r[0], min(r[1], r[0] + 2.0), r[3]))
    return out


# ---------------------------------------------------------------- the change of pace


def pace(B, lo, hi):
    """Log median of B's regular intervals inside [lo, hi], NaN with fewer than LEAST."""
    i, j = np.searchsorted(B.t, lo), np.searchsorted(B.t, hi, "right")
    q = B.x[i : max(i, j - 1)][B.ok[i : max(i, j - 1)]]
    return np.log(np.median(q)) if len(q) >= LEAST else np.nan


def changes(trains, events, move=0.0, back=False, only=None):
    """Rows of event number and B's change of log pace. back: the change that ends where the coda starts."""
    lo, hi = np.array([x.t[0] for x in trains]), np.array([x.t[-1] for x in trains])
    out = []
    for n, (t0, t1, way, *half) in enumerate(events):
        t0, t1 = t0 + move, t1 + move
        a, b = (t0 - 2 * WIDE - WAIT, t0 - WIDE) if back else (t0 - WIDE, t1 + WAIT)
        for k in np.flatnonzero((lo < t0 - WAIT) & (hi > b)):
            B = trains[k]
            if only and not only(half, B):
                continue
            near = B.z[slice(*np.searchsorted(B.t, (t0 - WIDE, t0)))]
            if len(near) and abs(np.median(near) - way) >= APART:
                d = pace(B, b, b + WIDE) - pace(B, a, a + WIDE)
                if abs(d) <= JUMP:
                    out.append((n, d))
    return out


def by_event(rows):
    """Mean change per event, over the whales that could be followed."""
    n, d = np.array(rows).reshape(-1, 2).T
    return np.array([d[n == k].mean() for k in np.unique(n)])


# ---------------------------------------------------------------- comparison

_JOB = {}


def one(job):
    """For each recording: sum over events, number of events, number of pairs, with one random move (none if seed < 0)."""
    seed, name, back = job
    rng, out = np.random.default_rng((SEED, max(seed, 0))), []
    for x in _JOB["recordings"]:
        move = 0.0 if seed < 0 else rng.uniform(*MOVE) * rng.choice([-1, 1])
        rows = changes(x["tracks"], x[name], move, back, x.get("only"))
        e = by_event(rows)
        out.append((e.sum(), len(e), len(rows)))
    return out


def together(recordings, name, back, moves, procs):
    """Array of moves by dates by (sum, events, pairs); the first row is the real one, or absent if there is none to see."""
    _JOB["recordings"] = recordings
    with multiprocessing.get_context("fork").Pool(procs) as pool:
        raw = np.array(pool.map(one, [(s, name, back) for s in moves], chunksize=8), float)
    dates = sorted({x["date"] for x in recordings})
    return dates, np.stack([raw[:, [x["date"] == d for x in recordings]].sum(1) for d in dates], 1)


def excess(real, null):
    """Pooled change per event, minus each date's own mean over the moves. Real: dates by 3. Null: moves by dates by 3."""
    base = null[:, :, 0].sum(0) / np.maximum(null[:, :, 1].sum(0), 1)
    part = lambda q: q[..., 0] - q[..., 1] * base
    return part(real).sum(-1) / np.maximum(real[..., 1].sum(-1), 1), part(real)


def verdict(real, null):
    """Effect, p, 95% interval that leaves out one date at a time, and the interval's half width."""
    from scipy.stats import t as student

    seen, part = excess(real, null)
    chance = excess(null, null)[0]
    p = (1 + (np.abs(chance) >= abs(seen)).sum()) / (1 + len(null))
    used = np.flatnonzero(real[:, 1])
    left = np.array([(part.sum() - part[k]) / max(real[:, 1].sum() - real[k, 1], 1) for k in used])
    n = len(used)
    se = np.sqrt((n - 1) / n * ((left - left.mean()) ** 2).sum()) if n > 1 else np.nan
    se = np.nanmax([se, chance.std()])
    half = student.ppf(0.975, max(n - 1, 1)) * se
    return seen, p, half, chance.std()


def reading(real, null, before=None, others=(), floors=True):
    """before and others: verdicts of the change before the coda and after other sounds."""
    seen, p, half, _ = verdict(real, null)
    same = lambda v: v[1] <= 0.05 and v[0] * np.sign(seen) >= abs(seen) / 2  # at least half as large
    if floors and ((real[:, 1] > 0).sum() < DATES or real[:, 1].sum() < EVENTS):
        return "too few cases"
    if p <= 0.05 and half < abs(seen):
        if before and same(before):
            return "already under way"
        return "after any sound" if any(map(same, others)) else "changes after a coda"
    if p > 0.05 and abs(seen) + half <= SMALL:
        return "at most 4%"
    return "undetermined"


# ---------------------------------------------------------------- whole archive


def load(folder, held_out):
    out = []
    for path in sorted(folder.glob("20*.npy")):
        date = path.name[:10]
        if held_out == (date in USED):
            continue
        time, delay = read(path)
        found = runs(time, delay)
        calls = codas(found, delay)
        out.append(
            {
                "date": date,
                "name": path.stem,
                "minutes": time[-1] / 60,
                "tracks": tracks(time, delay),
                "calls": calls,
                "codas": first(calls),
                "clicks": triggers(found, calls, "slow", 4),
                "bursts": triggers(found, calls, "burst", 3),
            }
        )
    return out


def gate(recordings, procs, moves):
    """Nothing here compares a coda with another whale at the same moment."""
    dates, null = together(recordings, "codas", False, range(moves), procs)
    print("date, codas, bouts, tracks, expected bouts and pairs with a second whale (codas moved)")
    for k, d in enumerate(dates):
        some = [x for x in recordings if x["date"] == d]
        n = null[:, k]
        print(
            f"{d} {sum(len(x['calls']) for x in some):5d} {sum(len(x['codas']) for x in some):4d} "
            f"{sum(len(x['tracks']) for x in some):5d} {n[:, 1].mean():6.1f} {n[:, 2].mean():6.1f}"
        )
    sd = excess(null, null)[0].std()
    print(f"all: {null[:, :, 1].sum(1).mean():.1f} bouts, {null[:, :, 2].sum(1).mean():.1f} pairs; SD of the pooled change {sd:.4f}")
    return dates, null


def power(null, sims):
    """Add a change to moved codas, compare with the other moves, and count what the frozen reading says."""
    for size in (0.0, 0.02, 0.03, 0.04, 0.05, 0.07, 0.1):
        got = []
        for k in range(sims):
            real = null[k].copy()
            real[:, 0] += size * real[:, 1]
            got.append(reading(real, np.delete(null, k, 0), floors=False))
        print(f"  change {size:.2f}: " + ", ".join(f"{w} {got.count(w) / sims:.0%}" for w in sorted(set(got))))


def score(recordings, procs, moves):
    seen = {}
    for label, name, back in (
        ("after a coda", "codas", False),
        ("before a coda", "codas", True),
        ("after ordinary clicks", "clicks", False),
        ("after a burst", "bursts", False),
    ):
        dates, both = together(recordings, name, back, range(-1, moves), procs)
        real, null = both[0], both[1:]
        x, p, half, sd = seen[label] = verdict(real, null)
        print(
            f"{label}: {int(real[:, 1].sum())} bouts, {int(real[:, 2].sum())} pairs, {(real[:, 1] > 0).sum()} dates; "
            f"change {x:+.4f} (95% {x - half:+.4f} to {x + half:+.4f}), p {p:.4f}, SD of moves {sd:.4f}"
        )
        if name == "codas":
            part = excess(real, null)[1] / np.maximum(real[:, 1], 1)
            print("   " + ", ".join(f"{d} {v:+.3f} ({int(n)})" for d, v, n in zip(dates, part, real[:, 1], strict=True) if n))
        if label == "after a coda":
            keep = real, null
    print("READING:", reading(*keep, seen["before a coda"], (seen["after ordinary clicks"], seen["after a burst"])))


# ---------------------------------------------------------------- added recordings


def mixtures(data):
    """Recordings added to themselves 13 to 25 minutes later (#1171): codas of one half, tracks of the other."""
    import beat_pace_posthoc as post

    out = []
    for date in bp.HELD_OUT:
        t0, d0 = read(data / "S08K" / f"{date}.npy")
        for later in post.LATER:
            time, delay = read(data / "S08K" / "mix" / f"{date}-{later}.npy")
            own = post.known(time, delay, t0, d0), post.known(time, delay, t0 - 60 * later, d0)
            only = own[0] & ~own[1], own[1] & ~own[0]
            x = []
            for n, i in enumerate(bp.follow(time, delay)):
                B = bp.Train(n, time[i], delay[i])
                B.z = delay[i][np.append(True, np.diff(time[i]) > bp.REPEAT)]
                B.half = post.side((only[0][i].mean(), only[1][i].mean()), post.ALIEN[0])
                x.append(B)
            calls = []
            for t, u, way in codas(runs(time, delay), delay):
                q = (time >= t - 1e-6) & (time <= u + 1e-6) & (np.abs(delay - way) < 0.15)
                calls.append((t, u, way, post.side((only[0][q].mean(), only[1][q].mean()), post.ALIEN[0])))
            other = lambda half, B: half[0] and B.half and half[0] != B.half
            out.append({"date": f"{date}-{later}", "tracks": x, "codas": [c for c in first(calls) if c[3]], "only": other})
    return out


# ---------------------------------------------------------------- self-tests


def herd(rng, push=0.0, whales=5, seconds=3000, calls=40):
    """Whales with wandering pace, each in its own direction, and codas from another; B's intervals grow by push after each."""
    at = np.sort(rng.uniform(100, seconds - 100, calls))
    time, delay = [], []
    for w in range(whales):
        t, x, shift = rng.uniform(0, 1), [], 0.0
        while t < seconds:
            x.append(t)
            shift = 0.98 * shift + rng.normal(0, 0.015)
            on = ((at + 1.5 < t) & (t < at + 20)).any()
            t += 0.6 * np.exp(shift + push * on)
        time.append(np.array(x))
        delay.append(-10 + 4 * w + rng.normal(0, 0.01, len(x)))
    for a in at:
        g = a + np.array([0, 0.2, 0.4, 0.6, 0.8])
        time.append(g)
        delay.append(np.full(5, 12.0))
    time.append(np.array([1.0]))  # the ship's end of the scale
    delay.append(np.array([20.0]))
    time, delay = np.concatenate(time), np.concatenate(delay)
    o = np.argsort(time)
    return time[o], delay[o]


def self_test(procs):
    rng = np.random.default_rng(4)
    assert first([(0, 1, 5), (20, 21, 5), (49, 50, 5), (80, 81, 5)]) == [(0, 1, 5), (80, 81, 5)]
    t, z = herd(rng)
    found = runs(t, z)
    assert len(codas(found, z)) >= 35
    B = bp.Train(0, np.arange(0, 60, 0.5), np.zeros(120))
    B.z = np.zeros(120)
    ev = [(30.0, 31.0, 5.0)]
    assert np.allclose(changes([B], ev), [(0, 0.0)])
    assert changes([B], [(30.0, 31.0, 0.9)]) == []  # too near in direction
    assert changes([B], [(56.0, 57.0, 5.0)]) == []  # not followed for long enough
    assert changes([B], [(3.0, 4.0, 5.0)]) == []
    t2 = np.concatenate([np.arange(0, 31, 0.5), 31 + 0.55 * np.arange(1, 60)])
    B2 = bp.Train(0, t2, np.zeros(len(t2)))
    B2.z = np.zeros(len(t2))
    assert np.allclose(changes([B2], ev)[0][1], np.log(1.1))
    assert np.allclose(changes([B2], ev, back=True)[0][1], 0)
    assert np.allclose(changes([B2], [(20.0, 21.0, 5.0)], move=10.0)[0][1], np.log(1.1))
    gone = np.delete(t2, [5, 12, 21, 50, 70, 71, 80])  # missed clicks are not a change of pace
    B3 = bp.Train(0, gone, np.zeros(len(gone)))
    B3.z = np.zeros(len(gone))
    assert np.allclose(changes([B3], ev)[0][1], np.log(1.1))
    for push, low, high in ((0.0, -0.03, 0.03), (0.08, 0.04, 0.10)):
        some = []
        for k in range(6):
            t, z = herd(np.random.default_rng((5, k)), push)
            some.append({"date": str(k), "tracks": tracks(t, z), "codas": first(codas(runs(t, z), z))})
        _, both = together(some, "codas", False, range(-1, 99), procs)
        x, p, *_ = verdict(both[0], both[1:])
        assert low < x < high and (p > 0.05) == (push == 0), (push, x, p)
    chance = np.zeros((200, 8, 3))  # eight dates of ten bouts each
    chance[:, :, 1:] = 10
    chance[:, :, 0] = rng.normal(0, 0.2, (200, 8))
    for size, before, others, want in (
        (0.1, (0.0, 0.9), (), "changes after a coda"),
        (-0.1, (0.0, 0.9), (), "changes after a coda"),
        (0.1, (0.06, 0.01), (), "already under way"),
        (0.1, (0.01, 0.01), (), "changes after a coda"),
        (0.1, (0.0, 0.9), ((0.0, 0.9), (0.08, 0.01)), "after any sound"),
        (0.0, (0.0, 0.9), (), "at most 4%"),
    ):
        real = chance.mean(0)
        real[:, 0] += 10 * size
        assert reading(real, chance, before, others) == want, (size, want)
    assert reading(chance[0][:5], chance[:, :5]) == "too few cases"
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tables", type=Path)
    ap.add_argument("--held-out", action="store_true")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--power", type=int)
    ap.add_argument("--mix", action="store_true")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--moves", type=int, default=MOVES)
    ap.add_argument("--procs", type=int, default=1)
    a = ap.parse_args()
    if a.test:
        return self_test(a.procs)
    if a.mix:
        _, both = together(mixtures(a.tables), "codas", False, range(-1, a.moves), a.procs)
        x, p, half, sd = verdict(both[0], both[1:])
        return print(f"added recordings: {int(both[0][:, 1].sum())} bouts, change {x:+.4f}, p {p:.4f}, SD of moves {sd:.4f}")
    some = load(a.tables, a.held_out)
    if a.gate or a.power:
        _, null = gate(some, a.procs, a.moves)
        return power(null, a.power) if a.power else None
    score(some, a.procs, a.moves)


if __name__ == "__main__":
    main()

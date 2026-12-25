"""Usage: python3 -I experiments/beat_pace.py DATA_DIR [--gate | --power SIMS | --test] [--only DATE ...] [--procs N]

Do sperm whales that forage side by side keep time with each other? Implements beat-pace-plan.md. DATA_DIR/S08K holds one
table of clicks per encounter, each click with its time and its direction (beat_clicks.py makes them, beat-pace.sha256
pins them). Whales are told apart by direction alone.

--gate follows the whales and prints only what needs no pair of whales at the same time, --power plants effects in pairs
that are minutes apart, --test runs the self-tests, and no flag prints the gate and then scores.
"""

import argparse
import hashlib
import multiprocessing
from collections import defaultdict
from pathlib import Path

import numpy as np

HELD_OUT = ("2017-07-16", "2017-09-18", "2017-10-28")  # scored; 2017-07-31 served to develop the method
Q, R, SIGMAS, CAP, FORGET, LEAST = 0.08, 0.02, 4.0, 0.25, 12.0, 18  # tracker: ms/s^1.5, ms, -, ms, s, clicks
REPEAT, REGULAR, PACE = 0.03, 0.25, (0.3, 2.0)  # s, share of the local median interval, s
APART = 0.5  # ms between two directions; closer whales are not paired, because the tracker could swap their clicks
BIN, WINDOW = 10.0, 6  # s, and bins per window of the beat
ENOUGH, COINCIDE, LAGS, CLIP = 15, 0.015, 6, 4.0  # changes per window, s, clicks, SDs
MACHINE = 0.004  # a train whose intervals change by less than this share is not a whale
CLICKS, JUMP = 5, 0.3  # regular intervals per bin of the pace, and a change that means missed clicks
MOVES, SHIFTS, SEED = (12, 60), 999, 20261222  # bins by which the other whale is moved, either way
ALPHA = 0.05 / 3
SMALL = (3.0, 0.05, 0.03)  # effects too small to forecast: ms, share of A's change, share of A's pace
NAMES = ("beat", "follow", "converge", "beat, nearest only", "together", "forecast gain")
DECIDE = 3  # only the first three have a reading
TWO_SIDED = np.array([n in ("follow", "converge", "together") for n in NAMES])


# ---------------------------------------------------------------- one whale, one direction


def follow(time, delay):
    """Chain clicks by direction alone. Each track predicts its next delay from its last ones and their trend."""
    alive, done = [], []
    for i, (t, z) in enumerate(zip(time, delay, strict=True)):
        best, score = None, 1.0
        for k in alive:
            dt = t - k[0]
            if dt <= FORGET:
                p = k[3] + 2 * dt * k[4] + dt * dt * k[5] + Q * Q * dt**3 / 3
                miss = abs(z - k[1] - k[2] * dt) / min(SIGMAS * (p + R * R) ** 0.5, CAP)
                if miss < score:
                    best, score = k, miss
        if best is None:
            alive.append([t, z, 0.0, R * R, 0.0, R * R, [i]])
        else:
            k, dt = best, t - best[0]
            p = k[3] + 2 * dt * k[4] + dt * dt * k[5] + Q * Q * dt**3 / 3
            c, v = k[4] + dt * k[5] + Q * Q * dt * dt / 2, k[5] + Q * Q * dt
            a, b, off = p / (p + R * R), c / (p + R * R), z - k[1] - k[2] * dt
            k[1], k[2] = k[1] + k[2] * dt + a * off, k[2] + b * off
            k[0], k[3], k[4], k[5] = t, (1 - a) * p, (1 - a) * c, v - b * c
            k[6].append(i)
        if i % 100 == 0:
            done += [k for k in alive if t - k[0] > FORGET]
            alive = [k for k in alive if t - k[0] <= FORGET]
    return [np.array(k[6]) for k in done + alive if len(k[6]) >= LEAST]


class Train:
    """The clicks of one track: which intervals are regular, how each differs from the last, pace and direction by bin."""

    def __init__(self, name, time, delay):
        keep = np.append(True, np.diff(time) > REPEAT)
        self.name, bins = name, (time // BIN).astype(int)
        self.way = {int(b): float(np.median(delay[bins == b])) for b in np.unique(bins)}
        self.set(time[keep])

    def set(self, t):
        self.t = t
        self.x = x = np.diff(t)
        m = np.array([np.median(x[max(0, k - 5) : k + 6]) for k in range(len(x))])
        self.ok = (np.abs(x / m - 1) < REGULAR) & (m > PACE[0]) & (m < PACE[1])
        k = np.flatnonzero(self.ok[1:] & self.ok[:-1]) + 1  # click k lies between two regular intervals
        bins, change = (t // BIN).astype(int), np.log(x[k] / x[k - 1])
        self.windows = []  # number, clicks k, their changes in units of the window's own spread, that spread in ms
        for w in np.unique(bins[k] // WINDOW):
            at = bins[k] // WINDOW == w
            e = change[at] - np.median(change[at])
            spread = 1.4826 * np.median(np.abs(e))
            if at.sum() >= ENOUGH and spread > MACHINE:
                self.windows.append(
                    (int(w), k[at], np.clip(e / spread, -CLIP, CLIP), 1000 * spread * np.median(x[k[at]]))
                )
        self.pace = {}  # log of the median regular interval that starts in a bin
        for b in np.unique(bins[:-1][self.ok]):
            q = self.ok & (bins[:-1] == b)
            if q.sum() >= CLICKS:
                self.pace[int(b)] = float(np.log(np.median(x[q])))

    def phase(self, s):
        """Phase of this whale's click cycle at times s, NaN outside its regular intervals."""
        j = np.searchsorted(self.t, s, "right") - 1
        good = (j >= 0) & (j < len(self.x))
        j = np.where(good, j, 0)
        good &= self.ok[j]
        return np.where(good, 2 * np.pi * (s - self.t[j]) / self.x[j], np.nan)

    def nearest(self, s):
        """Time from each of s to this whale's nearest click."""
        j = np.clip(np.searchsorted(self.t, s), 1, len(self.t) - 1)
        return np.minimum(np.abs(s - self.t[j - 1]), np.abs(s - self.t[j]))


def load(data, date):
    path = data / "S08K" / f"{date}.npy"  # rows of time in 10 us and delay between the hydrophones in 0.1 us
    pinned = dict(x.split()[::-1] for x in Path(__file__).with_name("beat-pace.sha256").read_text().splitlines() if x)
    if hashlib.sha256(path.read_bytes()).hexdigest() != pinned[path.name]:
        raise SystemExit(f"SHA-256 mismatch for {path.name}")
    time, delay = (np.load(path) / (1e5, 1e4)).T
    trains = [Train(n, time[i], delay[i]) for n, i in enumerate(follow(time, delay))]
    return [x for x in trains if x.windows or x.pace]


def pairs(trains, move):
    """Ordered pairs (A, B) of different tracks that share time once A is moved by so many bins."""
    lo, hi = np.array([x.t[0] for x in trains]), np.array([x.t[-1] for x in trains])
    for B in trains:
        for a in np.flatnonzero((lo + move * BIN < B.t[-1]) & (hi + move * BIN > B.t[0])):
            if trains[a] is not B:
                yield trains[a], B


def gap(A, B, first, bins, move):
    """Mean difference in direction (ms) over some bins of B, or zero if A, once moved, is not there."""
    d = [A.way[b - move] - B.way[b] for b in range(first, first + bins) if b in B.way and b - move in A.way]
    return abs(np.mean(d)) if d else 0.0


def copy(A, B):
    """Do ten of twelve intervals of A repeat B's within 1.5 ms, as in an echo?"""
    for m in range(-25, 26):
        i = np.arange(max(0, m), min(len(A.x), len(B.x) + m))
        if len(i) >= 12 and np.convolve(np.abs(A.x[i] - B.x[i - m]) < 0.0015, np.ones(12), "valid").max() > 9.5:
            return True
    return False


# ---------------------------------------------------------------- the statistics


def memory(trains):
    """Mean product of two changes of one whale, by the number of clicks between them."""
    total, n = np.zeros(LAGS + 1), np.zeros(LAGS + 1)
    for _, k, e, _ in (w for B in trains for w in B.windows):
        full = np.full(k[-1] - k[0] + 1, np.nan)
        full[k - k[0]] = e
        for g in range(LAGS + 1):
            two = full[: len(full) - g] * full[g:]
            total[g] += np.nansum(two)
            n[g] += (~np.isnan(two)).sum()
    return total / np.maximum(n, 1)


def beat_terms(A, B, mem, move):
    """Per window of B: score, its expectation without coupling, information (all for a push in ms), changes used, gap in
    direction, B and the window. The score is the squared first harmonic of B's changes over A's phase, so a constant but
    unknown travel time between the two makes no difference."""
    out = []
    for w, k, e, unit in B.windows:
        apart = gap(A, B, w * WINDOW, WINDOW, move)
        if apart < APART:
            continue
        p = A.phase(B.t[k] - move * BIN)
        good = ~np.isnan(p)
        for step in (-1, 0, 1):  # clicks that arrive together at the array may be mistimed
            good &= A.nearest(B.t[k + step] - move * BIN) > COINCIDE
        if good.sum() < ENOUGH:
            continue
        X = np.column_stack([np.cos(p[good]), np.sin(p[good])])
        X -= X.mean(0)
        P, lag = X @ X.T, np.abs(k[good][:, None] - k[good][None, :])
        expected = (P * np.where(lag <= LAGS, mem[np.minimum(lag, LAGS)], 0)).sum()
        score = e[good] @ P @ e[good]
        out.append((score / unit**2, expected / unit**2, (P * P).sum() / unit**4, good.sum(), apart, B.name, w))
    return out


def pace_rows(A, B, move):
    """B's next change of pace, its last change, its pace; A's last change, its pace, its next change (NaN if unknown)."""
    out = []
    for b, now in B.pace.items():
        a = b - move
        if b - 1 in B.pace and b + 1 in B.pace and a in A.pace and a - 1 in A.pace:
            turns = B.pace[b + 1] - now, now - B.pace[b - 1], A.pace[a] - A.pace[a - 1]
            if max(map(abs, turns)) <= JUMP and gap(A, B, b - 1, 2, move) >= APART:
                then = A.pace.get(a + 1, np.nan) - A.pace[a]
                out.append((*turns[:2], now, turns[2], A.pace[a], then if abs(then) <= JUMP else np.nan))
    return out


def amplitude2(beat):
    """Mean squared amplitude of the push from one whale (ms squared). Chance makes it negative as often as positive."""
    return 2 * (beat[:, 0] - beat[:, 1]).sum() / beat[:, 2].sum()


def nearest(beat):
    """For every window of B, only the terms with the whale closest in direction."""
    beat = beat[np.lexsort((beat[:, 4], beat[:, 6], beat[:, 5]))]
    return beat[np.append(True, (np.diff(beat[:, 5]) != 0) | (np.diff(beat[:, 6]) != 0))]


def slope(rows, j):
    """Least-squares slope of B's next change on column j, given B's own last change and pace."""
    rows = rows[~np.isnan(rows[:, j])]
    return np.linalg.lstsq(rows[:, [1, 2, j]], rows[:, 0], rcond=None)[0][2]


def gain(train, test):
    """Share of the squared forecast error on test that A's last change and pace save, with slopes fitted on train."""
    if not len(train):
        return 0.0
    own, both = (
        ((test[:, 0] - test[:, c] @ np.linalg.lstsq(train[:, c], train[:, 0], rcond=None)[0]) ** 2).sum()
        for c in ([1, 2], [1, 2, 3, 4])
    )
    return 1 - both / own


def measure(encounters, moves, skip=(), made=None):
    """All pairs of every encounter, with A moved by the encounter's number of bins. Returns the rows and their table:
    pooled and by encounter, by NAMES. With made, B comes from these altered copies of the tracks."""
    beats, paces = [], []
    for i, (trains, mem) in enumerate(encounters):
        beat, pace = [], []
        for A, B in pairs(trains, moves[i]):
            if not skip or (A.name, B.name) not in skip[i]:
                B = made[i][B.name] if made else B
                beat += beat_terms(A, B, mem, moves[i])
                pace += pace_rows(A, B, moves[i])
        beats.append(np.array(beat).reshape(-1, 7))
        pace = np.array(pace).reshape(-1, 6)
        paces.append(pace - np.nanmean(pace, 0))
    rows = [(np.concatenate(beats), np.concatenate(paces)), *zip(beats, paces, strict=True)]
    saved = [gain(np.concatenate([np.empty((0, 6)), *paces[:i], *paces[i + 1 :]]), p) for i, p in enumerate(paces)]
    saved = [np.average(saved, weights=[len(p) for p in paces]), *saved]  # one encounter left out at a time
    out = [
        (amplitude2(b), slope(p, 3), slope(p, 4), amplitude2(nearest(b)), slope(p, 5), s)
        for (b, p), s in zip(rows, saved, strict=True)
    ]
    return rows, np.array(out)


# ---------------------------------------------------------------- other minutes, and planted effects

_JOB = {}


def draw(rng):
    """For each encounter, a move of 2 to 10 minutes either way."""
    return [int(rng.integers(MOVES[0], MOVES[1] + 1) * rng.choice([-1, 1])) for _ in _JOB["encounters"]]


def moved(seed):
    return measure(_JOB["encounters"], draw(np.random.default_rng(seed)))[1]


def pool(f, jobs, procs):
    with multiprocessing.get_context("fork").Pool(procs) as p:
        return np.array(p.map(f, jobs, chunksize=1))


def null(procs):
    """Moves by (pooled, each encounter) by NAMES."""
    return pool(moved, [SEED + i for i in range(SHIFTS)], procs)


def planted(job):
    """The pooled row of a data set in which every whale is moved in time and then coupled to those it now hears."""
    seed, kind, size = job
    rng = np.random.default_rng(seed)
    moves, made = draw(rng), []
    for (trains, _), move in zip(_JOB["encounters"], moves, strict=True):
        heard = defaultdict(list)
        for A, B in pairs(trains, move):
            heard[B.name].append(A)
        made.append({B.name: couple(kind, B, heard[B.name], move, size, rng) for B in trains})
    return measure(_JOB["encounters"], moves, made=made)[1][0]


def couple(kind, B, heard, move, size, rng):
    """A copy of B that answers every whale heard. beat: A's phase when B clicks lengthens B's interval by up to size ms,
    while the unknown travel time drifts by up to a fifth of a cycle per minute. follow: B's next change of pace gains a
    share of A's last change. converge: it gains a share of A's pace minus B's."""
    new = Train.__new__(Train)
    new.name, new.way, new.t, new.windows, new.pace = B.name, B.way, B.t, B.windows, {}
    if kind == "beat":
        t, drift = B.t, 2 * np.pi * rng.uniform((0, -0.2 / 60), (1, 0.2 / 60), (len(heard), 2))
        for _ in range(3 if heard else 0):  # the phases depend on the pushed times, so settle them in three rounds
            waves = (A.phase(t - move * BIN) + a + b * t for A, (a, b) in zip(heard, drift, strict=True))
            by = sum(np.nan_to_num(np.cos(w)) for w in waves)
            t = B.t + np.append(0, np.cumsum(by[:-1])) * size / 1000
        new.set(t)
        return new
    for b in sorted(B.pace):
        new.pace[b] = B.pace[b]
        if b - 1 in B.pace:
            a, now = b - 1 - move, new.pace[b - 1]
            pull = [
                A.pace[a] - (A.pace[a - 1] if kind == "follow" else now)
                for A in heard
                if a in A.pace and a - 1 in A.pace
            ]
            new.pace[b] = now + B.pace[b] - B.pace[b - 1] + size * sum(pull)
    return new


# ---------------------------------------------------------------- gate, power, score


def prepare(data, dates):
    print("== Whales followed by direction. Nothing here pairs two whales at the same time")
    for date in dates:
        trains = load(data, date)
        windows, mem = [w for x in trains for w in x.windows], memory(trains)
        crowd = np.unique([w for w, *_ in windows], return_counts=True)[1]
        interval = np.percentile(np.concatenate([x.x[x.ok] for x in trains]), (5, 50, 95))
        unit = np.percentile([u for *_, u in windows], (25, 50, 75))
        turns = np.array([x.pace[b + 1] - x.pace[b] for x in trains for b in x.pace if b + 1 in x.pace])
        kept = turns[np.abs(turns) <= JUMP]
        print(
            f"  {date}: {len(trains)} tracks, {len(windows)} whale-minutes, median {np.median(crowd):.0f} and at most {crowd.max()} at once"
        )
        print(
            f"    interval {interval[1]:.3f} s (5-95%: {interval[0]:.2f} to {interval[2]:.2f}); changes by {unit[1]:.0f} ms from one to the next (SD; quartiles {unit[0]:.0f} and {unit[2]:.0f})"
        )
        print(
            f"    correlation with the changes one to {LAGS} clicks later: {' '.join(f'{x:+.2f}' for x in mem[1:] / mem[0])}"
        )
        print(
            f"    change of pace per {BIN:.0f} s {100 * kept.std():.1f}% (SD); {len(kept)} kept, {len(turns) - len(kept)} jumps left out"
        )
        yield trains, mem


def power(sims, procs):
    base = null(procs)
    print(f"== {len(base)} moves of 2 to 10 minutes: mean (SD), pooled; by encounter")
    for j, name in enumerate(NAMES):
        print(f"  {name}: " + "; ".join(f"{y.mean():+.4f} ({y.std():.4f})" for y in base[:, :, j].T))
    print(
        f"== {sims} planted data sets per size: share with p <= {ALPHA:.3f} for {', '.join(NAMES)}; its estimate, 5-95%"
    )
    base = base[:, 0]
    far = np.quantile(np.abs(base - base.mean(0)), 1 - ALPHA, axis=0)
    sizes = {"beat": (1, 1.5, 2, 2.5, 3, 4), "follow": (0.02, 0.03, 0.04, 0.06), "converge": (0.01, 0.02, 0.03, 0.04)}
    for kind, some in sizes.items():
        for i, size in enumerate(some):
            got = pool(planted, [(10**6 * (i + 1) + s, kind, size) for s in range(sims)], procs)
            hit = np.where(TWO_SIDED, np.abs(got - base.mean(0)) > far, got > np.quantile(base, 1 - ALPHA, axis=0))
            low, mid, up = np.quantile(got[:, NAMES.index(kind)], (0.05, 0.5, 0.95))
            print(
                f"  {kind}, {size}{' ms' if kind == 'beat' else ''} from every whale heard:"
                f" {' '.join(f'{h:.2f}' for h in hit.mean(0))}; {mid:+.4f}, {low:+.4f} to {up:+.4f}",
                flush=True,
            )


def score(dates, encounters, procs):
    base = null(procs)
    skip = [{(A.name, B.name) for A, B in pairs(trains, 0) if copy(A, B)} for trains, _ in encounters]
    rows, seen = measure(encounters, [0] * len(encounters), skip=skip)
    print("== Real pairs, copies left out")
    for place, (b, p), s in zip(dates, rows[1:], skip, strict=True):
        print(
            f"  {place}: beat {len(b)} pair-minutes and {b[:, 3].sum():.0f} changes, pace {len(p)} rows; {len(s)} copies"
        )
    print("== Real pairs against pairs 2 to 10 minutes apart: value; mean (SD) of the moves; z and p")
    p, off, sd = np.empty(seen.shape), seen - base.mean(0), base.std(0)
    z = off / np.maximum(sd, 1e-12)
    for j, name in enumerate(NAMES):
        for i, place in enumerate(("pooled", *dates)):
            y = base[:, i, j]
            worse = np.abs(y - y.mean()) >= abs(off[i, j]) if TWO_SIDED[j] else y >= seen[i, j]
            p[i, j] = (1 + worse.sum()) / (1 + len(y))
            print(
                f"  {name}, {place}: {seen[i, j]:+.4f}; {y.mean():+.4f} ({sd[i, j]:.4f}); z {z[i, j]:+.2f}, p {p[i, j]:.4f}"
            )
    limits = max(off[0, 0] + 1.96 * sd[0, 0], 0) ** 0.5, *(np.abs(off[0, 1:DECIDE]) + 1.96 * sd[0, 1:DECIDE])
    print(
        f"  largest effects left at 95%: a push of {limits[0]:.2f} ms, following {limits[1]:.4f}, converging {limits[2]:.4f}"
    )
    for j, name in enumerate(NAMES[:DECIDE]):
        print(f"READING, {name}: {reading(p[0, j], z[:, j], limits[j], SMALL[j])}")


def reading(p, z, limit, small):
    """z: pooled first, then by encounter."""
    if p <= ALPHA:
        return "found" if (z[1:] * np.sign(z[0]) > -1).all() else "undetermined"
    return "too small to forecast" if limit <= small else "undetermined"


# ---------------------------------------------------------------- self-tests


def toy(seed, ms=0.0, n=900):
    """Two whales 2 ms apart in direction. A's phase 90 ms before B's click lengthens B's interval by up to ms."""
    rng = np.random.default_rng(seed)
    a, b = np.cumsum(0.55 * np.exp(0.02 * rng.normal(size=n))), [0.2]
    A = Train(0, a, np.full(n, 3.0))
    for x in 0.49 * np.exp(0.02 * rng.normal(size=n)):
        b.append(b[-1] + x + ms / 1000 * np.nan_to_num(np.cos(A.phase(np.array([b[-1] - 0.09]))[0])))
    return A, Train(1, np.array(b), np.full(n + 1, 5.0))


def self_test():
    rng = np.random.default_rng(0)
    # two directions that drift, scatter 0.02 ms: every click stays with its whale
    t, who = np.sort(rng.uniform(0, 120, 480)), rng.integers(0, 2, 480)
    got = follow(t, np.where(who, -5 + 0.02 * t, 4 - 0.03 * t) + 0.02 * rng.normal(size=480))
    assert len(got) == 2 and all(len(set(who[i])) == 1 for i in got) and sum(map(len, got)) >= 470
    A, B = toy(1)
    assert np.allclose(A.phase((A.t[10:20] + A.t[11:21]) / 2), np.pi) and np.isnan(A.phase(np.array([-1.0]))).all()
    assert (
        np.allclose(A.nearest(A.t[5:9] + 0.01), 0.01)
        and abs(gap(A, B, 0, 6, 0) - 2) < 1e-9
        and gap(A, B, 0, 6, 10**6) == 0
    )
    assert copy(Train(2, B.t + 0.7, np.zeros(len(B.t))), B) and not copy(A, B)
    close = Train(3, A.t, np.full(len(A.t), 4.6))
    assert beat_terms(A, B, memory([B]), 0) and not beat_terms(close, B, memory([B]), 0) and not pace_rows(close, B, 0)
    # without coupling the score has its expected value; a push of 6 ms is found whatever the travel time
    beat = {
        ms: [np.array(beat_terms(*(two := toy(10 + s, ms)), memory([two[1]]), 0)) for s in range(60)] for ms in (0, 6)
    }
    assert abs(np.concatenate(beat[0])[:, 0].sum() / np.concatenate(beat[0])[:, 1].sum() - 1) < 0.1
    assert abs(amplitude2(np.concatenate(beat[0]))) < 1 and amplitude2(np.concatenate(beat[6])) > 9
    assert len(nearest(np.concatenate(beat[0]))) == len({w for b in beat[0] for w in b[:, 6]})
    # the slopes find planted effects
    r = 0.05 * rng.normal(size=(4000, 6))
    r[:, 0] += 0.3 * r[:, 3] - 0.2 * r[:, 1] - 0.1 * r[:, 2]
    assert abs(slope(r, 3) - 0.3) < 0.05 and abs(slope(r, 4)) < 0.05 and 0.04 < gain(r[:2000], r[2000:]) < 0.12
    lone, two = couple("follow", B, [], 0, 0.5, rng), couple("follow", B, [A], 0, 0.5, rng)
    b = next(b for b in sorted(B.pace) if {b, b + 1} <= B.pace.keys() and {b - 1, b} <= A.pace.keys())
    assert np.allclose([lone.pace[k] for k in B.pace], list(B.pace.values()))
    assert np.isclose(two.pace[b + 1] - two.pace[b] - B.pace[b + 1] + B.pace[b], 0.5 * (A.pace[b] - A.pace[b - 1]))
    assert reading(0.01, np.array([3, 1, 1, -0.9]), 9, 2) == "found"
    assert reading(0.01, np.array([-3, -1, -1, 1.1]), 0, 2) == "undetermined"
    assert (
        reading(0.02, np.ones(4), 1.9, 2) == "too small to forecast"
        and reading(0.02, np.ones(4), 2.1, 2) == "undetermined"
    )
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("data", type=Path, nargs="?")
    ap.add_argument("--gate", action="store_true")
    ap.add_argument("--power", type=int, metavar="SIMS")
    ap.add_argument("--test", action="store_true")
    ap.add_argument("--only", nargs="+", default=HELD_OUT, metavar="DATE")
    ap.add_argument("--procs", type=int, default=1)
    args = ap.parse_args()
    if args.test:
        return self_test()
    _JOB["encounters"] = list(prepare(args.data, args.only))
    if args.power:
        power(args.power, args.procs)
    elif not args.gate:
        score(args.only, _JOB["encounters"], args.procs)


if __name__ == "__main__":
    main()

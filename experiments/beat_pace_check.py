"""Independent recount written from the frozen plan without reading the scorer."""

import argparse
import math
import multiprocessing as mp
from dataclasses import dataclass
from itertools import pairwise
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

DATES = ("2017-07-16", "2017-09-18", "2017-10-28")
TICKS = 100_000
BIN = 10 * TICKS
R2 = 0.02**2
Q2 = 0.08**2
THRESHOLD = 0.0167
LAGS = np.arange(7)


def tracks(clicks):
    # State: last observation tick, position, velocity, Cdd, Cdv, Cvv, clicks (including repeats).
    live, done = [], []
    for tick, delay in clicks.tolist():
        cutoff = tick - 12 * TICKS
        best, ratio = None, 1.0
        z = delay * 0.0001
        current = []
        for state in live:
            last, d, v, p, c, w, rows = state
            if last < cutoff:
                if len(rows) >= 18:
                    done.append(rows)
                continue
            current.append(state)
            dt = (tick - last) / TICKS
            pred = d + dt * v
            miss = z - pred
            if abs(miss) >= 0.25:
                continue
            pv = p + dt * (2 * c + dt * (w + dt * Q2 / 3))
            rel = abs(miss) / min(4 * math.sqrt(pv + R2), 0.25)
            if rel < ratio:
                best, ratio = (state, dt, pred, miss, pv), rel
        live = current
        if best is None:
            live.append([tick, z, 0.0, R2, 0.0, R2, [(tick, delay)]])
            continue
        state, dt, pred, miss, pv = best
        c = state[4] + dt * (state[5] + dt * Q2 / 2)
        w = state[5] + dt * Q2
        inv = 1 / (pv + R2)
        state[:6] = tick, pred + pv * inv * miss, state[2] + c * inv * miss, pv * R2 * inv, c * R2 * inv, w - c**2 * inv
        state[6].append((tick, delay))
    return [np.asarray(rows, dtype=np.int64) for rows in done + [state[6] for state in live if len(state[6]) >= 18]]


def without_repeats(row):
    return row[np.r_[True, np.diff(row[:, 0]) > 3000]]


def regular_intervals(ici, strict_ends=False):
    n = ici.size
    result = np.zeros(n, dtype=bool)
    if n >= 11:
        med = np.median(sliding_window_view(ici, 11), axis=1)
        result[5:-5] = is_regular(ici[5:-5], med)
    if not strict_ends:
        for k in (*range(min(5, n)), *range(max(5, n - 5), n)):
            result[k] = is_regular(ici[k], np.median(ici[max(0, k - 5) : k + 6]))
    return result


def is_regular(ici, med):
    return (med >= 0.3 * TICKS) & (med <= 2 * TICKS) & (np.abs(ici - med) <= med / 4)


def group_sorted(index):
    starts = np.r_[0, np.flatnonzero(index[1:] != index[:-1]) + 1, index.size]
    return ((index[lo], slice(lo, hi)) for lo, hi in pairwise(starts) if lo < hi)


def echoes(a, b):
    ta, ia = a.t, a.ici
    tb, ib = b.t, b.ici
    ai = np.flatnonzero((ta[:-12] >= tb[0]) & (ta[:-12] <= tb[-1]))
    if not ai.size:
        return False
    near = np.searchsorted(tb, ta[ai]).clip(1, tb.size - 1)
    near -= ta[ai] - tb[near - 1] <= tb[near] - ta[ai]
    bj = near[:, None] + np.arange(-25, 26)
    keep = (bj >= 0) & (bj <= ib.size - 12)
    ii, jj = np.nonzero(keep)
    aa, bb = ai[ii], bj[ii, jj]
    matches = np.zeros(aa.size, dtype=np.int8)
    for k in range(5):
        matches += np.abs(ia[aa + k] - ib[bb + k]) <= 150
    ok = matches >= 3
    aa, bb, matches = aa[ok], bb[ok], matches[ok]
    for k in range(5, 12):
        matches += np.abs(ia[aa + k] - ib[bb + k]) <= 150
    return np.any(matches >= 10)


@dataclass
class Train:
    t: np.ndarray
    ici: np.ndarray
    regular: np.ndarray


@dataclass
class Segment:
    track: int
    k: np.ndarray
    t: np.ndarray
    e: np.ndarray
    spread_ms: float


def rho_for(e, sums, counts):
    valid = np.isfinite(e)
    e = np.where(valid, e, 0)
    for lag in LAGS:
        n = len(e) - lag
        sums[lag] += np.dot(e[:n], e[lag:])
        counts[lag] += np.count_nonzero(valid[:n] & valid[lag:])


class Encounter:
    def __init__(self, click_table, strict_ends=False):
        rows = [(raw, without_repeats(raw)) for raw in tracks(click_table)]
        rows = [(raw, train) for raw, train in rows if len(train) >= 18]
        nbins = int(click_table[-1, 0]) // BIN + 1
        self.trains = []
        self.windows = [[] for _ in range((nbins + 5) // 6)]
        self.head = np.full((len(rows), nbins), np.nan)
        self.pace = np.full_like(self.head, np.nan)
        self.occupied = self.whales = self.changes = 0
        sums, counts = np.zeros(7), np.zeros(7, dtype=int)
        for i, (raw, row) in enumerate(rows):
            t = row[:, 0]
            ici = np.diff(t)
            regular = regular_intervals(ici, strict_ends)
            self.trains.append(Train(t, ici, regular))
            bins = t // BIN
            for b, sl in group_sorted(raw[:, 0] // BIN):
                self.head[i, b] = np.median(raw[sl, 1]) * 0.0001
            self.occupied += np.count_nonzero(np.diff(bins // 6)) + 1
            ri = ici[regular]
            for b, sl in group_sorted(bins[:-1][regular]):
                if sl.stop - sl.start >= 5:
                    self.pace[i, b] = np.log(np.median(ri[sl]) / TICKS)
            k = 1 + np.flatnonzero(regular[:-1] & regular[1:])
            y = np.log(ici[k] / ici[k - 1])
            e = np.full(t.size, np.nan)
            for win, sl in group_sorted(bins[k] // 6):
                if sl.stop - sl.start < 15:
                    continue
                v = y[sl] - np.median(y[sl])
                u = 1.4826 * np.median(np.abs(v))
                if u <= 0.004:
                    continue
                j = k[sl]
                unit = u * np.median(ici[j]) * (1000 / TICKS)
                e[j] = np.clip(v / u, -4, 4)
                self.windows[win].append(Segment(i, j, t[j[:, None] + [-1, 0, 1]], e[j], unit))
                self.whales += 1
                self.changes += j.size
            rho_for(e, sums, counts)
        self.rho = np.divide(sums, counts, out=np.zeros_like(sums), where=counts > 0)
        self.echo = np.zeros((len(rows), len(rows)), dtype=bool)
        live = []
        for i in sorted(range(len(rows)), key=lambda j: self.trains[j].t[0]):
            a = self.trains[i]
            live = [j for j in live if self.trains[j].t[-1] >= a.t[0]]
            for j in live:
                b = self.trains[j]
                if echoes(a, b) or echoes(b, a):
                    self.echo[i, j] = self.echo[j, i] = True
            live.append(i)
        have_head = np.isfinite(self.head)
        self.active = [np.flatnonzero(np.any(have_head[:, max(0, b) : b + 6], axis=1)) for b in range(-5, nbins)]
        self.delta = np.full_like(self.pace, np.nan)
        self.delta[:, 1:] = np.diff(self.pace, axis=1)
        self.delta[np.abs(self.delta) > 0.3] = np.nan
        available = np.isfinite(self.delta)
        self.btrack, self.bbin = np.nonzero(available[:, :-1] & available[:, 1:])
        self.follow_bin, self.follow_track = np.nonzero(available.T)
        self.together_bin, self.together_track = np.nonzero(available[:, 1:].T)

    def beat(self, shift):
        total, nearest = np.zeros(6), np.zeros(6)
        nbins = self.head.shape[1]
        for win, segments in enumerate(self.windows):
            a0 = win * 6 - shift
            if not segments or a0 < -5 or a0 >= nbins:
                continue
            lo, hi = max(0, a0), min(nbins, a0 + 6, nbins - shift)
            ids = self.active[a0 + 5]
            if lo >= hi or not ids.size:
                continue
            a = self.head[ids, lo:hi]
            for seg in segments:
                diff = a - self.head[seg.track, lo + shift : hi + shift]
                n = np.count_nonzero(np.isfinite(diff), axis=1)
                gap = np.abs(np.nansum(diff, axis=1))
                allowed = ids != seg.track
                if shift == 0:
                    allowed &= ~self.echo[seg.track, ids]
                candidates = np.flatnonzero((n > 0) & (gap >= 0.5 * n) & allowed)
                if not candidates.size:
                    continue
                close = candidates[np.argmin(gap[candidates] / n[candidates])]
                for j in candidates:
                    result = score(self.trains[ids[j]], seg, shift * BIN, self.rho)
                    if result is not None:
                        total += result
                        if j == close:
                            nearest += result
        return total, nearest

    def pace_rows(self, shift, together=False):
        abins, atracks = (self.together_bin, self.together_track) if together else (self.follow_bin, self.follow_track)
        starts = np.searchsorted(abins, self.bbin - shift)
        stops = np.searchsorted(abins, self.bbin - shift, side="right")
        count = stops - starts
        j = np.repeat(np.arange(count.size), count)
        k = np.arange(j.size) + (stops - np.cumsum(count))[j]
        b, t = self.btrack[j], self.bbin[j]
        a, s = atracks[k], t - shift
        diff = self.head[a, s] - self.head[b, t]
        both = s > 0
        prev = np.full_like(diff, np.nan)
        prev[both] = self.head[a[both], s[both] - 1] - self.head[b[both], t[both] - 1]
        gap = np.where(np.isfinite(prev), (diff + prev) / 2, diff)
        ok = (np.abs(gap) >= 0.5) & (a != b)
        if shift == 0:
            ok &= ~self.echo[b, a]
        b, t, a, s = b[ok], t[ok], a[ok], s[ok]
        features = [self.delta[b, t + 1], self.delta[b, t], self.pace[b, t], self.delta[a, s + together]]
        if not together:
            features.append(self.pace[a, s])
        x = np.column_stack(features)
        if x.size:
            x -= x.mean(axis=0)
        return x.T @ x, len(x)

    def measure(self, shift):
        beat, nearest = self.beat(shift)
        pace, n = self.pace_rows(shift)
        together, _ = self.pace_rows(shift, True)
        return beat, nearest, pace, together, n


def score(a, b, offset, rho):
    q = b.t - offset
    after = np.searchsorted(a.t, q, side="right")
    lo, hi = (after - 1).clip(0, len(a.t) - 1), after.clip(0, len(a.t) - 1)
    left, right = q - a.t[lo], a.t[hi] - q
    safe = np.minimum(np.abs(left), np.abs(right)).min(axis=1) > 1500
    end = after[:, 1]
    use = safe & (end > 0) & (end < len(a.t)) & a.regular[lo[:, 1].clip(0, len(a.ici) - 1)]
    n = np.count_nonzero(use)
    if n < 15:
        return None
    base = lo[use, 1]
    phase = np.exp(2j * np.pi * left[use, 1] / a.ici[base])
    phase -= phase.mean()
    observed = abs(np.dot(phase, b.e[use])) ** 2
    k = b.k[use]
    x = np.zeros(k[-1] - k[0] + 1, dtype=complex)
    x[k - k[0]] = phase
    # The lag sum involves only nearby clicks; the Gram norm uses the two phase columns instead of N² entries.
    ss = np.vdot(phase, phase).real
    expected = rho[0] * ss + 2 * sum(rho[l] * np.vdot(x[:-l], x[l:]).real for l in LAGS[1:])
    norm2 = (ss**2 + abs(np.dot(phase, phase)) ** 2) / 2
    u2 = b.spread_ms**2
    return np.array([observed, expected, 2 * (observed - expected) / u2, norm2 / u2**2, 1, n])


def coeff(g, use):
    return np.linalg.lstsq(g[1:use, 1:use], g[1:use, 0], rcond=None)[0]


def stats(beat, gram, together):
    return np.array([beat[2] / beat[3], *coeff(gram, 5)[2:], beat[0] / beat[1], coeff(together, 4)[2]])


def forecast(grams):
    saved, baseline = 0.0, 0.0
    total = sum(grams)
    per_date = []
    for gram in grams:
        train = total - gram
        short = np.r_[1, -coeff(train, 3)]
        full = np.r_[1, -coeff(train, 5)]
        base = short @ gram[:3, :3] @ short
        full_err = full @ gram @ full
        saved += base - full_err
        baseline += base
        per_date.append((base - full_err) / base)
    return np.r_[saved / baseline, per_date]


def self_check():
    rng = np.random.default_rng(4451)
    a_t = np.arange(11000) * 44_511
    a = Train(a_t, np.diff(a_t), np.ones(a_t.size - 1, dtype=bool))
    totals = np.zeros((2, 4))
    for i in range(60):
        t = 50_000 * (i * 160 + np.arange(153)) + rng.integers(-3000, 3001, size=153)
        k = np.arange(1, t.size - 1)
        lag = t[k] % a_t[1]
        noise = rng.normal(size=k.size)
        for model in range(2):
            e = noise + model * 0.65 * np.cos(2 * np.pi * lag / a_t[1])
            segment = Segment(0, k, t[k[:, None] + [-1, 0, 1]], e, 10.0)
            result = score(a, segment, 0, np.r_[1.0, np.zeros(6)])
            if result is not None:
                totals[model] += result[:4]
    null, planted = totals[:, 0] / totals[:, 1]
    assert 0.8 < null < 1.2 and planted > 3, (null, planted)
    null_size, planted_size = totals[:, 2] / totals[:, 3]
    assert abs(null_size) < planted_size / 10
    delays = np.column_stack((np.arange(24) * 48_015, np.full(24, 2000)))
    duplicate = np.array([[48_016, 2000]])
    result = tracks(np.insert(delays, 2, duplicate, axis=0))
    assert len(result) == 1 and len(result[0]) == 25 and np.array_equal(without_repeats(result[0]), delays)
    ici = np.r_[np.full(11, 50_000), 100_000, np.full(11, 50_000)]
    assert np.flatnonzero(~regular_intervals(ici)).tolist() == [11]
    assert np.flatnonzero(regular_intervals(ici, strict_ends=True)).tolist() == [*range(5, 11), *range(12, 18)]


def compare(real, null, per_z=None):
    mean, sd = null.mean(axis=0), null.std(axis=0, ddof=1)
    values, center, stdev = real[:3], mean[:3], sd[:3]
    diff = values - center
    tails = np.column_stack((null[:, 0] >= values[0], np.abs(null[:, 1:3] - center[1:]) >= np.abs(diff[1:])))
    p = (1 + tails.sum(axis=0)) / (len(null) + 1)
    beat_bound = np.sqrt(max(0, real[0] - np.quantile(null[:, 0], 0.05)))
    pace_bounds = np.abs(real[1:3] - np.quantile(null[:, 1:3], [0.025, 0.975], axis=0)).max(axis=0)
    upper = np.r_[beat_bound, pace_bounds]
    opposed = np.zeros(3, dtype=bool) if per_z is None else np.any(per_z * np.sign(diff) <= -1, axis=0)
    z = np.divide(diff, stdev, out=np.zeros_like(diff), where=stdev > 0)
    for i, name in enumerate(("beat", "follow", "converge")):
        if p[i] <= THRESHOLD and not opposed[i]:
            reading = "found" if i else "found (conditional on detector control)"
        elif p[i] > THRESHOLD and upper[i] <= (3, 0.05, 0.03)[i]:
            reading = "too small to forecast"
        else:
            reading = "undetermined"
        print(
            f"  {name:8} real={values[i]:+.8g} moves={center[i]:+.8g} SD={stdev[i]:.8g} "
            f"z={z[i]:+.8g} p={p[i]:.8g} upper95={upper[i]:.8g}{' ms' if not i else ''}: {reading}"
        )
    print(f"  beat ratio (descriptive)={real[3]:.8g} moves={mean[3]:.8g} SD={sd[3]:.8g}")
    print(f"  together (descriptive)={real[4]:+.8g} moves={mean[4]:+.8g} SD={sd[4]:.8g}")
    return z


def solve_date(args):
    path, shifts, strict_ends = args
    clicks = np.load(path, allow_pickle=False)
    assert clicks.dtype == np.int32 and clicks.ndim == 2 and clicks.shape[1] == 2
    assert clicks[0, 0] >= 0 and np.all(clicks[1:, 0] >= clicks[:-1, 0])
    enc = Encounter(clicks, strict_ends)
    cases = {int(s): enc.measure(s) for s in np.r_[0, np.unique(shifts)]}
    echo_count = np.count_nonzero(enc.echo) // 2
    return (len(clicks), len(enc.trains), enc.occupied, enc.whales, enc.changes, echo_count), cases


def describe(label, true, moved, z=None):
    print(label)
    real, near, gram, together, _ = true
    null = np.array([stats(beat, g, t) for beat, _, g, t, _ in moved])
    near_null = np.array([n[0] / n[1] for _, n, _, _, _ in moved])
    nearest = near[0] / near[1]
    answer = compare(stats(real, gram, together), null, z)
    print(
        f"  nearest beat ratio (descriptive)={nearest:.8g} moves={near_null.mean():.8g} SD={near_null.std(ddof=1):.8g}"
    )
    return answer


def pool_cases(cases):
    return tuple(map(sum, zip(*cases)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data_dir", type=Path)
    parser.add_argument("--moves", type=int, default=199)
    parser.add_argument("--procs", type=int, default=3, choices=range(1, 5))
    parser.add_argument(
        "--strict-ends", action="store_true", help="drop intervals without five neighbors on both sides"
    )
    parser.add_argument("--dates", nargs="+", default=DATES, metavar="DATE")
    args = parser.parse_args()
    if args.moves < 2:
        parser.error("--moves must be at least 2")
    self_check()
    seed = 894221
    rng = np.random.default_rng(seed)
    shape = (len(args.dates), args.moves)
    shifts = rng.integers(12, 61, size=shape) * rng.choice([-1, 1], size=shape)
    inputs = [(args.data_dir / "S08K" / f"{date}.npy", s, args.strict_ends) for date, s in zip(args.dates, shifts)]
    if args.procs == 1:
        results = list(map(solve_date, inputs))
    else:
        with mp.get_context("fork").Pool(args.procs) as pool:
            results = pool.map(solve_date, inputs)
    print(f"Independent recount; self-checks passed; {args.moves} moves, seed {seed}, threshold {THRESHOLD}")
    print(f"Track ends: {'strict 11 intervals' if args.strict_ends else 'cut at the ends'}. Beat tested in signed ms².")
    print("Pair-minutes and changes used are ordered beat contributions; whale-minutes are normalized before pairing.")
    real, moved, z = [], [], []
    for date, (counts, cases), ss in zip(args.dates, results, shifts):
        clicks, track_count, occupied, whales, changes, echo_count = counts
        case = cases[0]
        null = [cases[s] for s in ss]
        real.append(case)
        moved.append(null)
        print(
            f"{date}: clicks={clicks} tracks={track_count} occupied whale-minutes={occupied} whale-minutes={whales} "
            f"normalized changes={changes} pair-minutes={int(case[0][4])} changes used={int(case[0][5])} "
            f"pace rows={case[4]} echo pairs={echo_count}"
        )
        z.append(describe("  Compared with moves:", case, null))
    describe("Pooled:", pool_cases(real), [pool_cases(cases) for cases in zip(*moved)], np.array(z))
    if len(real) > 1:
        gains = forecast([case[2] for case in real])
        null_gains = np.vstack([forecast([case[2] for case in cases]) for cases in zip(*moved)])
        for label, item, mu, sigma in zip(
            ("Pooled", *args.dates), gains, null_gains.mean(axis=0), null_gains.std(axis=0, ddof=1)
        ):
            print(f"{label} forecast gain (descriptive)={item:+.8g} moves={mu:+.8g} SD={sigma:.8g}")
    print("Detector control requires superposed audio and rerunning the detector; not done with click tables.")


if __name__ == "__main__":
    main()

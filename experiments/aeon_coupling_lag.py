"""Usage: python3 -s -E experiments/aeon_coupling_lag.py CLICKS_DIR FILES.csv --out SUMS.npz WHAT [--worlds N] [--sizes MS ...] [--procs N]
       WHAT: never            files of two encounters laid over each other, so that no whale can have heard the other
             push:LO:HI       every A of a file turned by 90 s or more, B pushed at the whale, whales LO to HI km from the recorder
             check            ten such pairs of files, written as a table for whoever writes the scorer anew
             real             the pairs at the same moment; on held-out files only with --public, after this plan is public
       python3 -s -E experiments/aeon_coupling_lag.py --test CLICKS_DIR   # against beat_pace.py and aeon_coupling.py

The score of aeon-coupling-plan.md for one alignment of the whales of a file and for its 24 slides of 5 to 60 s. The search over
the lag and the kernel come from the programs behind #1545's score table, the slides from its test of surrogates. New: every
time is a whole number of samples and every limit is compared in whole numbers, and pairs near in pace are left out.
"""

import argparse
import csv
import multiprocessing
import sys
from collections import defaultdict
from pathlib import Path

import numpy as np
from numba import njit

sys.path.insert(0, str(Path(__file__).resolve().parent))
import aeon_coupling as ac
import beat_pace as bp
from aeon_coupling_score import encounters

FS, MINUTE, BIN = ac.FS, 60 * ac.FS, 10 * ac.FS
SLIDES = np.array([0, *(s * q for q in range(5, 61, 5) for s in (1, -1))])  # s; the first is the alignment itself
STEP = 3200  # samples between two places of the lag, 0.2 s
PUSH, VAR = 2.2, 6.0  # ms, the push of the likelihood; variance of the excess in units of its information
AWAY = 9  # bins of 10 s: least turn for planted pushes, so that no slide comes nearer than 30 s to the real moment
BINS = 60  # of 10 s; no file is longer
READ = {}  # path: whales of the files read so far
COLUMNS = ("score", "beat x information", "information", "pair-minutes", "square of the excess", "its information")


def staying(places=21):
    """Chances of the lag's place 0 to 8 minutes later: in one minute it stays (0.7) or moves to a neighbour (0.15 each)."""
    p = np.eye(places) * 0.7 + np.eye(places, k=1) * 0.15 + np.eye(places, k=-1) * 0.15
    return np.array([np.linalg.matrix_power(p / p.sum(1, keepdims=True), i) for i in range(9)])


POWERS = staying()  # from 0 to 4 s


@njit(cache=True)
def median2(x):
    """Twice the median of whole numbers."""
    y = np.sort(x)
    n = len(y)
    return y[(n - 1) // 2] + y[n // 2]


@njit(cache=True)
def regular(t):
    """Intervals, and which are regular: within a quarter of the median of the eleven around, that median 0.3 to 2 s."""
    x, near = np.diff(t), np.empty(11, np.int64)
    ok = np.zeros(len(x), np.bool_)
    for k in range(len(x)):
        n = 0
        for j in range(max(0, k - 5), min(len(x), k + 6)):  # sorted by insertion
            i = n
            while i > 0 and near[i - 1] > x[j]:
                near[i] = near[i - 1]
                i -= 1
            near[i] = x[j]
            n += 1
        m = near[(n - 1) // 2] + near[n // 2]
        ok[k] = 4 * abs(2 * x[k] - m) < m and 9600 < m < 64000
    return x, ok


@njit(cache=True)
def nearest(t, s):
    j = min(max(np.searchsorted(t, s), 1), len(t) - 1)
    return min(abs(s - t[j - 1]), abs(t[j] - s))


@njit(cache=True)
def echo(a, b, middle):
    """At least a fifth of the clicks of the sparser train have a click of the other at one lag, up to 3 s, that drifts by up
    to 6 ms/s, all within 5 ms. Whole numbers: lags in 1/10,000 of a sample, drifts in steps of 0.1 ms/s."""
    few = min(len(a), len(b))
    if few < 5:
        return False
    lag, at, n = np.empty(len(a) * len(b), np.int64), np.empty(len(a) * len(b), np.int64), 0
    for i in range(len(b)):
        for j in range(np.searchsorted(a, b[i] - 48000), len(a)):
            if a[j] > b[i] + 48000:
                break
            lag[n], at[n] = 10000 * (b[i] - a[j]), b[i] - middle
            n += 1
    lag, at = lag[:n], at[:n]
    if 5 * n < few:
        return False
    wide, off, maybe = 800000 + 4 * MINUTE // 2, 600000000, False  # cells wide enough for the four drifts between two coarse ones
    for s in range(-60, 61, 4):
        cell = np.zeros(2 * off // wide + 3, np.int64)
        for i in range(n):
            cell[(lag[i] - s * at[i] + off) // wide + 1] += 1
        if 5 * (cell[:-1] + cell[1:]).max() >= few:
            maybe = True
            break
    if not maybe:
        return False
    for s in range(-60, 61):
        z = np.sort(lag - s * at)
        hi = 0
        for i in range(n):
            while hi < n and z[hi] <= z[i] + 800000:
                hi += 1
            if 5 * (hi - i) >= few:
                return True
    return False


@njit(cache=True)
def pair(ta, la, seam, wa, slide, tb, lb, wb, mem, var, powers, out):
    """Adds one ordered pair, A's clicks slide seconds later, to out (COLUMNS). seam: sample in A across which an interval never
    happened, or -1. wa, wb: directions by 10 s, first number 9 where there is none."""
    ta = ta + slide * FS
    a, b, right = np.ones(len(ta), np.bool_), np.ones(len(tb), np.bool_), 0
    for i in range(len(tb)):  # the detector keeps the louder of two clicks within 8 ms
        while right < len(ta) and ta[right] < tb[i]:
            right += 1
        j = min(max(right, 1), len(ta) - 1)
        if tb[i] - ta[j - 1] < ta[j] - tb[i]:
            j -= 1
        if abs(tb[i] - ta[j]) <= 128:
            if lb[i] < la[j]:
                b[i] = False
            else:
                a[j] = False
    ta, tb = ta[a], tb[b]
    if len(ta) < 18 or len(tb) < 18:
        return
    (xa, oa), (xb, ob) = regular(ta), regular(tb)
    if seam >= 0:
        j = np.searchsorted(ta, seam + slide * FS) - 1
        if 0 <= j < len(oa):
            oa[j] = False
    ks = np.flatnonzero(ob[1:] & ob[:-1]) + 1
    places = powers.shape[1]
    p, total, last = np.ones(places) / places, 0.0, -1
    for w in range(BINS // 6):
        lo, hi = w * MINUTE, (w + 1) * MINUTE
        k = ks[(tb[ks] >= lo) & (tb[ks] < hi)]
        if len(k) < 15:
            continue
        change = np.log(xb[k] / xb[k - 1])
        e = change - np.median(change)
        spread = 1.4826 * np.median(np.abs(e))
        if not spread > 0.004:
            continue
        e, unit = np.minimum(np.maximum(e / spread, -4.0), 4.0), spread * median2(xb[k]) / 2 / 16
        turn, m = 0.0, 0
        for q in range(6 * w, 6 * w + 6):
            r = (10 * q + 5 - slide) // 10
            if 0 <= r < BINS and wa[r, 0] < 5 and wb[q, 0] < 5:
                turn += np.degrees(np.arccos(min(1.0, max(-1.0, (wa[r] * wb[q]).sum()))))
                m += 1
        if m == 0 or turn / m < 15:
            continue
        ia, ib = xa[oa & (ta[:-1] >= lo) & (ta[:-1] < hi)], xb[ob & (tb[:-1] >= lo) & (tb[:-1] < hi)]
        if len(ia) == 0 or len(ib) == 0:
            continue
        pa, pb = median2(ia), median2(ib)
        if 20 * abs(pb - pa) < pa or 4 * pb >= 7 * pa:  # B's interval within 5% of A's, or 1.75 times it or more
            continue
        n = len(k)
        far = np.ones(n, np.bool_)
        for i in range(n):
            far[i] = min(nearest(ta, tb[k[i] - 1]), nearest(ta, tb[k[i]]), nearest(ta, tb[k[i] + 1])) > 240
        D, I, some = np.zeros(places), np.zeros(places), False
        c, s, good = np.zeros(n), np.zeros(n), np.zeros(n, np.bool_)
        for g in range(places):
            m = 0
            j = np.searchsorted(ta, tb[k[0]] - STEP * g, side="right") - 1
            for i in range(n):
                q = tb[k[i]] - STEP * g
                while j + 1 < len(ta) and ta[j + 1] <= q:
                    j += 1
                good[i] = far[i] and 0 <= j < len(xa) and oa[j]
                if good[i]:
                    phase = 2 * np.pi * (q - ta[j]) / xa[j]
                    c[i], s[i] = np.cos(phase), np.sin(phase)
                    m += 1
            if m < 15:
                continue
            some = True
            mc, ms = c[good].sum() / m, s[good].sum() / m
            ec = es = cc = ss = cs = chance = 0.0
            for i in range(n):
                if not good[i]:
                    continue
                u, v = c[i] - mc, s[i] - ms
                ec, es, cc, ss, cs = ec + e[i] * u, es + e[i] * v, cc + u * u, ss + v * v, cs + u * v
                chance += mem[0] * (u * u + v * v)
                for j in range(i + 1, n):
                    if k[j] - k[i] > 6:
                        break
                    if good[j]:
                        chance += 2 * mem[k[j] - k[i]] * (u * (c[j] - mc) + v * (s[j] - ms))
            D[g], I[g] = (ec * ec + es * es - chance) / unit**2, (cc * cc + ss * ss + 2 * cs * cs) / unit**4
        if not some or echo(ta[(ta >= lo) & (ta < hi)], tb[(tb >= lo) & (tb < hi)], lo + MINUTE // 2):
            continue
        weight = min(1.0, (unit / 8) ** 4)
        D, I = weight * np.minimum(D, 6 * np.sqrt(I)), weight * I
        L = PUSH**2 / (2 * var) * D - PUSH**4 / (8 * var) * I
        if last >= 0:
            p = np.dot(p, powers[min(8, w - last)])
        last, most = w, L.max()
        p = p * np.exp(L - most)
        total += most + np.log(p.sum())
        p /= p.sum()
        out[1] += 2 * D[0]
        out[2] += I[0]
        out[3] += 1
        out[4] += D[0] ** 2
        out[5] += weight * I[0]
    out[0] += total


# ---------------------------------------------------------------- whales


class Whale:
    """name, t (samples), level (dB), way (direction by 10 s), seam. push() also reads seconds, intervals and regular ones."""

    def __init__(self, name, t, level, way, seam=-1):
        self.name, self.t, self.level, self.way, self.seam = name, t, level, way, seam


@njit(cache=True)
def minutes(t):
    """The minutes in which a whale can be measured: 15 changes between regular intervals, and no machine."""
    x, ok = regular(t)
    out = [-1]
    ks = np.flatnonzero(ok[1:] & ok[:-1]) + 1
    for w in range(BINS // 6):
        k = ks[(t[ks] >= w * MINUTE) & (t[ks] < (w + 1) * MINUTE)]
        if len(k) >= 15:
            e = np.log(x[k] / x[k - 1])
            if 1.4826 * np.median(np.abs(e - np.median(e))) > 0.004:
                out.append(w)
    return out[1:]


def whales(path):
    """The tracks of a file (or of a table of clicks) without those that repeat a longer one, and the number of whole 10 s."""
    if isinstance(path, Path) and path in READ:
        return READ[path]
    z = np.load(path) if isinstance(path, Path) else {"c": path, "seconds": 0}
    x, out, c = [], [], z["c"]
    for q in (ac.train(n, c[i]) for n, i in enumerate(ac.follow(c[:, 0], c[:, 4:]))):
        if q.ratio < ac.SPERM:
            continue
        t = np.rint(q.raw[:, 0] * FS).astype(np.int64)
        keep, way = np.append(True, np.diff(t) > 480), np.full((BINS, 3), 9.0)
        for b, v in q.way.items():
            way[b] = v
        x.append(Whale(q.name, t[keep], q.raw[keep, 1], way))
    part = lambda A, w: A.t[(A.t >= w * MINUTE) & (A.t < (w + 1) * MINUTE)]  # noqa: E731
    seen = {A.name: set(minutes(A.t)) for A in x}
    for B in sorted(x, key=lambda q: (-len(q.t), q.name)):
        for A in out:
            both = seen[A.name] & seen[B.name]
            if both and 2 * sum(echo(part(A, w), part(B, w), w * MINUTE + MINUTE // 2) for w in both) >= len(both):
                break
        else:
            out.append(B)
    return sorted((A for A in out if seen[A.name]), key=lambda q: q.name), int(float(z["seconds"]) // 10)


def turned(A, by, bins):
    """A's clicks by x 10 s later inside the first bins x 10 s, those past the end put at the start."""
    i = A.t < bins * BIN
    t = (A.t[i] + by * BIN) % (bins * BIN)
    if len(t) < 18:
        return None
    o, way = np.argsort(t), np.full((BINS, 3), 9.0)
    way[(np.arange(bins) + by) % bins] = A.way[:bins]
    return Whale(A.name, t[o], A.level[i][o], way, by * BIN if by else -1)


def seconds(A):
    """The whale as aeon_coupling.detour and push want it: seconds, intervals, and which are regular."""
    x = bp.Train.__new__(bp.Train)
    x.name, x.way, x.t = A.name, {b: v for b, v in enumerate(A.way) if v[0] < 5}, A.t / FS
    x.x, (_, x.ok) = np.diff(x.t), regular(A.t)
    if A.seam >= 0 and 0 <= (j := np.searchsorted(A.t, A.seam) - 1) < len(x.ok):
        x.ok[j] = False
    return x


@njit(cache=True)
def missed(t, x, ok):
    """A's clicks as B would hear them: gaps of 2 to 6 intervals filled evenly, a click that splits one interval taken out
    (from the travel simulation behind #1545)."""
    good, mid, out = x[ok], t[:-1][ok], [t[0]]
    if len(good) < 5:
        return t
    for i in range(1, len(t)):
        j = np.searchsorted(mid, t[i])
        d, u = t[i] - out[-1], np.median(good[max(0, j - 6) : j + 6])
        if d < 0.75 * u and i + 1 < len(t) and abs((t[i + 1] - out[-1]) / u - 1) < 0.25:
            continue
        n = int(np.rint(d / u))
        if 2 <= n <= 6 and abs(d / n / u - 1) < 0.25:
            for m in range(1, n):
                out.append(t[i] - d + d / n * m)
        out.append(t[i])
    return np.array(out)


@njit(cache=True)
def answers(t0, x, times, step, ok, first, wait, size):
    """aeon_coupling.push with a detour, for speed: heard whales one after the other in times, step and ok, from first on."""
    t = np.empty(len(x) + 1)
    t[0] = t0
    at = first[:-1].copy()
    for k in range(len(x)):
        by = 0.0
        for h in range(len(first) - 1):
            s, lo, hi = t[k] - wait[h, k], first[h], first[h + 1]
            j = at[h]
            while j + 1 < hi and times[j + 1] <= s:
                j += 1
            while j > lo and times[j] > s:
                j -= 1
            at[h] = j
            if times[j] <= s and j + 1 < hi and ok[j]:
                by += np.cos(2 * np.pi * (s - times[j]) / step[j])
        t[k + 1] = t[k] + x[k] + by * size / 1000
    return t


def pushed(B, heard, size, late):
    """B, whose every interval grows by up to size ms with the place in the cycle of every whale it hears."""
    b = seconds(B)
    many = [len(A.t) for A in heard]
    fill = lambda f, n: np.concatenate([np.append(getattr(A, f), np.zeros(n, getattr(A, f).dtype)) for A in heard])  # noqa: E731
    t = answers(b.t[0], b.x, fill("t", 0), fill("x", 1), fill("ok", 1), np.cumsum([0, *many]), np.array([late(A, b, b.t) for A in heard]), size)
    return Whale(B.name, np.rint(t * FS).astype(np.int64), B.level, B.way)


def all_slides(jobs, mem, var):
    """jobs: (A, B, sign). Sums over all ordered pairs for each slide."""
    out = np.zeros((len(SLIDES), len(COLUMNS)))
    for A, B, sign in jobs:
        for n, s in enumerate(SLIDES):
            pair(A.t, A.level, A.seam, A.way, int(sign * s), B.t, B.level, B.way, mem, var, POWERS, out[n])
    return out


# ---------------------------------------------------------------- worlds


def silent(x, gaps, bins, by=0):
    """x without its clicks inside common gaps (first, last sample) of a clock on which x is by x 10 s late."""
    t = (x.t + by * BIN) % (bins * BIN)
    keep = ~np.any([(t >= lo) & (t < hi) for lo, hi in gaps] or [np.zeros(len(t), bool)], 0)
    return Whale(x.name, x.t[keep], x.level[keep], x.way) if keep.sum() >= 18 else None


def never(job):
    """X's whales and Y's, moved by x 10 s inside the shorter of the two files."""
    path, other, mem, mem_other, turns, var, pauses, seed = job
    (x, nx), (y, ny) = whales(path), whales(other)
    bins, out = min(nx, ny), []
    for v, u in enumerate(turns):
        rng, by, X, Y = np.random.default_rng([*seed, v]), int(u * bins), x, y
        if pauses:
            at = np.sort(rng.uniform(0, bins * BIN, rng.poisson(pauses * bins / 6)))
            gaps = np.column_stack([at, at + rng.uniform(1, 3, len(at)) * FS])
            X = [q for t in x if (q := silent(t, gaps, bins)) is not None]
            Y = [q for t in y if (q := silent(t, gaps, bins, by)) is not None]
        one = [(q, B, 1) for A in Y if (q := turned(A, by, bins)) is not None for B in X]
        two = [(q, B, -1) for A in X if (q := turned(A, -by % bins, bins)) is not None for B in Y]
        out.append(all_slides(one, mem, var) + all_slides(two, mem_other, var))
    return np.array(out)[:, None]


def push(job):
    """One file. For i before j in the list of whales, i is turned by +by for j, and j by -by for i: one alignment."""
    path, mem, worlds, sizes, km, var, seed, whole = job
    x, bins = whales(path)
    able, out, plain = np.arange(AWAY, bins - AWAY + 1), [], [seconds(A) for A in x]
    for v in range(worlds):
        by = int(np.random.default_rng([*seed, v]).choice(able))
        late = ac.detour(plain, km, np.random.default_rng([*seed, v, 999]))
        there = {(i, sign): turned(A, by if sign > 0 else bins - by, bins) for i, A in enumerate(x) for sign in (1, -1)}
        there = {k: q for k, q in there.items() if q is not None}
        heard = {k: as_heard(seconds(q)) if whole else seconds(q) for k, q in there.items()}
        row = []
        for size in sizes:
            jobs = []
            for j, B in enumerate(x):
                now = [k for i in range(len(x)) if i != j and (k := (i, 1 if i < j else -1)) in there]
                C = pushed(B, [heard[k] for k in now], size, late) if size and now else B
                jobs += [(there[k], C, k[1]) for k in now]
            row.append(all_slides(jobs, mem, var))
        out.append(row)
    return np.array(out)


def as_heard(A):
    A.t = missed(A.t, A.x, A.ok)
    A.x, (_, A.ok) = np.diff(A.t), regular(np.rint(A.t * FS).astype(np.int64))
    return A


def real(job):
    path, mem, var = job
    x, _ = whales(path)
    return all_slides([(A, B, 1 if i < j else -1) for i, A in enumerate(x) for j, B in enumerate(x) if i != j], mem, var)[None, None]


def changes(t):
    """For every minute that can be measured: B's clicks between two regular intervals, and the change of interval there."""
    x, ok = regular(t)
    ks = np.flatnonzero(ok[1:] & ok[:-1]) + 1
    for w in minutes(t):
        k = ks[(t[ks] >= w * MINUTE) & (t[ks] < (w + 1) * MINUTE)]
        e = np.log(x[k] / x[k - 1])
        e -= np.median(e)
        yield k, np.clip(e / (1.4826 * np.median(np.abs(e))), -4, 4)


def memory(path):
    """The whales of one file and the sums behind bp.memory."""
    total = np.zeros((2, bp.LAGS + 1))
    for A in whales(path)[0]:
        for k, e in changes(A.t):
            full = np.full(k[-1] - k[0] + 1, np.nan)
            full[k - k[0]] = e
            for g in range(bp.LAGS + 1):
                two = full[: len(full) - g] * full[g:]
                total[:, g] += np.nansum(two), (~np.isnan(two)).sum()
    return total, whales(path)


def halves(rows):
    """Development encounters in two halves: ranked by ordered pairs of tracks, taken two by two, a coin for each two."""
    names = sorted({ac.date(r) for r in rows})
    met = dict(zip(names, encounters(names).tolist(), strict=True))
    size = defaultdict(int)
    for r in rows:
        size[met[ac.date(r)]] += int(r["ordered_pairs"])
    order, rng, side = sorted(size, key=lambda e: (-size[e], e)), np.random.default_rng(20261225), {}
    for a, b in zip(order[::2], [*order[1::2], None], strict=False):
        coin = int(rng.integers(2))
        side[a], side[b] = "AB"[coin], "AB"[1 - coin]
    return [met[ac.date(r)] for r in rows], [side[met[ac.date(r)]] for r in rows]


def partners(met, side, bins, rng):
    """Every file with one of another encounter of its half, equally long to 10 s: [(X, Y)], each file once where it can be."""
    out = []
    for h in sorted(set(side)):
        free = [int(i) for i in rng.permutation(np.flatnonzero(np.array(side) == h))]
        left = []
        while free:
            i = free.pop()
            j = next((j for j in free if met[j] != met[i] and abs(bins[j] - bins[i]) <= 1), None)
            if j is None:
                left.append(i)
                continue
            free.remove(j)
            out.append((i, j))
        every = [int(j) for j in np.flatnonzero(np.array(side) == h)]
        for i in left:  # the largest encounter has more files than all others: their files serve again
            can = [j for j in every if met[j] != met[i] and abs(bins[j] - bins[i]) <= 1]
            if can:
                out.append((i, int(rng.choice(can))))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", type=Path)
    ap.add_argument("files", type=Path, nargs="?")
    ap.add_argument("what", nargs="?")
    ap.add_argument("--split", default="dev")
    ap.add_argument("--public", action="store_true", help="the plan is frozen and public and its gate is passed")
    ap.add_argument("--worlds", type=int, default=20)
    ap.add_argument("--sizes", type=float, nargs="+", default=[0.0, PUSH])
    ap.add_argument("--pauses", type=float, default=0, help="with never: common pauses of 1 to 3 s a minute")
    ap.add_argument("--half", choices="AB")
    ap.add_argument("--var", type=float, default=VAR)
    ap.add_argument("--only-heard", action="store_true", help="with push: B does not hear the clicks of A that the recorder missed")
    ap.add_argument("--reach", type=int, default=4, help="s, the greatest lag searched; only 4 is in the plan")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test(a.folder)
    globals()["POWERS"] = staying(5 * a.reach + 1)
    if a.split != "dev" and not a.public:
        raise SystemExit("held-out files: nothing that pairs two whales before the plan is public")
    if a.what == "real" and not a.public:
        raise SystemExit("no pair at the same moment, development included, before the plan is public")
    with a.files.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == a.split and r["species"] != "thin"]
    paths = [a.folder / f"{Path(r['path']).stem}.npz" for r in rows]
    if lost := [p.name for p in paths if not p.exists()]:
        raise SystemExit(f"STOP: {len(lost)} of {len(rows)} files missing")
    names = sorted({ac.date(r) for r in rows})
    day = np.array([names.index(ac.date(r)) for r in rows])
    met, side = halves(rows) if a.split == "dev" else (encounters(names)[day].tolist(), ["-"] * len(rows))
    total = np.zeros((len(names), 2, bp.LAGS + 1))
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        for path, d, (t, x) in zip(paths, day, pool.imap(memory, paths, 8), strict=True):
            total[d] += t
            READ[path] = x
    mem = total[:, 0] / np.maximum(total[:, 1], 1)
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:  # a new one, which knows READ
        use = [i for i in range(len(rows)) if a.half in (None, side[i])]
        if a.what == "never":
            bins = [READ[p][1] for p in paths]
            jobs, unit = [], []
            for v in range(a.worlds):  # every world has partners and turns of its own
                rng = np.random.default_rng([bp.SEED, a.seed, v])
                for i, j in partners(met, side, bins, rng):
                    if side[i] in (a.half or "AB"):
                        jobs.append((paths[i], paths[j], mem[day[i]], mem[day[j]], [rng.uniform()], a.var, a.pauses, (bp.SEED, a.seed, v, i)))
                        unit.append((v, i, j))
            done = pool.map(never, jobs, 8)
        elif a.what == "check":
            rng = np.random.default_rng([bp.SEED, 77])
            some = [(i, j, int(rng.integers(6, 24))) for i, j in partners(met, side, [READ[p][1] for p in paths], rng) if side[i] == "A"]
            jobs = [(paths[i], paths[j], mem[day[i]], mem[day[j]], [(u + 0.5) / min(READ[paths[i]][1], READ[paths[j]][1])], a.var, 0, (0,)) for i, j, u in some]
            with a.out.open("w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(["file_x", "file_y", "turn", "slide", "score", "beat_x_information", "information", "pair_minutes"])
                full = [(n, q[0, 0]) for n, q in enumerate(pool.map(never, jobs, 1)) if q[0, 0, 0, 3] >= 5][:10]
                for n, q in full:
                    w.writerows([paths[some[n][0]].stem, paths[some[n][1]].stem, some[n][2], s, *(f"{v:.6g}" for v in r[:4])] for s, r in zip(SLIDES, q, strict=True))
            return
        elif a.what == "real":
            unit, done = [(0, i, i) for i in use], pool.map(real, [(paths[i], mem[day[i]], a.var) for i in use], 4)
        else:
            km = [float(k) for k in a.what.split(":")[1:]]
            use = [i for i in use if READ[paths[i]][1] >= 2 * AWAY]
            unit = [(0, i, i) for i in use]
            done = pool.map(push, [(paths[i], mem[day[i]], a.worlds, a.sizes, km, a.var, (bp.SEED, a.seed, i), not a.only_heard) for i in use], 1)
    np.savez_compressed(a.out, sums=np.array(done), unit=np.array(unit), met=np.array(met), side=np.array(side), date=np.array(names)[day], many=np.array([int(r["ordered_pairs"]) for r in rows]), sizes=np.array(a.sizes), what=a.what, var=a.var)
    print(a.what, np.array(done).shape, "pair-minutes at slide 0, all worlds:", np.array(done)[..., 0, 3].sum((0,)).tolist() if len(done) < 3000 else np.array(done)[..., 0, 3].sum())


def slow(A):
    x = bp.Train.__new__(bp.Train)
    x.name, x.way = A.name, seconds(A).way
    x.set(A.t / FS)
    x.ok = x.ok & seconds(A).ok  # without the seam
    return x


def self_test(folder):
    """On development files, A always turned by 90 s or more."""
    ac.PACED, n, near = 0.05, 0, 0
    mem, rng = np.array([1, -0.4, 0.1, 0, 0, 0, 0.0]), np.random.default_rng(0)
    for path in sorted(folder.glob("*.npz"))[::60]:
        x, bins = whales(path)
        if bins < 2 * AWAY:
            continue
        for A in x:
            T = turned(A, AWAY, bins)
            for B in x:
                if A is B or T is None:
                    continue
                quiet = np.array([nearest(T.t, s) for s in B.t]) > 128  # the slow programs do not know the 8 ms rule
                C = Whale(B.name, B.t[quiet], B.level[quiet], B.way)
                if quiet.sum() < 18:
                    continue
                got = np.zeros(6)
                pair(T.t, T.level, T.seam, T.way, 0, C.t, C.level, C.way, mem, VAR, POWERS, got)
                one, two, d, i, m = slow(T), slow(C), 0.0, 0.0, 0
                for r in bp.beat_terms(one, two, mem, 0):
                    if ac.usable(one, two, r[6]):
                        unit = next(w[3] for w in two.windows if w[0] == r[6])
                        w = min(1, (unit / 8) ** 4)
                        d, i, m = d + 2 * w * min(r[0] - r[1], 6 * r[2] ** 0.5), i + w * r[2], m + 1
                near += not np.allclose(got[1:3], (d, i))
                n += 1
    print(f"{n} ordered pairs of whales, {near} unlike the slow program (ties)")
    assert n > 100 and near <= 0.01 * n
    x, bins = max((whales(p) for p in sorted(folder.glob("*.npz"))[::60]), key=lambda q: len(q[0]))
    one, two = seconds(x[0]), [seconds(A) for A in x[1:4]]
    late = ac.detour([one, *two], (0.3, 3), rng)
    assert np.abs(ac.push(slow(x[0]), two, 4.0, rng, lambda A, B, t: late(A, one, t)).t * FS - pushed(x[0], two, 4.0, late).t).max() <= 0.51
    hits = 0
    for _ in range(1500):
        a = np.unique(rng.integers(0, MINUTE, rng.integers(20, 130)))
        b = a * (1 + rng.uniform(-0.007, 0.007)) + rng.uniform(-3, 3) * FS
        b = np.unique(np.r_[rng.integers(0, MINUTE, rng.integers(5, 90)), np.rint(b[rng.random(len(b)) < rng.uniform(0, 0.5)]).astype(int)])
        got = echo(a, b, MINUTE // 2)
        hits += got
        assert got == (ac.share(a / FS, b / FS) >= ac.SHARE)
    print(f"echo rule equal in 1,500 made-up minutes, {hits} echoes; self-tests passed")


if __name__ == "__main__":
    main()

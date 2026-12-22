"""Usage: python3 -s -E experiments/aeon_coupling.py --frame LISTING.csv DATES.csv        # the split, from dates alone
       python3 -s -E experiments/aeon_coupling.py --scan CLICKS_DIR FILES.csv [--split held]
       python3 -s -E experiments/aeon_coupling.py --supply CLICKS_DIR FILES.csv [--split dev] [--procs N] [--out TABLE.pkl]
       python3 -s -E experiments/aeon_coupling.py --count CLICKS_DIR FILES.csv [--split held] [--out COUNTS.csv]
       python3 -s -E experiments/aeon_coupling.py --moved CLICKS_DIR FILES.csv [--moves N] [--sizes MS ... [--km LO HI]] [--real | --never-met N] --out ROWS.npz
       python3 -s -E experiments/aeon_coupling.py --test

The 2 ms push of T-1171 at AEON's Northeast Channel recorder. Implements aeon-coupling-plan.md. This is adeon_coupling.py
(#1545) with a new split, its repaired turns (every file fills every place of the null), and pairs of nearly equal or double
pace left out, because they look coupled without any push.
Clicks and directions: adeon-onsets/acoustic.py (T-1152). Beat: the unchanged beat_pace.py of T-1171.

Without --real no score of two whales at the same time leaves this script: for them only the information is kept, and
--supply sets every whale's own changes to zero before it forms a pair. On held-out files only --count runs before --public.
"""

import argparse
import base64
import csv
import hashlib
import io
import multiprocessing
import pickle
import sys
import time
import urllib.parse
import urllib.request
from bisect import bisect_right
from collections import defaultdict
from datetime import date as Day
from datetime import timedelta
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent / "adeon-onsets")]
import beat_pace as bp

BUCKET = "https://storage.googleapis.com/noaa-passive-bioacoustic/"
FS = 16000
BLOCK, GAP, SEED = 28, 7, 20261222  # dates per block, dates dropped at each change of side, seed of the draw
ARM, RMS, CC = (4.6, 5.9), 0.2, 0.45  # samples, samples, correlation: a plane wave across the four channels
SAME, MERGE = 8.0, 0.025  # degrees and s: later clicks this close from one direction are repeats

GATE, KEEP = 6.5, 0.85  # degrees to a track's running direction, and the weight of its past (both as in T-1060)
bp.APART = 15.0  # degrees between two whales, more than twice the gate
SPERM = 6.0  # dB, least median of 1-4.5 over 6.5-7.8 kHz for a track, the sperm whale rule of T-1060
ECHO, REACH, SHARE = 0.005, 3.0, 0.2  # s, s, share of clicks: a track that repeats another at one lag is its echo,
PACED, DOUBLE = 0.05, 1.75  # a pair is left out if B's interval over A's is this close to 1, or at least so large
SLOPES = np.arange(-6.0, 6.01, 0.1) / 1000  # also if the lag drifts by up to 6 ms/s, as it can when a whale dives


def angle(a, b):
    return np.degrees(np.arccos(np.clip(np.sum(np.asarray(a) * b, axis=-1), -1, 1)))


def gap(A, B, first, bins, move):
    """bp.gap for directions in space: mean angle over some bins of B, or zero if A, once moved, is not there."""
    d = [angle(A.way[b - move], B.way[b]) for b in range(first, first + bins) if b in B.way and b - move in A.way]
    return float(np.mean(d)) if d else 0.0


bp.gap = gap


def date(row):
    d = row["path"].split(".")[-2]
    return f"{d[:4]}-{d[4:6]}-{d[6:8]}"


def parts(first, last):
    """{date: part}. Of every three blocks in a row one, drawn at random, is for development. At each change of side the
    first GAP dates of the later block are dropped."""
    n, rng, out = (last - first).days // BLOCK + 1, np.random.default_rng(SEED), {}
    dev = {k + int(rng.integers(0, min(3, n - k))) for k in range(0, n, 3)}
    for i in range((last - first).days + 1):
        b, r = divmod(i, BLOCK)
        change = b and (b in dev) != (b - 1 in dev)
        out[first + timedelta(i)] = "gap" if change and r < GAP else "dev" if b in dev else "held"
    return out


def nearest_sides(split):
    """Least number of days between a development and a held-out date. Encounters join dates up to 2 days apart."""
    d, h = (np.array([Day.fromisoformat(str(k)).toordinal() for k, v in split.items() if v == s]) for s in ("dev", "held"))
    return int(np.abs(d[:, None] - h[None]).min())


def frame(listing, out):
    """listing: name, size, MD5 of each four-channel file, from the bucket."""
    with listing.open(newline="") as f:
        days = [Day.fromisoformat(date({"path": r[0]})) for r in csv.reader(f)]
    split = parts(min(days), max(days))
    assert nearest_sides(split) > GAP
    with out.open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["date", "part", "files"])
        w.writerows([d, p, days.count(d)] for d, p in split.items())


def follow(time, u):
    """Chain clicks by direction alone."""
    alive, done = [], []
    for i, t in enumerate(time):
        done += [k for k in alive if t - k[0] > bp.FORGET]
        alive = [k for k in alive if t - k[0] <= bp.FORGET]
        off = angle(np.array([k[1] for k in alive]), u[i]) if alive else np.array([np.inf])
        j = int(np.argmin(off))
        if off[j] < GATE:
            k = alive[j]
            v = KEEP * k[1] + (1 - KEEP) * u[i]
            k[0], k[1] = t, v / np.linalg.norm(v)
            k[2].append(i)
        else:
            alive.append([t, u[i], [i]])
    return [np.array(k[2]) for k in done + alive if len(k[2]) >= bp.LEAST]


def train(name, c, start=0.0):
    """A bp.Train whose direction is a unit vector per bin."""
    x = bp.Train(name, c[:, 0] + start, np.zeros(len(c)))
    bins = ((c[:, 0] + start) // bp.BIN).astype(int)
    x.way = {int(b): (m := np.median(c[bins == b, 4:], 0)) / np.linalg.norm(m) for b in np.unique(bins)}
    x.up, x.level, x.ratio = float(np.median(c[:, 6])), float(np.median(c[:, 1])), float(np.median(c[:, 2]))
    return x


def share(a, b):
    """Largest share of the clicks of the sparser train that have a click of the other at one, steadily drifting lag."""
    if min(len(a), len(b)) < 5:
        return 0.0
    lag, at = (b[:, None] - a[None]).ravel(), np.repeat(b - b.mean(), len(a))
    near = np.abs(lag) <= REACH
    lag = np.sort(lag[near][None] - SLOPES[:, None] * at[near][None], axis=1)
    most = max((np.searchsorted(x, x + ECHO, "right") - np.arange(len(x))).max(initial=0) for x in lag)
    return float(most / min(len(a), len(b)))


def echoes(A, B, w):
    """Does one of two tracks repeat the other in this window?"""
    lo, hi = w * bp.WINDOW * bp.BIN, (w + 1) * bp.WINDOW * bp.BIN
    return share(A.t[(A.t >= lo) & (A.t < hi)], B.t[(B.t >= lo) & (B.t < hi)]) >= SHARE


def pace(A, B, w):
    """B's median interval over A's in this window, NaN if one has none."""
    lo, hi = w * bp.WINDOW * bp.BIN, (w + 1) * bp.WINDOW * bp.BIN
    a, b = (x if len(x := t.x[t.ok & (t.t[:-1] >= lo) & (t.t[:-1] < hi)]) else [np.nan] for t in (A, B))
    return float(np.median(b) / np.median(a))


def usable(A, B, w):
    """Left out are echoes, and pairs of nearly equal or double pace. There A's phase stays nearly the same from click to
    click of B, and B's own return to its pace passes for an answer to A."""
    r = pace(A, B, w)
    return abs(r - 1) >= PACED and r < DOUBLE and not echoes(A, B, w)


def without_echoes(x):
    """Drop every track that repeats a longer one in at least half of the windows they share."""
    kept = []
    for B in sorted(x, key=lambda q: -len(q.t)):
        for A in kept:
            both = sorted({w[0] for w in A.windows} & {w[0] for w in B.windows})
            if both and np.mean([echoes(A, B, w) for w in both]) >= 0.5:
                break
        else:
            kept.append(B)
    return kept


def singles(c, start=0.0):
    """Every track by itself, echoes included: no timing of one is set against another."""
    out = [train(n, c[i], start) for n, i in enumerate(follow(c[:, 0], c[:, 4:]))]
    return [x for x in out if x.ratio >= SPERM and x.windows]


def tracks(c, start=0.0):
    return without_echoes(singles(c, start))


def count(job):
    """One file, for held-out files too: tracks per minute, and ordered pairs of tracks 15 degrees apart. Only directions
    are compared, never times, so echoes and near paces are still in."""
    path, row = job
    z = np.load(path)
    per = defaultdict(list)
    for t in singles(z["c"]):
        for w in t.windows:
            way = np.mean([v for b, v in t.way.items() if b // bp.WINDOW == w[0]], 0)
            per[w[0]].append(way / np.linalg.norm(way))
    pairs = sum(int((angle(np.array(u), v)[i + 1 :] >= bp.APART).sum()) * 2 for u in per.values() for i, v in enumerate(u))
    return {**row, "n": [1, float(z["seconds"]) / 60, sum(map(len, per.values())), sum(len(u) > 1 for u in per.values()), pairs, pairs > 0]}


def supply(job):
    """One file: whale-minutes, and for each usable ordered pair-minute its information and whether it is an echo."""
    path, row = job
    z = np.load(path)
    x = tracks(z["c"])
    for t in x:
        t.windows = [(w, k, np.zeros(len(k)), unit) for w, k, _, unit in t.windows]
    mem = np.zeros(bp.LAGS + 1)
    named = {t.name: t for t in x}
    rows = []
    for A, B in bp.pairs(x, 0):
        for r in bp.beat_terms(A, B, mem, 0):
            unit = next(q[3] for q in B.windows if q[0] == r[6])
            rows.append((r[2] * min(1, (unit / 8) ** 4), unit, usable(A, B, r[6]), A.name, B.name, r[6]))
    solo = [(w[0], t.name, w[3], t.up, t.level, len(w[1])) for t in named.values() for w in t.windows]
    return {**row, "seconds": float(z["seconds"]), "clicks": len(z["c"]), "tracks": len(x), "solo": solo, "pairs": rows}


def get(url, tries=5):
    for k in range(tries):
        try:
            with urllib.request.urlopen(url, timeout=120) as f:
                return f.read()
        except OSError:
            if k == tries - 1:
                raise
            time.sleep(2**k)


def clicks(x):
    """Rows of time (s), level (dB over the noise), middle over high band (dB), low over middle (dB), direction."""
    import acoustic

    d = acoustic.detect(x)
    d = d[(d[:, 4] > ARM[0]) & (d[:, 4] < ARM[1]) & (d[:, 5] <= RMS) & (d[:, 6] >= CC)]
    rows = np.column_stack([d[:, 0] / FS, 20 * np.log10(d[:, 7]), d[:, 8], d[:, 9], d[:, 1:4] / d[:, 4:5]])
    keep, kept = [], []
    for i, r in enumerate(rows):
        kept = [j for j in kept if r[0] - rows[j, 0] < MERGE]
        if not any(angle(r[4:], rows[j, 4:]) <= SAME for j in kept):
            keep.append(i)
            kept.append(i)
    return rows[keep]


def audio(row):
    import soundfile as sf

    raw = get(BUCKET + urllib.parse.quote(row["path"]))
    if base64.b64encode(hashlib.md5(raw).digest()).decode() != row["md5"]:
        raise ValueError(f"MD5 mismatch {row['path']}")
    x, fs = sf.read(io.BytesIO(raw), dtype="float32", always_2d=True)
    if fs != FS or x.shape[1] != 4:
        raise ValueError(f"format {row['path']}")
    return x


def scan(job):
    """Stream one file, check its MD5 and keep only its clicks."""
    folder, row = job
    out = folder / f"{Path(row['path']).stem}.npz"
    if out.exists():
        return ""
    try:
        x = audio(row)
        np.savez_compressed(out, c=clicks(x).astype("f8"), seconds=len(x) / FS)
    except Exception as e:
        return f"{e!r} {row['path']}"
    return ""


# ---------------------------------------------------------------- pairs that are minutes apart, with and without a push


def turned(A, by, bins):
    """A's clicks moved by some bins inside the file, those past its end put at its start."""
    long = bins * bp.BIN
    t = A.t[A.t < long]
    t = np.sort((t + by * bp.BIN) % long)
    if len(t) < bp.LEAST:
        return None
    new = bp.Train(A.name, t, np.zeros(len(t)))
    seam = np.searchsorted(t, by * bp.BIN) - 1  # the interval across the seam never happened
    if 0 <= seam < len(new.ok):
        new.ok[seam] = False
    new.way = {(b + by) % bins: v for b, v in A.way.items() if b < bins}
    return new


def moves(seconds, short=3):
    """Turns of at least two minutes either way, or 30 s in a file under six minutes, where two minutes leave only six (#1545)."""
    bins = int(seconds // bp.BIN)
    least = bp.MOVES[0] if bins >= 36 else short
    return bins, range(least, bins - least + 1)


def detour(x, km, rng):
    """Extra travel time of A's click by way of B, in s at time t, for every A and B: measured directions, but distances to
    the recorder drawn between two limits in km, and straight swimming at 1.5 m/s in drawn directions."""
    at = {}
    for A in x:
        u, v = np.median(list(A.way.values()), 0), rng.normal(size=3)
        at[A.name] = 1000 * rng.uniform(*km) * u / np.linalg.norm(u), 1.5 * v / np.linalg.norm(v)

    def late(A, B, t):
        a, b = (p + v * (np.asarray(t)[:, None] - np.mean(t)) for p, v in (at[A.name], at[B.name]))
        return (np.linalg.norm(a - b, axis=1) + np.linalg.norm(b, axis=1) - np.linalg.norm(a, axis=1)) / 1494

    return late


def push(B, heard, size, rng, late=None):
    """A copy of B whose every interval grows by up to size ms with A's phase at the click that starts it, summed over all A
    heard, while an unknown travel time drifts by up to a fifth of a cycle per minute. Click by click, because the three
    rounds of bp.couple do not settle when two whales keep nearly the same pace. With late, B answers what it hears itself:
    the click of A that reaches the recorder a detour earlier. Its distances then replace the drawn travel time."""
    way = [(rng.uniform(0, 2 * np.pi), 2 * np.pi * rng.uniform(-0.2, 0.2) / 60) for _ in heard]
    if late:
        way = [(0.0, 0.0)] * len(heard)
    wait = [late(A, B, B.t).tolist() if late else [0.0] * len(B.t) for A in heard]
    others = [(A.t.tolist(), A.x.tolist(), A.ok.tolist(), a, b, d) for A, (a, b), d in zip(heard, way, wait, strict=True)]
    t = [float(B.t[0])]
    for k, x in enumerate(B.x.tolist()):
        by = 0.0
        for times, step, ok, a, b, d in others:
            s = t[-1] - d[k]
            j = bisect_right(times, s) - 1
            if 0 <= j < len(step) and ok[j]:
                by += np.cos(2 * np.pi * (s - times[j]) / step[j] + a + b * t[-1])
        t.append(t[-1] + x + by * size / 1000)
    new = bp.Train.__new__(bp.Train)
    new.name, new.way = B.name, B.way
    new.set(np.array(t))
    return new


def apart(job):
    """Rows of (file, turn, size, day, excess, information, spread, window, B, pace ratio) with every A turned (moves).
    Only with real, turn -1 holds the pairs at the same moment. With donor, A comes from that file instead: whales that never
    met, so that turn -1 is a data set in which no push is possible."""
    n, path, day, mem, count, sizes, real, donor, km = job
    z, out = np.load(path), []
    x = tracks(z["c"])
    from_ = tracks(np.load(donor)["c"]) if donor else x
    bins, able = moves(float(z["seconds"]))
    rng = np.random.default_rng([bp.SEED, n])
    turns = [(k, int(by)) for k, by in enumerate(np.resize(rng.permutation(able), count))]
    for k, by in [(-1, 0)] * real + turns:
        others = [a for t in from_ if (a := turned(t, by, bins)) is not None] if by else from_
        for size in sizes:  # each push has its own seed, so that the list of sizes changes nothing
            for B in x:
                heard = [A for A in others if (donor or A.name != B.name) and A.t[0] < B.t[-1] and A.t[-1] > B.t[0]]
                if not heard:
                    continue
                own = [bp.SEED, n, k + 1, round(1000 * size), B.name]
                late = detour(x, km, np.random.default_rng([*own[:-1], 999])) if size and km else None
                C = push(B, heard, size, np.random.default_rng(own), late) if size else B
                units = {w[0]: w[3] for w in C.windows}
                for A in heard:
                    for r in bp.beat_terms(A, C, mem, 0):
                        if usable(A, C, r[6]):
                            out.append((n, k, size, day, r[0] - r[1], r[2], units[r[6]], r[6], B.name, pace(A, C, r[6])))
    return out


def alone(job):
    """Sums behind bp.memory for one file."""
    path, day = job
    total = np.zeros((2, bp.LAGS + 1))
    for t in tracks(np.load(path)["c"]):
        for _, k, e, _ in t.windows:
            full = np.full(k[-1] - k[0] + 1, np.nan)
            full[k - k[0]] = e
            for g in range(bp.LAGS + 1):
                two = full[: len(full) - g] * full[g:]
                total[:, g] += np.nansum(two), (~np.isnan(two)).sum()
    return day, total


def strangers(jobs, later):
    """{file: partner} for files that start so many times 20 minutes apart on one date, each file in one pair. Lengths repeat
    every three files."""
    at = {(date(r), Path(r["path"]).stem.split(".")[0], round(second(r) / 1200)): p for p, r in jobs}
    out = {}
    for (d, rec, k), p in sorted(at.items()):
        q = at.get((d, rec, k + later))
        if q and p not in out and q not in out:
            out[p], out[q] = q, p
    return out


def second(row):
    t = row["path"].split(".")[-2][9:]
    return int(t[:2]) * 3600 + int(t[2:4]) * 60 + int(t[4:6])


def moved(jobs, args):
    """All whales of a date share one memory of their own changes."""
    days = sorted({date(r) for _, r in jobs})
    number = {d: i for i, d in enumerate(days)}
    todo = [(p, number[date(r)]) for p, r in jobs]
    total = defaultdict(lambda: np.zeros((2, bp.LAGS + 1)))
    with multiprocessing.get_context("fork").Pool(args.procs) as pool:
        for day, x in pool.imap_unordered(alone, todo, chunksize=4):
            total[day] += x
        donor = strangers(jobs, args.never_met) if args.never_met else {p: None for p, _ in todo}
        todo = [
            (n, p, d, total[d][0] / np.maximum(total[d][1], 1), args.moves, args.sizes, args.real or bool(donor[p]), donor[p], args.km)
            for n, (p, d) in enumerate(todo)
            if p in donor
        ]
        rows = [r for part in pool.imap_unordered(apart, todo, chunksize=2) for r in part]
    np.savez_compressed(args.out, rows=np.array(rows), days=np.array(days), real=args.real)
    print(f"{len(rows)} rows of {len(days)} dates")


def report_counts(done, out):
    if out:
        with out.open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(["path", "size", "md5", "split", "minutes", "track_minutes", "minutes_with_two", "ordered_pairs"])
            w.writerows([r["path"], r["size"], r["md5"], r["split"], f"{r['n'][1]:.2f}", *r["n"][2:5]] for r in done)
    total = defaultdict(lambda: np.zeros(6))
    for r in done:
        for k in (date(r), date(r)[:4], "all"):
            total[k] += r["n"]
    print("date,files,minutes,track_minutes,minutes_with_two,ordered_pairs,files_with_pairs")
    for k, v in sorted(total.items()):
        print(",".join([k, *(f"{x:.0f}" for x in v)]))


def report(done):
    total = defaultdict(lambda: np.zeros(8))
    for r in done:
        good = [p for p in r["pairs"] if p[2]]
        crowd = np.unique([s[0] for s in r["solo"]], return_counts=True)[1]
        v = [1, r["seconds"] / 60, crowd.sum(), (crowd > 1).sum(), len(good), sum(p[0] for p in good), len(crowd) > 0, len(good) > 0]
        for k in (date(r), date(r)[:4], "all"):
            total[k] += v
    print("date,files,minutes,whale_minutes,minutes_with_two,pair_minutes,information,files_with_whales,files_with_pairs")
    for k, v in sorted(total.items()):
        print(",".join([k, *(f"{x:.4f}" if n == 5 else f"{x:.0f}" for n, x in enumerate(v))]))


def self_test():
    rng = np.random.default_rng(0)
    a = np.cumsum(0.8 * np.exp(0.03 * rng.normal(size=300)))
    b = np.cumsum(0.9 * np.exp(0.03 * rng.normal(size=280)))
    e = a[rng.random(300) < 0.9] + 0.4

    def rows(t, u):
        u = np.array(u) + 0.01 * rng.normal(size=(len(t), 3))
        return np.column_stack([t, np.full((len(t), 3), 10.0), u / np.linalg.norm(u, axis=1)[:, None]])

    c = np.concatenate([rows(a, (1, 0, 0)), rows(b, (0, 1, 0)), rows(e, (0.7, 0, 0.7))])
    got = tracks(c[np.argsort(c[:, 0])])
    assert sorted(len(x.t) for x in got) == [280, 300]  # the echo is gone
    one, two = (next(x for x in got if abs(x.t[0] - s[0]) < 1e-9) for s in (a, b))
    assert not echoes(one, two, 1) and abs(gap(one, two, 1, 6, 0) - 90) < 2
    far = turned(one, 13, 25)
    assert len(far.t) == (one.t < 250).sum() and not far.ok[np.searchsorted(far.t, 130) - 1] and 11 in far.way
    # a pair of equal or double pace is left out, others stay
    for ratio, good in ((1, False), (1.03, False), (0.97, False), (2.02, False), (1.2, True), (0.6, True), (1.5, True)):
        a, b = (bp.Train(n, t, np.zeros(len(t))) for n, t in enumerate((np.arange(0, 60, 0.7), np.arange(0.31, 60, 0.7 * ratio))))
        b.t = b.t + 0.02 * rng.normal(size=len(b.t))  # not an echo
        assert usable(a, b, 0) == good and abs(pace(a, b, 0) - ratio) < 0.01
    late = detour([one, two], (1, 1), np.random.default_rng(1))  # at 1 km and 90 degrees the way by B is sqrt(2) km longer
    assert abs(np.mean(late(one, two, two.t)) - 1000 * np.sqrt(2) / 1494) < 0.1 and (late(one, two, two.t) >= 0).all()
    shift = lambda A, B, t: np.full(len(t), 0.4)  # noqa: E731
    same = push(two, [bp.Train(one.name, one.t + 0.4, np.zeros(len(one.t)))], 2.2, rng, lambda A, B, t: np.zeros(len(t)))
    assert np.allclose(push(two, [one], 2.2, rng, shift).t, same.t, atol=1e-6)
    # every file fills all places of the null
    for able, n in ((moves(299.0)[1], 24), (moves(539.0)[1], 30)):
        assert len(able) == n and len(np.resize(rng.permutation(able), 30)) == 30
    # no encounter can lie on both sides: the committed split keeps its distance, and is the one the rule gives
    with Path(__file__).with_name("aeon-coupling-dates.csv").open(newline="") as f:
        split = {r["date"]: r["part"] for r in csv.DictReader(f)}
    first, last = (Day.fromisoformat(f(split)) for f in (min, max))
    assert {str(d): p for d, p in parts(first, last).items()} == {d: "held" if p == "spent" else p for d, p in split.items()}
    assert nearest_sides(split) > GAP and nearest_sides({d: "held" if p == "spent" else p for d, p in split.items()}) > GAP
    assert nearest_sides({"2022-01-01": "dev", "2022-01-02": "gap", "2022-01-03": "held"}) == 2
    print("self-tests passed")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--frame", nargs=2, type=Path, metavar=("LISTING", "DATES"))
    ap.add_argument("--supply", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"))
    ap.add_argument("--count", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"), help="tracks one by one; the only count allowed on held-out files")
    ap.add_argument("--moved", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"))
    ap.add_argument("--scan", nargs=2, type=Path, metavar=("CLICKS_DIR", "FILES"))
    ap.add_argument("--moves", type=int, default=12)
    ap.add_argument("--sizes", type=float, nargs="+", default=[0.0])
    ap.add_argument("--real", action="store_true", help="with --moved, also pairs at the same moment")
    ap.add_argument("--never-met", type=int, default=0, metavar="N", help="development only: A from the file N x 20 minutes away")
    ap.add_argument("--km", type=float, nargs=2, help="planted pushes travel: limits of the drawn distances to the recorder")
    ap.add_argument("--split", default="dev")
    ap.add_argument("--public", action="store_true", help="the plan is frozen and public and its gate is passed")
    ap.add_argument("--procs", type=int, default=1)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    if a.test:
        return self_test()
    if a.never_met and a.split != "dev":
        raise SystemExit("never-met pairs are a check on development files")
    if a.split != "dev" and (a.moved or a.supply) and not a.public:
        raise SystemExit("held-out files: nothing that pairs two whales, real, turned or planted, before the plan is public")
    if a.frame:
        return frame(*a.frame)
    folder, files = a.supply or a.moved or a.scan or a.count
    with files.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["split"] == a.split and r.get("species") != "thin"]
    if a.scan:
        folder.mkdir(parents=True, exist_ok=True)
        with multiprocessing.get_context("fork").Pool(a.procs) as pool:
            bad = [b for b in pool.imap_unordered(scan, [(folder, r) for r in rows]) if b]
        return print(f"{len(rows)} files, {len(bad)} failed", *bad, sep="\n")
    jobs = [(p, r) for r in rows if (p := folder / f"{Path(r['path']).stem}.npz").exists()]
    print(f"{len(jobs)} of {len(rows)} files of the split {a.split}")
    if a.moved:
        return moved(jobs, a)
    with multiprocessing.get_context("fork").Pool(a.procs) as pool:
        done = pool.map(count if a.count else supply, jobs, chunksize=4)
    if a.count:
        return report_counts(done, a.out)
    if a.out:
        a.out.write_bytes(pickle.dumps(done))
    report(done)


if __name__ == "__main__":
    main()

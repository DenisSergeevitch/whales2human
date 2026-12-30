"""Reconstruct the selected pair of pulse triples in S08 minute 2."""

import csv
import hashlib
import math
from bisect import bisect_left as left
from bisect import bisect_right as right
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from functools import cache
from statistics import median

import numpy as np
import soundfile as sf
from scipy import ndimage, signal

MS = 72
S = 1000 * MS
NATIVE = 500000
MINUTE, KEY = 2, 12
SHA = [
    "6bd28e0c4145907f6163c91b9d7feb9a19e911961266f91c201809d96b1e86ce",
    "cd26c6dfa642b10fdb559568b833ada57da6bc2ee6b9f05a8047a95ddb6aebd7",
]


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def manifest(catalog):
    names, pins = [catalog / ("hawaii-center." + s) for s in ["tsv", "sha256"]]
    if [digest(names), digest(pins)] != SHA:
        raise ValueError("Check the S08 file lists")
    with names.open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    sums = {}
    for line in pins.read_text().splitlines():
        h, key = line.split()
        assert sums.setdefault(key, h) == h
    assert len(rows) == len({r["filename"] for r in rows}) == 22
    return [
        dict(
            r,
            sha=sums[r["filename"]],
            day=r["filename"].split("_")[1],
            roster="other" if r["detection"] == "-" else "coded",
        )
        for r in rows
    ]


def audio(folder, meta):
    path = folder / meta["filename"]
    if digest(path) != meta["sha"] or path.stat().st_size != int(meta["bytes"]):
        raise ValueError("Check FLAC input")
    with sf.SoundFile(path) as f:
        assert (f.format, f.samplerate, f.channels, f.subtype, len(f)) == (
            "FLAC",
            NATIVE,
            6,
            "PCM_16",
            60 * NATIVE,
        )
        return f.read(dtype="int16")


def detect(x, rate=NATIVE):
    sos = signal.butter(4, (2000, 20000), btype="bandpass", fs=rate, output="sos")
    filtered = signal.sosfiltfilt(sos, x.astype(np.float64))
    z = signal.resample_poly(filtered, S, rate)
    del filtered
    assert len(z) == len(x) * S // rate
    level = np.sqrt(np.maximum(0, ndimage.uniform_filter1d(z * z, size=18)))
    candidates = signal.find_peaks(level, distance=2 * MS, height=8 * np.median(level))[0]
    q = candidates[(candidates > 100 * MS) & (candidates < len(z) - 100 * MS)]
    q += abs(z[q[:, None] + np.arange(-11, 12)]).argmax(axis=1) - 11
    snippets = z[q[:, None] + np.arange(-36, 37)]
    norms = np.linalg.norm(snippets, axis=1)[:, None]
    assert np.all(norms > 0) and np.all(np.diff(q) > 0)
    return q, snippets / norms


def link(a, b, window, shift=0):
    """Mutual nearest by shape among every detected peak in a window."""
    left, right = {}, {}
    times, U = a
    other, V = b
    low = np.searchsorted(other, times + (shift - window) * MS)
    high = np.searchsorted(other, times + (shift + window) * MS, side="right")
    for i, (l, r) in enumerate(zip(low, high)):
        for j in range(l, r):
            score = float(abs(np.correlate(U[i], V[j], "full")[58:87]).max())
            if score < 0.75:
                continue
            left[i] = max(left.get(i, (-1, -1)), (score, j))
            right[j] = max(right.get(j, (-1, -1)), (score, i))
    return {i: j for i, (s, j) in left.items() if right[j][1] == i}


def spacing(m):
    result = [0]
    for k in range(2, 7):
        x = Decimal(m["h" + str(k)]) * 100
        assert x == int(x)
        result.append(int(x))
    return result


def plane(a, b, m):
    _, _, x, y, _, z = spacing(m)
    rear = sorted(b)
    edges, hits = defaultdict(list), Counter()
    for u, v in sorted(a.items()):
        for t in rear[left(rear, u - 32 * MS) : right(rear, u + 32 * MS)]:
            if (
                max(abs((v - u) * y - (t - u) * x), abs((b[t] - t) * y - (t - u) * (z - y)))
                <= 9 * y
            ):
                edges[u].append(t)
                hits[t] += 1
    for u, ts in edges.items():
        if len(ts) == 1 and hits[ts[0]] == 1:
            t = ts[0]
            yield u, a[u], t, b[t]


def groups(p):
    t = [r[0] for r in p]
    lag = [r[2] - r[0] for r in p]
    used = set()
    for i, x in enumerate(t):
        if i in used or not 6 * S <= x <= 52 * S:
            continue
        take = [i]
        while len(take) < 3:
            at = t[take[-1]]
            l, r = left(t, at + 80 * MS), right(t, at + S)
            trial = next(
                (
                    j
                    for j in range(l, r)
                    if j not in used and all(abs(lag[j] - lag[w]) <= 2 * MS for w in take)
                ),
                None,
            )
            if trial is None:
                break
            take.append(trial)
        if len(take) < 3 or not (p[i][2] >= 6 * S and p[take[-1]][2] <= 54 * S):
            continue
        used.update(take)
        yield [p[k][m] for m in range(4) for k in take]


def options(t, peaks, unit, cap, width):
    """All allowed triples (lag spread, first lag, three peak indices in time units)."""
    a, b, c = t
    if b - a <= width * unit or c - b <= width * unit:
        raise ValueError("Requires separated targets")
    w = int(width * unit)
    for x in peaks[left(peaks, a - cap * unit) : right(peaks, a + cap * unit)]:
        u = x - a
        for y in peaks[left(peaks, b + u - w) : right(peaks, b + u + w)]:
            hi, lo = max(u, y - b), min(u, y - b)
            for z in peaks[left(peaks, c + hi - w) : right(peaks, c + lo + w)]:
                yield max(hi, z - c) - min(lo, z - c), u, (x, y, z)


def candidates(template, opts, snips):
    # Times for each list have already been verified unique. Keep every
    # choice and score each peak only once per position and template.
    @cache
    def score(i, time):
        return float(abs(np.correlate(template[i], snips[time], "full")[58:87]).max())

    return sorted(
        (-min(score(i, t) for i, t in enumerate(row)), lag, row, spread)
        for spread, lag, row in opts
    )


def estimate(row, h, meta):
    a, b, c = spacing(meta)[h - 2 : h + 1]
    return [((c - b) * u + (b - a) * v, c - a) for u, v in zip(row[h - 1], row[h + 1])]


def reference(estimate, seq, tol):
    # Exact comparisons against tol in microseconds on the 72 kHz grid.
    result = []
    for num, den in estimate:
        u, v = num * 1000, tol * MS * den
        start = -((v - u) // (den * 1000))
        stop = (u + v) // (den * 1000)
        i, j = left(seq, start), right(seq, stop)
        if j != i + 1:
            return None
        result.append(seq[i])
    return tuple(result)


def corr(a, b):
    v = np.correlate(a, b, "full")[58:87]
    return round(float(v[np.argmax(np.abs(v))]), 7)


def logs(folder, m):
    path = folder / "DCLDE_LaskerArrayDepth.csv"
    if digest(path) != "d39b2295e518b88db84585c38fdc1acf699f7f61289598b05b52ddab07a84ae9":
        raise ValueError("Check Lasker depth log")
    start = datetime.strptime(m["filename"][5:-5], "%Y%m%d_%H%M%S_%f")
    local = []
    with path.open() as f:
        next(f)
        for line in f:
            if not line.startswith("10/28/2017 "):
                continue
            stamp, _, a, b = line.strip().split(",")
            when = datetime.strptime(stamp, "%m/%d/%Y %H:%M:%S")
            if -4 <= (when - start).total_seconds() <= 64:
                local.append((when, float(a), float(b)))
    return {m["ship"]: local}


def gauge(m, time, data):
    query = datetime.strptime(m["filename"][5:-5], "%Y%m%d_%H%M%S_%f") + timedelta(
        seconds=int(time) / S
    )
    values = [z for z in data[m["ship"]] if abs((z[0] - query).total_seconds()) <= 2]
    result = {}
    for k, j in [("front", 1), ("rear", 2)]:
        samples = [v[j] for v in values if v[j] > 0 and math.isfinite(v[j])]
        if not samples:
            raise ValueError("Missing depth")
        result.update(
            {
                k + "_n": len(samples),
                k + "_min": min(samples),
                k + "_median": median(samples),
                k + "_max": max(samples),
            }
        )
    return result


def near(items, at, w):
    return items[left(items, at - w) : right(items, at + w)]


def neighbors(m, p, seq, t, exclude, template):
    candidates = []
    detail = {}
    for k in [4, 6]:
        pool = [
            (u, corr(template, p[k][u]))
            for u in near(seq[k], t, math.floor(0.9 * MS))
            if u != exclude.get(k)
        ]
        clean = [(u, c) for u, c in pool if abs(c) >= 0.75]
        detail["n" + str(k)] = len(clean)
        detail["corr" + str(k)] = clean[0][1] if len(clean) == 1 else ""
        candidates.append(clean[0][0] if len(clean) == 1 else None)
    a, b = candidates
    residual = None
    if None not in candidates:
        x, y, z = spacing(m)[3:6]
        residual = ((z - x) * t - (z - y) * a - (y - x) * b) / (z - x)
    detail["res_us"] = round(1000 * residual / MS, 4) if residual is not None else ""
    ok = residual is not None and abs(residual) <= 9
    return detail, {k: v for k, v in zip([4, 6], [a, b]) if v is not None}, ok


def front(p, seq, t, delta, rad):
    matched = {}
    for k in [1, 3]:
        v = [
            u
            for u in near(seq[k], t[k] + delta, math.floor(rad * MS))
            if u != t[k] and abs(corr(p[k][u], p[k][t[k]])) >= 0.60
        ]
        if len(v) != 1:
            return False
        matched[k] = v[0]
    return abs(matched[1] - matched[3]) <= 1.6 * MS


def get(folder, catalog, gauges):
    files = manifest(catalog)
    m = files[MINUTE - 1]
    assert m["filename"] == "1705_20171028_204027_033.flac"
    depth = logs(gauges, m)
    x = audio(folder, m)
    peaks = {k: detect(x[:, k - 1]) for k in range(1, 7)}
    del x
    seq = {j: list(map(int, v[0])) for j, v in peaks.items()}
    p = {j: dict(zip(seq[j], v[1])) for j, v in peaks.items()}

    def group(j):
        pairs = link(peaks[j], peaks[j + 2], 1.6)
        return {seq[j][u]: seq[j + 2][v] for u, v in sorted(pairs.items())}

    roster = list(groups(list(plane(group(1), group(4), m))))
    if len(roster) != 236:
        raise ValueError("Check minute-2 peak detector")
    t = {k: tuple(roster[KEY - 1][3 * i : 3 * i + 3]) for i, k in enumerate([1, 3, 4, 6])}
    late = reference(estimate(t, 5, m), seq[5], 125)
    template = [p[1][s] for s in t[1]]
    pool = list(options(t[1], seq[5], MS, 5200, 2))
    choices = [pos for neg, lag, pos, w in candidates(template, pool, p[5]) if neg <= -0.75]
    (early,) = choices
    assert all(v > u for u, v in zip(early, late))
    rows = []
    for no, (u, v) in enumerate(zip(early, late), 1):
        chosen = {k: row[no - 1] for k, row in t.items()}
        gauges = gauge(m, v, depth)
        _, close, yes = neighbors(m, p, seq, u, chosen, p[5][u])
        assert yes
        assert front(p, seq, chosen, u - v, 1.5)
        for k in [1, 3]:
            found = [
                mark
                for mark in near(seq[k], chosen[k] + u - v, 108)
                if mark != chosen[k] and abs(corr(p[k][mark], p[k][chosen[k]])) >= 0.60
            ]
            (close[k],) = found
        mid = reference(estimate({k: (close[k], chosen[k]) for k in [1, 3]}, 2, m), seq[2], 125)
        assert mid is not None
        close[2], chosen[2] = mid
        close[5], chosen[5] = u, v
        for k in range(1, 7):
            assert close[k] < chosen[k]
            z = gauges["front_median" if k <= 3 else "rear_median"]
            rows.append(
                {
                    "no": no,
                    "ch": k,
                    "h_cm": spacing(m)[k - 1],
                    "z_cm": round(z * 100),
                    "early": close[k],
                    "late": chosen[k],
                    "delta": chosen[k] - close[k],
                    "r": corr(p[k][close[k]], p[k][chosen[k]]),
                }
            )
    return rows

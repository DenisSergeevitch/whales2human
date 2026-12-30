"""Recover the exact 5 ms comparison of #4406 without a checkout of that PR."""

from bisect import bisect_left
from collections import Counter
from decimal import Decimal
from hashlib import file_digest
from pathlib import Path
from typing import NamedTuple

import numpy as np
import rdata

EXPERIMENTS = Path(__file__).resolve().parents[1]
TAGS = ("sw19_241a", "sw19_241b")
S = 10**13  # ticks per second in the decimal click lists
MINUTE = 60 * S
OFFSET = 4230 * S


class Case(NamedTuple):
    hour: int
    x: float       # raw B start, seconds
    z: float       # earlier vertical gap, metres
    lag: float     # signed difference after adjusting B, seconds


def verify(path, digest):
    with path.open("rb") as f:
        if file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(f"Check input {path.name}")


def windows(times, lo, hi, stride):
    rows = np.lib.stride_tricks.sliding_window_view(times, 13)[::stride]
    rows = rows[(rows[:, 0] >= lo) & (rows[:, -1] < hi)]
    gaps = np.diff(rows, axis=1)
    keep = ((gaps >= 3*S//10) & (gaps <= 2*S)).all(axis=1)
    return rows[keep, 0], gaps[keep], np.flatnonzero(keep) * stride


def pair(a, b, reverse=False):
    ta, left, _ = a
    tb, right, starts = b
    pairs = []
    tol = S // 200
    # A cheap first-gap screen leaves the full twelve-gap test unchanged.
    for i, row in enumerate(left):
        if reverse:
            row = row[::-1]
        near = np.flatnonzero(abs(right[:, 0] - row[0]) <= tol)
        good = near[(abs(right[near] - row) <= tol).all(axis=1)]
        pairs.extend((i, j) for j in good)
    ac = Counter(i for i, _ in pairs)
    bc = Counter(j for _, j in pairs)
    unique = sorted((j, i) for i, j in pairs if ac[i] == bc[j] == 1)
    # Keep physical indices, including any intervening ineligible windows.
    return [(int(ta[i]), int(tb[j])) for j, i in unique
            if all(j == k or abs(starts[j] - starts[k]) >= 13 for k, _ in unique)]


def earlier(grids, cutoff):
    last = [bisect_left(times, cutoff) - 1 for times, _ in grids]
    if any(i < 0 or cutoff - t[i] > MINUTE for i, (t, _) in zip(last, grids)):
        raise ValueError("Missing earlier pressure reading")
    at = min(t[i] for i, (t, _) in zip(last, grids))
    out = []
    for i, (t, depth) in zip(last, grids):
        if t[i] == at:
            out.append(depth[i])
        elif i and t[i-1] < at and t[i] - t[i-1] == MINUTE:
            out.append(depth[i-1] + (depth[i] - depth[i-1]) * ((at - t[i-1]) / MINUTE))
        else:
            raise ValueError("Invalid pressure bracket")
    return abs(out[0] - out[1])


def recover(root):
    for line in (EXPERIMENTS / "pressure-time.sha256").read_text().splitlines():
        digest, name = line.split()
        verify(root / name, digest)
    series = {f'"{tag}"'.encode(): [] for tag in TAGS}
    with (root / "S429C/clall.txt").open("rb") as f:
        for line in f:
            if b'"sw19_241' in line:
                _, stamp, tag, _ = line.split()
                tick = Decimal(stamp.decode()) * S
                if tick != int(tick):
                    raise ValueError("Unexpected precision")
                series[tag].append(int(tick))
    a, b = [np.array(sorted(v), dtype=np.int64) for v in series.values()]
    if (len(a), len(b)) != (168025, 91942):
        raise ValueError("Click count mismatch")
    b += OFFSET

    m = rdata.read_rda(root / "S160W/Supplementary_data.Rdata")["mtab"]
    grids = []
    for tag, count in zip(TAGS, (1406, 1254)):
        rows = m.loc[m.ind == tag].sort_values("datetime")
        t = [(round((x - 1567036800) * 10) - 307654) * (S // 10) for x in rows.datetime]
        z = list(map(float, rows.depth_first))
        if len(t) != count or not np.isfinite(z).all() or not np.all(np.diff(t) == MINUTE):
            raise ValueError("Pressure coverage mismatch")
        grids.append((t, z))
    if (grids[1][0][0] - grids[0][0][0]) % MINUTE != 25*S:
        raise ValueError("Pressure phase mismatch")

    q = int(max(a[0], b[0])) + 10860*S
    u = q + 18000*S
    end = int(min(a[-1], b[-1])) - MINUTE
    samples = []
    for lo, hi, expected in ((q + MINUTE, u, 22), (u + MINUTE, end, 20)):
        left, right = windows(a, lo, hi, 13), windows(b, lo, hi, 1)
        links = pair(left, right)
        decoy = pair(left, right, reverse=True)
        print("eligible A B, kept, reversed", len(left[0]), len(right[0]), len(links), len(decoy))
        if len(links) != expected or decoy:
            raise ValueError("Cannot reproduce the original links")
        rows = []
        for at, bt in links:
            cutoff = bt - 10*S
            if cutoff >= at:
                raise ValueError("Late pressure cutoff")
            earlier(grids, cutoff - 600*S)  # same coverage requirement as #4406
            rows.append(Case(1 + (bt-q)//(3600*S), (bt-OFFSET)/S,
                             earlier(grids, cutoff), (at-bt)/S))
        samples.append(rows)
    return samples

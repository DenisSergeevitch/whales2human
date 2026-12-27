"""Directional histories for T-4028. All clocks are integer 16 kHz samples."""
from typing import NamedTuple

import duckdb
import numpy as np

FS = 16_000
MS = 16
C3, C6, C15 = np.cos(np.deg2rad([3, 6, 15]))


class Marks(NamedTuple):
    t: np.ndarray
    row: np.ndarray
    u: np.ndarray
    bearing: np.ndarray
    level: np.ndarray
    quality: np.ndarray
    fit: np.ndarray

    def take(self, which):
        return Marks(*(x[which] for x in self))

    def window(self, start, end):
        i, j = self.t.searchsorted((start, end))
        return self.take(slice(i, j))

    def aligned(self, start, length):
        x = self.window(start, start + length)
        return x._replace(t=x.t - start)


def load_clicks(path, stamps):
    # No retrospective whale, echo, fit-by-file or track membership labels.
    with duckdb.connect(config={"threads": 1}) as con:
        con.execute("create temp table keep(stamp varchar primary key)")
        con.executemany("insert into keep values (?)", [(s,) for s in sorted(stamps)])
        data = con.execute("""
            select recording, file_row_number as idx, second as t, loud, alike,
                   khz, bearing, x, y, up from read_parquet(?, file_row_number=true)
            where recording in (select stamp from keep)
            order by recording, second, idx
        """, [str(path)]).fetchnumpy()

    def col(k, digits):
        return data[k].astype(float).round(digits)

    v = np.column_stack([col(k, 3) for k in ("x", "y", "up")])
    norm = np.linalg.norm(v, axis=1)
    loud = col("loud", 1)
    ok = (loud > 11.8) & (col("alike", 2) > .40) & (col("khz", 2) < 4.60)
    t = np.rint(data["t"].astype(float) * FS).astype(np.int64)
    all_marks = Marks(t, data["idx"], v / np.maximum(norm[:, None], 1e-12),
                      col("bearing", 1), loud, ok, (norm > .88) & (norm < 1.12))
    names = data["recording"]
    edges = np.r_[0, 1 + np.flatnonzero(names[1:] != names[:-1]), len(names)]
    result = {s: all_marks.take(slice(0, 0)) for s in stamps}
    for lo, hi in zip(edges, edges[1:]):
        if lo < hi:
            if np.any(np.diff(t[lo:hi]) <= 0):
                raise ValueError("Check time ties or order")
            result[names[lo]] = all_marks.take(slice(lo, hi))
    return result


class Cone(NamedTuple):
    centre: np.ndarray
    az: float
    seed: int
    marks: Marks
    n: int                  # history before h
    median: float

    @property
    def times(self):
        return self.marks.t[:self.n]


def thin(times):
    return np.flatnonzero(np.r_[True, np.diff(times) > 120 * MS]) if len(times) else []


def cones(raw, h, count):
    """h is the start of the ten-second anchor block. Fit on [h-30s,h)."""
    count["blocks"] += 1
    x = raw.window(h - 30 * FS, h + 13 * FS)
    past = (x.t < h) & x.quality
    loud = past.sum()
    n = np.count_nonzero(past & x.fit)
    if loud < 24 or 10 * n < 7 * loud or not 24 <= n <= 600:
        reason = "few_loud" if loud < 24 else "bad_fit" if 10*n < 7*loud else "density"
        count[reason] += 1
        return []
    x = x.take(x.quality & x.fit)
    v = x.u[:n]
    close = v @ v.T > C3
    density = close.sum(1)
    accepted = []
    while density.max() >= 12:
        s = density.argmax()
        c = np.median(v[close[s]], axis=0)
        c /= np.linalg.norm(c)
        density[v @ c >= C6] = 0
        density[s] = 0
        count["seeds"] += 1
        if any(c @ a.centre >= C6 for a in accepted):
            count["overlap"] += 1
            continue
        group = x.take(x.u @ c > C3)
        marks = group.take(thin(group.t))
        k = marks.t.searchsorted(h)
        if k < 12:
            count["sparse"] += 1
            continue
        gaps = np.diff(marks.t[:k])
        m = np.median(gaps)
        if not .35 * FS <= m <= 1.2 * FS:
            count["pace"] += 1
            continue
        near = (10 * gaps > 7 * m) & (10 * gaps < 13 * m)
        changes = abs(np.diff(gaps))[near[:-1] & near[1:]]
        if len(changes) < 5 or not .005 <= np.median(changes) / m < .10:
            count["uneven"] += 1
            continue
        accepted.append(Cone(c, x.bearing[s], x.row[s], marks, k, m))
    count["cones"] += len(accepted)
    count["two_cones"] += int(len(accepted) >= 2)
    return accepted


def separated(a, b):
    return (a.centre @ b.centre <= C15 and
            abs(round(10 * (a.az - b.az) + 1800) % 3600 - 1800) >= 150)


def copied(a, b):
    x, y = np.diff(a.times), np.diff(b.times)
    if min(len(x), len(y)) < 12:
        return False
    same = abs(x[:, None] - y) <= 24
    i, j = np.nonzero(same)
    for k in np.flatnonzero(np.bincount(j - i + len(x)) >= 10) - len(x):
        d = same.diagonal(int(k))
        if len(d) >= 12 and np.convolve(d, np.ones(12, int), "valid").max() >= 10:
            return True
    return False


def link(local, witness, rotate_at=None):
    """Mutually unique timing links. lag = witness minus local, past only."""
    matches = []
    for i, a in enumerate(local):
        for j, b in enumerate(witness):
            times = b.times
            if rotate_at is not None:
                times = (times - rotate_at + 10 * FS) % (30 * FS) + rotate_at - 30 * FS
            diff = (times[None, :] - a.times[:, None]).ravel()
            diff = diff[abs(diff) < 2 * FS]
            if len(diff) < 9:
                continue
            d = np.sort(diff)
            n = d.searchsorted(d + 16 * MS) - np.arange(len(d))
            k = n.argmax()
            rival = n[abs(d - d[k]) > 100 * MS].max(initial=0)
            if n[k] >= 9 and 2 * n[k] >= 3 * rival:
                hits = diff[(d[k] <= diff) & (diff < d[k] + 16 * MS)]
                matches.append((i, j, int(np.median(hits[-5:]))))
    return {i: (witness[j], lag) for i, j, lag in matches
            if sum(k == i or q == j for k, q, _ in matches) == 1}

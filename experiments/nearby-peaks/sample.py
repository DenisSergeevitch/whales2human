"""T-3921. Recover the clock, project the peaks and rerun slow.listeners."""
from collections import defaultdict
import csv
from datetime import date
from decimal import Decimal
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
SLOW = HERE.parent / "slow-listeners"
MINUTES = HERE.parent / "whale-minutes"
COS8 = np.cos(np.deg2rad(8))
OFF = (np.arange(360)[:, None] + np.arange(-12, 13)) % 360
RULES = ("six", "first", "last", "loudest")


def verify(folder):
    if not __debug__:
        raise RuntimeError("Run with checks enabled")
    for line in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        expected, name = line.split()
        if name.endswith(".parquet"):
            with (folder / name).open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
        else:
            data = (HERE.parent / name).read_bytes().replace(b"\r\n", b"\n")
            actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            raise ValueError(f"Wrong version of {name}")


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def hundredths(value):
    x = Decimal(value) * 100
    assert x == int(x)
    return int(x)


def calendar(year, counts):
    lengths = {r["recording"]: int(r["seconds"])
               for r in rows(SLOW / f"{year}-recordings.csv")}
    bouts, listeners = defaultdict(list), defaultdict(list)
    for r in rows(SLOW / f"{year}-bouts.csv"):
        bouts[r["recording"]].append((hundredths(r["begin"]),
                                      hundredths(r["end"]), float(r["bearing"])))
    for r in rows(SLOW / f"{year}-listeners.csv"):
        if r["who"] == "listener":
            c = float(r["bearing"])
            assert c.is_integer() and -180 <= c < 180
            listeners[r["recording"]].append((int(c), r["clicks_in_5s"]))
    counts.update(files=len(lengths), with_bouts=len(bouts))
    for name, events in sorted(bouts.items()):
        last, starts = -10**9, []
        for t, _, _ in sorted(events):
            counts["bouts"] += 1
            if not 6000 <= t <= lengths[name] * 100 - 6000:
                counts["edge"] += 1
            elif t - last <= 9000:
                counts["previous"] += 1
            else:
                starts.append(t)
            last = t
        if not starts:
            continue
        splits = [round(t / 500) for t in starts]
        old = {}
        for centre, code in listeners[name]:
            assert centre not in old and all(12 <= i <= len(code) - 12 for i in splits)
            old[centre] = np.array([[int(v, 36) >= 2 for v in code[i-12:i+12]]
                                    for i in splits])
        stamp = name.split(".")[1]
        yield stamp, np.array(starts), np.array(splits), old, np.array(events), lengths[name]


def calibration(year):
    r, = [x for x in rows(MINUTES / "recorders.csv") if x["recorder"] == str(year)]
    assert not any(x["recorder"] == str(year) for x in rows(MINUTES / "moved.csv"))
    assert r["corner"] == "3" and r.get("swapped") != "yes" and r["samples_per_s"] == "16000"
    arms = np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])
    vertices = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]])
    vertices = vertices * 0.589 / (2 * np.sqrt(2))
    basis = (vertices[[1, 3, 0]] - vertices[2]) / arms[:, None]
    old = json.loads((SLOW / "array.json").read_text())[str(year)]
    up = np.array(old["up"])
    a = np.cross(up, [1, 0, 0] if abs(up[0]) < 0.9 else [0, 1, 0])
    a /= np.linalg.norm(a)
    return np.linalg.solve(basis.T, np.array(old["T"]).T), a, np.cross(up, a)


def links(tick, h):
    """All edges, including those that jump over another row."""
    assert np.all(np.diff(tick) >= 128)
    graph = defaultdict(list)
    for k in range(1, 4):  # four steps take at least 512 samples
        i = np.flatnonzero(tick[k:] - tick[:-k] < 400)
        for a in i[(h[i] * h[i+k]).sum(axis=1) > COS8].tolist():
            graph[a].append((a + k, int(tick[a+k] - tick[a])))
    return sorted(graph.items())


def merge(n, graph, level, cut=400, rule="six"):
    """The anchor can lose. A later survivor is visited in its own turn."""
    keep = [True] * n
    for i, edges in graph:
        if not keep[i] or edges[0][1] >= cut:
            continue
        group = [i] + [j for j, lag in edges if lag < cut and keep[j]]
        if len(group) == 1:
            continue
        if rule == "first":
            best = i
        elif rule == "last":
            best = group[-1]
        else:
            assert rule in ("six", "loudest")
            limit = max(map(level.__getitem__, group)) - (60 if rule == "six" else 0)
            best = next(j for j in group if level[j] >= limit)
        for j in group:
            keep[j] = j == best
    return np.array(keep, dtype=bool)


class File:
    def __init__(self, meta, times, tick, level, h, az):
        self.stamp, self.starts, self.splits, self.printed, self.events, self.length = meta
        self.day = self.stamp[:8]
        self.week = (date.fromisoformat(self.day) - date(1970, 1, 1)).days // 7
        self.t, self.tick, self.level, self.h = times, tick, level, h
        self.graph = links(tick, h)
        self.all = np.ones(len(tick), dtype=bool)
        self.edges = 5 * (self.splits[:, None] + np.arange(-12, 13))
        self.aligned = (self.starts[:, None] + 500 * np.arange(-12, 13)) / 100
        # Store both directions of the sector-to-peak relation.
        inside = abs((az[:, None] - np.arange(-180, 180) + 180) % 360 - 180) < 6
        self.count = inside.sum(0)
        self.index = [np.flatnonzero(column) for column in inside.T]
        self.votes = [np.flatnonzero(row) for row in inside]

    def select(self, keep, removed=None):
        n = self.count.copy()
        if removed is None:
            removed = np.flatnonzero(~keep)
        for j in removed:
            n[self.votes[j]] -= 1
        out = []
        while n.max() >= 30:
            i = int(n.argmax())
            pos = self.index[i]
            d = np.diff(self.t[pos[keep[pos]]])
            if np.count_nonzero((d > 0.25) & (d < 1.6)) >= 20:
                out.append(i - 180)
            n[OFF[i]] = 0
        return sorted(out)

    def score(self, keep, centres=None, aligned=False):
        if centres is None:
            centres = self.select(keep)
        edges = self.aligned if aligned else self.edges
        out = {}
        for c in centres:
            pos = self.index[c + 180]
            out[c] = np.diff(np.searchsorted(self.t[pos[keep[pos]]], edges)) >= 2
        return out

    def merge(self, cut=400, rule="six"):
        return merge(len(self.t), self.graph, self.level, cut, rule)


def files(folder, counts):
    verify(folder)
    for year in (2022, 2024):
        matrix, a, b = calibration(year)
        batch = list(calendar(year, counts))
        keys = [x[0] for x in batch]
        q = duckdb.execute("""
            SELECT recording, second, loud, alike, x, y, up
            FROM read_parquet(?) WHERE recording IN (SELECT unnest(?))
            ORDER BY recording, second
        """, [str(folder / f"{year}.parquet"), keys]).fetchnumpy()
        assert all(v.dtype == np.float32 and np.isfinite(v).all()
                   for k, v in q.items() if k != "recording")
        names, first, number = np.unique(q["recording"], return_index=True,
                                         return_counts=True)
        assert list(names) == keys
        for meta, start, n in zip(batch, first, number):
            sl = slice(start, start+n)
            t = q["second"][sl].astype(float)
            ticks = np.rint(16000 * t).astype(np.int64)
            assert (0 <= t).all() and t[-1] < meta[-1] < 1024
            assert np.array_equal((ticks / 16000).astype("f4"), t)
            assert np.all(np.diff(ticks) >= 128)
            assert np.array_equal(np.floor(t / 5), ticks // 80000)
            pos = np.flatnonzero((q["loud"][sl] > np.float32(11.8)) &
                                 (q["alike"][sl] > np.float32(0.4)))
            v = np.column_stack([q[k][sl][pos] for k in ("x", "y", "up")])
            w = v.astype(float) @ matrix
            norm = np.linalg.norm(w, axis=1)
            h = w / np.maximum(norm, 1e-12)[:, None]
            az = np.degrees(np.arctan2(h @ b, h @ a))
            fit = abs(norm - 1) < 0.12
            far = (abs((az[:, None] - meta[4][:, 2] + 180) % 360 - 180) > 15).all(1)
            take = fit & far
            j = pos[take]
            loud = q["loud"][sl][j]
            level = np.rint(loud.astype(float) * 10).astype(int)
            assert np.array_equal((level / 10).astype("f4"), loud)
            counts.update(rows=int(n), scalar=len(pos), fit=int(fit.sum()), strict=len(j))
            yield File(meta, t[j], ticks[j], level.tolist(), h[take], az[take])

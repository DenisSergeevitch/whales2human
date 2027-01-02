"""T-3850. Lock all observations except admission at two rounded cutoffs."""
from collections import defaultdict
import csv
from dataclasses import dataclass
from datetime import datetime
import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
SLOW = HERE.parent / "slow-listeners"
MINUTES = HERE.parent / "whale-minutes"
UNIT = 1_000_000
CUTS = ((np.float32(11.8), 1), (np.float32(0.4), 2))


def verify(folder):
    for line in (HERE / "inputs.sha256").read_text(encoding="ascii").splitlines():
        expected, name = line.split()
        if name.endswith(".parquet"):
            with (folder / name).open("rb") as stream:
                actual = hashlib.file_digest(stream, "sha256").hexdigest()
        else:
            data = (HERE.parent / name).read_bytes().replace(b"\r\n", b"\n")
            actual = hashlib.sha256(data).hexdigest()
        if actual != expected:
            raise ValueError(f"Wrong input version: {name}")


def rounded(x, digits):
    return np.round(np.array([x], dtype="f4"), digits)[0]


def preimage(cut, digits):
    """Closed binary32 interval. On [0, 32] each rounding stage is monotone."""
    def value(bits):
        return np.uint32(bits).view("f4")

    def first(strict):
        lo, hi = 0, int(np.float32(32).view("u4"))
        while hi - lo > 1:
            mid = (lo + hi) // 2
            x = rounded(value(mid), digits)
            if x > cut or (not strict and x == cut):
                hi = mid
            else:
                lo = mid
        return hi

    a, b = first(False), first(True) - 1
    assert value(a) < cut < value(b)
    assert rounded(value(a - 1), digits) < cut < rounded(value(b + 1), digits)
    assert rounded(value(a), digits) == rounded(value(b), digits) == cut
    return value(a), value(b)


def rows(path):
    with path.open(encoding="utf-8", newline="") as stream:
        yield from csv.DictReader(stream)


def calibration(year):
    r, = [x for x in rows(MINUTES / "recorders.csv") if x["recorder"] == str(year)]
    assert not any(x["recorder"] == str(year) for x in rows(MINUTES / "moved.csv"))
    assert r["corner"] == "3" and r.get("swapped") != "yes"
    arms = np.array([float(r[k]) / 100 for k in ("x_cm", "y_cm", "up_cm")])
    vertex = np.array([[1, 1, 1], [1, -1, -1], [-1, 1, -1], [-1, -1, 1]])
    vertex = vertex * 0.589 / (2 * np.sqrt(2))
    basis = (vertex[[1, 3, 0]] - vertex[2]) / arms[:, None]
    old = json.loads((SLOW / "array.json").read_text())[str(year)]
    up = np.array(old["up"])
    a = np.cross(up, [1, 0, 0] if abs(up[0]) < 0.9 else [0, 1, 0])
    a /= np.linalg.norm(a)
    return basis, np.linalg.solve(basis.T, np.array(old["T"]).T), a, np.cross(up, a)


def project(v, callers, cal):
    _, matrix, a, b = cal
    w = v.astype(float) @ matrix
    norm = np.linalg.norm(w, axis=1)
    h = w / np.maximum(norm, 1e-12)[:, None]
    az = np.degrees(np.arctan2(h @ b, h @ a))
    far = (abs((az[:, None] - callers + 180) % 360 - 180) > 15).all(axis=1)
    keep = (abs(norm - 1) < 0.12) & far
    return keep, az[keep]


def calendar(year):
    files = {r["recording"]: int(r["seconds"])
             for r in rows(SLOW / f"{year}-recordings.csv")}
    bouts, listeners = defaultdict(list), defaultdict(list)
    for r in rows(SLOW / f"{year}-bouts.csv"):
        bouts[r["recording"]].append((float(r["begin"]), float(r["bearing"])))
    for r in rows(SLOW / f"{year}-listeners.csv"):
        if r["who"] == "listener":
            c = float(r["bearing"])
            assert c.is_integer() and -180 <= c < 180
            listeners[r["recording"]].append((int(c), r["clicks_in_5s"]))
    for name, series in sorted(bouts.items()):
        last, splits = -np.inf, []
        for t, _ in sorted(series):
            if t - last > 90 and 60 <= t <= files[name] - 60:
                splits.append(round(t / 5))
            last = t
        if not splits:
            continue
        old = []
        for c, counts in sorted(listeners[name]):
            assert all(12 <= i <= len(counts) - 12 for i in splits)
            old.append((c, tuple(sum((int(x, 36) >= 2) << j
                                     for j, x in enumerate(counts[i-12:i+12]))
                                 for i in splits)))
        if old:
            centres = [c for c, _ in old]
            assert min(np.diff(centres + [centres[0] + 360])) >= 13
        stamp = name.split(".")[1]
        date = datetime.strptime(stamp, "%Y%m%dT%H%M%SZ")
        week = (date - datetime(1970, 1, 1)).days // 7
        yield stamp, week, tuple(splits), tuple(old), np.array([b for _, b in series])


@dataclass(eq=False)
class Record:
    stamp: str
    week: int
    splits: tuple
    printed: tuple          # (signed integer centre, 24-bit activity words by start)
    times: np.ndarray       # seconds, sorted double
    angles: np.ndarray      # integer millionths of degrees
    flags: np.ndarray       # 0 fixed, 1 loud, 2 alike, 3 both

    @property
    def full(self):
        return (1 << int(np.count_nonzero(self.flags))) - 1

    def bits(self):
        index = 0
        for flag in self.flags:
            yield (1 << index) if flag else 0
            index += int(bool(flag))


def release(folder):
    verify(folder)
    for year in (2022, 2024):
        files = list(calendar(year))
        cal = calibration(year)
        q = duckdb.execute("""
            SELECT recording, second, loud, alike, x, y, up
            FROM read_parquet(?) WHERE recording IN (SELECT unnest(?))
            ORDER BY recording, second
        """, [str(folder / f"{year}.parquet"), [x[0] for x in files]]).fetchnumpy()
        assert all(v.dtype == np.float32 and np.isfinite(v).all()
                   for k, v in q.items() if k != "recording")
        # Every retained higher value is itself a witness. Equal fields
        # have input witnesses on both sides of the original strict cut.
        keep = np.ones(len(q["second"]), bool)
        flags = np.zeros(len(keep), dtype=np.uint8)
        for j, (name, (cut, digits)) in enumerate(zip(("loud", "alike"), CUTS)):
            preimage(cut, digits)
            x = q[name]
            assert np.array_equal(np.round(x, digits), x)
            keep &= x >= cut
            flags[x == cut] |= 1 << j
        stamps, first, count = np.unique(q["recording"], return_index=True,
                                         return_counts=True)
        assert list(stamps) == [x[0] for x in files]
        for (stamp, week, splits, old, calls), i, n in zip(files, first, count):
            pos = np.flatnonzero(keep[i:i+n]) + i
            v = np.column_stack([q[k][pos] for k in ("x", "y", "up")])
            ok, az = project(v, calls, cal)
            t = q["second"][pos[ok]].astype(float)
            assert (np.diff(t) > 0).all() and (t >= 0).all()
            angles = np.rint(az * UNIT).astype(np.int64)
            # Strict membership can change only on an integer bearing.
            at = angles % UNIT == 0
            assert np.all(az[at] == angles[at] / UNIT)
            yield Record(stamp, week, splits, old, t, angles, flags[pos[ok]])

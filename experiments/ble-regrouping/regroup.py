"""Rebuild groupings from local, verified detector caches. Run as described in README."""

import csv
import hashlib
import importlib.util
import sys
from datetime import datetime
from pathlib import Path
from statistics import median
import numpy as np


def checked(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(path)


def original(root):
    path = root / "primary/followup/check.py"
    checked(path, "294a9b384214923bb9b9cb57c176fed65fac37609646c431c10ae72c33f7bf3c")
    checked(
        root / "primary/plan.md", "da8315e1375db00d6a77705dddcb2382c61a00ab49711ca3b32b91fb048f1baa"
    )
    spec = importlib.util.spec_from_file_location("original", path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.verify(root)
    return mod


def cases(root):
    checked(
        root / "windows.csv", "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
    )
    checked(
        root / "noaa.sha256", "d15166fa3ae19e62fd3381fc23b7c33a42c2afbc1df974034a4ea59a69d2b54d"
    )
    with (root / "windows.csv").open(newline="") as f:
        return [r for r in csv.DictReader(f) if r["cand"] == "True"]


def offset(r, key):
    stamp = lambda k: datetime.strptime(r[k], "%Y%m%dT%H%M%SZ")
    seconds = 60 * int(r["minute"])
    if key == "B":
        seconds += int((stamp("A") - stamp("B")).total_seconds()) - 51
    return seconds * 1_000_000


def frame(tilt, az):
    h, b = np.radians([tilt, az])
    up = np.array([np.sin(h) * np.cos(b), np.sin(h) * np.sin(b), np.cos(h)])
    x = np.array([1.0, 0.0, 0.0]) - up[0] * up
    x /= np.linalg.norm(x)
    return np.array([x, np.cross(up, x), up])


def marks(root, r, key, orient=None):
    name = ("AMAR384." if key == "A" else "AMAR705.") + r[key] + ".flac.npy"
    data = np.load(root / "cache" / name, allow_pickle=False)
    t = data[:, 0].astype(np.int64) - offset(r, key)
    valid = (t >= 0) & (t < 60_000_000)
    if orient is None:
        orient = (18.2, 170) if key == "A" else (1.7, 125)
    x, y, z = (data[valid, 1:] @ frame(*orient).T).T
    return t[valid], np.degrees(np.arctan2(y, x)) % 360, np.degrees(np.arcsin(z.clip(-1, 1)))


def listed(events, r, key):
    off = offset(r, key)
    items = [
        (t - off, az % 360, el)
        for track in events[r[key]].values()
        for t, (az, el) in track.items()
        if off <= t < off + 60_000_000
    ]
    return np.asarray(items).reshape(-1, 3).T


def group(mod, points):
    t, b, h = points
    groups = {}
    for j in range(8):
        if len(t) < 12:
            break
        s = np.sort(b)
        ext = np.r_[s, s + 360]
        sizes = np.searchsorted(ext, s + 10, side="right") - np.arange(len(s))
        idx = sizes.argmax()
        if sizes[idx] < 12:
            break
        arc = ext[idx : idx + sizes[idx]]
        center = np.degrees(np.angle(np.exp(1j * np.radians(arc)).mean()))
        chosen = abs((b - center + 180) % 360 - 180) <= 7.5
        groups[j] = {
            int(x): (float(y), float(z)) for x, y, z in zip(t[chosen], b[chosen], h[chosen])
        }
        t, b, h = t[~chosen], b[~chosen], h[~chosen]
    return mod.active(groups, 0)


def fast_peak(x, y, n, mod):
    """Same peak search as T-3063 with integer arrays for dense raw groups."""
    if min(len(x), len(y)) < n:
        return []
    diff = np.subtract.outer(np.asarray(x, dtype=np.int64), np.asarray(y, dtype=np.int64))
    ds = np.sort(diff[np.abs(diff) < 2_000_000])
    if len(ds) < n:
        return []
    start, where = np.unique(ds, return_index=True)
    counts = np.searchsorted(ds, start + 30_000) - where
    i = counts.argmax()
    peak = int(start[i])
    rival = counts[abs(start - peak) > 100_000].max(initial=0)
    if counts[i] < max(n, 2 * rival):
        return []
    matches = mod.fixed(x, y, peak, peak + 30_000)
    return matches if len(matches) >= n else []


def pairs(mod, a, b, shift=0):
    if shift:
        b = (
            {
                j: {(t + shift * mod.US) % mod.MIN: v for t, v in marks.items()}
                for j, marks in b[0].items()
            },
            b[1],
        )
    # Use the pinned selection and matching rules with the vectorised peak counts.
    slow = mod.detect
    try:
        mod.detect = lambda x, y, n: fast_peak(x, y, n, mod)
        return mod.quartets(a, b, False)
    finally:
        mod.detect = slow


def details(links):
    if not links:
        return ["", "", ""]
    q = min(links)
    return ["-".join(map(str, q)), *[median(x - y for x, y in v) / 1000 for v in links[q]]]


def run(root, out):
    mod = original(root)
    rs = cases(root)
    a, b = [mod.load(root, device)[2] for device in (mod.A, mod.B)]
    rows = []
    for r in rs:
        ga, gb = [group(mod, marks(root, r, k)) for k in ("A", "B")]
        sa, sb = [group(mod, listed(e, r, k)) for k, e in [("A", a), ("B", b)]]
        direct = pairs(mod, ga, gb)
        labels = [int(bool(pairs(mod, ga, gb, s))) for s in (20, -20, 7, -13)]
        rows.append(
            [
                r["start_utc"],
                r["A"],
                r["minute"],
                r["B"],
                int(r["full"] == "True"),
                int(bool(direct)),
                int(bool(pairs(mod, sa, sb))),
                *labels,
                *details(direct),
            ]
        )
    with out.open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(
            "utc A m B original raw regrouped_table plus20 minus20 plus7 minus13 quartet lag1_ms lag2_ms".split()
        )
        writer.writerows(rows)
    print(
        "scope candidates original raw kept lost gained both_negative table_kept table_gained controls(+20,-20,+7,-13)"
    )

    def counts(seq):
        q = np.array([v[4:11] for v in seq])
        x, y, z = q[:, :3].T
        return [
            len(x),
            sum(x),
            sum(y),
            x @ y,
            x @ (1 - y),
            (1 - x) @ y,
            (1 - x) @ (1 - y),
            x @ z,
            (1 - x) @ z,
            *q[:, 3:].sum(axis=0),
        ]

    days = sorted({v[0][:10] for v in rows})
    tot = counts(rows)
    print("all", *tot)
    rates = []
    for d in days:
        u = counts([r for r in rows if r[0][:10] == d])
        print(d, *u)
        rates.append((tot[3] - u[3]) / (tot[1] - u[1]))
    print("retained fraction omitting one date", round(min(rates), 4), round(max(rates), 4))
    for label, ours, theirs, n in [("losses", tot[4], 49, 143), ("gains", tot[5], 59, 85)]:
        print(label, "possible shared minutes", max(0, ours + theirs - n), min(ours, theirs))
    print("raw positives file pairs", len({(r[1], r[3]) for r in rows if r[5]}))


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]))

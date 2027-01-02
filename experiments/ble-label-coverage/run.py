"""Read only published summaries and pinned release data. Run with assertions on."""

import ast
from collections import Counter, defaultdict
import csv, hashlib, sys
from datetime import datetime, timedelta
from pathlib import Path
import numpy as np
import pyarrow.parquet as pq

root = Path(sys.argv[1])
US = 1000000


def checked(path, sha):
    if hashlib.sha256(path.read_bytes()).hexdigest() != sha:
        raise ValueError(path)
    return path


def rows(path, sha):
    with checked(root / path, sha).open(encoding="utf8", newline="") as f:
        return list(csv.DictReader(f))


panel = rows(
    "windows.csv", "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49"
)
assert len(panel) == 570 and len({r["start_utc"] for r in panel}) == len(panel)
names = {"A": "384", "B": "705"}


def offsets(r):
    start = datetime.strptime(r["start_utc"], "%Y-%m-%dT%H:%M:%SZ")
    values = [
        (start - datetime.strptime(r[k], "%Y%m%dT%H%M%SZ")).total_seconds() + s
        for k, s in [("A", 51), ("B", 0)]
    ]
    assert values[0] == 60 * int(r["minute"]) and start.strftime("%Y%m%d") == r["day"]
    return list(map(int, values))


def load():
    tables = {}
    for k, stem, pin in [
        (
            "A",
            "BLE2018-384",
            "25e5e0070b5186a761e2e917a7b77800d824b531a34e4dfaf346671e39d05fd4",
        ),
        (
            "B",
            "BLE2019-705",
            "52991c7b17f5306b5c2b410b2bf3e795e2d6cd0e6f0ef7e3a60a7ad6afec94e8",
        ),
    ]:
        stamps = sorted({r[k] for r in panel})
        path = checked(root / "clicks" / (stem + ".parquet"), pin)
        cols = ["recording", "second", "whale", "echo", "bearing"]
        t = pq.read_table(path, columns=cols, filters=[("recording", "in", stamps)])
        # Keep per-recording arrays. A label check includes echoes.
        codes = t["recording"].combine_chunks().dictionary_encode()
        ids = codes.indices.to_numpy()
        order = np.argsort(ids, kind="stable")
        cuts = np.cumsum(np.bincount(ids))[:-1]
        sec = t["second"].to_numpy()
        labels = t["whale"].to_numpy()
        echo = t["echo"].to_numpy()
        az = t["bearing"].to_numpy()
        for a, b in zip(codes.dictionary.to_pylist(), np.split(order, cuts)):
            take = b[np.isfinite(sec[b])]
            if k == "B":
                angles[a] = az[take].astype(float)
            tables[k, a] = (
                np.rint(sec[take].astype(float) * US).astype(np.int64),
                labels[take],
                echo[take],
            )
    return tables


def marks(t, offset, start, stop, label):
    x, w, e = t
    v = x - offset * US
    ok = (v >= start * US) & (v < stop * US) & (~e) & (w == label)
    return np.unique(v[ok])


def pair(a, b, lo, hi):
    i = j = 0
    hits = []
    while i < len(a) and j < len(b):
        v = a[i] - b[j]
        if v < lo:
            i += 1
        elif v >= hi:
            j += 1
        else:
            hits.append((a[i], b[j]))
            i += 1
            j += 1
    return hits


def train(a, b):
    if min(len(a), len(b)) < 12:
        return None
    gaps = np.subtract.outer(a, b).ravel()
    d = np.sort(gaps[abs(gaps) < 2 * US])
    if len(d) < 12:
        return None
    peaks = np.searchsorted(d, d + 30000) - np.arange(len(d))
    k = peaks.argmax()
    if peaks[k] < 2 * peaks[abs(d - d[k]) > 100000].max(initial=0):
        return None
    h = pair(a, b, d[k], d[k] + 30000)
    if len(h) < 12:
        return None
    return float(np.median([i - j for i, j in h]))


def fixed(a, b, lag):
    return pair(a, b, lag - 15000, np.nextafter(float(lag + 15000), np.inf))


def ceiling(n):
    seconds = n // 16000 + 1
    cap = 30 * (max(seconds, 300) // 30)
    assert cap == max(k + 60 for k in range(0, max(seconds, 300) - 59, 30))
    return cap


def headers():
    manifest = []
    sizes = {}
    for k, a in sorted({(k, r[k]) for r in panel for k in names}):
        name = f"AMAR{names[k]}.{a}.flac.head"
        path = root / "headers" / name
        if not path.exists():
            continue
        raw = path.read_bytes()
        assert (
            len(raw) == 42
            and raw[:4] == b"fLaC"
            and raw[4] & 127 == 0
            and int.from_bytes(raw[5:8], "big") == 34
        )
        x = int.from_bytes(raw[18:26], "big")
        n = x % (1 << 36)
        assert (x >> 44) == 16000 and ((x >> 41) & 7) == 3 and n > 0
        sizes[k, a] = (n, ceiling(n))
        manifest.append(f"{hashlib.sha256(raw).hexdigest()}  {name}\n")
    (root / "headers.sha256").write_text("".join(manifest))
    return sizes


def coverage(r, sizes, delta=0):
    start = offsets(r)
    stop = (start[0] + 60, start[1] + 60 + delta)
    if not all((k, r[k]) in sizes for k in names):
        return None
    data = [sizes[k, r[k]] for k in names]
    sound = all(x[0] >= 16000 * (u + 10) and u >= 60 for x, u in zip(data, stop))
    gaps = [x[1] - u for x, u in zip(data, stop)]
    return sound, min(gaps), gaps[0], gaps[1]


def audit(sizes, t):
    files = {(k, r[k]) for k in names for r in panel}
    pairs = {(r["A"], r["B"]) for r in panel}
    active = [r for r in panel if coverage(r, sizes) != None]
    violations = 0
    for k in names:
        selected = [(a, x) for (i, a), x in sizes.items() if i == k]
        checks = 0
        bad = 0
        for a, (n, c) in selected:
            if (k, a) not in t:
                continue
            tx, w, _ = t[k, a]
            if np.any(w >= 0):
                checks += 1
                bad += int(np.any(tx[w >= 0] > c * US + 1000))
        print(
            "device headers label-bearing files violations",
            names[k],
            len(selected),
            checks,
            bad,
        )
        violations += bad
    print(
        "headers expected present pairs complete windows",
        len(files),
        len(sizes),
        len(pairs),
        len(active),
    )
    print("group rows audio short strict_before before_minute_end Ashort Bshort")

    def count(block, label, delta=0):
        vals = [coverage(r, sizes, delta) for r in block]
        v = [q for q in vals if q[0]]
        print(
            label,
            len(block),
            len(v),
            sum(z[1] < 10 for z in v),
            sum(z[1] < 0 for z in v),
            sum(z[1] < 0 for z in vals),
            sum(z[2] < 10 for z in v),
            sum(z[3] < 10 for z in v),
        )

    for ds in (-1, 0, 1):
        count(active, f"B{ds:+d}", ds)
    for key in ["cand", "full"]:
        count([r for r in active if r[key] == "True"], key)
    for m in ["0", "1", "2"]:
        count([r for r in active if r["minute"] == m], "minute" + m)
    days = sorted({r["day"] for r in active})
    for d in days:
        count([r for r in active if r["day"] == d], d)
    sound = [r for r in active if coverage(r, sizes)[0]]
    bad = [r for r in sound if coverage(r, sizes)[1] < 10]
    dates = Counter(r["day"] for r in bad)
    omitted = [
        (len(bad) - dates[d]) / sum(r["day"] != d for r in sound)
        for d in days
        if any(r["day"] != d for r in sound)
    ]
    print(
        "fraction, omit range, affected days",
        *[f"{v:.4f}" for v in [len(bad) / len(sound), min(omitted), max(omitted)]],
        len(dates),
    )
    delta = {
        a: ((c + 29) * 16000 - n) / 16
        for (k, a), (n, c) in sizes.items()
        if k == "B" and any(r["B"] == a and coverage(r, sizes)[3] < 10 for r in bad)
    }
    print("affected B within 4 to 8 ms", sum(4 <= x <= 8 for x in delta.values()))
    if delta:
        print(
            "ms to next step on affected B files n min median max",
            len(delta),
            min(delta.values()),
            float(np.median(list(delta.values()))),
            max(delta.values()),
        )
    print(
        "repeated",
        violations == 0
        and len(active) >= 0.9 * len(panel)
        and 10 * len(bad) >= len(sound)
        and len(dates) >= 3,
    )
    with (root / "coverage.csv").open("w") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(
            [
                "UTC",
                "A",
                "B",
                "audio_10",
                "joint_margin_s",
                "A_margin_s",
                "B_margin_s",
                "ms_to_next_B_step",
            ]
        )
        for r in active:
            n, c = sizes["B", r["B"]]
            w.writerow(
                [
                    r["start_utc"],
                    r["A"],
                    r["B"],
                    *coverage(r, sizes),
                    ((c + 29) * 16000 - n) / 16,
                ]
            )


def continuations(sizes, t):
    delta = [0, -2, -1, 1, 2]
    trails = []
    raw = 0
    directional = []
    noaxis = 0
    for r in panel:
        if r["minute"] != "2" or not r["group"]:
            continue
        raw += 2
        status = coverage(r, sizes)
        if not status or not status[0]:
            continue
        offa, offb = offsets(r)
        a, b = [t[k, r[k]] for k in names]
        group = ast.literal_eval(r["group"])
        assert len(group) == 4
        for i, j in (group[:2], group[2:]):
            lag = train(marks(a, offa, 0, 50, i), marks(b, offb, 0, 50, j))
            if lag is None:
                continue
            ax = marks(a, offa, 60, 70, i)
            bx = marks(b, offb, 60, 70, -1)
            bx = bx[bx > (60 + status[3]) * US + 1000]
            hits = [len(fixed(ax, bx, lag + s * US)) for s in delta]
            trails.append((r["A"], r["B"], r["day"], status[3], hits))
            # Post hoc. Same test restricted to the early B direction.
            tx, lab, echo = b
            q = (
                (lab == j)
                & (~echo)
                & (tx >= offb * US)
                & (tx < (offb + 50) * US)
                & np.isfinite(angles[r["B"]])
            )
            theta = angles[r["B"]]
            axis = np.mean(np.exp(1j * np.radians(theta[q]))) if q.any() else 0j
            if abs(axis) < 0.5:
                noaxis += 1
                continue
            keep = abs((theta - np.angle(axis, deg=True) + 180) % 360 - 180) <= 5
            pool = tx[keep & (lab == -1) & (~echo)] - offb * US
            clean = np.intersect1d(bx, pool)
            hits = [len(fixed(ax, clean, lag + s * US)) for s in delta]
            directional.append((r["A"], r["B"], r["day"], status[3], hits))
    print("group links attempted", raw, "series order", *delta)

    def tally(z, label):
        pairs = {(a, b) for a, b, *_ in z}
        successes = [
            {(a, b) for a, b, d, g, v in z if v[j] >= 3} for j in range(len(delta))
        ]
        counts = [sum(v[j] >= 3 for a, b, d, g, v in z) for j in range(len(delta))]
        print(
            label,
            "days pairs links",
            len({v[2] for v in z}),
            len(pairs),
            len(z),
            "series",
            *counts,
            "pairs",
            *map(len, successes),
        )
        return counts

    for d in sorted({v[2] for v in trails}):
        tally([v for v in trails if v[2] == d], d)
    counts = tally(trails, "all")
    tally([v for v in trails if v[3] < 10], "short")
    print("above every lag shift", counts[0] > max(counts[1:]))
    print("post hoc B bearing within five degrees, no axis", noaxis)
    for d in sorted({v[2] for v in directional}):
        tally([v for v in directional if v[2] == d], d)
    tally(directional, "directional")
    tally([v for v in directional if v[3] < 0], "strictly before")


if __name__ == "__main__":
    assert len(fixed([15000, 85000], [0, 100000], 0)) == 2
    assert ceiling(539 * 16000 - 1) == 510 and ceiling(539 * 16000) == 540
    angles = {}
    sizes = headers()
    t = load()
    audit(sizes, t)
    continuations(sizes, t)

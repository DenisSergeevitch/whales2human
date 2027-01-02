"""Estimate two local directions of the station baseline using other UTC dates."""

from collections import Counter
import datetime as dt
import csv
import gzip
import hashlib
import itertools
import math
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np

from measure import RECS, RATE
from raw import HERE, PINS, table

MINUTE = RATE * 60
GUIDE = HERE.parent / "whale-minutes"
TABLE = HERE.parent / "two-track-minutes/audit/windows.csv"
META = {r["recorder"]: r for r in table(GUIDE / "recorders.csv")}
MOVES = table(GUIDE / "moved.csv")


def unit(x):
    return x / np.linalg.norm(x)


def upright(device, stamp):
    meta = META[RECS[device]].copy()
    for row in MOVES:
        if row["recorder"] == RECS[device] and stamp >= row["from"]:
            meta.update(row)
    tilt, toward = np.radians([float(meta[k]) for k in ("lean", "toward")])
    return np.array(
        [np.sin(tilt) * np.cos(toward), np.sin(tilt) * np.sin(toward), np.cos(tilt)]
    )


def transform(device, stamp, orient=0):
    z = upright(device, stamp)
    x = unit(np.eye(3)[0] - z[0] * z)
    y = np.cross(z, x)
    a = math.radians(orient)
    return np.array([x * math.cos(a) + y * math.sin(a), y * math.cos(a) - x * math.sin(a), z])


def timestamp(s):
    return int(
        dt.datetime.strptime(s, "%Y%m%dT%H%M%SZ").replace(tzinfo=dt.timezone.utc).timestamp()
    )


def pin(path, sha):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(path.name + " has changed")


def flags(exclusion):
    pin(exclusion, "9f2bcd1cda5ecc5fb98e94f3ae2ab385b417268ff4cdf096a2ad5e0e2e80bb92")
    times = {}
    for rec in RECS.values():
        with gzip.open(GUIDE / "recordings" / (rec + ".csv.gz"), "rt") as f:
            times[rec] = {r["recording"]: int(float(r["seconds"])) for r in csv.DictReader(f)}
    overlaps = []
    for row in table(exclusion):
        k, s = row["recorder"], row["recording"]
        if k.startswith("BLE"):
            t = timestamp(s)
            overlaps.append((t - 54, t + times.get(k, {}).get(s, 1200) + 54))

    def check(f, g):
        repeated = False
        for d, s in [(384, f), (705, g)]:
            t = timestamp(s)
            end = t + times[RECS[d]][s]
            repeated |= any(lo < end and t < hi for lo, hi in overlaps)
        # Include both the nominal and the 51 s corrected start.
        t = timestamp(f)
        hum = any(50 * 60 <= i % 3600 < 56 * 60 for i in range(t - 51, t + times[RECS[384]][f]))
        return dict(overlap=repeated, hum=hum)

    return check


def blocks(folder, device, stamps):
    import duckdb

    file = folder / (RECS[device] + ".parquet")
    pin(file, PINS[device])
    rows = {}
    with duckdb.connect(
        ":memory:",
        config={
            "threads": 1,
            "memory_limit": "120MB",
            "autoload_known_extensions": False,
            "autoinstall_known_extensions": False,
        },
    ) as db:
        q = db.execute(
            """select recording, whale, second, x, y, up from read_parquet(?)
            where recording in (select unnest(?)) and whale >= 0 and not echo
            order by recording, second""",
            [str(file), sorted(stamps)],
        ).fetchnumpy()
    for s in sorted(stamps):
        a, b = np.searchsorted(q["recording"], [s, s + "z"])
        xyz = np.column_stack([q[k][a:b].astype(float) for k in ["x", "y", "up"]])
        size = np.linalg.norm(xyz, axis=1)
        valid = (np.abs(size - 1) < 0.12) & np.isfinite(q["second"][a:b])
        t = np.rint(q["second"][a:b].astype(float)[valid] * RATE).astype(int)
        v = xyz[valid] / size[valid, None]
        rows[s] = (t, q["whale"][a:b][valid], v @ transform(device, s).T)
    return rows


def tracks(block, start):
    t, w, v = block
    begin, end = np.searchsorted(t, [start, start + MINUTE])
    rs = {}
    for label in np.unique(w[begin:end]):
        i = np.flatnonzero(w[begin:end] == label) + begin
        if len(i) >= 12:
            assert (np.diff(t[i]) > 0).all()
            rs[int(label)] = t[i] - start, v[i]
    return rs


def match(x, y):
    # As in T-3326, earliest modal start, enforce one-to-one chronological pairing.
    t, u = x
    s, v = y
    delta = (s[None, :] - t[:, None]).ravel()
    d = np.sort(delta[np.abs(delta) < 2 * RATE])
    if len(d) < 12:
        return None
    count = np.searchsorted(d, d + 480) - np.arange(len(d))
    k = int(count.argmax())
    lag = d[k]
    if count[k] < max(12, 2 * count[np.abs(d - lag) > 1600].max(initial=0)):
        return None
    chosen = []
    first = 0
    for i, candidate in enumerate(np.searchsorted(s, t + lag)):
        j = max(first, candidate)
        if j < len(s) and s[j] - t[i] < lag + 480:
            chosen.append((i, j))
            first = j + 1
    if len(chosen) < 12:
        return None
    i, j = np.array(chosen).T
    return float(np.median(t[i] - s[j]) / RATE), unit(u[i].mean(0)), unit(v[j].mean(0))


def contrasts(folder, check):
    pin(TABLE, "4a0d351c60d878d5cbab48e49138775f3eb6fe21816f0b52f0b7792c1fb20d49")
    windows = table(TABLE)
    assert len(windows) == 570
    closed = {
        r["path"].split("/")[-1].split(".")[1]
        for r in table(HERE.parent / "adeon-coupling-files.csv")
        if r["split"] == "held" and r["site"] == "BLE"
    }
    assert closed.isdisjoint({r[k] for r in windows for k in ("A", "B")})
    X = blocks(folder, 384, {r["A"] for r in windows})
    Y = blocks(folder, 705, {r["B"] for r in windows})
    for row in windows:
        f, g = row["A"], row["B"]
        m = int(row["minute"])
        offset = timestamp(f) - 51 + 60 * m - timestamp(g)
        assert offset >= 0
        a, b = tracks(X[f], m * MINUTE), tracks(Y[g], offset * RATE)
        offers = {}
        for i, j in itertools.product(a, b):
            link = match(a[i], b[j])
            if link is not None:
                offers[i, j] = link
        links = [
            p
            for (i, j), p in offers.items()
            if sum(k == i or other_id == j for k, other_id in offers) == 1
        ]
        for (lag, x, y), (other, v, w) in itertools.combinations(links, 2):
            if max(x @ v, y @ w) > math.cos(math.radians(20)):
                continue
            yield dict(
                day=row["day"],
                pair=f + g,
                early=f < "20191105",
                x=(x - v).tolist(),
                y=(y - w).tolist(),
                dist=(lag - other) * 1500,
                **check(f, g),
            )


def fit(rows, day, device, early):
    key = "x" if device == 384 else "y"
    r = [z for z in rows if device == 705 or z["early"] == early]
    train = [a for a in r if a["day"] != day]
    if not train:
        return None
    unique = Counter(set((x["day"], x["pair"]) for x in train))
    pairs = Counter(k for k, p in unique)
    counts = Counter(x["pair"] for x in train)
    weights = np.array([1 / (pairs[x["day"]] * counts[x["pair"]]) for x in train]) / len(pairs)
    assert abs(weights.sum() - 1) < 1e-10
    a = np.radians(np.arange(3600) / 10)
    basis = 281 * np.stack((np.cos(a), np.sin(a)))
    features = np.array([a[key][:2] for a in train])
    observed = np.array([a["dist"] for a in train])
    loss = weights @ np.abs(features @ basis - observed[:, None])
    k = int(loss.argmin())
    hold = [a for a in r if a["day"] == day]
    signed = [np.dot(a[key][:2], basis[:, k]) for a in hold]
    truth = [a["dist"] for a in hold]

    def err(sign):
        return float(np.median(np.abs(np.array(signed) * sign - truth)) / 1.5) if hold else None

    return dict(
        angle=k / 10,
        training_dates=len(pairs),
        contrasts=len(train),
        held=len(hold),
        error=err(1),
        reverse=err(-1),
    )

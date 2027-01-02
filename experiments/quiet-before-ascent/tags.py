"""From public timestamps and pressure to risk sets. No repository-code imports."""

import csv
from decimal import Decimal
from functools import lru_cache
from pathlib import Path
import sys
import hashlib
import json
import numpy as np
from scipy.io import loadmat

US = 1000000
SITES = [
    ("sw14_106", "ab", [0, 12898000000], 1, 1),
    ("sw14_114", "ab", [0, 4286000000], 2, 2),
    ("sw14_119", "ab", [0, 1870170000], 3, 3),
    ("sw15_061", "bc", [0, 3833840000], 4, 4),
    ("sw15_078", "abc", [0, 1224220000, 2466840000], 5, 3),
    ("sw15_090", "ab", [0, 1449720000], 6, 3),
    ("sw15_091", "ab", [0, 2011470000], 6, 3),
    ("sw15_100", "ab", [0, 2751000000], 7, 2),
]
NAMES = [d + k for d, letters, *_ in SITES for k in letters]
TABLES = {
    "behaviour-labels/inputs.sha256": "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f",
    "behaviour-labels/deployments.csv": "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee",
    "pressure-faults/faults.csv": "2d242b05a197c5f1ded51ba5e954e2a51449c26ae0b501f3f56786501e67a9f2",
}
PIN = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"


def data_meta(repo):
    texts = {}
    for file, h in TABLES.items():
        text = (Path(repo) / "experiments" / file).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(text).hexdigest() != h:
            raise ValueError(file)
        texts[file] = text.decode().splitlines()
    wear = {
        r["tag"]: (int(r["on_whale_s"]), int(r["off_whale_s"]))
        for r in csv.DictReader(texts["behaviour-labels/deployments.csv"])
    }
    bad = {n: [] for n in NAMES}
    for r in csv.DictReader(texts["pressure-faults/faults.csv"]):
        if r["tag"] in bad:
            bad[r["tag"]].append(
                (round(float(r["start_s"]) * 10) - 10, round(float(r["end_s"]) * 10) + 10)
            )
    hashes = {s: h for h, s in map(str.split, texts["behaviour-labels/inputs.sha256"])}
    return wear, bad, hashes


def valid_span(n, wear):
    start, end = wear
    return start + 30, min(
        end - 30 + (11 if n == "sw15_091a" else 0), 16346 if n == "sw15_078c" else end + 11
    )


def pressure(n, path, wear, faults):
    d = loadmat(path, variable_names=["fs", "p"])
    assert d["fs"].item() == 10
    z = d["p"].reshape(-1).astype(float)
    start, end = wear
    q = np.arange(len(z))
    ok = np.isfinite(z) & (q >= 10 * (start + 30)) & (q < 10 * (end - 30))
    for lo, hi in faults:
        ok &= ~((lo <= q) & (q <= hi))
    tick = q * 10
    if n == "sw15_091a":
        tick[q >= 64320] += 1123
    group = tick // 100 + 1
    size = valid_span(n, wear)[1] + 1
    m = ok & (group < size)
    full = np.bincount(group[m], minlength=size) == 10
    out = np.full(size, np.nan)
    out[full] = np.median(z[m & full[group.clip(max=size - 1)]].reshape(-1, 10), axis=1)
    return out


def prepare(repo, folder, save):
    wear, bad, hashes = data_meta(repo)
    folder = Path(folder)
    marks = {n.encode(): [] for n in NAMES}
    with open(folder / "clall.txt", "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == PIN
        f.seek(0)
        assert next(f).strip() == b'"sss" "tag" "z"'
        for row in f:
            _, t, n, _ = row.split()
            n = n.strip(b'"')
            if n in marks:
                marks[n].append(round(Decimal(t.decode()) * US))
    arrays = {}
    items = []
    for n in NAMES:
        p = folder / "S06" / (n + "prh10.mat")
        with p.open("rb") as f:
            h = hashlib.file_digest(f, "sha256").hexdigest()
        assert h == hashes[p.name]
        y = pressure(n, p, wear[n], bad[n])
        a, b = valid_span(n, wear[n])
        original = marks[n.encode()]
        tt = np.unique(original)
        clicks = tt[(tt >= a * US) & (tt < b * US)]
        arrays[n + "_t"] = clicks
        arrays[n + "_z"] = y
        arrays[n + "_span"] = np.array([a, b])
        items.append(
            dict(
                tag=n,
                sha=h,
                valid=int(np.isfinite(y).sum()),
                on=a,
                off=b,
                original=len(original),
                unique=len(tt),
                kept=len(clicks),
            )
        )
    dst = Path(save)
    np.savez(dst / "tags.npz", **arrays)
    (dst / "inventory.json").write_text(json.dumps(items, indent=2))
    print(
        "tags",
        len(items),
        "marks",
        sum(i["original"] for i in items),
        "in wear",
        sum(i["kept"] for i in items),
        "valid seconds",
        sum(i["valid"] for i in items),
    )


def starts(z, w=10, speed=0.5):
    """s is a second boundary and the start of a sustained gain after that boundary."""
    assert 0 < w <= 60
    gain = z[:-w] - z[w:] >= w * speed
    k = 61 - w
    yes = np.zeros(len(z), bool)
    yes[: len(z) - 60] = np.convolve(gain.view(np.int8), np.ones(k, np.int8), "valid") == k
    return np.flatnonzero(yes & ~np.roll(yes, 1))


def regular(t):
    mask = np.zeros(len(t), bool)
    if len(t) >= 8:
        good = (np.diff(t) >= 300000) & (np.diff(t) <= 2000000)
        mask[7:] = np.convolve(good.view(np.int8), np.ones(7, np.int8), "valid") == 7
    return mask


class Tag:
    def __init__(self, name, offset, x, z, span):
        self.name = name
        self.offset = int(offset)
        self.start, self.stop = map(int, span)
        self.z = z
        self.t = x
        self.original = self.name not in ("sw15_091a", "sw15_091b", "sw15_078c")
        self.reg = regular(x)
        self.turn = starts(z)
        self.turn20 = starts(z, 20)
        self.beg = np.maximum.accumulate(np.where(z >= 100, 0, np.arange(len(z)) + 1))
        self.end = np.minimum.accumulate(np.where(z >= 100, len(z), np.arange(len(z)))[::-1])[::-1]
        self.missing = np.r_[0, np.cumsum(~np.isfinite(z))]
        tt = np.arange(len(z))
        self.deep = (tt - self.beg >= 299) & (z >= 200)
        self.up = np.zeros(len(z), bool)
        v = tt[tt >= 120]
        self.up[v] = (np.maximum(z[v - 60], z[v - 120]) - z[v] > 5) | (
            (z[v - 20] - z[v - 10] >= 3) & (z[v - 10] - z[v] >= 3)
        )
        self.risk = self.deep & ~self.up
        self.peak = np.full(len(z), np.nan)
        for st in np.flatnonzero((self.beg == tt) & (z >= 100)):
            en = self.end[st]
            self.peak[st:en] = np.maximum.accumulate(z[st:en])

    def features(self, v, own=False):
        depth = self.z[v]
        age = (v - self.beg[v] + 1) / 60.0
        out = [
            depth,
            *[self.z[v - i] - depth for i in (10, 20, 60, 120, 299)],
            self.peak[v],
            depth / self.peak[v],
            age,
            *[np.maximum(age - x, 0) for x in (20, 30, 40)],
        ]
        if own:
            ix, iy, iz = [np.searchsorted(self.t, (v - i) * US, side="right") for i in (0, 60, 120)]
            last = np.maximum(ix - 1, 0)
            out.extend(
                [ix - iy, iy - iz, np.where(ix == 0, 120, np.minimum(120, v - self.t[last] / US))]
            )
        return np.array(out).T

    def follow(self, v, n=180):
        edge = v + n + 1
        return (edge <= len(self.z)) & (
            self.missing[np.minimum(edge, len(self.z))] == self.missing[v + 1]
        )


def days(folder):
    with np.load(Path(folder) / "tags.npz", allow_pickle=False) as r:
        for day, suffix, offsets, block, merged in SITES:
            yield (
                day,
                block,
                merged,
                [
                    Tag(key, shift, r[key + "_t"], r[key + "_z"], r[key + "_span"])
                    for key, shift in zip([day + k for k in suffix], offsets, strict=True)
                ],
            )


def copied(x, y):
    if not len(x) or not len(y):
        return False
    # Only sorted datetimes within a 60 s window, integer microseconds.
    lo = np.searchsorted(y, x - 3 * US)
    hi = np.searchsorted(y, x + 3 * US, "right")
    diffs = np.sort(np.concatenate([v - y[a:b] for v, a, b in zip(x, lo, hi)]))
    k = max(4, (min(len(x), len(y)) + 4) // 5)
    return bool(len(diffs) >= k and (diffs[k - 1 :] - diffs[: len(diffs) - k + 1] <= 4000).any())


class Link:
    def __init__(self, A, B):
        self.a, self.b = A, B
        self.off = A.offset - B.offset

    @lru_cache(maxsize=20000)
    def copyflag(self, k):
        anchor = int(self.a.t[k])
        x = self.a.t
        y = self.b.t
        # Each tag's preceding minute in a common clock, clipped at the last A mark.
        return copied(
            x[x.searchsorted(anchor - 60 * US) : k + 1],
            y[
                y.searchsorted(anchor + self.off - 60 * US) : y.searchsorted(
                    anchor + self.off, "right"
                )
            ]
            - self.off,
        )

    def age(self, query):
        out = np.full(len(query), -1, dtype=np.int64)
        raw = np.full(len(query), -1, dtype=np.int64)
        k = np.searchsorted(self.a.t, query * US, "right") - 1
        ix = np.flatnonzero(k >= 7)
        lo = self.a.t[k[ix] - 7] + self.off
        hi = self.a.t[k[ix]] + self.off
        age = query[ix] * US - self.a.t[k[ix]]
        keep = (
            self.a.reg[k[ix]]
            & (lo >= US * self.b.start)
            & (hi < US * self.b.stop)
            & (age >= 2500000)
            & (age <= 480 * US)
        )
        ix = ix[keep]
        raw[ix] = age[keep]
        ok = np.array([not self.copyflag(int(i)) for i in k[ix]], dtype=bool)
        out[ix[ok]] = raw[ix[ok]]
        return out, raw

    def grid(self):
        a, b = self.a, self.b
        t = np.arange(10, len(b.z), 10, dtype=np.int64)
        u = (t * US - self.off - 10 * US) // US
        yes = (u >= 300) & (u < len(a.z)) & b.risk[t] & a.deep[u.clip(0, len(a.z) - 1)]
        t, u = t[yes], u[yes]
        age, raw = self.age(u)
        control, _ = self.age(u - 120)
        bx = b.features(t, True)
        ax = a.features(u)
        x = np.column_stack(
            [bx, ax, np.abs(bx[:, 0] - ax[:, 0]), bx[:, 8] - ax[:, 8], bx[:, 8] * ax[:, 8]]
        )
        assert np.isfinite(x).all()
        return t, u, x, age, raw, control, b.follow(t)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    prepare(*sys.argv[1:])

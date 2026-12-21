import csv
import hashlib
import itertools
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat

PAIRS = {
    "14_119ab": 187017,
    "15_061bc": 383384,
    "15_078ac": 246684,
    "15_090ab": 144972,
    "15_091ab": 201147,
}
STOP = {"119a": 33470, "119b": 31620, "061b": 26830, "078a": 35600, "090b": 32485}
S = 10**9


def log(*args):
    print(*args, file=sys.stderr)


def inputs(root):
    for line in Path(__file__).with_name("files.sha256").read_text().splitlines():
        digest, name = line.split()
        with (root / name).open("rb") as stream:
            if hashlib.file_digest(stream, "sha256").hexdigest() != digest:
                raise ValueError(name)
    marks = {"sw" + k[:-2] + c: [] for k in PAIRS for c in k[-2:]}
    with (root / "clall.txt").open("rb") as stream:
        next(stream)
        for line in stream:
            _, t, tag, z = line.split()
            key = tag[1:-1].decode()
            if key in marks:
                marks[key].append((round(float(t) * S), float(z)))
    return marks


class Tag:
    def __init__(self, root, name, marks):
        self.name = name[-4:]
        m = loadmat(
            root / "S06" / (name + "prh10.mat"),
            squeeze_me=True,
            variable_names=["head", "pitch", "p", "fs"],
        )
        assert m["fs"] == 10
        t, z = zip(*marks)
        self.t, idx = np.unique(t, return_index=True)
        k = self.t // (S // 10)
        ok = (k >= 0) & (k < len(m["p"]))
        error = np.median(abs(m["p"][k[ok]] - np.array(z)[idx[ok]]))
        assert error <= 2
        stop = 10 * (STOP[self.name] - 30) if self.name in STOP else None
        self.data = np.array([m[key][:stop] for key in ("head", "pitch", "p")])
        gaps = np.diff(self.t)
        regular = (gaps >= S // 5) & (gaps <= 3 * S // 2)
        self.ends, self.gaps = self.t[1:][regular], gaps[regular]
        log(name, len(t), len(idx), len(self.ends), round(error, 4))

    def tempo(self, t):
        i, j, k = self.ends.searchsorted([t - 20 * S, t - 10 * S, t], "right")
        if min(j - i, k - j) >= 4:
            return np.median(self.gaps[i:j]), np.median(self.gaps[j:k])

    def state(self, t):
        i = t // (S // 10)
        if 9 <= i < self.data.shape[1]:
            h, p, z = self.data[:, i - 9 : i + 1]
            v = np.exp(1j * h).mean()
            if abs(v) > 1e-8 and np.isfinite([p, z]).all():
                return v, max(abs(p)), z.mean(), p.mean()


def copies(x, y):
    ends = []
    lo = y[:-4].searchsorted(x[:-4] - 3 * S)
    hi = y[:-4].searchsorted(x[:-4] + 3 * S, "right")
    dx, dy = np.diff(x), np.diff(y)
    for i in np.flatnonzero(hi > lo):
        for j in range(lo[i], hi[i]):
            if all(abs(dx[i + k] - dy[j + k]) <= 3000000 for k in range(4)):
                ends.append(max(x[i + 4], y[j + 4]))
    return np.unique(ends)


def turn(u, v):
    return np.angle(v[0] / u[0], deg=True)


def history(u, v):
    d = turn(u, v)
    return [d, abs(d), v[2], v[2] - u[2], v[3]]


def opportunities(tags, offset):
    first, second = tags
    echo = copies(first.t, second.t + offset)
    count = Counter()
    stop = min(
        (first.data.shape[1] - 1) * (S // 10),
        offset + (second.data.shape[1] - 1) * (S // 10),
    )
    for t in range(
        ((offset + 20 * S + 10 * S - 1) // (10 * S)) * 10 * S, stop + 1, 10 * S
    ):
        count["all"] += 2
        if echo.searchsorted(t - 20 * S) < echo.searchsorted(t, "right"):
            count["copy"] += 2
            continue
        times = [t, t - offset]
        tempos = [tag.tempo(u) for tag, u in zip(tags, times)]
        if None in tempos:
            count["pace"] += 2
            continue
        for i in (0, 1):
            a, b = tags[i], tags[1 - i]
            x, y = times[i], times[1 - i]
            past = [a.state(x - j * S) for j in (20, 10, 0)]
            past += [b.state(y - j * S) for j in (20, 10, 0, -5)]
            if any(s is None or s[1] > np.pi / 3 for s in past):
                count["history"] += 1
                continue
            l, m, n, r, s, u, v = past
            d = turn(m, n)
            if abs(d) < 5:
                count["small"] += 1
                continue
            w = b.state(y + 15 * S)
            if w is None:
                count["lost"] += 1
                continue
            old, new = tempos[i]
            delta = np.angle(n[0] / v[0])
            features = (
                history(l, m)
                + history(m, n)
                + history(r, s)
                + history(s, u)
                + history(u, v)
            )
            features += [np.sin(delta), np.cos(delta), old, *tempos[1 - i], np.sign(d)]
            count["scored"] += 1
            yield (
                [a.name, t // S, d, turn(u, v), turn(v, w), int(10 * new <= 9 * old)],
                features,
            )
    log(first.name, offset / S, count)


def score(rows, shift):
    meta, features = zip(*rows)
    x = np.asarray(features)
    tag, t, d, prior, future, flag = map(np.array, zip(*meta))
    day = np.array([k[:3] for k in tag])
    y = (future > 0).astype(float)
    base = np.zeros(len(y))
    rng = np.random.default_rng(808)
    gains, controls = [], []
    for date in dict.fromkeys(day):
        train = (day != date) & (day != "091")
        test = day == date
        sd = x[train].std(0)
        z = (x - x[train].mean(0)) / np.where(sd > 0, sd, 1)
        a = z[train]
        beta = np.linalg.solve(
            a.T @ a + 30 * np.eye(x.shape[1]), a.T @ (y[train] - y[train].mean())
        )
        base[test] = np.clip(y[train].mean() + z[test] @ beta, 0.05, 0.95)
        loss = (base - y) ** 2
        step = 0.05 * np.sign(d)
        effect = loss - (base + step - y) ** 2
        gain = effect * flag
        disagree = test & (d * prior <= 0)
        same = (d > 0) == (future > 0)
        log(
            date,
            "counts",
            [(sum(test & (flag == f)), sum(test & (flag == f) & same)) for f in (0, 1)],
            "times",
            len(set(t[test])),
            "base gain reverse",
            loss[test].mean(),
            gain[test].mean(),
            ((base - step * flag - y) ** 2)[test].mean(),
            "opposed",
            sum(disagree),
            gain[disagree].mean(),
        )
        if date == "091":
            continue
        gains.append(gain[test].mean())
        if shift == 0:
            null = np.zeros(999)
            for key in sorted(set(zip(tag[test], t[test] // 1800))):
                idx = np.flatnonzero(test & (tag == key[0]) & (t // 1800 == key[1]))
                moves = rng.integers(len(idx), size=(999, 1))
                null += (
                    flag[idx[(np.arange(len(idx)) - moves) % len(idx)]] @ effect[idx]
                )
            controls.append(null / test.sum())
    log("shift", shift, "gain", np.mean(gains))
    if shift == 0:
        log(
            "rotations",
            sum(np.mean(controls, axis=0) >= np.mean(gains)),
            "signs",
            sum(
                np.mean(np.array(gains) * s) >= np.mean(gains)
                for s in itertools.product([-1, 1], repeat=4)
            ),
        )
        out = csv.writer(sys.stdout)
        out.writerow("A t turn prior future flag base updated".split())
        for row, p in zip(meta, base):
            out.writerow([*row, p, p + 0.05 * np.sign(row[2]) * row[5]])


root = Path(sys.argv[1])
marks = inputs(root)
runs = {0: [], -1: [], 1: []}
for pair, cs in PAIRS.items():
    names = ["sw" + pair[:-2] + c for c in pair[-2:]]
    tags = [Tag(root, name, marks[name]) for name in names]
    for shift, rows in runs.items():
        if not shift or pair != "15_091ab":
            rows.extend(opportunities(tags, cs * (S // 100) + shift * S))
for shift, rows in runs.items():
    score(rows, shift)

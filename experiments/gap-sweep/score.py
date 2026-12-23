import csv
import hashlib
import sys
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import minimize
from scipy.special import expit

PAIRS = {
    "14_119ab": 187017,
    "15_061bc": 383384,
    "15_078ac": 246684,
    "15_090ab": 144972,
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


def motion(tag, t, future=False):
    i = t // (S // 10)
    start, end = (i + 50, i + 260) if future else (i - 210, i)
    if start < 0 or end >= tag.data.shape[1]:
        return
    block = tag.data[:, start + 1 : end + 1]
    if not np.isfinite(block).all():
        return
    h, p, z = block
    vectors = np.exp(1j * h.reshape(-1, 10)).mean(1)
    if min(abs(vectors)) < 0.9:
        return
    v = vectors[::5]
    turns = np.angle(v[1:] / v[:-1], deg=True)
    return (
        turns,
        np.rad2deg(max(abs(p))),
        [z[-10:].mean(), z[-10:].mean() - z[:10].mean(), p.mean(), p[-10:].mean()],
    )


def both(turns, limit=10):
    return int(min(turns) <= -limit and max(turns) >= limit)


def cases(tags, offset):
    echo = copies(tags[0].t, tags[1].t + offset)
    stop = min(
        (tags[0].data.shape[1] - 1) * S // 10,
        offset + (tags[1].data.shape[1] - 1) * S // 10,
    )
    counts = Counter()
    for t in range(((offset + 21 * S - 1) // (5 * S) + 1) * 5 * S, stop + 1, 5 * S):
        counts["grid"] += 2
        if echo.searchsorted(t - 20 * S) < echo.searchsorted(t, "right"):
            counts["shared"] += 2
            continue
        times = [t, t - offset]
        ix = [
            tag.t.searchsorted([u - 20 * S, u - 10 * S, u], "right")
            for tag, u in zip(tags, times)
        ]
        for a, b in [(0, 1), (1, 0)]:
            l, m, n = ix[a]
            r, s, k = ix[b]
            age = times[a] - tags[a].t[n - 1] if n else 7 * S
            gaps = np.diff(tags[a].t[n - 6 : n])
            if n < 6 or age >= 7 * S or min(gaps) < S // 5 or max(gaps) > 3 * S // 2:
                counts["run"] += 1
                continue
            if k - r < 4:
                counts["inactive"] += 1
                continue
            past = [motion(tags[j], times[j]) for j in (a, b)]
            if None in past or max(h[1] for h in past) > 60:
                counts["history"] += 1
                continue
            future = motion(tags[b], times[b], True)
            if future is None or future[1] > 60:
                counts["followup"] += 1
                continue
            x = [
                m - l,
                np.median(gaps) / S,
                s - r,
                k - s,
                (times[b] - tags[b].t[k - 1]) / S,
            ]
            for d, _, state in past:
                x.extend([*d, *abs(d), both(d), *state])
            counts["scored"] += 1
            yield (
                tags[a].name,
                t // S,
                int(age >= 2 * S),
                both(past[1][0]),
                max(future[1], past[0][1], past[1][1]),
                future[0],
                x,
            )
    log(tags[0].name, offset, counts)


def forecast(x, y, test):
    train = x[~test]
    z = (x - train.mean(0)) / np.maximum(train.std(0), 1e-8)
    z = np.column_stack([np.ones(len(x)), z])
    w = z[~test]

    def objective(beta):
        u = w @ beta
        penalty = 10 * beta
        penalty[0] = 0
        return (np.logaddexp(0, u) - y[~test] * u).sum() + penalty @ beta / 2, w.T @ (
            expit(u) - y[~test]
        ) + penalty

    fit = minimize(objective, np.zeros(w.shape[1]), jac=True, method="L-BFGS-B")
    if not fit.success:
        raise RuntimeError(fit.message)
    return expit(z[test] @ fit.x)


def score(rows, label):
    tag, t, gap, prior, pitch, turns, x = map(np.array, zip(*rows))
    date = np.array([a[:3] for a in tag])
    y = np.array([both(d, 15 if label == "jitter" else 10) for d in turns])
    p = np.zeros(len(y))
    rng = np.random.default_rng(566)
    rotations = np.zeros(999)
    gains = []
    for day in sorted(set(date)):
        test = date == day
        p[test] = forecast(x, y, test)
        q = np.minimum(1, p + 0.05)
        effect = (p - y) ** 2 - (q - y) ** 2
        gain = (gap * effect)[test].mean()
        gains.append(gain)
        flagged = test & (gap == 1)
        other = test & ~flagged
        log(
            label,
            day,
            flagged.sum(),
            y[flagged].sum(),
            other.sum(),
            y[other].sum(),
            np.mean((p[test] - y[test]) ** 2),
            gain,
        )
        if label == "main":
            for a, h in sorted(set(zip(tag[test], t[test] // 1800))):
                i = np.flatnonzero((tag == a) & (t // 1800 == h))
                j = (np.arange(len(i)) + rng.integers(len(i), size=(999, 1))) % len(i)
                rotations += (gap[i[j]] @ effect[i]) / test.sum()
    log(label, np.mean(gains))
    if label == "main":
        log(
            "rotations",
            sum(rotations / len(gains) >= np.mean(gains)),
            "omit",
            [(sum(gains) - g) / 3 for g in gains],
        )
        out = csv.writer(sys.stdout)
        out.writerow("A t gap prior y base updated".split())
        out.writerows(zip(tag, t, gap, prior, y, p, np.minimum(1, p + 0.05 * gap)))


root = Path(sys.argv[1])
marks = inputs(root)
runs = {0: [], -1: [], 1: []}
for pair, cs in PAIRS.items():
    names = ["sw" + pair[:-2] + c for c in pair[-2:]]
    tags = [Tag(root, name, marks[name]) for name in names]
    for shift, rows in runs.items():
        rows.extend(cases(tags, cs * S // 100 + shift * S))
score(runs[0], "main")
score(runs[0], "jitter")
score([r for r in runs[0] if r[4] <= 45], "pitch")
score([r for r in runs[0] if not r[3]], "quiet")
for shift in (-1, 1):
    score(runs[shift], str(shift))

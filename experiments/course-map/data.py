"""Depth, clicks and codas of the 13 tags of six Dominica dates on common clocks, and what each whale could be heard doing, second by second."""
import csv
import hashlib
import os
from collections import defaultdict
from pathlib import Path

import numpy as np

ADD = {"sw14_119a": 0, "sw14_119b": 1870.17, "sw15_061b": 0, "sw15_061c": 3833.84, "sw15_078a": 0, "sw15_078b": 1224.22, "sw15_078c": 2466.84,
       "sw15_090a": 0, "sw15_090b": 1449.72, "sw15_091a": 0, "sw15_091b": 2011.47, "sw16_133a": 0, "sw16_133b": 109.28}
SKIP, END = {"sw15_091a": (6432, 11.23)}, {"sw15_078c": 16346}
CUES = ["clicking now", "began to click, 1 min", "began to click, 5 min", "stopped clicking, 1 min", "stopped clicking, 5 min", "a pause in the clicks",
        "clicks faster than before", "its own coda, 1 min", "another whale's coda, 1 min"]


def known():
    return {n: h for h, n in (l.split() for l in Path(__file__).with_name("inputs.sha256").read_text().splitlines())}


def check(path, want):
    with open(path, "rb") as f:
        assert hashlib.file_digest(f, "sha256").hexdigest() == want, path


def common(tag, s):
    """seconds on the tag's own clock to the common clock of the date"""
    at, n = SKIP.get(tag, (np.inf, 0))
    return s + np.where(s > at, n, 0) + ADD[tag]


def depths(folder):
    """tag -> (first second, depth once a second, NaN where unknown)"""
    from scipy.io import loadmat
    out = {}
    for name, h in known().items():
        if name.startswith("S06/"):
            f, tag = os.path.join(folder, name[4:]), name[4:13]
            check(f, h)
            m = loadmat(f, variable_names=["p", "fs"])
            fs, p = float(m["fs"].ravel()[0]), m["p"].ravel().astype(float)
            if tag in END:
                p = p[:int(END[tag] * fs)]
            s = np.arange(int((len(p) - 1) / fs))
            t = np.round(common(tag, s)).astype(int)
            z = np.full(t[-1] - t[0] + 1, np.nan)
            z[t - t[0]] = p[np.round(s * fs).astype(int)]
            out[tag] = (t[0], z)
    return out


def clicks(path):
    check(path, known()["clall.txt"])
    out = defaultdict(list)
    with open(path) as f:
        next(f)
        for line in f:
            _, t, tag, _ = line.split()
            if (tag := tag[1:-1]) in ADD:
                out[tag].append(float(t))
    return {k: np.sort(common(k, np.unique(v))) for k, v in out.items()}


def codas(path):
    """tag -> (the wearer's codas, other whales' codas)"""
    check(path, known()["retag.csv"])
    out = {t: ([], []) for t in ADD}
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            tag = next((t for t in ADD if r["Tag"] == "sw" + t[5:]), None)
            if tag and r["Focal"][:1] in ("0", "1") and not (tag in END and float(r["TsTo"]) > END[tag]):
                out[tag][0 if r["Focal"][:1] == "1" else 1].append(float(common(tag, np.array(float(r["TsTo"])))))
    return {t: [np.sort(np.array(v)) for v in c] for t, c in out.items()}


def shared(ta, tb):
    """Stretches listed on both tags: runs of four gaps equal to 2 ms at a delay under 3 s. Returns their times on both lists."""
    ga, gb = np.diff(ta), np.diff(tb)
    low, high, x, y = np.searchsorted(tb, ta - 3), np.searchsorted(tb, ta + 3), [], []
    for i in range(len(ga) - 3):
        if ga[i:i + 4].min() > .2:
            j = np.arange(low[i], min(high[i], len(gb) - 3))
            if len(j):
                ok = np.abs(gb[j[:, None] + np.arange(4)] - ga[i:i + 4]).max(1) < .002
                x += [ta[i]] * int(ok.any())
                y += tb[j[ok]].tolist()
    return np.unique(x), np.unique(y)


def last(times, s):
    """seconds since the last of `times` at each second s, inf before the first"""
    i = np.searchsorted(times, s, "right")
    return np.where(i > 0, s - np.r_[-np.inf, times][i], np.inf) if len(times) else np.full(len(s), np.inf)


def count(times, s, w):
    return np.searchsorted(times, s, "right") - np.searchsorted(times, s - w, "right")


def heard(c, own, other, s, both):
    """The nine cues at each second s, from sounds up to s only, and where they can be used"""
    gone = last(c, s)                                                  # seconds of silence so far
    gap = np.r_[np.inf, np.diff(c)]
    begin = c[gap >= 120]                                              # first click after two minutes of silence
    many = count(c, s - np.minimum(gone, 1e6), 300) >= 100             # it had been clicking steadily
    r1, r5 = count(c, s, 60) / 60, count(c, s - 60, 240) / 240
    X = np.stack([gone <= 10, last(begin, s) <= 60, last(begin, s) <= 300, many & (gone > 30) & (gone <= 90), many & (gone > 30) & (gone <= 330),
                  many & (gone > 5) & (gone <= 30), (r1 > 1.25 * r5) & (r5 > .5) & (gone <= 10),
                  last(own, s) <= 60, last(other, s) <= 60]).astype(np.float32)
    ok = last(both, s) > 330                                           # no stretch of doubtful origin inside any window
    return X, ok

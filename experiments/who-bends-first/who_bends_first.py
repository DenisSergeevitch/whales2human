"""When two companions leave the surface together, does the second begin its dive before the first has gone?

who_bends_first.py S06 --plan   single departures only: how a dive begins; joint departures are counted, not measured
who_bends_first.py S06          the score

Needs numpy and scipy. Rules: plan.md
"""
import hashlib
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.io import loadmat

# Offsets from clicks that both tags list (T-1229). Two sensor records skip seconds (theories/failed/next-click.md).
PAIRS = {"sw14_119": {"a": 0, "b": 1870.17}, "sw15_061": {"b": 0, "c": 3833.84},
         "sw15_078": {"a": 0, "b": 1224.22, "c": 2466.84}, "sw15_090": {"a": 0, "b": 1449.72}, "sw15_091": {"a": 0, "b": 2011.47}}
SKIP = {"sw15_091a": (6432, 11.23)}
END = {"sw15_078c": 16346}                     # after this its clock is off by an unknown 9 to 17 s
SURFACE, UNDER, DEEP, GONE = 10.0, 50.0, 200.0, 2.0
TOGETHER, BEND, AT_ONCE, LAST = 60.0, -10.0, 3.0, 60.0


def load(folder):
    known = dict(reversed(line.split()) for line in Path(__file__).with_name("inputs.sha256").read_text().splitlines())
    tags = {}
    for d, g in PAIRS.items():
        for x in g:
            f = Path(folder) / f"{d}{x}prh10.mat"
            with open(f, "rb") as h:
                assert hashlib.file_digest(h, "sha256").hexdigest() == known["S06/" + f.name], f.name
            m = loadmat(f, variable_names=["p", "fs", "pitch", "head"])
            fs = float(m["fs"].ravel()[0])
            n = int(END.get(d + x, np.inf) * fs) if d + x in END else None
            k = np.ones(int(fs)) / int(fs)     # one second
            pitch = np.degrees(m["pitch"].ravel()[:n].astype(float))
            tags[d + x] = {"p": m["p"].ravel()[:n].astype(float), "fs": fs, "pitch": np.convolve(np.nan_to_num(pitch), k, "same"),
                           "head": m["head"].ravel()[:n].astype(float)}
    return tags


def common(tag, t):
    at, length = SKIP.get(tag, (np.inf, 0))
    return t + (length if t > at else 0) + PAIRS[tag[:8]][tag[8]]


def sample(tag, t, fs):
    t = t - PAIRS[tag[:8]][tag[8]]
    at, length = SKIP.get(tag, (np.inf, 0))
    return int(round((t - length if t - length > at else t) * fs))


def departures(tag, v):
    """For each dive below DEEP: arrival, bend, gone, departure on the common clock.

    departure: last moment above 10 m. gone: last moment above 2 m before it. bend: last moment before that when the body
    still pointed no more than 10 degrees down."""
    p, fs, out = v["p"], v["fs"], []
    up, deep = np.flatnonzero(p < SURFACE), np.flatnonzero(np.diff((p >= DEEP).astype(int)) == 1) + 1
    k = np.searchsorted(up, deep) - 1
    under, top, level = np.flatnonzero(p > UNDER), np.flatnonzero(p < GONE), np.flatnonzero(v["pitch"] > BEND)
    for i in np.unique(up[k[k >= 0]] + 1):
        a = np.searchsorted(under, i) - 1
        if a < 0:
            continue
        g = top[np.searchsorted(top, i) - 1]
        b = level[np.searchsorted(level, g, "right") - 1]
        out.append(tuple(float(common(tag, j / fs)) for j in (under[a], b, g, i)))
    return out


def shared(tags):
    """Stays with both whales up: date, tags, begin, both departures, together or not."""
    out, dives = [], {t: departures(t, v) for t, v in tags.items()}
    for d, g in PAIRS.items():
        for x, y in combinations([d + k for k in g], 2):
            for a in dives[x]:
                for b in dives[y]:
                    begin, end = max(a[0], b[0]), min(a[3], b[3])
                    if end - begin >= LAST:
                        out.append((d, (x, y), begin, (a, b), abs(a[3] - b[3]) < TOGETHER))
    return out, dives


def measure(row):
    """Seconds from the first bend to the second, and whether the second bent before the first bender was gone."""
    first, second = sorted(row[3], key=lambda v: v[1])
    return second[1] - first[1], second[1] < first[2]


def verdict(gaps, before):
    if np.mean(np.array(gaps) <= AT_ONCE) >= .5:
        return "they begin at once"
    return "the second begins while the first is still going" if np.mean(before) >= .5 else "the second may follow the departure"


def alike(tags, row, end, last=LAST):
    """Mean cosine of the angle between the two headings, second by second, over the `last` seconds before `end`."""
    when, h = np.arange(end - last, end), []
    for t in row[1]:
        v = tags[t]
        i = np.array([sample(t, w, v["fs"]) for w in when])
        h.append(v["head"][np.clip(i, 0, len(v["head"]) - 1)])
    return np.nanmean(np.cos(h[0] - h[1]))


def heading(tags, rows, rng, n=9999):
    """Rank of the last minute before the first bend among all minutes of the same stay (0 to 1), averaged over stays."""
    rank = []
    for r in rows:
        end = min(v[1] for v in r[3])
        others = np.arange(r[2] + LAST, end - LAST, 10)
        if len(others) >= 12:
            c = np.array([alike(tags, r, e) for e in others])
            rank.append((c < alike(tags, r, end)).mean())
    got = np.mean(rank)
    return got, len(rank), (1 + (rng.random((n, len(rank))).mean(1) >= got).sum()) / (n + 1)


def main():
    tags = load(sys.argv[1])
    rows, dives = shared(tags)
    joint, apart = [r for r in rows if r[4]], [r for r in rows if not r[4]]
    if sys.argv[2:] == ["--plan"]:
        busy = {(t, v[3]) for r in joint for t, v in zip(r[1], r[3])}
        alone = [v for t, q in dives.items() for v in q if (t, v[3]) not in busy]
        long = np.array([v[2] - v[1] for v in alone])
        print(f"{len(joint)} joint departures, {len(apart)} stays that ended apart, {len(alone)} other departures")
        print(f"  other departures: from the bend to gone, median {np.median(long):.1f} s, middle half {np.quantile(long, .25):.1f} to {np.quantile(long, .75):.1f}, over 30 s in {(long > 30).sum()}")
        return
    rng = np.random.default_rng(20261222)
    gaps, before = zip(*[measure(r) for r in joint])
    print(f"from the first bend to the second: median {np.median(gaps):.1f} s; within {AT_ONCE:.0f} s in {sum(g <= AT_ONCE for g in gaps)} of {len(gaps)}, within 10 s in {sum(g <= 10 for g in gaps)}")
    print(f"  the second bent before the first was gone in {sum(before)} of {len(before)}  -> {verdict(gaps, before)}")
    for name, use in (("together", joint), ("apart", apart)):
        got, n, p = heading(tags, use, rng)
        print(f"  headings alike in the last minute, {name}: rank {got:.2f} among the minutes of the same stay ({n} stays, .50 by luck), p {p:.4f}")


if __name__ == "__main__":
    main()

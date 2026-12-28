"""Separate arithmetic on the two paired 2 March examples. Run after audit.py."""

import csv
import sys
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from statistics import median

from scipy.io import loadmat

base = Path(sys.argv[1])
labels = Path(__file__).resolve().parents[1] / "behaviour-labels/bouts.csv"


def checked(name, digest):
    path = base / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(name)
    return path


marks = checked(
    "sw15_061.txt", "6b4394b169a1b7b709aed29981ca541e4439cd119b16048cccb956046972e1f6"
)
data = {}
locators = {}
for row in marks.read_text().splitlines():
    number, t, tag, _ = row.split()
    locators.setdefault((tag.strip('"')[-1], float(t)), number.strip('"'))
    data.setdefault(tag.strip('"')[-1], set()).add(float(t))


def boundaries(tag):
    vals = sorted(data[tag])
    toss = set()
    for a, b in pairwise(vals):
        if b - a <= 0.2:
            toss.update((a, b))
    groups = []
    for t in sorted(data[tag] - toss):
        if not groups or t - groups[-1][-1] >= 480:
            groups.append([])
        groups[-1].append(t)
    return [(g[0], g[-1]) for g in groups[:-1]]


p = {}
for key, digest in [
    ("b", "3d3e087e4a81676b1d643f9f92687da0fd6879458521642f6cadafb7111f8861"),
    ("c", "be609b63d2a8ba9a4d7e23b41a7eacd070009fd6d3e4eaf0a24536f62df9caa2"),
]:
    f = checked("sw15_061" + key + "prh10.mat", digest)
    p[key] = loadmat(f, variable_names=["p"])["p"].reshape(-1).astype(float).tolist()
if (
    sha256(labels.read_bytes()).hexdigest()
    != "faf61709c988ef26cd5a9019e7b5c36bb6b00c11999d3c6b68fd3c67c4316ae7"
):
    raise ValueError("bouts")
with labels.open() as f:
    rows = list(csv.DictReader(f))


def climb(tag, interval, w):
    lo, hi = interval

    def level(i):
        return median(p[tag][10 * i : 10 * i + 10])

    s = int(hi) + 1
    while level(s) >= 100:
        s += 1
    i = s - w
    while i >= int((lo + hi) / 2) and level(i) - level(i + w) >= w * 0.5:
        i -= 1
    if s - i - 1 < 60:
        raise ValueError("duration")
    return i + 1


for lag in [233.20, 30.73]:
    # Only the published end lag identifies each pair, no start or depth filter.
    ((a, b),) = [
        (a, b)
        for a in boundaries("c")
        for b in boundaries("b")
        if round(b[1] - a[1] - 3833.84, 2) == lag
    ]
    print("S429C end IDs A B", locators["c", a[1]], locators["b", b[1]])
    c = a[1] + 3833.84
    print("B end lag", lag, "start lag", round(b[0] - a[0] - 3833.84, 2))
    # Post hoc: reproduce the exact T-1799 prior flag (inclusive 20 s windows).
    tick = int(c * 10)
    old = median(p["b"][tick - 800 : tick - 599]) - median(
        p["b"][tick - 200 : tick + 1]
    )
    print("T-1799 B rise", round(old, 2), old > 30)
    for w in [10, 20]:
        x = climb("c", a, w) + 3833.84
        y = climb("b", b, w)
        print(w, "s X-C Y-C Y-X", *[round(v, 2) for v in (x - c, y - c, y - x)])
    for tag, span in [("c", a), ("b", b)]:
        now = c - (3833.84 if tag == "c" else 0)

        def center(samples, t):
            return median(v for i, v in enumerate(samples) if t - 10 <= i / 10 < t)

        diff = center(p[tag], now - 60) - center(p[tag], now)
        print(tag, "prior", round(diff, 2))
        for r in rows:
            if r["tag"] != "sw15_061" + tag or r["phase_b"] != "surface":
                continue
            i, j = int(r["start_s"]), int(r["end_s"])
            if span[0] <= i < j <= span[1]:
                ticks = [p[tag][n] for n in range(10 * i, 10 * j)]
                print(
                    tag,
                    "internal surface",
                    i,
                    j,
                    round(min(ticks), 2),
                    round(max(ticks), 2),
                )

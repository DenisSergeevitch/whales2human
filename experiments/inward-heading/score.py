"""T-297. Can a repeat delay and both courses fix the listener's sign?"""

import csv
import hashlib
import itertools
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(EXP / name) for name in ("recheck-reciprocal-range", "nose-axis")]
import frame
import score as links  # #3004 in recheck-reciprocal-range, first on sys.path

ANCHORS = [
    (2609, 2700),
    (2616, 2707),
    (2629, 2720),
    (2659, 2729),
    (2664, 2734),
    (2665, 2735),
    (2673, 2743),
    (2687, 2757),
    (2697, 2767),
]
ANGLE = np.arange(3600) * np.pi / 1800
U = np.array([np.cos(ANGLE), np.sin(ANGLE)]).T
PAD = np.pi / 3600
EPS = 1e-9


def pool(data):
    streams, counts, incomplete = links.load(data / "codas.csv")
    candidates, _, _, matched = links.matches(streams)
    _, _, _, supported, reasons = links.attribution(streams, candidates, matched)
    partners = defaultdict(list)
    with (EXP.parent / "tools/coda-pairs.csv").open() as f:
        for row in csv.DictReader(f):
            if row["table"] == "S19A":
                a, b = int(row["line"]), int(row["other_line"])
                partners[a].append(b)
                partners[b].append(a)
    out = {}
    for block, group in enumerate(links.block_links(matched), 1):
        for link in group:
            if link.lines not in supported:
                continue
            if any(m.end - m.start > 2 or min(m.gaps) < Decimal(".015") for m in (link.a, link.b)):
                reasons[link.lines] = "duration or gap"
            elif any(partners[i] != [j] for i, j in itertools.permutations(link.lines)):
                reasons[link.lines] = "counterpart"
            else:
                out[link.lines] = (block, link)
    print(
        "marks, incomplete, candidates, matches, kept, rejected",
        sum(counts.values()),
        len(incomplete),
        len(candidates),
        len(matched),
        len(out),
        dict(Counter(reasons.values())),
    )
    for key in ANCHORS:
        block, first = out[key]
        repeats = [
            m
            for n, m in out.values()
            if n == block
            and m.direction == first.direction
            and 0 < m.a.start - first.a.start <= 20
            and 0 < m.b.start - first.b.start <= 20
        ]
        yield block, [first] + repeats


def record(data, tag):
    name = f"sw15_091{tag}"
    path = data / (name + "prh10.mat")
    hashes = dict(
        reversed(line.split())
        for line in (EXP / "inputs.sha256").read_text().splitlines()
        if line.endswith("S06/" + path.name)
    )
    if hashlib.sha256(path.read_bytes()).hexdigest() != hashes["S06/" + path.name]:
        raise ValueError(path.name)
    d = loadmat(path)
    if d["fs"].item() != 10:
        raise ValueError("unexpected rate")
    if tag == "a":
        d = frame.put_right(d, name)
    return d["head"].ravel(), d["p"].ravel(), frame.read(name)


def path(recording, tag, group, speed, shift):
    head, p, stays = recording
    ticks = [int(getattr(m, tag).start * 10) + shift for m in group]
    t = ticks[0]
    if not any(a * 10 <= t - 59 and t + 200 < b * 10 for a, b, _ in stays):
        return None
    if tag == "a" and t - 59 <= 64320 <= t + 200:
        return None
    h = head[t - 50 : t + 200]
    if not np.isfinite(h).all() or not np.isfinite(p[t - 59 : t + 201]).all():
        raise ValueError("missing samples")
    steps = speed / 10 * np.stack((np.cos(h), np.sin(h)), axis=1)
    xy = np.vstack(([0.0, 0.0], steps.cumsum(axis=0)))
    z = np.array([p[i - 9 : i + 1].mean() for i in ticks])
    return xy[np.array(ticks) - t + 50] - xy[50], z, xy[50] / 5, (xy[120] - xy[70]) / 5


def classify(vector, speed, fit, outer):
    if not outer.any():
        return "incompatible"
    if not fit.any():
        return "unresolved"
    v = U @ vector
    lo, hi = np.argmin(np.where(fit, v, np.inf)), np.argmax(np.where(fit, v, -np.inf))
    if v[lo] < -EPS and v[hi] > EPS:
        label = "both"
    elif v[outer].min() > speed * PAD + EPS:
        label = "in"
    elif v[outer].max() < -speed * PAD - EPS:
        label = "out"
    else:
        label = "unresolved"
    return f"{label} {lo / 10:.1f}°:{v[lo]:+.4f} {hi / 10:.1f}°:{v[hi]:+.4f}"


def common_clock(q, prior, later, sign):
    """Two bearings must share a constant intercept, including at the anchor."""
    low, high = q.max(axis=1) - 1.5, q.min(axis=1) + 1.5
    ok = high - low > EPS
    if sign:
        ok &= sign * prior > EPS
    inward = np.flatnonzero(ok & (later > EPS))
    best = None
    for i in np.flatnonzero(ok & (later < -EPS)):
        width = np.minimum(high[i], high[inward]) - np.maximum(low[i], low[inward])
        choices = inward[width > EPS]
        if choices.size:
            margins = np.minimum(-later[i], later[choices])
            k = margins.argmax()
            best = max(best or (), (margins[k], -i, -choices[k]))
    if best is None:
        return "-"
    margin, i, j = best
    return f"{-i / 10:.1f}°/{-j / 10:.1f}° ({margin:.4f})"


def assess(
    group,
    records,
    H=10,
    speeds=(0.5, 0.5),
    shifts=(0, 0),
    flip=False,
    error=1.0,
    drift=0.05,
    radius=0.0,
    common=False,
):
    tracks = [path(records[tag], tag, group, v, k) for tag, v, k in zip("ab", speeds, shifts)]
    if None in tracks:
        return ["boundary"] * 3
    if len(group) < 2:
        return ["missing"] * 3
    s = group[0].direction * (-1 if flip else 1)
    a, b = tracks
    delta = b[0] - a[0]
    ranges = np.sqrt(((H * U[:, None, :] + delta) ** 2).sum(axis=2) + (b[1] - a[1]) ** 2)
    lag = [1.5 * s * float(m.lag - group[0].lag) for m in group]
    q = lag - ranges
    if common:
        listener = b if s == 1 else a
        return [
            common_clock(q, -s * (U @ listener[2]), -s * (U @ listener[3]), sign) for sign in (0, -1, 1)
        ]
    slack = np.full(len(U), np.inf)
    for i, j in itertools.combinations(range(len(group)), 2):
        dt = float(abs(group[j].a.start - group[i].a.start))
        tolerance = 1.5 * (2 * error + drift * dt) + 2 * radius
        slack = np.minimum(slack, tolerance - abs(q[:, i] - q[:, j]))
    fit, outer = slack > EPS, slack >= -2 * H * PAD - EPS
    A, B = (0, 1) if s == 1 else (1, 0)
    return [
        classify(sign * tracks[tag][index], speeds[tag], fit, outer)
        for tag, index, sign in ((B, 3, -s), (B, 2, -s), (A, 3, s))
    ]


def main(data):
    records = {t: record(data, t) for t in "ab"}
    cases = list(pool(data))
    print("block, anchor and repeats (a/b), caller, spans 7s, B, prior B, A, reversed B")
    for block, group in cases:
        m = group[0]
        spans = any(min(r.a.start - m.a.start, r.b.start - m.b.start) >= 7 for r in group[1:])
        print(
            block,
            [r.lines for r in group],
            "a" if m.direction == 1 else "b",
            spans,
            *assess(group, records),
            assess(group, records, flip=True)[0],
            sep=" | ",
        )
    print("common clock, prior unrestricted / outward / inward")
    for _, group in cases:
        if len(group) > 1:
            print(group[0].a.line, *assess(group, records, common=True), sep=" | ")
    for H, va, vb in itertools.product((3, 10, 30), (0.25, 0.5, 1.0), (0.25, 0.5, 1.0)):
        summary(cases, records, H=H, speeds=(va, vb))
    for shifts in itertools.product((-1, 0, 1), repeat=2):
        summary(cases, records, shifts=shifts)
    summary(cases, records, error=0.1, drift=0)
    summary(cases, records, error=2.0, drift=0.1)
    summary(cases, records, radius=1.0)


def summary(cases, records, **kwargs):
    results = [assess(g, records, **kwargs)[0].split()[0] for _, g in cases]
    print(kwargs, *results)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

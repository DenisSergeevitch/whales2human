"""Resolution audit: minute-grid laws, constructive witnesses and a fine-time challenge."""

import csv
import io
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from hashlib import sha256
from itertools import pairwise
from pathlib import Path
from random import Random
from zipfile import ZipFile

import numpy as np
import rdata

W = 60000  # ms
H = 10000
LAWS = ((1000, 1000, 1000, 1000, -4000), (-1000, -1000, -1000, -1000, 4000), (0,))


def law(lags, offset):
    """Probability B falls in shifted bin j, given A in bin 0 and uniform phase."""
    offset %= W
    cells = Counter()
    for d in lags:
        for j in range(-2, 2):
            left = offset + j * W - d
            cells[j] += max(0, min(W, left + W) - max(0, left))
    return tuple(Fraction(cells[j], W * len(lags)) for j in range(-2, 2))


def recover(lags):
    return 60 * (law(lags, 0)[-1] - law(lags, 1000)[-1])


def grid(offset):
    # Independent enumeration: floor each shifted time, no interval integrals.
    models = []
    for lags in LAWS:
        actual = law(lags, offset)
        idx = (np.arange(W)[:, None] + np.array(lags) - offset % W) // W
        check = np.bincount(idx.ravel() + 2, minlength=4)
        if actual != tuple(Fraction(int(n), idx.size) for n in check):
            raise ValueError("phase enumeration failed")
        models.append(actual)
    a, b, c = models
    tv = sum(abs(x - y) for x, y in zip(a, b, strict=True)) / 2
    return (offset % W, a == b, a == c, str(tv))


def ordered(a, b):
    # Independent of the alignment used to generate the witness.
    return sum(bisect_right(b, t + H) - bisect_right(b, t) for t in a)


def witness(a, b):
    """Input: sorted starts of positive minutes only. Never return invented event times."""
    edges = Counter(y - x for x in a for y in b if abs(y - x) < W)
    if not edges:
        return None
    d = min(edges, key=lambda v: (-edges[v], abs(v), v))
    size = edges[d]
    lo, hi = max(5000, -d), min(W - 5000, W - d)
    if hi <= lo or 2 * size < sum(edges.values()):
        raise ValueError("insufficient phase room or matches")
    phase = (lo + hi) // 2
    radius = min(1500, (hi - lo - 1) // 3)
    rng = Random(1320)
    A = [x + d + phase + rng.randint(-radius, radius) for x in a]
    base = [y + phase + rng.randint(-radius, radius) for y in b]
    target = {(i, j) for i, x in enumerate(a) for j, y in enumerate(b) if y - x == d}
    if len({i for i, j in target}) != size or len({j for i, j in target}) != size:
        raise ValueError("not a matching")
    results = []
    for shift in [5000, -5000, 25000 if phase < W // 2 else -25000]:
        B = [y + shift for y in base]
        for times, expected in [(A, a), (B, b)]:
            origin = expected[0]
            if [origin + W * ((t - origin) // W) for t in times] != expected:
                raise ValueError("changed flags")
        if [y - x for x, y in pairwise(B)] != [y - x for x, y in pairwise(base)]:
            raise ValueError("changed inter-start intervals")
        forward = {
            (i, j) for i, x in enumerate(A) for j, y in enumerate(B) if 0 < y - x <= H
        }
        backwards = {
            (i, j) for i, x in enumerate(A) for j, y in enumerate(B) if 0 < x - y <= H
        }
        if forward != (target if shift == 5000 else set()) or backwards != (
            target if shift == -5000 else set()
        ):
            raise ValueError("unexpected match identities")
        got = (ordered(A, B), ordered(B, A))
        if got != (len(forward), len(backwards)):
            raise ValueError("independent recount failed")
        results.append(got)
    return (sum(edges.values()), size, d, radius, *results)


def bounds(a, b, width):
    """Bin starts with multiplicity. True lag lies in the open interval diff +/- width."""
    aa, bb = Counter(a), Counter(b)
    forced = possible = 0
    for x, n in aa.items():
        for y, m in bb.items():
            lo, hi = y - x - width, y - x + width
            if lo >= 0 and hi <= H:
                forced += m * n
            if hi > 0 and lo < H:
                possible += m * n
    return forced, possible


PINS = [
    "aba021b76f73f759ac98bc435e85faaca4320812a3526502917365b6cbdbd7b8",
    "966fe64865e55ed970cfd2e1cc54f271b9daa00dc8ae6b5764fcb9c5e06860bb",
    "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5",
]
PAIRS = [("241a", "241b"), ("244a", "245a"), ("255b", "255c"), ("259a", "259b")]
EARLY = [
    ("199a", "199b"),
    ("199a", "199c"),
    ("199b", "199c"),
    ("182a", "182b"),
    ("186a", "186b"),
]
CUT = {"182": "2017-07-01T22:18:00+00:00", "186": "2017-07-06T04:12:00+00:00"}
WIDTHS = (60000, 10000, 1000, 100)


def ms(value):
    return round(1000 * float(value))


def rows(m, tag, modern):
    if modern:
        g = m[m.ind == "sw19_" + tag]
        t, flag, mask = (
            g[["datetime", "BUZZ_pres", "use"]].to_numpy(float, na_value=np.nan).T
        )
        ok = (mask == 1) & np.isin(flag, [0, 1])
        offsets = [0] * len(g)
    else:
        full = ("sw05_" if tag.startswith("199") else "sw17_") + tag
        g = m[m.Tag_ID == full]
        t, flag, elapsed = (
            g[["Start_UTC", "nBUZZ", "sfromtot"]].to_numpy(float, na_value=np.nan).T
        )
        ok = g.Session.eq("Baseline").to_numpy(bool, na_value=False) & np.isfinite(flag)
        if tag[:3] in CUT:
            ok &= t + 60 <= datetime.fromisoformat(CUT[tag[:3]]).timestamp()
        offsets = list(map(ms, elapsed))
    times = list(map(ms, t))
    if not times or any(y - x != W for x, y in pairwise(times)):
        raise ValueError("irregular grid " + tag)
    if not modern and len({u - v for u, v in zip(times, offsets, strict=True)}) != 1:
        raise ValueError("unstable elapsed origin")
    if not np.all((flag[ok] >= 0) & (flag[ok] == np.floor(flag[ok]))):
        raise ValueError("invalid flag")
    print("  coverage", tag, len(g), int(ok.sum()))
    return [(times[i], int(flag[i]), offsets[i]) for i in np.flatnonzero(ok)]


def shared(m, a, b, modern):
    sides = [rows(m, tag, modern) for tag in (a, b)]
    if not all(sides):
        raise ValueError("no shared coverage")
    start = max(g[0][0] for g in sides)
    stop = min(g[-1][0] for g in sides)
    filtered = [[row for row in g if start <= row[0] <= stop] for g in sides]
    if not all(filtered):
        raise ValueError("no shared coverage")
    return filtered


def load_starts(path):
    result = defaultdict(list)
    with ZipFile(path) as z, z.open("IsojunnoMiller_2018_btab.csv") as f:
        for line, row in enumerate(csv.DictReader(io.TextIOWrapper(f, newline="")), 2):
            if row["ind"] not in ("", "NA"):
                result[row["ind"]].append((ms(row["sfromtot"]), line))
    return result


def attach(events, tag, side):
    key = ("sw05_" if tag.startswith("199") else "sw17_") + tag
    if not events.get(key):
        raise ValueError("missing tag " + key)
    by_elapsed = {r[2]: r[0] for r in side}
    origin = side[0][2]
    marks = []
    lines = []
    phases = []
    count = Counter()
    for t, line in sorted(events[key]):
        phase = (t - origin) % W
        if t - phase in by_elapsed:
            phases.append(phase)
            lines.append(line)
            marks.append(by_elapsed[t - phase] + phase)
            count[t - phase] += 1
    mismatches = sum(n != count[edge] for _, n, edge in side)
    # Each shift is in [-min_phase, 60000-max_phase) in ms.
    print(
        "  labels",
        tag,
        len(side),
        sum(r[1] for r in side),
        len(marks),
        mismatches,
        -min(phases),
        W - max(phases),
        W - max(phases) + min(phases),
    )
    bad = {t for t, n, e in side if n != count[e]}
    return marks, lines, bad


def check_subsets(xinfo, yinfo, t, u, a, b, groups):
    """Audit only close observed pairs, without re-selecting clocks or coverage."""
    x, xlines, bad_x = xinfo
    y, ylines, bad_y = yinfo
    for i, left in enumerate(x):
        for j, right in enumerate(y):
            if not 0 < abs(right - left) <= H:
                continue
            flags = []
            for w in WIDTHS:
                d = right - (right - u) % w - (left - (left - t) % w)
                certified = w <= abs(d) <= H - w
                flags.append(int(certified))
                if w == 1000 and not certified:
                    print(
                        "one-second miss",
                        a,
                        xlines[i],
                        b,
                        ylines[j],
                        "B-A ms",
                        right - left,
                        "bin difference ms",
                        d,
                    )
            agree = (
                left - (left - t) % W not in bad_x
                and right - (right - u) % W not in bad_y
            )
            for key, include in [
                ("all", True),
                ("agreement", agree),
                ("omit199", not a.startswith("199")),
            ]:
                if include:
                    groups[key] += np.array([1, *flags])


def rebin(events, base, width):
    return [t - (t - base) % width for t in events]


def main(files):
    for path, h in zip(files, PINS, strict=True):
        if sha256(path.read_bytes()).hexdigest() != h:
            raise ValueError("wrong input " + path.name)
    for t in (0, 1000):
        print("control", *grid(t))
    print("recovered B later", *(str(recover(rule)) for rule in LAWS))
    data = rdata.read_rda(files[0])
    m = data["mtab"]
    m["use"] = data["fitBool_baseline"]
    n = matches = overlaps = known = positive = 0
    for a, b in PAIRS:
        aa, bb = shared(m, a, b, True)
        x = [t for t, k, _ in aa if k]
        y = [t for t, k, _ in bb if k]
        print("grid", a, b, *grid(bb[0][0] - aa[0][0]))
        result = witness(x, y)
        print("world", a, b, len(aa), len(bb), len(x), len(y), result)
        if result:
            n += 1
            overlaps += result[0]
            matches += result[1]
        known += len(aa) + len(bb)
        positive += len(x) + len(y)
    print("construction totals", n, known, positive, overlaps, matches)
    earlier = rdata.read_rda(files[1])["mtab"]
    events = load_starts(files[2])
    totals = Counter()
    groups = {k: np.zeros(5, dtype=int) for k in ("all", "agreement", "omit199")}
    for a, b in EARLY:
        aa, bb = shared(earlier, a, b, False)
        t, u = aa[0][0], bb[0][0]
        print("grid", a, b, *grid(u - t))
        xi, yi = attach(events, a, aa), attach(events, b, bb)
        check_subsets(xi, yi, t, u, a, b, groups)
        x, y = xi[0], yi[0]
        counts = []
        for shift in (-2000, 0, 2000):
            yy = [v + shift for v in y]
            counts.append((ordered(x, yy), ordered(yy, x)))
        print("fine", a, b, counts)
        for s, r, o, p in ((x, y, t, u), (y, x, u, t)):
            truth = ordered(s, r)
            if truth != sum(0 < j - i <= H for i in s for j in r):
                raise ValueError("fine recount failed")
            totals["true"] += truth
            summary = []
            for width in WIDTHS:
                lower, upper = bounds(rebin(s, o, width), rebin(r, p, width), width)
                if not lower <= truth <= upper:
                    raise ValueError("invalid envelope")
                totals[width, "forced"] += lower
                totals[width, "possible"] += upper
                summary.append((lower, upper))
            print("  envelope", truth, summary)
    if groups["all"].tolist() != [
        totals["true"],
        *(totals[w, "forced"] for w in WIDTHS),
    ]:
        raise ValueError("individual certifications disagree with binned counts")
    for label, v in groups.items():
        print(
            "stress",
            label,
            v.tolist(),
            "too few" if v[0] < 10 else bool(5 * v[3] >= 4 * v[0]),
        )
    print(
        "pooled",
        totals["true"],
        [
            (width, totals[width, "forced"], totals[width, "possible"])
            for width in WIDTHS
        ],
    )
    print(
        "1 s criterion",
        "too few"
        if totals["true"] < 10
        else 5 * totals[1000, "forced"] >= 4 * totals["true"],
    )


if __name__ == "__main__":
    main(list(map(Path, sys.argv[1:])))

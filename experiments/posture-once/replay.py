"""Rebuild #3721 from the seven releases, then forbid shared movement samples."""

import csv
import hashlib
import math
import sys
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from statistics import mean
from typing import NamedTuple

import numpy as np
from scipy.io import loadmat

EXP = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXP.parent / "tools"))
import coda_pairs
import s06

TAGS = ["sw14_106a", "sw15_061b", "sw15_078a", "sw15_085a", "sw15_090b", "sw15_100b"]
FORK = set(TAGS[2:5])
TABLE = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
STEP = 0.024


def inputs(root):
    hashes = {
        p: h
        for h, p in map(
            str.split, (EXP / "same-call/inputs.sha256").read_text().splitlines()
        )
    }
    files = {tag: f"S06/{tag}prh10.mat" for tag in TAGS}
    files["csv"] = TABLE
    for path in files.values():
        if hashlib.sha256((root / path).read_bytes()).hexdigest() != hashes[path]:
            raise ValueError(f"wrong input: {path}")
    return {key: root / path for key, path in files.items()}


def read(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def number(value):
    try:
        return float(value)
    except ValueError:
        return math.nan


class Mark(NamedTuple):
    line: int
    s: float
    e: float
    own: bool
    cell: tuple
    target: bool
    valid: bool


def marks(rows, tag):
    for line, row in rows.items():
        s = number(row["TsTo"])
        if row["Tag"] != "sw" + tag[-4:] or not 0 <= s < math.inf:
            continue
        n = number(row["nClicks"])
        gaps = (
            [number(row[f"ICI{i}"]) for i in range(1, int(n))]
            if n.is_integer() and 2 <= n <= 41
            else []
        )
        ok = bool(gaps) and all(0 < x < math.inf for x in gaps)
        duration = sum(gaps) if ok else number(row["Duration"])
        end = s + (duration if 0 < duration < math.inf else 0)
        kind = row["guy_coda_type"].strip()
        f, w, b = map(number, (row["Focal"], row["Whale"], row["Bout"]))
        valid = (
            ok
            and n == 5
            and f == 0
            and w.is_integer()
            and w >= 2
            and b.is_integer()
            and b >= 0
            and kind.lower() not in {"", "unknown", "na", "nan", "unclassified"}
        )
        yield Mark(line, s, end, f == 1, (b, w), kind == "1+1+3", valid)


def windows(m, shift=0):
    b = math.ceil((m.s - 0.2) * 10) - 50 + shift
    r = math.ceil((m.e + 0.2) * 10) + shift
    return 2 * b - r, b, r


def cohort(events, raw, start, stop):
    counts, cells = Counter(), defaultdict(list)
    for m in events:
        if not m.valid:
            continue
        counts["eligible", m.target] += 1
        if any(
            o.line != m.line and o.s <= m.e + 0.01 and o.e >= m.s - 0.01 for o in events
        ):
            counts["overlap", m.target] += 1
            continue
        a, _, r = windows(m)
        if not (
            start <= a
            and r + 50 <= stop
            and all(
                len(raw[k]) >= r + 50 and np.isfinite(raw[k][a : r + 50]).all()
                for k in ("pitch", "roll")
            )
        ):
            counts["coverage", m.target] += 1
            continue
        cells[m.cell].append(m)
    supported = [
        m
        for group in cells.values()
        if len({v.target for v in group}) == 2
        for m in group
    ]
    counts.update(("supported", m.target) for m in supported)
    return supported, counts


class Case(NamedTuple):
    line: int
    start: int
    stop: int
    state: tuple
    residual: float
    earlier: float


def history(x, p, a, b, own):
    u = x[a - 300 : a].mean()
    e, before = x[a : a + 50].mean(), x[b : b + 50].mean()
    state = (own, p[b : b + 50].mean() < 2, before > e, u > before)
    return (
        state,
        (before + u) / 2 if own else before,
        before - ((e + u) / 2 if own else e),
    )


def pairs(events, selected, data, bounds, jumps, disputed, shift):
    cells, counts = defaultdict(lambda: ([], [])), Counter()
    x = np.cos(data["pitch"]) * np.cos(data["roll"])
    for m in selected:
        a, b, r = windows(m, shift)
        lo, hi = a - 300, r + 50
        if (
            lo < bounds[0]
            or hi > bounds[1]
            or any(lo < j * 10 < hi for j in jumps)
            or any(
                hi > len(data[k]) or not np.isfinite(data[k][lo:hi]).all()
                for k in ("pitch", "roll", "head", "p", "M")
            )
        ):
            counts["sensor", m.target] += 1
            continue
        own = {v.line for v in events if v.own and m.s - 5 <= v.e < m.s}
        if own & disputed:
            counts["disputed", m.target] += 1
            continue
        state, pred, earlier = history(x[:r], data["p"][:r], a, b, bool(own))
        case = Case(m.line, a, hi, state, x[r:hi].mean() - pred, earlier)
        cells[m.cell][int(m.target)].append(case)
    out = []
    for controls, targets in cells.values():
        for t, c in product(targets, controls):
            counts["all"] += 1
            for key, left, right in zip(
                ("own", "depth", "trend", "return"), t.state, c.state
            ):
                if left != right:
                    break
                counts[key] += 1
            else:
                out.append((t, c))
    return sorted(out), counts


def reconstruct(root):
    files = inputs(root)
    rows = dict(enumerate(read(files["csv"]), 2))
    owns = {i for i, row in rows.items() if number(row["Focal"]) == 1}
    disputed = {i for i, others in coda_pairs.other("S19A").items() if others & owns}
    spans = {
        d["tag"]: (10 * int(d["on_whale_s"]), 10 * int(d["off_whale_s"]))
        for d in read(EXP / "behaviour-labels/deployments.csv")
    }
    days = {k: {} for k in (-1, 0, 1)}
    for tag in TAGS:
        raw = loadmat(
            files[tag], variable_names=["pitch", "roll", "fs"], squeeze_me=True
        )
        if raw["fs"] != 10 or len(raw["pitch"]) != len(raw["roll"]):
            raise ValueError(tag)
        events = list(marks(rows, tag))
        selected, counts = cohort(events, raw, *spans[tag])
        data = s06.loadmat(
            files[tag], repair=s06.ALL + ("posture",), blame="acc", squeeze_me=True
        )
        print(tag, len(events), dict(counts), s06.notes(data))
        for shift, panel in days.items():
            result, losses = pairs(
                events, selected, data, spans[tag], s06.jumps(tag), disputed, shift
            )
            print(shift, dict(losses))
            if result:
                panel[tag] = result
    return days


def gain(d, step=STEP):
    # Equivalent to |d| - |d-step|, with exact ties on both plateaus.
    aligned = math.copysign(1, step) * d
    return 2 * min(abs(step), max(0.0, aligned)) - abs(step)


def scores(pair):
    t, c = pair
    d = t.residual - c.residual
    g, lead = gain(d), gain(t.earlier - c.earlier)
    return abs(d), abs(d - STEP), g, gain(d, -STEP), lead, g - lead


def largest(pairs, mode):
    """Include or skip each edge. Prune only strictly smaller possible sets."""

    def compatible(t, c):
        if mode == "rows":
            return t.line != c.line
        pad = 300 if mode == "full" else 0
        return t.stop <= c.start - pad or c.stop <= t.start - pad

    def search(edges, chosen):
        if len(chosen) + len(edges) < len(best[0]):
            return
        if not edges:
            if len(chosen) > len(best[0]):
                best.clear()
            best.append(chosen)
            return
        first, *rest = edges
        remaining = [
            p for p in rest if all(compatible(t, c) for t, c in product(first, p))
        ]
        search(remaining, chosen + [first])
        search(rest, chosen)

    best = [[]]
    possible = [p for p in pairs if compatible(*p)]
    if not possible:
        return []
    search(possible, [])
    return best


def average(group):
    return tuple(map(mean, zip(*(scores(p) for p in group))))


def limits(groups):
    means = [average(g) for g in groups]
    return tuple(f(row[i] for row in means) for i in (2, 5) for f in (min, max))


def show(label, values):
    print(label, *(f"{v:+.8f}" for v in values))


def report(days, shift):
    print("shift", shift, "baseline type gain reversed earlier gain-minus-earlier")
    for tag, group in days.items():
        show((tag, len(group)), average(group))
    show("balanced", map(mean, zip(*(average(g) for g in days.values()))))
    print("mode tag size choices / gain min max / gain-minus-earlier min max")
    for mode in ("rows", "measured", "full"):
        contrasts = []
        bounds = {}
        for tag, group in days.items():
            sets = largest(group, mode)
            if not sets:
                print(mode, tag, "no pair")
                continue
            bounds[tag] = limits(sets)
            show((mode, tag, len(sets[0]), len(sets)), bounds[tag])
            if mode == "measured" and shift == 0:
                contrasts.append([average(g)[5] for g in sets])
                witness = min(
                    sets,
                    key=lambda g: (average(g)[5], [(t.line, c.line) for t, c in g]),
                )
                print("witness", [(t.line, c.line) for t, c in witness])
        if contrasts:
            print(
                "sign of measured contrast across maximum sets",
                Counter(int(np.sign(mean(x))) for x in product(*contrasts)),
            )
        drops = [set()]
        if mode == "measured":
            drops += [{tag} for tag in days] + [FORK, {TAGS[1], TAGS[4]}]
        for drop in drops:
            kept = [v for k, v in bounds.items() if k not in drop]
            show(
                (mode, "omit", sorted(drop), len(kept)),
                map(mean, zip(*kept)) if kept else [math.nan],
            )


def test():
    def case(i):
        return Case(i, i * 50, (i + 1) * 50, (), 0.0, 0.0)

    a, b, c = map(case, range(3))
    assert len(largest([(a, b), (a, c)], "measured")) == 2
    assert not largest([(a, b)], "full")
    x = np.arange(600, dtype=float)
    before = history(x, x, 300, 360, True)
    x[420:] = np.nan
    assert history(x, x, 300, 360, True) == before


if __name__ == "__main__":
    test()
    panels = reconstruct(Path(sys.argv[1]))
    print(
        "tag target control recent-own / D baseline type gain reversed earlier gain-minus-earlier"
    )
    for tag, group in panels[0].items():
        for t, c in group:
            show(
                (tag, t.line, c.line, t.state[0]),
                (t.residual - c.residual, *scores((t, c))),
            )
    for shift, days in panels.items():
        report(days, shift)

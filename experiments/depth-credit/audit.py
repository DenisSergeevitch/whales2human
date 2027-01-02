"""Frozen T-4784 forecasts: how much of the saving accrues after issue?"""

import argparse
import csv
import gzip
import hashlib
import random
from collections import Counter, defaultdict
from dataclasses import dataclass
from math import fsum, isclose, isfinite, sqrt
from pathlib import Path
from statistics import fmean

EX = Path(__file__).resolve().parents[1]
SLOPE = 0.224598523801969  # score.py, fit through 2018; independently checked


@dataclass(frozen=True)
class Row:
    rec: str
    file: str
    m: int
    B: int
    peers: str
    block: str
    A: float
    old: int | None
    x: int | None
    y: int | None
    H: float
    P: float
    E: float
    Q: float

    @property
    def source(self):
        return self.rec, self.file

    @property
    def label(self):
        return self.rec, self.file, self.m, self.B

    def pair(self, code):
        a, b = code
        return getattr(self, a), getattr(self, b)


def load(path):
    depths = {}
    for line in (EX / "depth-from-clicks/inputs.sha256").read_text().splitlines():
        sha, name = line.split()
        src = EX.parent / name
        if hashlib.sha256(src.read_bytes()).hexdigest() != sha:
            raise ValueError(name)
        if src.parent.name != "minutes":
            continue
        with gzip.open(src, "rt") as stream:
            for raw in csv.DictReader(stream):
                k = (
                    src.name.split(".")[0],
                    raw["recording"],
                    int(raw["minute"]),
                    int(raw["whale"]),
                )
                if k in depths:
                    raise ValueError(k)
                depths[k] = int(raw["depth"]) if raw["depth"] else None
    rows = []
    seen = set()
    with path.open(newline="") as stream:
        for raw in csv.DictReader(stream):
            rec, file = raw["rec"], raw["file"]
            m, b = int(raw["m"]), int(raw["B"])
            old, x, y = [depths.get((rec, file, i, b)) for i in (m - 1, m, m + 1)]
            if [x, y] != [int(raw[k]) if raw[k] else None for k in ("current", "y")]:
                raise ValueError("depth discrepancy")
            nums = [float(raw[k]) for k in "AHPEQ"]
            r = Row(
                rec,
                file,
                m,
                b,
                raw["peers"],
                raw["block"],
                nums[0],
                old,
                x,
                y,
                *nums[1:],
            )
            if r.label in seen or not all(map(isfinite, nums)):
                raise ValueError(r.label)
            seen.add(r.label)
            rows.append(
                (
                    r,
                    "current"
                    if x is not None
                    else "never"
                    if raw["cold"] == "True"
                    else "older",
                )
            )
    return rows


def weights(rows):
    counts = Counter(r.source for r in rows)
    return [1 / (len(counts) * counts[r.source]) for r in rows]


def avg(rows, fn, w=None):
    if w is None:
        w = weights(rows)
    return fsum(a * fn(r) for a, r in zip(w, rows, strict=True))


def gain(h, p, z):
    return (p - h) * (2 * z - p - h)


def changes(r, code="HP"):
    h, p = r.pair(code)
    now = gain(h, p, r.x)
    step = 2 * (p - h) * (r.y - r.x)
    return now, now + step, step, now - step, now - abs(step), now + abs(step)


def eligible(rows):
    return [r for r in rows if r.y is not None and r.x is not None]


def panel(rows, code="HP", equal_rows=False):
    rows = eligible(rows)
    w = [1 / len(rows)] * len(rows) if equal_rows else weights(rows)
    h, p = [avg(rows, lambda r, k=k: (getattr(r, k) - r.y) ** 2, w) for k in code]
    terms = [
        fsum(a * x for a, x in zip(w, col, strict=True))
        for col in zip(*(changes(r, code) for r in rows))
    ]
    if not isclose(h - p, terms[1], abs_tol=1e-7):
        raise ValueError("score identity")
    return 100 * terms[2] / h, *terms, h, p, avg(rows, lambda r: (r.y - r.x) ** 2, w)


def grouped(rows, code="HP"):
    groups = defaultdict(list)
    for r in eligible(rows):
        groups[r.block].append(r)
    sums = []
    for key, g in sorted(groups.items()):
        n = len({r.source for r in g})
        s = panel(g, code)
        sums.append((key, n * s[3], n * s[7]))
    return sums


def uncertainty(rows, code):
    groups = grouped(rows, code)

    def pooled(draw):
        return 100 * fsum(u for _, u, _ in draw) / fsum(v for _, _, v in draw)

    leave = [(pooled(groups[:i] + groups[i + 1 :]), g[0]) for i, g in enumerate(groups)]
    rng = random.Random(4784)
    draws = sorted(pooled(rng.choices(groups, k=len(groups))) for _ in range(20000))
    low, high = draws[499], draws[19499]
    bottom, top = min(leave), max(leave)
    verdict = "unresolved"
    if len(eligible(rows)) >= 1000 and len(groups) >= 15:
        if min(low, bottom[0]) > 5:
            verdict = "step lead"
        if max(high, top[0]) < 5:
            verdict = "below useful"
    print(
        code,
        "interval",
        fmt(low, high),
        "omit",
        bottom[1],
        fmt(bottom[0]),
        top[1],
        fmt(top[0]),
        verdict,
    )


def earlier(r, candidates):
    return [
        d.A
        for d in candidates
        if d.source == r.source and d.B == r.B and d.peers == r.peers and d.m <= r.m - 2
    ]


def controls(rows, scored):
    triples = [r for r in scored if r.old is not None]
    print(
        "triples old now next",
        size(triples),
        fmt(
            *(
                avg(triples, lambda r, k=k: gain(r.H, r.P, getattr(r, k)))
                for k in ("old", "x", "y")
            )
        ),
    )
    files = defaultdict(list)
    for r in rows:
        files[r.source].append(r)
    shift = {}
    for r in scored:
        alts = earlier(r, files[r.source])
        if alts:
            shift[r] = [r.P + SLOPE * (a - r.A) for a in alts]
    target = list(shift)

    def cost(r, k):
        return fmean(gain(alt, r.P, getattr(r, k)) for alt in shift[r])

    x, y = [avg(target, lambda r, k=k: cost(r, k)) for k in ("x", "y")]
    print(
        "earlier minus actual loss now next change",
        size(target),
        "links",
        sum(map(len, shift.values())),
        fmt(x, y, y - x),
    )


def stress(rows):
    # rows include every issue with a contemporaneous B depth.
    w = weights(rows)
    mass = avg(rows, lambda r: r.y is None, w)
    center = avg(rows, lambda r: gain(r.H, r.P, r.x if r.y is None else r.y), w)
    rms = sqrt(
        avg(rows, lambda r: 0 if r.y is None else (r.y - r.x) ** 2, w) / (1 - mass)
    )
    slope = 2 * sqrt(
        mass * avg(rows, lambda r: (r.P - r.H) ** 2 if r.y is None else 0, w)
    )
    return mass, center, rms, slope


def fmt(*args):
    return " ".join(f"{v:.6f}" for v in args)


def size(rows):
    return len(rows), len({r.source for r in rows}), len({r.block for r in rows})


def main(path):
    data = load(path)
    rows = [r for r, k in data]
    observed = [r for r in rows if r.y is not None]
    mse = avg(observed, lambda r: (r.H - r.y) ** 2)
    ratio = 100 * avg(observed, lambda r: gain(r.H, r.P, r.y)) / mse
    if (len(rows), len(observed), round(ratio, 2)) != (3583, 2085, 23.65):
        raise ValueError("parent result changed")
    print("n files blocks | parent", size(rows), size(observed), fmt(ratio))
    for label in ("current", "older", "never"):
        sample = [r for r, k in data if label == k]
        print(
            label, size(sample), "scored", size([r for r in sample if r.y is not None])
        )
    scored = eligible(rows)
    print("step_pp now next step reflected worst best base_MSE plus_MSE repeat_MSE")
    for code in ("HP", "EQ"):
        print(code, size(scored), fmt(*panel(scored, code)))
        uncertainty(scored, code)
    print("equal rows", fmt(*panel(scored, equal_rows=True)))
    for rec in sorted({r.rec for r in scored}):
        part = [r for r in scored if r.rec == rec]
        print(rec, size(part), fmt(*panel(part)))
    for i in range(3):
        terms = [changes(r)[i] for r in scored]
        print(
            ("now", "next", "step")[i],
            "gain tie loss",
            sum(x > 0 for x in terms),
            terms.count(0),
            sum(x < 0 for x in terms),
        )
    for f in (min, max):
        r = f(scored, key=lambda r: changes(r)[2])
        print(
            f.__name__,
            *r.label,
            "peers",
            r.peers,
            "x y H P step",
            r.x,
            r.y,
            fmt(r.H, r.P, changes(r)[2]),
        )
    controls(rows, scored)
    anchored = [r for r in rows if r.x is not None]
    for seen in (True, False):
        part = [r for r in anchored if (r.y is not None) == seen]
        print(
            "current credit, next measured",
            seen,
            size(part),
            fmt(avg(part, lambda r: gain(r.H, r.P, r.x))),
        )
    w, c, s, k = stress(anchored)
    print("missing weight center RMS slope zero-radius", fmt(w, c, s, k, abs(c) / k))
    for scale in (1, 2):
        print("R lower upper", fmt(scale * s, c - scale * s * k, c + scale * s * k))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("issued", type=Path)
    main(parser.parse_args().issued)

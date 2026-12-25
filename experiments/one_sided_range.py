"""Joint clock and separation constraints for the one-sided returns of #606."""

import argparse
import csv
import hashlib
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from decimal import Decimal
from itertools import combinations, product
from pathlib import Path

import numpy as np
from scipy.io import loadmat
from scipy.optimize import linprog

MARKS = "S19A/dswp-2014-2016-retagged-maor-2025.csv"
A = "S06/sw15_090aprh10.mat"
B = "S06/sw15_090bprh10.mat"
PINS = {
    MARKS: "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    A: "3ea8e4faaeaba078b3497b354ee3f0212bd42bd3a08940d435ce816a0d1ec371",
    B: "277e832d6a0729ed0b7a0fae3a1127c0dbfc4d0a2aebe724612671b1613c7ff8",
}
TOL = 1e-6


@dataclass(frozen=True)
class Mark:
    line: int
    day: str
    tag: str
    rec: str
    role: str
    t: Decimal
    gaps: tuple


def marks(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        for line, r in enumerate(csv.DictReader(f), 2):
            n = int(r["nClicks"])
            gaps = (
                tuple(Decimal(r[f"ICI{i}"] or 0) for i in range(1, n))
                if 4 <= n <= 41
                else ()
            )
            day = r["Date"].replace("מרץ", "03").replace("מאי", "05")
            yield Mark(
                line, day, r["Tag"], r["REC"], r["Focal"], Decimal(r["TsTo"]), gaps
            )


def subset(path):
    """Rebuild the reciprocal matches and A-only targets at #606, 279bc128."""
    tags, pools = defaultdict(list), defaultdict(list)
    for m in marks(path):
        tags[m.day, m.tag].append(m)
        if m.gaps and min(m.gaps) > 0:
            pools[m.day, len(m.gaps)].append(m)
    hits, disputed = defaultdict(list), set()
    for group in pools.values():
        for a, b in combinations(group, 2):
            if a.tag == b.tag or any(
                abs(x - y) > Decimal(".002") for x, y in zip(a.gaps, b.gaps)
            ):
                continue
            hits[a, b.tag].append(b)
            hits[b, a.tag].append(a)
            if a.role == b.role == "1.0":
                disputed.update([a, b])
    links = {
        (a, t): v[0]
        for (a, t), v in hits.items()
        if len(v) == 1 and len(hits[v[0], a.tag]) == 1
    }
    options = defaultdict(list)
    for (a, tag), b in links.items():
        if a in disputed or (a.role, b.role) != ("1.0", "0.0"):
            continue
        if any(
            i.day == a.day
            and i.tag == a.tag
            and t == tag
            and 0 < a.t - i.t <= 60
            and 0 < b.t - j.t <= 60
            and abs((b.t - j.t) - (a.t - i.t)) <= Decimal(".1")
            for (i, t), j in links.items()
        ):
            options[a].append(b)

    def next_other(m):
        candidates = sorted(
            (x for x in tags[m.day, m.tag] if x.role != m.role and 0 <= x.t - m.t <= 8),
            key=lambda x: x.t,
        )
        if (
            candidates
            and candidates[0].t > m.t
            and candidates[0].role
            and (len(candidates) == 1 or candidates[0].t < candidates[1].t)
        ):
            return candidates[0]

    counts = Counter()
    found = []
    for a, bs in options.items():
        if len(bs) != 1:
            continue
        (b,) = bs
        x = next_other(a)
        if x is None:
            continue
        if next_other(b):
            counts["paired"] += 1
            continue
        counts["one"] += 1
        y = links.get((x, b.tag))
        if y and y.role == "0.0" and abs((y.t - b.t) - (x.t - a.t)) <= Decimal(".1"):
            found.append((a, b, x, y))
    original = (
        len(links) // 2,
        len(options),
        counts["paired"],
        counts["one"],
        len(found),
        len({(x, y) for _, _, x, y in found}),
        len({b.rec for _, b, _, _ in found}),
    )
    print("links cues paired one subset targets B-excerpts", *original)
    if original != (308, 128, 34, 34, 17, 15, 7):
        raise ValueError("Different #606 selection")
    groups = defaultdict(set)
    excluded = Counter()
    for a, b, x, y in found:
        if (a.tag, b.tag) != ("sw090a", "sw090b"):
            raise ValueError("Unexpected tag pair")
        if (a.rec, b.rec) != (x.rec, y.rec):
            excluded["changed excerpt"] += 1
        elif any(z.rec == b.rec and z.role == "1.0" for z in tags[b.day, b.tag]):
            excluded["B credit"] += 1
        else:
            groups[a.rec, b.rec].update([(a, b, False), (x, y, True)])
    print("excluded cue links", dict(excluded))
    return sorted(groups.values(), key=lambda g: min(x.line for x, _, _ in g))


@dataclass(frozen=True)
class Event:
    i: int
    j: int
    target: bool
    a: float
    b: float
    lag: float
    dz: float
    ia: int = 0
    ib: int = 0


def prepare(root):
    for name, pin in PINS.items():
        with (root / name).open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != pin:
                raise ValueError(name)
    traces = []
    for name in (A, B):
        data = loadmat(root / name, variable_names=["p", "fs"], squeeze_me=True)
        if data["fs"] != 10 or data["p"].ndim != 1:
            raise ValueError("Expected a 10 Hz trace")
        traces.append(data["p"])
    out = []
    for group in subset(root / MARKS):
        block = []
        for a, b, is_target in sorted(group, key=lambda p: (p[0].t, p[0].line)):
            u, v = int(a.t * 10), int(b.t * 10)
            if not (0 <= u < len(traces[0]) and 0 <= v < len(traces[1])):
                break
            dz = float(abs(traces[0][u] - traces[1][v]))
            if not np.isfinite(dz):
                break
            block.append(
                Event(
                    a.line,
                    b.line,
                    is_target,
                    float(a.t),
                    float(b.t),
                    float((b.t - a.t) * 1000),
                    dz,
                    u,
                    v,
                )
            )
        if len(block) == len(group):
            out.append(block)
        else:
            print("missing depth, block omitted", sorted(a.line for a, _, _ in group))
    n = len({(m.i, m.j) for g in out for m in g if m.target})
    print("coverage blocks targets", len(out), n)
    if n < 10 or len(out) < 3:
        raise ValueError("Insufficient coverage")
    return out, traces


@dataclass(frozen=True)
class Budget:
    radius: float = 1
    depth: float = 0.5
    clock: float = 0.05
    travel: float = 2
    limit: float = 1
    flat: bool = False


MODELS = {
    "primary": Budget(),
    "no-depth": Budget(flat=True),
    "point": Budget(radius=0),
    "wide": Budget(5, 1, 0.1, 4, 2),
}


def solve(block, mode, budget=Budget(), details=False, maximum=None):
    """Minimize common e or maximize a separation in metres with e capped.

    C is relative to the first observed lag. D is in ms. With maximum
    set, None denotes infeasible and infinity denotes no upper bound.
    """
    events = [m for m in block if mode != "ref" or not m.target]
    n = len(events)
    floor = maximum == "floor"
    unit = np.eye(2 * n + 1 + int(floor))
    error = unit[2 * n]
    objective = error
    if maximum is not None:
        if floor:
            objective = -unit[-1]
        else:
            objective = -unit[
                n + next(i for i, m in enumerate(events) if m.i == maximum)
            ]
    offset = events[0].lag
    rows, rhs = [], []

    def bound(row, value):
        rows.append(row)
        rhs.append(value)

    if maximum is not None:
        bound(error, budget.limit)
    for k, m in enumerate(events):
        c, d, y = unit[k], unit[n + k], m.lag - offset
        lower = 0 if budget.flat else max(0, m.dz - 2 * budget.depth) / 1.5
        bound(-d, -lower)
        bound(-c - d - error, -y)
        bound(c - d - error, y)
        role = (mode[m.i] if isinstance(mode, dict) else mode) if m.target else "A"
        allowance = 2 * budget.radius / 1.5
        if role == "shared":
            bound(d, allowance)
            if floor:
                bound(unit[-1] - d, 0)
            role = "both"
        if role in ("A", "both"):
            bound(c + d - error, y + allowance)
        if role in ("B", "both"):
            bound(-c + d - error, -y + allowance)
        if role not in ("A", "B", "free", "both"):
            raise ValueError(role)
        for j, w in enumerate(events[:k]):
            a, b = abs(m.a - w.a), abs(m.b - w.b)
            for change, cap in (
                (c - unit[j], budget.clock * a),
                (d - unit[n + j], budget.travel * (a + b)),
            ):
                bound(change, cap)
                bound(-change, cap)
    res = linprog(
        objective,
        A_ub=rows,
        b_ub=rhs,
        bounds=[(None, None)] * n + [(0, None)] * (n + 1 + int(floor)),
    )
    if maximum is not None:
        if res.status == 2:
            return None
        if res.status == 3:
            return np.inf
    if (
        not res.success
        or np.max(np.asarray(rows) @ res.x - rhs) > TOL
        or min(res.x[n:]) < -TOL
    ):
        raise ValueError(res.message)
    if details:
        for k, m in enumerate(events):
            print(
                "witness",
                mode,
                m.i,
                m.j,
                "target" if m.target else "ref",
                "y dz C D e",
                m.lag,
                m.dz,
                res.x[k] + offset,
                res.x[n + k],
                res.x[2 * n],
            )
            if mode == "shared":
                d = res.x[n + k]
                limit = 2 * budget.radius / 1.5
                lo = max(-d, d - limit)
                hi = min(d, limit - d) if m.target else d
                observed = m.lag - offset - res.x[k]
                q = np.clip(observed, lo, hi)
                if lo > hi + TOL or abs(q - observed) > res.x[2 * n] + TOL:
                    raise ValueError("No shared lag")
                print("true lag ms", m.i, m.j, q)
    return -1.5 * res.fun if maximum is not None else res.fun


def fixtures():
    a = Event(1, 2, False, 0, 0, 0, 0)
    # With increasing lag an A-to-B switch fails, but two A calls can fit.
    b = Event(3, 4, True, 1, 1.005, 5, 0)
    assert solve([a, b], "A", MODELS["point"]) < 1
    assert solve([a, b], "B", MODELS["point"]) > 2
    # Equal lags need no range without depth. With 7 m separation the
    # minimum D is 4 ms and e is 4 - 2/1.5 - 0.05/2 at the optimum.
    pair = [Event(1, 2, False, 0, 0, 0, 7), Event(3, 4, True, 1, 1, 0, 7)]
    assert abs(solve(pair, "B") - (4 - 2 / 1.5 - 0.025)) < TOL
    assert solve(pair, "B", MODELS["no-depth"]) < TOL
    assert solve(pair, "free") < TOL


def challenge(blocks, traces, details):
    """Post hoc intersections, mixtures and shifted vertical bounds."""
    entire = sorted((m for g in blocks for m in g), key=lambda m: m.a)
    print("latest B onset and dive.py cutoff", max(m.b for m in entire), 32485 - 30)
    point = MODELS["point"]
    for k, block in enumerate(blocks, 1):
        ids = [m.i for m in block if m.target]
        scores = {}
        for mix in product("AB", repeat=len(ids)):
            scores["".join(mix)] = solve(block, dict(zip(ids, mix, strict=True)))
        print(
            "common",
            k,
            solve(block, "both", Budget(), details),
            "mixtures",
            len(scores),
            "max",
            max(scores.values()),
            "failures",
            [label for label, v in scores.items() if v > 1 + TOL],
        )
        print("point no depth", k, solve(block, "B", replace(point, flat=True)))
        if 2279 in ids:
            # Minimum radius at fixed error. A larger radius only relaxes constraints.
            lo, hi = 0.0, 1.0
            assert solve(block, "B", point) > 1 and solve(block, "B", Budget()) <= 1
            for _ in range(32):
                mid = (lo + hi) / 2
                if solve(block, "B", replace(point, radius=mid)) > 1:
                    lo = mid
                else:
                    hi = mid
            print("radius m", k, hi)
    for name, budget in MODELS.items():
        print(
            "whole",
            name,
            "ref free A B both",
            *(
                solve(entire, m, budget, details and name == "primary" and m == "both")
                for m in ("ref", "free", "A", "B", "both")
            ),
        )
    for u, v in product((-1, 0, 1), repeat=2):
        scores = []
        for block in blocks:
            shifted = []
            for m in block:
                i, j = m.ia + u, m.ib + v
                if not (0 <= i < len(traces[0]) and 0 <= j < len(traces[1])):
                    break
                z = float(abs(traces[0][i] - traces[1][j]))
                if not np.isfinite(z):
                    break
                shifted.append(replace(m, dz=z))
            scores.append(
                solve(shifted, "B", point) if len(shifted) == len(block) else None
            )
        print("shift point B", u, v, *scores)


def pair_cap(w, t, budget, sharpen=False):
    # Add the A and B endpoint inequalities, then eliminate D_w.
    a, b = abs(t.a - w.a), abs(t.b - w.b)
    k = w.lag - t.lag + 4 * budget.radius / 1.5 + 2 * budget.limit + budget.clock * a
    z = 0 if budget.flat else max(0, w.dz - 2 * budget.depth) / 1.5
    # The A signed lag is also at least max(-D_w,D_w-2r/c) >= -r/c.
    if sharpen:
        z = max(z, budget.radius / 1.5)
    return min(k - z, (k + budget.travel * (a + b)) / 2) * 1.5


def measure(blocks, details):
    """What independent constraint on the distance could test a B credit?"""
    entire = sorted((m for g in blocks for m in g), key=lambda m: m.a)
    targets = [m for m in entire if m.target]
    refs = [m for m in entire if not m.target]
    print("common true error ms", solve(entire, "shared"))
    print(
        "common true max floor m",
        solve(entire, "shared", details=details, maximum="floor"),
    )
    for name, budget in MODELS.items():
        for t in targets:
            upper, i = min((pair_cap(w, t, budget), w.i) for w in refs)
            sharp, j = min((pair_cap(w, t, budget, True), w.i) for w in refs)
            maxima = []
            for role in ("A", "B"):
                choices = {m.i: (role if m == t else "free") for m in targets}
                maxima.append(solve(entire, choices, budget, maximum=t.i))
            a, b = maxima
            if a != np.inf or (
                b is not None and (b > upper + TOL or abs(b - sharp) > TOL)
            ):
                raise ValueError("Check envelope", t.i, a, b, upper)
            print(
                "max m",
                name,
                t.i,
                t.j,
                "A B",
                a,
                b,
                "pair cap",
                upper,
                "via",
                i,
                "sharpened",
                sharp,
                "via",
                j,
            )


def run(root, details, extra, bounds):
    fixtures()
    blocks, traces = prepare(root)
    for k, block in enumerate(blocks, 1):
        refs = [m for m in block if not m.target]
        targets = [m for m in block if m.target]
        print(
            "block",
            k,
            "refs",
            [(m.i, m.j) for m in refs],
            "targets",
            [(m.i, m.j) for m in targets],
        )
        for name, budget in MODELS.items():
            values = [
                solve(block, mode, budget, details and name == "primary")
                for mode in ("ref", "free", "A", "B")
            ]
            alone = [solve(refs + [t], "B", budget) for t in targets]
            print(
                "fit",
                k,
                name,
                "ref free A B",
                *(f"{x:.9f}" for x in values),
                "individual B",
                *(f"{x:.9f}" for x in alone),
            )
            if values[-1] > budget.limit + TOL and len(refs) > 1:
                for r in refs:
                    left = [m for m in block if m != r]
                    print(
                        "omit",
                        k,
                        name,
                        r.i,
                        "free B",
                        solve(left, "free", budget),
                        solve(left, "B", budget),
                    )

    if extra:
        challenge(blocks, traces, details)
    if bounds:
        measure(blocks, details)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--details", action="store_true")
    parser.add_argument("--challenge", action="store_true")
    parser.add_argument("--bounds", action="store_true")
    args = parser.parse_args()
    run(args.root, args.details, args.challenge, args.bounds)

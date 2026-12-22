"""Audit T-225 control sensitivity. Use Python 3.11+, NumPy and SciPy."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import sys
from collections import defaultdict
from contextlib import redirect_stdout
from dataclasses import dataclass
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction
from itertools import product
from pathlib import Path
from statistics import mean

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csc_matrix

T225 = "f632008e4958f5fbbcbcfa70e69cf0272cf8a58e2fe240f4ffa2a859f5663130"
S19A = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
TRANSFER = "2016-04-12"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def original():
    path = Path(__file__).with_name("overlap_repeat.py")
    require(hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest() == T225,
            "Expected the published T-225 module beside this script")
    spec = importlib.util.spec_from_file_location("t225", path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def transfer(t, path):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == S19A,
            "S19A checksum mismatch. Use the original release.")
    t.DAYS["sw103"] = TRANSFER
    calls = []
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for i, d in enumerate(csv.DictReader(stream), 2):
            if d["Tag"] != "sw103a":
                continue
            n = int(D(d["nClicks"]))
            require(d["Date"] == "12-04-2016" and d["REC"].startswith("sw103a")
                    and D(d["Focal"]) in (0, 1) and 1 <= n <= 41
                    and D(d["nClicks"]) == n, f"Check source mark {i}")
            gaps = tuple(D(d[f"ICI{k}"]) for k in range(1, n))
            start = D(d["TsTo"])
            require(start.is_finite() and all(x.is_finite() and x > 0 for x in gaps),
                    f"Check timing on row {i}")
            calls.append(t.Call(i, d["REC"], D(d["Focal"]) == 1, start, gaps))
    require(bool(calls), "Missing sw103a")
    return calls


def screen(t, calls):
    buf = io.StringIO()
    with redirect_stdout(buf):
        events = t.screen(calls)
    return events, buf.getvalue().strip().splitlines()


@dataclass(frozen=True)
class Edge:
    rows: tuple
    delta: int
    cross: int
    cost: int


def candidate_edges(events, *, disjoint=True):
    exposed = [x for x in events if x.speakers]
    controls = [x for x in events if not x.speakers]
    edges = []
    for x, y in product(exposed, controls):
        rows = (x.a.row, x.c.row, y.a.row, y.c.row)
        if x.stratum != y.stratum or (disjoint and len(set(rows)) != 4):
            continue
        a, b = x.a.duration, y.a.duration
        if max(a, b)*4 > min(a, b)*5:
            continue
        cost = int((abs(a-b)*10**6).to_integral_value(rounding=ROUND_HALF_UP))
        edges.append(Edge(rows, x.repeat - y.repeat, int(x.a.rec != y.a.rec), cost))
    return edges


def sign_capacity(contrasts_by_day):
    """Bound a one-sided sign-flip tail for any nonnegative within-day weighting.

    Supply all allowable elementary differences on each date, including zero.
    Even a matching rule that knows the outcomes cannot beat this bound.
    Every flip set avoiding strictly positive dates ties or improves the sum.
    A day with any positive total must have at least one positive element.
    """
    days = {day: list(values) for day, values in contrasts_by_day.items()}
    active = [day for day, values in days.items() if values]
    possible = [day for day in active if max(days[day]) > 0]
    return dict(contributing_days=len(active), positive_possible=possible,
                floor=2.0**(-len(possible)) if active else None)


def capacity(events, days):
    # Broader than all optimized designs. Include even pairs sharing a mark.
    values, reusable = {}, {}
    for day in sorted(days):
        edges = candidate_edges([x for x in events if x.a.day == day], disjoint=False)
        values[day] = [e.delta for e in edges]
        # With reuse, choices for different exposed A rows are unrestricted.
        by_exposure = defaultdict(list)
        for e in edges:
            by_exposure[e.rows[0]].append(e.delta)
        reusable[day] = dict(pairs=len(by_exposure),
                             free=[sum(f(v) for v in by_exposure.values()) for f in (min, max)])
    return {**sign_capacity(values), "fixed_exposures": summary(reusable, "free"),
            "delta_minus_zero_plus": {d: [v.count(k) for k in (-1, 0, 1)]
                                      for d, v in values.items()}}


def min_flip_tail(upper):
    """Exact minimum for Cartesian products of attainable daily extrema.

    Flipping subset S meets the original value iff sum(S) <= 0. For every
    subset the indicator is nonincreasing in every daily value. Therefore
    simultaneous daily maxima minimize the tail. No floating-point ties.
    """
    hits = sum(sum(x*m for x, m in zip(upper, mask)) <= 0
               for mask in product((0, 1), repeat=len(upper)))
    return [hits, 2**len(upper)]


class Packing:
    """A binary variable per pair. Every focal/follow-up row has capacity one."""

    def __init__(self, edges):
        self.edges = edges
        rows = {r: j for j, r in enumerate(sorted(set(r for e in edges for r in e.rows)))}
        index = [rows[r] for e in edges for r in e.rows]
        size = len(edges)
        matrix = csc_matrix((np.ones(4*size), (index, np.repeat(np.arange(size), 4))),
                            shape=(len(rows), size))
        self.base = LinearConstraint(matrix, 0, 1)
        self.n = np.ones(size, dtype=int)
        self.score = np.array([e.delta for e in edges], dtype=int)
        self.cross = np.array([e.cross for e in edges], dtype=int)
        self.cost = np.array([e.cost for e in edges], dtype=int)

    def solve(self, objective, conditions):
        constraints = [self.base] + [LinearConstraint(v[None, :], lo, hi)
                                     for v, lo, hi in conditions]
        sol = milp(objective, integrality=1, bounds=Bounds(0, 1),
                   constraints=constraints,
                   options={"mip_rel_gap": 0.0, "time_limit": 120.0})
        if not sol.success or sol.status != 0:
            raise RuntimeError(f"No certified optimum: {sol.message}")
        w = np.rint(sol.x).astype(int)
        require(np.max(np.abs(sol.x-w)) < 1e-5 and set(w) <= {0, 1}, "Nonbinary solution")
        indices = np.flatnonzero(w)
        used = [r for i in indices for r in self.edges[i].rows]
        require(len(set(used)) == len(used), "Reused row")
        for v, lo, hi in conditions:
            require(lo <= v @ w <= hi, "Violated integer constraint")
        value = int(objective @ w)
        require(abs(value-sol.fun) < 1e-4 and sol.mip_dual_bound > value-0.99999,
                "No matching integer bound")
        return value, [self.edges[i].rows for i in indices]


def optimize(edges, quality=True):
    """Report attainable extrema. The endpoints use outcomes deliberately."""
    if not edges:
        return {"edges": 0, "pairs": 0}, {}
    m = Packing(edges)
    n = -m.solve(-m.n, [])[0]
    fixed = [(m.n, n, n)]
    result, audit = {"edges": len(edges), "pairs": n}, {}

    def extremes(label, conditions):
        lo, low = m.solve(m.score, conditions)
        hi, high = m.solve(-m.score, conditions)
        require(lo <= -hi, "Inconsistent bounds")
        result[label] = [lo, -hi]
        audit[label] = {"min": low, "max": high}

    extremes("free", fixed)
    if quality:
        cross = m.solve(m.cross, fixed)[0]
        fixed.append((m.cross, cross, cross))
        best = m.solve(m.cost, fixed)[0]
        result.update(cross=cross, cost_us=best)
        extremes("best", fixed + [(m.cost, best, best)])
        extremes("near", fixed + [(m.cost, best, best*11//10)])
    return result, audit


def counts(pairs):
    return [len(pairs), sum(x.repeat for x, _ in pairs), sum(y.repeat for _, y in pairs),
            len({y.a.row for _, y in pairs})]


def by_date(t, events, days):
    result, witnesses = {}, {}
    for day in sorted(days):
        part = [e for e in events if e.a.day == day]
        edges = candidate_edges(part)
        print(day, len(part), "transitions,", len(edges), "admissible edges", flush=True)
        stats, audit = optimize(edges)
        rec, local = optimize([e for e in edges if not e.cross], quality=False)
        stats["same_rec"] = rec
        stats["greedy"] = counts(t.match(part, disjoint=True))
        result[day] = stats
        witnesses[day] = dict(audit, same_rec=local.get("free"))
        print(json.dumps(stats), flush=True)
    return result, witnesses


def summary(data, key):
    rows = {d: (s["same_rec"] if key == "same_rec" else s) for d, s in data.items()}
    rows = {d: v for d, v in rows.items() if v["pairs"]}
    if not rows:
        return None
    metric = "free" if key == "same_rec" else key
    n = sum(v["pairs"] for v in rows.values())
    rates = {day: [100*k/v["pairs"] for k in v[metric]] for day, v in rows.items()}
    informative = sum(x != [0, 0] for x in rates.values())
    upper = [Fraction(v[metric][1], v["pairs"]) for v in rows.values()]
    return dict(pairs=n, days=len(rows), informative=informative,
                positive_days=sum(x[1] > 0 for x in rates.values()),
                min_flip_tail=min_flip_tail(upper),
                pooled_pp=[100*sum(v[metric][j] for v in rows.values())/n for j in (0, 1)],
                equal_day_pp=[mean(z) for z in zip(*rates.values())],
                leave_out_pp={d: [mean(z) for z in zip(*(v for day, v in rates.items()
                              if day != d))] for d in rates} if len(rates) > 1 else {})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("s01", type=Path)
    parser.add_argument("s19a", type=Path)
    parser.add_argument("--out", type=Path, required=True, help="New directory for outputs")
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    t = original()
    days = set(t.DAYS.values())
    events, selection = screen(t, t.read(args.s01))
    require(counts(t.match(events)) == [172, 151, 146, 96], "T-225 replay changed")
    require(counts(t.match(events, disjoint=True)) == [93, 79, 76, 93], "Greedy mismatch")
    stats, witness = by_date(t, events, days)
    aggregate = {k: summary(stats, k) for k in ("free", "best", "near", "same_rec")}
    broad = capacity(events, days)
    print("S01", json.dumps(aggregate, indent=2))
    print("S01 broad capacity", broad)
    other, screening = screen(t, transfer(t, args.s19a))
    print("S19A sw103a", screening)
    matches = t.match(other)
    groups = sorted({x.a.rec for x, _ in matches})
    recs = sorted({z.a.rec for pair in matches for z in pair})
    check = dict(primary=counts(matches), unique=counts(t.match(other, unique=True)),
                 same=counts(t.match(other, same_rec=True)), excerpts=len(groups),
                 all_excerpts=len(recs), five_click=sum(x.a.n == 5 for x, _ in matches),
                 drop_rec={g: counts(t.match([e for e in other if e.a.rec != g]))
                           for g in recs})
    check["eligible"] = [[sum(bool(e.speakers) == b for e in other),
                          sum(e.repeat for e in other if bool(e.speakers) == b)] for b in (True, False)]
    check["capacity"] = capacity(other, [TRANSFER])
    print("Transfer", check)
    extra, more = by_date(t, other, [TRANSFER])
    t.audit(args.out/"transfer_pairs.csv", matches)
    report = dict(s01_selection=selection, s01=stats, aggregate=aggregate, capacity=broad,
                  s19a_selection=screening, transfer=check, s19a=extra)
    for name, result in (("summary", report), ("witnesses", {**witness, **more})):
        (args.out/(name+".json")).write_text(json.dumps(result, indent=2)+"\n", encoding="utf-8")


if __name__ == "__main__":
    main()

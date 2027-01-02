"""Independent S19A overlap reconstruction and optimization. No project code is imported."""
import csv
import hashlib
import sys
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path
from typing import NamedTuple, Optional

import numpy as np
from scipy.optimize import linprog

INPUT = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"


class Call(NamedTuple):
    row: int
    day: str
    label: str
    times: tuple


class Opportunity(NamedTuple):
    other: Call
    wearer: Call
    reply: Optional[Call]
    gap: Decimal


def observations(path):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != INPUT:
        raise ValueError("Wrong S19A release")
    recordings = defaultdict(lambda: [[], []])
    excluded = Counter(unknown=0, echo=0)
    with open(path, encoding="utf-8-sig", newline="") as source:
        for index, row in enumerate(csv.DictReader(source), 2):
            role = row["Focal"].strip()
            if role not in ("0", "1", "0.0", "1.0"):
                excluded["unassigned"] += 1
                continue
            day, month, year = row["Date"].split("-")
            month = {"מרץ": "03", "מאי": "05"}.get(month, month)
            iso = f"{year}-{int(month):02d}-{int(day):02d}"
            ts = [Decimal(row["TsTo"])]
            for j in range(1, min(41, int(row["nClicks"]))):
                ts.append(ts[-1] + Decimal(row["ICI" + str(j)]))
            item = Call(index, iso, row["guy_coda_type"].strip(), tuple(ts))
            excluded["focal_" + role] += 1
            recordings[row["REC"]][int(float(role))].append(item)
    out = []
    for others, own in recordings.values():
        own.sort(key=lambda c: c.times[0])
        for call in others:
            a, b = call.times[0], call.times[-1]
            overlaps = [w for w in own if w.times[0] < b and w.times[-1] > a]
            if not overlaps:
                excluded["no_overlap"] += 1
                continue
            if any(echo(call.times, w.times) for w in overlaps):
                excluded["echo"] += 1
                continue
            wearer = max(overlaps, key=lambda c: c.times[0])
            if not wearer.label or not call.label:
                excluded["unknown"] += 1
                continue
            if wearer.label == call.label:
                excluded["same_type"] += 1
                continue
            cutoff = max(b, wearer.times[-1])
            reply = next((w for w in own if cutoff < w.times[0] <= b + 10), None)
            if reply and not reply.label:
                excluded["unknown"] += 1
                continue
            separation = min(abs(x - y) for w in own for x in w.times for y in call.times)
            out.append(Opportunity(call, wearer, reply, separation))
    return out, excluded


def echo(t, u):
    delta = t[0] - u[0]
    return (len(t) == len(u) and abs(delta) < Decimal(".1")
            and all(abs(x - y - delta) <= Decimal(".002") for x, y in zip(t, u)))


def disputed(path):
    with open(path, encoding="utf-8-sig", newline="") as stream:
        rows = {i: r for i, r in enumerate(csv.DictReader(stream), 2)}
    links = Path("tools/coda-pairs.csv")
    expected = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
    if hashlib.sha256(links.read_bytes()).hexdigest() != expected:
        raise ValueError("Unexpected link table")
    both = set()
    with links.open(newline="") as stream:
        for pair in csv.DictReader(stream):
            if pair["table"] == "S19A":
                lines = int(pair["line"]), int(pair["other_line"])
                if all(rows[i]["Focal"] in {"1", "1.0"} for i in lines):
                    both.update(lines)
    return both


def margins(items, width=".020"):
    counts = defaultdict(lambda: np.zeros((2, 3), int))
    for o, w, r, delta in items:
        state = 0 if r is None else 1 + int(r.label == o.label)
        counts[o.day][int(delta <= Decimal(width)), state] += 1
    return counts


def summarize(items, title):
    print(title, len(items), "rows. Clean N Oth M then collision N Oth M")
    table = margins(items)
    for date, nums in sorted(table.items()):
        print(date, *nums.ravel())
    print("pooled", *sum(table.values()).ravel())
    print("supported", *sum(matrix for matrix in table.values() if matrix.sum(1).min()).ravel())
    return table


def panels(path):
    data, excluded = observations(path)
    print("Exclusions and input rows", sorted(excluded.items()))
    uncertain = disputed(path)
    print("Disputed lines", len(uncertain))
    criteria = Counter((o.gap < Decimal(".001"), o.wearer.row in uncertain,
                        bool(o.reply and o.reply.row in uncertain)) for o in data)
    print("Under 1 ms, disputed W, disputed next", sorted(criteria.items()))
    kept = [o for o in data if o.gap >= Decimal(".001") and o.wearer.row not in uncertain
            and (not o.reply or o.reply.row not in uncertain)]
    return summarize(data, "primary"), summarize(kept, "screen")


def check(rows):
    """Keep each cell as an unknown. No intersection formulas or shared solvers."""
    data = np.array([m for m in rows if m.sum(1).min() > 0])
    if not len(data):
        return "no support"
    k = len(data)
    # Each of the 9 entries belongs to one row and one column.
    incidence = np.vstack([np.repeat(np.eye(3), 3, axis=1), np.tile(np.eye(3), 3)])
    eq = np.kron(np.eye(k), incidence)
    rhs = (data / data.sum(2, keepdims=True) / k).ravel()
    turn = np.tile([0, 1, 1, 1, 0, 0, 1, 0, 0], k)
    listed = np.tile([0, 0, 0, 0, 1, 1, 0, 1, 1], k)
    net = np.tile([0, 0, 0, 0, 0, 1, 0, -1, 0], k)

    def lp(cost, matrix, target):
        fit = linprog(cost, A_eq=matrix, b_eq=target, method="highs")
        if fit.status == 2:
            return None
        if not fit.success or np.max(np.abs(matrix @ fit.x - target)) > 1e-8:
            raise ArithmeticError(fit.message)
        return fit.fun

    lo = lp(turn, eq, rhs)
    hi = -lp(-turn, eq, rhs)
    shared = -lp(-listed, eq, rhs)
    if shared < 1e-10:
        return "no positive common listing"
    can_vanish = lp(listed, eq, rhs) < 1e-10
    # For fixed marginals, minimizing turnover maximizes the sum of common
    # listings. Thus a zero-net solution at minimum cost attains the largest
    # feasible denominator among zero-net solutions.
    zero = lp(turn, np.vstack([eq, net]), np.r_[rhs, 0])
    # Charnes-Cooper: multiply all cells by t = 1 / common listings.
    # One extra variable t and one normalization row. No grid search in t.
    summary = []
    for fixed in [True, False]:
        matrix = np.vstack([np.column_stack([eq, -rhs]), np.r_[listed, 0]])
        target = np.r_[np.zeros(len(rhs)), 1]
        if fixed:
            matrix = np.vstack([matrix, np.r_[turn, -lo]])
            target = np.r_[target, 0]
        for sign in [1, -1]:
            summary.append(sign * lp(np.r_[sign * net, 0], matrix, target))
    if zero is None or summary[-2] > 1e-10 or summary[-1] < -1e-10:
        zero_text = "impossible"
    else:
        zero_text = f"{zero:.10f} {max(0.0, zero - lo):+.10f}"
    nums = " ".join(f"{x + 0.:+.10f}" for x in [lo, hi, *summary])
    return f"{k} {nums} {zero_text} undefinedPossible={can_vanish}"


if __name__ == "__main__":
    primary, screen = panels(sys.argv[1])
    print("groups Bmin Bmax Dmin@min Dmax@min Dmin Dmax Bzero excess")
    for name, panel in [("primary", primary), ("screen", screen)]:
        print(name, "all dates", check(panel.values()))
        print(name, "pooled", check([sum(panel.values())]))
        # Additional checks after seeing the primary result.
        common = [m for m in panel.values() if m.sum(1).min() > 0]
        averaged = np.mean([m / m.sum(1, keepdims=True) for m in common], axis=0)
        print(name, "post hoc pooled supported", check([sum(common)]))
        print(name, "post hoc mean margins", check([averaged]))
        if name == "primary":
            for omit in sorted(panel):
                print("drop", omit, check([m for d, m in panel.items() if d != omit]))
    print("equal response", check([np.array([[5, 3, 2], [5, 2, 3]])]))
    print("full response", check([np.array([[0, 3, 2], [0, 2, 3]])]))
    print("zero common", check([np.array([[5, 0, 0], [2, 1, 2]])]))
    print("no support", check([np.array([[1, 0, 0], [0, 0, 0]])]))
    print("zero numerator only at zero denominator",
          check([np.array([[1, 1, 0], [1, 0, 1]])]))

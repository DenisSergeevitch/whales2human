"""Independent audit of the tempo-merge roster, extrema and scores.

python3 -I experiments/tempo-merge/check.py R.csv C.csv PRIVATE_DIR
Run from repository root. PRIVATE_DIR contains cells.csv and events.csv
from the primary analysis. Omit it for an independent first calculation.
"""
import argparse
import csv
import hashlib
import math
from array import array
from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation, localcontext
from itertools import combinations, groupby, pairwise, product
from pathlib import Path
from typing import NamedTuple


R_SHA = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
C_SHA = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
P_SHA = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
TAGS = {
    2014: "106a 114b 119a",
    2015: "061b 078a 085a 090a 091a 097a 100a",
    2016: "103a 115b 133a 134a",
}
SCALE = 10**28


def require(condition, message):
    if not condition:
        raise ValueError(message)


def table(path, digest):
    require(hashlib.sha256(path.read_bytes()).hexdigest() == digest, path)
    with path.open(encoding="utf-8-sig", newline="") as handle:
        for line, row in enumerate(csv.DictReader(handle), 2):
            yield line, {k: v.strip() for k, v in row.items()}


def number(s):
    try:
        value = Decimal(s)
    except InvalidOperation:
        return None
    return value if value.is_finite() else None


def by_key(rows):
    indexed = defaultdict(list)
    for i, row in rows:
        raw = row["Date"].replace("/", "-")
        d, m, y = raw.split("-")
        m = {"מרץ": "3", "אפר": "4", "מאי": "5"}.get(m, m)
        day = date(int(y), int(m), int(d))
        key = number(row["codaNUM2018"])
        if key and key > 0 and int(key) == key:
            indexed[day, int(key)].append((i, row))
    return {key: group[0] for key, group in indexed.items() if len(group) == 1}


class Call(NamedTuple):
    time: Decimal
    key: int
    rline: int
    cline: int
    role: int
    x: int


def valid(s):
    return s.upper() not in {"", "NA", "#N/A", "NAN", "NONE"}


def centered(calls):
    total = sum(c.x for c in calls)
    return [len(calls) * c.x - total for c in calls]


def panel(r, c, pairs):
    selected = {
        date(year, 1, 1) + timedelta(days=int(tag[:3]) - 1): "sw" + tag
        for year, tags in TAGS.items() for tag in tags.split()
    }
    blocked, links = defaultdict(set), defaultdict(list)
    for _, row in table(pairs, P_SHA):
        name = row["table"]
        if name not in {"S19A", "DominicaCodas"}:
            continue
        linked = (int(row["line"]), int(row["other_line"]))
        links[name].append(linked)
        if int(row["part"]):
            blocked[name].update(linked)
        if row["click_twice"]:
            blocked[name].add(int(row["click_twice"]))

    # Count keys in the complete tables before applying the tag roster.
    a, b = by_key(table(r, R_SHA)), by_key(table(c, C_SHA))
    groups = defaultdict(list)
    for day, key in a.keys() & b.keys():
        i, left = a[day, key]
        j, right = b[day, key]
        if left["Tag"] != selected.get(day):
            continue
        if i in blocked["S19A"] or j in blocked["DominicaCodas"]:
            continue
        ts, role = number(left["TsTo"]), number(left["Focal"])
        unit, typ = right["Unit"], right["CodaType"]
        if ts is None or role not in (0, 1) or not valid(unit) or not valid(typ):
            continue
        n = number(right["nClicks"])
        if n not in range(3, 11) or n != number(left["nClicks"]):
            continue
        intervals = [(number(left[f"ICI{k}"]), number(right[f"ICI{k}"]))
                     for k in range(1, int(n))]
        if any(not u or not v or min(u, v) <= 0 or abs(u - v) > Decimal("0.00101")
               for u, v in intervals):
            continue
        with localcontext() as ctx:
            ctx.prec = 45
            dur = sum(v for _, v in intervals)
            x = round(dur.ln() * SCALE)
        groups[day, unit, typ, int(n)].append(Call(ts, key, i, j, int(role), x))

    all_calls = [z for rows in groups.values() for z in rows]
    for name, used in (("S19A", {z.rline for z in all_calls}),
                       ("DominicaCodas", {z.cline for z in all_calls})):
        require(not any(i in used and j in used for i, j in links[name]), name)

    chosen = {}
    for cell in sorted(groups, key=lambda k: (-len(groups[k]), k)):
        rows = sorted(groups[cell])
        n = len(rows)
        if n < 10 or len({z.role for z in rows}) < 2:
            continue
        if n != len({z.time for z in rows}) or n != len({z.key for z in rows}):
            continue
        if sum(v*v for v in centered(rows)) * 10**18 <= (n*SCALE)**2:
            continue
        chosen.setdefault(cell[0], (cell, rows))
    return [chosen[d] for d in sorted(chosen)]


def switches(word):
    return sum(a != b for a, b in pairwise(word))


def edges(z, path):
    return sum(z[i] * z[j] for i, j in pairwise(path))


def jumps(z, path):
    return sum((z[i] - z[j])**2 for i, j in pairwise(path))


def extrema(word, z):
    """Optimize squared jumps for whole runs rather than one call at a time.

    Start from all adjacencies internal to each role's ordered queue.
    Each run after the first adds one bridge and (except run 2) removes
    one old adjacency. The cost change depends only on the counts at
    its start. Varying its endpoint needs only prefix extrema.
    """
    runs = 1 + switches(word)
    if runs == 1:
        return (tuple(range(len(word))),) * 2

    queues = [[i for i, r in enumerate(word) if r == role]
              for role in (word[0], 1-word[0])]
    a, b = queues
    extra = (len(a)-(runs+1)//2, len(b)-runs//2)
    # A run must use at least one element. Track how many beyond those
    # have already been used, first for the latest role, then the other.
    bridges = [(z[i] - z[b[0]])**2 for i in a[:extra[0]+1]]
    lo = hi = [bridges] * (extra[1]+1)
    history = []
    for run in range(2, runs):
        role = run % 2
        prior, current = queues[1-role], queues[role]
        cut = run // 2
        starts = current[cut:cut+extra[role]+1]
        fees = [(z[i]-z[j])**2 for i, j in zip(starts, current[cut-1:])]
        new_lo, new_hi = [], []
        back = []
        for p in range(extra[1-role]+1):
            last = z[prior[(run-1)//2+p]]
            below, above = [], []
            prev_min, prev_max = array("I"), array("I")
            for q, i in enumerate(starts):
                change = (last-z[i])**2 - fees[q]
                lower, upper = lo[p][q] + change, hi[p][q] + change
                if q == 0 or lower < minimum:
                    minimum, left = lower, q
                if q == 0 or upper > maximum:
                    maximum, right = upper, q
                below.append(minimum)
                above.append(maximum)
                prev_min.append(left)
                prev_max.append(right)
            new_lo.append(below)
            new_hi.append(above)
            back.append((prev_min, prev_max))
        history.append(back)
        lo, hi = list(zip(*new_lo)), list(zip(*new_hi))

    def witness(which, delta):
        # Follow optimal cuts backwards, then splice whole runs.
        used = [extra[(runs-1) % 2], extra[runs % 2]]
        for layer in reversed(history):
            used.append(layer[used[-1]][which][used[-2]])
        pos, path = [0, 0], []
        for r, count in enumerate(reversed(used)):
            role = r % 2
            end = r//2 + 1 + count
            path.extend(queues[role][pos[role]:end])
            pos[role] = end
        require([i for i in path if word[i] == word[0]] == a and
                [i for i in path if word[i] != word[0]] == b and
                path[0] == 0 and path[-1] == len(word)-1 and
                switches([word[i] for i in path]) == runs-1, "infeasible witness")
        cost = jumps(z, a) + jumps(z, b) + delta
        require(cost == jumps(z, path), "wrong jump cost")
        require(2 * edges(z, path) == 2 * sum(v*v for v in z)
                - z[0]**2 - z[-1]**2 - cost, "wrong product score")
        return tuple(path)

    # Maximum jump energy means minimum adjacent-product sum.
    return witness(1, hi[-1][-1]), witness(0, lo[-1][-1])


def examples():
    checked = 0
    for n in range(2, 11):
        x = [(i*i + 7*i + 3) % 17 for i in range(n)]
        z = [n*v - sum(x) for v in x]
        for w in product([0, 1], repeat=n):
            if not switches(w):
                continue
            zeros = [i for i in range(n) if w[i] == 0]
            ones = [i for i in range(n) if w[i] == 1]
            scores = []
            for selected in combinations(range(n), len(ones)):
                a, b = iter(zeros), iter(ones)
                path = [next(b) if i in selected else next(a) for i in range(n)]
                if (path[0] == 0 and path[-1] == n-1
                        and switches([w[i] for i in path]) == switches(w)):
                    scores.append(edges(z, path))
            got = [edges(z, path) for path in extrema(w, z)]
            require(got == [min(scores), max(scores)], w)
            checked += 1
    require(checked == 2026, "synthetic word count")
    return checked


EVENT = "date,key,rline,cline,role,bin".split(",")
CELL = "date,unit,type,clicks,n,switches,bins,timed,key,low,high,bin_low,bin_high".split(",")


def replay(groups):
    cells, events = [], []
    for (day, unit, typ, clicks), calls in groups:
        n = len(calls)
        z = centered(calls)
        q = sum(v*v for v in z)
        ref = list(range(n))
        key = sorted(ref, key=lambda i: calls[i].key)
        word = [item.role for item in calls]
        bins = [int((item.time-calls[0].time)//10) for item in calls]
        for item, k in zip(calls, bins):
            events.append((day.isoformat(), item.key, item.rline, item.cline, item.role, k))
        lower, upper = extrema(word, z)
        local_low, local_high = [], []
        for k, indices in groupby(ref, key=bins.__getitem__):
            idx = list(indices)
            low, high = extrema([word[i] for i in idx], [z[i] for i in idx])
            local_low.extend(idx[i] for i in low)
            local_high.extend(idx[i] for i in high)
        counts = [edges(z, path) for path in
                  (ref, key, lower, upper, local_low, local_high)]
        require(counts[2] <= counts[4] <= counts[0] <= counts[5] <= counts[3], day)
        scores = [(q + n * value) / (n * q) for value in counts]
        cells.append((day.isoformat(), unit, typ, clicks, n, switches(word),
                      len(set(bins)), *scores))
    return cells, events


def summary(cells):
    clustered = defaultdict(list)
    for row in cells:
        day = "2015-03-31" if row[0] == "2015-04-01" else row[0]
        clustered[day].append(row[7:])
    unit_rows = {day: [math.fsum(xs)/len(xs) for xs in zip(*rows)]
                 for day, rows in clustered.items()}
    print(len(unit_rows), "units. Means in order:", *CELL[7:])
    ok = True
    for omit in [None, *sorted(clustered)]:
        rows = [v for k, v in unit_rows.items() if k != omit]
        means = [math.fsum(xs)/len(xs) for xs in zip(*rows)]
        print(omit or "all dates ", *[f"{x:.10f}" for x in means])
        ok &= means[2] < -1e-9 and means[3] > 1e-9
    print("Prediction:", "inconclusive" if len(clustered) < 8 else "passes" if ok else "fails")
    print("Cells spanning zero, unrestricted and binned:",
          *[sum(row[i] < 0 < row[i+1] for row in cells) for i in (9, 11)])


def compare(path, header, calculated, floats=0):
    with path.open(encoding="utf-8-sig", newline="") as handle:
        rows = csv.DictReader(handle)
        require(rows.fieldnames == header, ("header", path))
        observed = sorted(rows, key=lambda row: row["date"])
    require(len(observed) == len(calculated), ("count", path))
    worst = 0.0
    for i, (left, right) in enumerate(zip(observed, calculated), 2):
        for j, name in enumerate(header):
            if j < len(header)-floats:
                same = left[name] == str(right[j])
            else:
                error = abs(float(left[name])-right[j])
                same = error <= 1e-8
                worst = max(worst, error)
            require(same, ("mismatch", path, i, name))
    print(path.name, len(observed), "complete rows agree. Largest score error", worst)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("R", type=Path)
    cli.add_argument("C", type=Path)
    cli.add_argument("private", nargs="?", type=Path)
    cli.add_argument("--pairs", type=Path, default=Path("tools/coda-pairs.csv"))
    args = cli.parse_args()
    print("Verified exhaustive endpoints on", examples(), "binary words")
    cells, events = replay(panel(args.R, args.C, args.pairs))
    print(len(cells), "cells", len(events), "calls")
    for row in cells:
        print(*row)
    summary(cells)
    if args.private is not None:
        compare(args.private / "events.csv", EVENT, events)
        compare(args.private / "cells.csv", CELL, cells, 6)


if __name__ == "__main__":
    main()

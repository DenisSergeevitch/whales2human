"""Audit the T-3605 type gain under whole-conversation role mappings."""
import sys
from collections import Counter, defaultdict
from csv import DictReader
from hashlib import sha256
from itertools import pairwise, product
from math import fsum, isfinite, log2
from pathlib import Path
from statistics import mean
from typing import NamedTuple

DAY = "2015-03-02"
REC = "sw061b00"


class Call(NamedTuple):
    line: int
    day: str
    tag: str
    rec: str
    bout: int
    role: int
    start: float
    end: float
    label: str


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        return list(DictReader(f))


def panel(path):
    if sha256(path.read_bytes()).hexdigest() != (
        "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    ):
        raise ValueError("Unexpected S19A version")
    dates = {"sw" + v[5:]: r["date"] for r in read("tools/encounters.csv")
             for v in r["views"].split() if v.startswith("S19A:")}
    omitted = {dates[p[k]] for p in read("tools/coda-pairs.csv")
               if p["table"] == "S19A" for k in ("tag", "other_tag")}
    assert omitted == {"2014-04-29", "2015-03-19", "2015-03-31", "2015-04-01", "2016-05-12"}
    groups = defaultdict(list)
    raw = read(path)
    for i, r in enumerate(raw, 2):
        tag, rec = r["Tag"], r["REC"]
        t, d = float(r["TsTo"]), float(r["Duration"])
        role, label = int(r["Whale"]), r["decision_tree_coda_type"].strip()
        assert tag and rec and role > 0 and isfinite(t+d) and d >= 0
        assert label and label.lower() != "nan"
        if dates[tag] not in omitted:
            groups[tag, rec].append(Call(i, dates[tag], tag, rec, int(r["Bout"]),
                                         role, t, t+d, label))
    print("raw, retained, recordings", len(raw), sum(map(len, groups.values())), len(groups))
    assert {rec for (_, rec), rows in groups.items() if len({r.bout for r in rows}) > 1} == {REC}
    return groups


def advance(rows, state=(), flip=False):
    """Sweep onsets. State keys are assigned slots, values are original calls."""
    def slot(r):
        return 5-r.role if flip and r.role in (2, 3) else r.role

    past = dict(state)
    pending = sorted(rows, key=lambda x: (x.end, x.start, x.line), reverse=True)

    def complete():
        x = pending.pop()
        s = slot(x)
        past[s] = past.get(s, ())[-9:] + (x,)

    windows = {}
    for y in sorted(rows, key=lambda r: r.start):
        while pending and pending[-1].end < y.start:
            complete()
        own = past.get(slot(y))
        rivals = [s for s in past if s != slot(y) and len(past[s]) == 10]
        if own and rivals:
            a = max(rivals, key=lambda s: (past[s][-1].end, -s))
            windows[y] = own, past[a]
    while pending:
        complete()
    return tuple(sorted(past.items())), windows


def gain(y, own, partner, train, decoy=None):
    w = 1 if y.start-own[-1].end <= 5 else .25
    extra = w * (2 + (y.start-partner[-1].end <= 2))
    hits = sum(x.label == y.label for x in own)
    prior = (train[y.label]+1) / (train.total()+25)
    p = (4*prior + hits + extra*(own[-1].label == y.label)) / (4+len(own)+extra)
    matches = sum(x.label == y.label for x in (decoy or partner))
    return log2(.9 + .01*matches/p)


def choices(rows):
    return (False, True) if any(x.role in (2, 3) for x in rows) else (False,)


def solve(blocks, train, role_one=False):
    # For equal histories keep two paths, one attaining each extreme.
    paths = {(): [(0., ()), (0., ())]}
    independent = {}
    peak = 1
    for block in blocks:
        edges = []
        common = {y for y in block if not role_one or y.role == 1}
        for state, limits in paths.items():
            for flip in choices(block):
                dest, windows = advance(block, state, flip)
                common.intersection_update(windows)
                edges.append((dest, limits, flip, windows))
        paths = {}
        for dest, limits, flip, windows in edges:
            scores = []
            for y in common:
                value = gain(y, *windows[y], train)
                lo, hi = independent.get(y, (value, value))
                independent[y] = min(lo, value), max(hi, value)
                scores.append(value)
            step = fsum(scores)
            add = (block[0].bout,) if flip else ()
            options = [(v+step, chain+add) for v, chain in limits]
            if dest not in paths:
                paths[dest] = options
            else:
                paths[dest][0] = min(paths[dest][0], options[0])
                paths[dest][1] = max(paths[dest][1], options[1])
        peak = max(peak, len(paths))
    return independent, (min(v[0] for v in paths.values()), max(v[1] for v in paths.values())), peak


def direct(rows, swaps, train, targets):
    """Rebuild each case in reverse completion order, with no rolling state."""
    slots = {r: (5-r.role if r.bout in swaps and r.role in (2, 3) else r.role)
             for r in rows}
    newest = sorted(rows, key=lambda x: (x.end, x.start, x.line), reverse=True)
    scores = {}
    for y in targets:
        history = defaultdict(list)
        for x in newest:
            if x.end < y.start and len(history[slots[x]]) < 10:
                history[slots[x]].append(x)
        own = history.pop(slots[y], [])
        eligible = [s for s, h in history.items() if len(h) == 10]
        if not own or not eligible:
            continue
        a = history[min(eligible, key=lambda s: (-history[s][0].end, s))]
        mass = Counter({y.label: 4*(1+train[y.label])/(25+sum(train.values()))})
        mass.update(x.label for x in own)
        bonus = (3 if a[0].end >= y.start-2 else 2) / (4 if own[0].end < y.start-5 else 1)
        mass[own[0].label] += bonus
        p = mass[y.label]/(4+len(own)+bonus)
        q = .9*p + .1*mean(x.label == y.label for x in a)
        scores[y] = log2(q)-log2(p)
    return scores


def check_prefix(blocks, train):
    first = blocks[:8]
    rows = [x for block in first for x in block]
    by_path = []
    for bits in product(*(choices(b) for b in first)):
        swaps = {b[0].bout for b, bit in zip(first, bits) if bit}
        by_path.append(direct(rows, swaps, train, rows))
    common = set.intersection(*(set(s) for s in by_path))
    totals = [fsum(s[y] for y in common) for s in by_path]
    per_row, bounds, _ = solve(first, train)
    assert common == per_row.keys()
    for i, select in enumerate((min, max)):
        assert abs(select(totals)-bounds[i][0]) < 1e-9
        for y in common:
            assert abs(select(s[y] for s in by_path)-per_row[y][i]) < 1e-9
    print("exhaustive prefix maps, starts", len(by_path), len(common))


def check_suffix(blocks, train, per_row, bounds):
    """Second optimizer. Keep orientation bits, never the history state.

    Forget a bit once ten later completions are guaranteed in BOTH
    slots, using only the smaller slot count of each later conversation.
    """
    prefixes = {(): (0., 0.)}
    previous, seen, ids = [], set(), []
    minima = {}
    for block in blocks:
        counts = Counter(x.role for x in block)
        variable = bool(counts[2] or counts[3])
        options = {}
        for bits, limits in prefixes.items():
            for new in ((0, 1) if variable else (0,)):
                swaps = {n for n, bit in zip(ids, bits, strict=True) if bit}
                if new:
                    swaps.add(block[0].bout)
                key = (bits + (new,)) if variable else bits
                values = direct(previous + block, swaps, train, block)
                options[key] = limits, values
        common = set.intersection(*(set(v) for _, v in options.values()))
        seen.update(common)
        previous.extend(block)
        if variable:
            ids.append(block[0].bout)
            minima[ids[-1]] = min(counts[2], counts[3])
        while sum(minima[i] for i in ids[1:]) >= 10:
            ids.pop(0)
        prefixes = {}
        for key, (limits, values) in options.items():
            delta = fsum(values[y] for y in common)
            tail = key[len(key)-len(ids):]
            a, b = prefixes.get(tail, (float("inf"), -float("inf")))
            prefixes[tail] = min(a, limits[0]+delta), max(b, limits[1]+delta)
    assert seen == per_row.keys()
    assert abs(min(a for a, _ in prefixes.values()) - bounds[0][0]) < 1e-9
    assert abs(max(b for _, b in prefixes.values()) - bounds[1][0]) < 1e-9
    print("suffix verification: common starts", len(seen))


def span(pair):
    return pair[1][-1].end - min(x.start for x in pair[1])


def show(name, n, *values):
    print(name, n, *(f"{v:+.8f}" for v in values))


def main(path):
    groups = panel(path)
    rows = groups["sw061b", REC]
    bouts = defaultdict(list)
    for r in rows:
        bouts[r.bout].append(r)
    blocks = sorted(bouts.values(), key=lambda b: min(x.start for x in b))
    for a, b in pairwise(blocks):
        assert max(x.end for x in a) < min(x.start for x in b)
    print("rows, bouts, variable", len(rows), len(blocks), sum(len(choices(b))-1 for b in blocks))
    original = {y: h for scene in groups.values() for y, h in advance(scene)[1].items()}
    assert len(original) == 1284
    days = sorted({y.day for y in original})
    trains = {d: Counter(y.label for y in original if y.day != d) for d in days}
    train = trains[DAY]
    printed = {y: gain(y, *h, trains[y.day]) for y, h in original.items()}
    spans = {y: span(h) for y, h in original.items()}
    controls = {}
    for y, h in original.items():
        donors = (r for r in original if r.day != y.day and r.tag != y.tag)
        donor = min(donors, key=lambda r: (abs(spans[r]-spans[y]), r.line))
        controls[y] = gain(y, *h, trains[y.day], original[donor][1])
    print("date, eligible, printed, decoy")
    for d in days:
        keys = [y for y in original if y.day == d]
        show(d, len(keys), mean(printed[y] for y in keys), mean(controls[y] for y in keys))
    show("parent equal", len(original), mean(mean(printed[y] for y in original if y.day == d)
                                              for d in days))
    check_prefix(blocks, train)
    fixed = {y for y in original if y.day == DAY and y.rec != REC}
    reset = {y: gain(y, *h, train) for b in blocks for y, h in advance(b)[1].items()}
    assert reset.keys() <= original.keys()
    reset.update({y: printed[y] for y in fixed})
    show("restart: printed, restart", len(reset), mean(printed[y] for y in reset), mean(reset.values()))
    for role_one in (True, False):
        per_row, bounds, peak = solve(blocks, train, role_one)
        if not role_one:
            check_suffix(blocks, train, per_row, bounds)
        unchanged = {y for y in fixed if not role_one or y.role == 1}
        kept = unchanged | per_row.keys()
        const = fsum(printed[y] for y in unchanged)
        for value, swaps in bounds:
            check = direct(rows, swaps, train, per_row)
            assert check.keys() == per_row.keys() and abs(fsum(check.values())-value) < 1e-9
            print("replayed swaps", *swaps)
        initial = {y for y in original if y.day == DAY and (not role_one or y.role == 1)}
        print("role 1 only", role_one, "peak states", peak, "fixed", len(unchanged))
        print("lost lines", *sorted(y.line for y in initial-kept))
        print("different scores, sign flips", sum(hi-lo > 1e-12 for lo,hi in per_row.values()),
              sum(lo < 0 < hi for lo,hi in per_row.values()))
        print("printed, decoy, coherent low/high, separate low/high")
        limits = [(const+v)/len(kept) for v, _ in bounds]
        separate = [(const+fsum(v[i] for v in per_row.values()))/len(kept) for i in range(2)]
        assert separate[0]-1e-10 <= limits[0] <= limits[1] <= separate[1]+1e-10
        show(DAY, len(kept), mean(printed[y] for y in kept), mean(controls[y] for y in kept),
             *limits, *separate)
        # Supplementary diagnostic: keep only starts in the affected recording.
        show("sw061b00 only", len(per_row), mean(printed[y] for y in per_row),
             *(v/len(per_row) for v, _ in bounds))
        y = max(per_row, key=lambda y: (per_row[y][1]-per_row[y][0], -y.line))
        show("widest: line, printed, low, high", y.line, printed[y], *per_row[y])
    # A future perturbation and a collision at every target.
    for y in per_row:
        revised = [x if x.start < y.start else x._replace(label="changed", role=1)
                   for x in rows if x != y]
        revised += [y, y._replace(line=-1, start=y.start-1, end=y.start)]
        assert advance(revised)[1][y] == original[y]
    print("cutoff checks", len(per_row))
    common = kept | {y for y in original if y.day != DAY}
    averages = {}
    for d in days:
        keys = [y for y in common if y.day == d]
        base = mean(printed[y] for y in keys)
        averages[d] = (base, mean(controls[y] for y in keys), *(limits if d == DAY else [base]*2))
    show("equal", len(common), *map(mean, zip(*averages.values())))
    external = fsum(printed[y] for y in common if y.day != DAY)
    show("pooled", len(common), mean(printed[y] for y in common), mean(controls[y] for y in common),
         *((external+v*len(kept))/len(common) for v in limits))
    for d in days:
        show("omit "+d, len(days)-1, *map(mean, zip(*(a for k, a in averages.items() if k != d))))


if __name__ == "__main__":
    main(Path(sys.argv[1]))

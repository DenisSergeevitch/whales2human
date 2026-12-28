"""Reallocate conditional mass on T-929's risk sets. See plan.md."""

import math
import sys
from bisect import bisect_right
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import catch_up as cu
import own_cycle as oc
import own_cycle_2018 as may


def bounds(pairs, budget, boost=False):
    """Minimum, common-factor and maximum spill into the opposite band."""
    moves = []
    for p, q in pairs:
        source, other = (q, p) if boost else (p, q)
        if 0 < source < 1:
            room = 1 - source if boost else source
            moves.append((other / (1 - source), room, p, q))
    if budget <= 0 or budget > math.fsum(move[1] for move in moves):
        return None

    def verify(move, take):
        # Scale the reduced side back to the requested mass. For a late
        # boost this scales all non-late rows, including the early ones.
        slope, room, p, q = move
        scale = (room - take) * (1 - room) / (room * (1 - room + take))
        assert 0 <= scale <= 1 + 1e-12
        rest = max(0, 1 - p - q)
        raw = (p*scale, q, rest*scale) if boost else (p*scale, q, rest)
        a, b, c = (x / sum(raw) for x in raw)
        assert abs(a + b + c - 1) < 1e-12
        loss, gain = p-a, b-q
        direct, spill = (gain, loss) if boost else (loss, gain)
        assert abs(direct - take) < 1e-10 and abs(spill - slope*take) < 1e-10

    def greedy(reverse):
        left = budget
        result = 0.0
        for move in sorted(moves, key=lambda x: x[0], reverse=reverse):
            slope, room, _, _ = move
            take = min(left, room)
            verify(move, take)
            result += slope * take
            left -= take
            if left <= 0:
                break
        assert abs(left) < 1e-9
        return result

    # room is p when reducing early and 1-q when increasing late.
    # In the latter case scale every non-late alternative by the reciprocal.
    lo, hi = 0.0, 1.0
    for _ in range(60):
        factor = (lo + hi) / 2
        moved = [room * (1 - room) * (1 - factor) / (1 - room + room * factor)
                 for _, room, _, _ in moves]
        if math.fsum(moved) > budget:
            lo = factor
        else:
            hi = factor
    assert abs(math.fsum(moved) - budget) < 1e-9
    common = math.fsum(d * move[0] for d, move in zip(moved, moves))
    return greedy(False), common, greedy(True)


def self_test():
    assert bounds([(1, 0), (0, 1)], .1) is None
    assert bounds([(1, 0), (0, 1)], .1, True) is None
    assert bounds([(.5, .5)], 0) is None
    # Two equal early masses. Only one set has a late alternative.
    for boost, pairs in [(False, [(.5, .5), (.5, 0)]),
                         (True, [(.5, .5), (0, .5)])]:
        values = bounds(pairs, .75, boost)
        assert all(abs(a - b) < 1e-12 for a, b in zip(values, (.25, .375, .5)))
    # At a common factor of 1/2, reducing 1/3 and 1/2 gives 1/5 and 1/3.
    result = bounds([(1/3, 1/3), (.5, 0)], 2/15 + 1/6)
    assert abs(result[1] - 1/15) < 1e-12


def provisional(clicks, onsets, own, origin, t):
    """All clocks inclusive through tick t. Input rows stay fixed."""
    u = oc.U
    i = bisect_right(clicks, (t - 60*u, math.inf))
    j = bisect_right(clicks, (t, math.inf))
    latest = {row: time for time, row in clicks[i:j]}
    ends = [x for x in latest.values() if t - x > u//4]
    recent = max(ends, default=origin)
    band = cu.band_of(oc, t - recent) if recent > origin else None
    return tuple(int(k == band) for k in cu.BANDS) + (
        int(any(t - 2*u < x <= origin for x in ends)),
        math.log1p(sum(x <= t - 2*u for x in ends)),
        math.log1p(oc.count_in(own, t - 60*u, t)),
        int(len(ends) < len(latest)),
        int(oc.count_in(onsets, t - u, t) > 0),
    )


def earlier_designs(waits, risks, context, tags):
    streams = {}
    for name, tag in tags.items():
        clicks = sorted((x, row["line"]) for row in context[name]["group"]
                        if row["complete"] and row["focal"] == 0 for x in row["clicks"])
        streams[name] = clicks, tag.onsets, tag.own
    prefix, shifted = [], []
    checked = 0
    for i, rivals, age in risks:
        date, name = waits[i]["date"], waits[i]["tag"]
        clicks, onsets, own = streams[name]
        rows, control = [], []
        for j in rivals:
            e = waits[j]["E"]
            t = e + age - 1
            x = provisional(clicks, onsets, own, e, t)
            lag = 10 * oc.U
            old = provisional(clicks, onsets, own, e-lag, t-lag)
            if j == i:
                cut = (clicks[:bisect_right(clicks, (t, math.inf))],
                       onsets[:bisect_right(onsets, t)], own[:bisect_right(own, t)])
                assert x == provisional(*cut, e, t)
                assert old == provisional(*cut, e-lag, t-lag)
                checked += 1
            rows.append(x)
            control.append(old[:4] + x[4:])
        prefix.append((date, rows, rivals.index(i)))
        shifted.append((date, control, rivals.index(i)))
    print("unchanged return features", checked)
    return oc.compress(prefix), oc.compress(shifted)


def masses(data):
    beta = oc.fit_w(data)
    for date, rows, counts, event in data:
        weights = [n * math.exp(sum(a*b for a, b in zip(beta[4:], x[4:])))
                   for n, x in zip(counts, rows)]
        total = math.fsum(weights)
        p, q = (math.fsum(w for w, x in zip(weights, rows) if x[k]) / total
                for k in (1, 2))
        yield date, p, q, event[1], event[2]


def totals(records):
    p, q, early, late = (math.fsum(col) for col in list(zip(*records))[1:])
    return p - early, late - q


def show(label, records):
    d, late = totals(records)
    pairs = [(p, q) for _, p, q, *_ in records]
    down = bounds(pairs, d)
    up = bounds(pairs, late, True)
    def fmt(values):
        return "undefined" if values is None else " ".join(f"{n:.6f}" for n in values)
    print(label, f"D {d:.6f} L {late:.6f}",
          "C", fmt([late/d] if d > 0 else None),
          "early-only C", fmt([n/d for n in down] if down else None),
          "late-only dip", fmt(up))


def audit(data, waits, risks):
    records = list(masses(data))
    assert len(waits) == 1246 and len(records) == 1193
    for col, expected in zip(list(zip(*records))[1:], (156.461499, 242.760184, 121, 287)):
        assert abs(math.fsum(col) - expected) < 1e-6
    print("risk entries", sum(len(r) for _, r, _ in risks),
          "from censored waits", sum(not waits[j]["event"] for _, r, _ in risks for j in r),
          "distinct censored waits", len({j for _, r, _ in risks for j in r if not waits[j]["event"]}))
    print("mixed sets", sum(p > 0 and q > 0 for _, p, q, *_ in records),
          "ties", len(risks) - len({(waits[i]["tag"], e) for i, _, e in risks}))
    show("primary", records)
    for boost in (False, True):
        slopes = []
        for k, (_, p, q, *_) in enumerate(records):
            source, other = (q, p) if boost else (p, q)
            if 0 < source < 1:
                slopes.append((k, other/(1-source)))
        k, slope = max(slopes, key=lambda pair: pair[1])
        i, rivals, _ = risks[k]
        v = waits[i]
        print("highest slope", "late" if boost else "early", v["tag"], v["line"],
              v["target"], "size", len(rivals), "p q", *records[k][1:3], "slope", slope)
        if boost:
            print("capacity at highest late slope",
                  sum(1 - records[j][2] for j, s in slopes if abs(s - slope) < 1e-10))
    for date in sorted({r[0] for r in records}):
        rows = [r for r in records if r[0] == date]
        print(date, len(rows), "D L", *(round(x, 6) for x in totals(rows)))
    def group(day):
        return "2015-03-31" if day == "2015-04-01" else day
    for day in sorted({group(r[0]) for r in records}):
        show("omit " + day, list(masses([r for r in data if group(r[0]) != day])))


def main(root):
    groups, own, _ = cu.cohorts(may, oc, root)
    waits, context = [], {}
    for name, (rows, flags, intervals, why, ctx) in groups.items():
        print(name, len(rows), "flags", len(flags), dict(why),
              "censored", sum(not v["event"] for v in intervals))
        waits.extend(intervals)
        context.update(ctx)
    tags = cu.tags_from(oc, context, own)
    risks = oc.risk_sets(waits)
    data = oc.compress(cu.design(waits, risks, tags))
    audit(data, waits, risks)
    local = oc.compress(cu.design(waits, oc.risk_sets(waits, local=True), tags))
    show("cluster", list(masses(local)))
    prefix, shifted = earlier_designs(waits, risks, context, tags)
    show("prefix", list(masses(prefix)))
    show("shifted", list(masses(shifted)))


if __name__ == "__main__":
    self_test()
    if sys.argv[1:] == ["--test"]:
        print("synthetic checks passed")
    else:
        main(Path(sys.argv[1]))

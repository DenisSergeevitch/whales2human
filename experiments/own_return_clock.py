"""T-577. Separate a head start from time to 30 m on each tag's own clock."""
import argparse
from collections import Counter
import hashlib
from itertools import islice
import math
from pathlib import Path
import runpy
from statistics import mean
from typing import NamedTuple

import numpy as np

SECOND = 1_000_000
# Local, reviewed #577 programs and their data manifest at 3d73b971.
PINS = {
    "first_down.py": "ae185c0db20cdcd50f64b8f256432f0f54bb9828b752a8b13ca04b9e3c4ca694",
    "first_down_dominica.py": "9a07cf4009a7db28ae44ed52a85a4438fb203c5fc27b1abadd4b15a1fae1a2a1",
    "first-down.sha256": "a4bc76242e90d73e67d9238e5baedefe6c71c2ef56cb9ee4d472aec66cb30808",
}


class Visit(NamedTuple):
    tag: str
    row: int
    arrival: int  # times and periods in integer microseconds
    period: int
    previous: int | None


class Pair(NamedTuple):
    group: str
    a: Visit
    b: Visit
    ha: int
    hb: int


def history(times, depths, returns):
    """Immediately preceding own return, with a known hit before this return."""
    prior = {}
    last = None
    for j in returns:
        prior[j] = None
        if last is not None:
            x = depths[last:j]
            hits = np.flatnonzero(x >= 30)
            if len(hits) and np.isfinite(x[:hits[0]+1]).all():
                prior[j] = int(times[last+hits[0]]-times[last])
        last = j
    return prior


def norway(ref, data, limit):
    # Only the seven predeclared groups. Do not enter the Gulf reader.
    for g, tracks in data:
        visits = {}
        for tag, s in tracks.items():
            times = s.ticks * (SECOND//10)
            past = history(times, s.z, (j for j, _ in ref["ascents"](s, limit)))
            for j, d in past.items():
                row = int(s.rows[j])
                visits[tag, row] = Visit(tag, row, int(times[j]), 60*SECOND, d)
        skipped = Counter()
        for r in ref["freeze"](tracks, limit, skipped):
            a, b = (visits[r[k], r[k+"row"]] for k in ("a", "b"))
            reason = ref["resolve"](r, tracks)
            if reason != "ordered":
                skipped[reason] += 1
                continue
            t = max(a.arrival, b.arrival)
            assert t == r["t"]*(SECOND//10)
            ha, hb = (t + round(SECOND*r[k+"_hit_s"]) for k in ("a", "b"))
            yield Pair(g, a, b, ha, hb)
        print("excluded", g, dict(skipped))


def dominica(ref, data, limit, shift):
    for tags, offset, raw in data:
        visits, views = [], []
        for tag, dt in zip(tags, (0, offset+shift*SECOND)):
            v = ref["view"](raw[tag], dt, False)
            views.append(v)
            past = history(v.time, v.depth, (j for _, j in ref["dives"](v, limit)))
            visits.append({j: Visit(tag, int(v.index[j]), int(v.time[j]), raw[tag][1], d)
                           for j, d in past.items()})
        skipped = Counter()
        for now, idx in ref["pairs"](views, limit):
            a, b = (xs[i[1]] for xs, i in zip(visits, idx))
            assert max(a.arrival, b.arrival) == now
            result, loss = ref["case"](views, now, idx)
            if loss is None:
                skipped[result[3]] += 1
                continue
            ha, hb = (int(v.time[ref["hit"](v, now, i)[0]]) for v, i in zip(views, idx))
            yield Pair(tags[0][:3], a, b, ha, hb)
        print("excluded", *tags, dict(skipped))


def compare(rows):
    counts = Counter()
    for _, a, b, ha, hb in rows:
        if a.arrival == b.arrival:
            counts["tied arrival"] += 1
            continue
        if a.arrival > b.arrival:
            a, b, ha, hb = b, a, hb, ha
        gap = b.arrival - a.arrival
        extra = (ha-a.arrival) - (hb-b.arrival)
        assert hb-ha == gap-extra
        if ha > hb:
            counts["earlier lost"] += 1
            continue
        counts["wins"] += 1
        counts["longer" if extra > 0 else "equal" if extra == 0 else "shorter"] += 1
        counts["wins either way"] += abs(extra) < gap
        if gap < b.period or abs(extra) < a.period+b.period:
            counts["uncertain"] += 1
        else:
            counts["secure longer" if extra > 0 else "secure shorter"] += 1
    return dict(counts)


def probability(difference):
    # Probability of A first. Use a stable sigmoid even for long prior intervals.
    z = difference / (300*SECOND)
    p = 1/(1+math.exp(-abs(z)))
    return p if z >= 0 else 1-p


def forecast(a, b, clip=False):
    t = max(a.arrival, b.arrival)
    da, db = a.previous, b.previous
    if da is None or db is None:
        return "missing", ()
    if not clip and min(a.arrival+da, b.arrival+db) <= t:
        return "expired", ()

    def projected(u, d):
        return max(t, u+d) if clip else u+d

    deltas = (b.arrival-a.arrival, projected(b.arrival, db)-projected(a.arrival, da),
              projected(b.arrival, da)-projected(a.arrival, db))
    return "scored", tuple(map(probability, deltas))


def scores(rows, clip):
    status = Counter()
    scored = []
    for group, a, b, ha, hb in rows:
        label, ps = forecast(a, b, clip)
        status[label] += 1
        if ps:
            scored.append((group, ps, int(ha < hb)))
    print("clipped" if clip else "strict", dict(status), len(set(g for g, _, _ in scored)),
          "groups", end="")
    for column in zip(*(ps for _, ps, _ in scored)):
        truth = [y for _, _, y in scored]
        right = sum((p > .5) == y and p != .5 for p, y in zip(column, truth))
        loss = mean((p-y)**2 for p, y in zip(column, truth))
        print(f" {loss:.9f} ({right}+{column.count(.5)} ties)", end="")
    print()


def report(title, pairs, details):
    print(title)
    rows = list(pairs)
    if details:
        print("group A row B row uB-uA RA RB DA DB hB-hA (microseconds), P(A) arrival own swap")
        for g, a, b, ha, hb in rows:
            label, ps = forecast(a, b)
            print("pair", g, a.tag, a.row, b.tag, b.row, b.arrival-a.arrival,
                  ha-a.arrival, hb-b.arrival, a.previous, b.previous, hb-ha, label, *ps)
    groups = sorted({r.group for r in rows})
    selections = [("all", rows)]
    for g in groups:
        selections.append((g, [r for r in rows if r.group == g]))
        selections.append(("omit "+g, [r for r in rows if r.group != g]))
    for name, selected in selections:
        print(name, len(selected), compare(selected))
        scores(selected, False)
        scores(selected, True)


def april(ref, native, details):
    """Across the 091 alternative alignment from #429, find all changes in order."""
    (tags, offset, raw), = [r for r in native if r[0][0] == "091a"]
    lo, hi, step = -offset, 2_011_470_000, SECOND//10
    assert lo == 2_000_202_000 and all(raw[k][1] == step for k in tags)
    edges = [lo, *range((lo//step+1)*step, hi, step), hi]
    probes = sorted(edges+[(x+y)//2 for x, y in zip(edges, edges[1:])])
    print("091 probes", len(probes), "A minus B in microseconds")
    a = ref["view"](raw[tags[0]], 0, False)
    previous = None
    last = None
    for dt in probes:
        views = a, ref["view"](raw[tags[1]], -dt, False)
        verdicts = {}
        for now, idx in ref["pairs"](views, 10):
            key = tuple(i[1] for i in idx)
            verdicts[key] = ref["case"](views, now, idx)[0][3]
        if previous is not None and verdicts != previous:
            print("last probe", last, previous)
        if verdicts != previous or dt == hi:
            print("boundary" if dt in edges else "interior", dt, verdicts)
        previous, last = verdicts, dt
    revised = [(ids, -hi if ids == tags else off, records) for ids, off, records in native]
    report("Dominica 10 alternate 091", dominica(ref, revised, 10, 0), details)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("reference", type=Path, help="reviewed #577 experiments directory")
    parser.add_argument("--details", action="store_true")
    args = parser.parse_args()
    for name, pin in PINS.items():
        if hashlib.sha256((args.reference / name).read_bytes()).hexdigest() != pin:
            raise ValueError(name)
    nor, dom = (runpy.run_path(str(args.reference / name)) for name in PINS if name.endswith(".py"))
    tracks = list(islice(nor["load"](args.data), 7))
    assert len(tracks) == 7
    native = [((a, b), dt, {k: dom["read"](args.data, k) for k in (a, b)})
              for a, b, dt in dom["align"](args.data)]
    for limit in (10, 5, 20):
        report(f"Norway {limit}", norway(nor, tracks, limit), args.details)
        for shift in ([0, -1, 1] if limit == 10 else [0]):
            report(f"Dominica {limit} {shift:+d}", dominica(dom, native, limit, shift), args.details)
    april(dom, native, args.details)


if __name__ == "__main__":
    main()

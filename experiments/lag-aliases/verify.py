"""Rebuild the roster and check intact and deleted offsets by an edge sweep."""
import csv
import sys
from collections import defaultdict
from datetime import datetime, timedelta, timezone
from decimal import Decimal
from itertools import product
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parent))
import audit
import check as prior  # #3029, made importable by audit
from score import load, require


def sweep(a, b):
    events = defaultdict(list)
    events[-30000], events[30001] = [], []
    for i, j in product(range(len(a)), range(len(b))):
        d = a[i] - b[j]
        if abs(d) <= 30400:
            events[max(-30000, d - 400)].append((True, (i, j)))
            events[min(30001, d + 401)].append((False, (i, j)))
    edges, records = set(), []
    stops = sorted(events)
    for left, stop in zip(stops, stops[1:]):
        for add, edge in events[left]:
            (edges.add if add else edges.remove)(edge)
        n = prior.longest_ordered(edges)
        # At a fixed lag a deletion costs one iff every maximum chain
        # uses that vertex. Check every active vertex at every lag, even
        # far below the peak. Inactive vertices can never cost a match.
        essential = set()
        for axis, side in enumerate("AB"):
            for i in {edge[axis] for edge in edges}:
                rest = [e for e in edges if e[axis] != i]
                if prior.longest_ordered(rest) < n:
                    essential.add((side, i))
        records.append((left, stop - 1, n, essential))
    peak = max(n for _, _, n, _ in records)
    close = [(l, r) for l, r, n, _ in records if n + 1 >= peak]
    fits = {}
    keys = [("-", -1)] + [(s, i) for s, t in zip("AB", (a, b)) for i in range(len(t))]
    for key in keys:
        top, spans = -1, []
        for lo, hi, n, essential in records:
            score = n - (key in essential)
            if score > top:
                top, spans = score, []
            if score == top:
                if spans and spans[-1][1] == lo - 1:
                    spans[-1] = (spans[-1][0], hi)
                else:
                    spans.append((lo, hi))
        fits[key] = top, spans
    return (close[0][0], close[-1][1]), fits


def check_pair(a, b, key):
    near, fits = sweep(a, b)
    require(audit.solve(a, b) == (near, fits), f"Different maxima {key}")
    ends = [v for span in fits["-", -1][1] for v in span]
    best = min((-abs(u-v), side, i, u, v, n)
               for (side, i), (n, spans) in fits.items()
               for u in ends for interval in spans for v in interval)
    distance = -best[0]
    require(audit.witness(fits) == (distance, *best[1:]), f"Different witness {key}")
    return fits["-", -1], distance, near


def fixtures():
    require(check_pair([0, 1000], [0, 1000], "exact")[0] == (2, [(-400, 400)]), "Edges")
    require(check_pair([30400, 40400], [0, 10000], "end")[0] == (2, [(30000, 30000)]), "Bound")
    require(check_pair([0, 1], [90000, 90001], "empty")[0] == (0, [(-30000, 30000)]), "Empty")
    for a, b in (([0, 100, 1900], [50, 1900]), ([0, 5000], [0, 5000, 10000])):
        (n, spans), _, _ = check_pair(a, b, "collision")
        rev, _, _ = check_pair(b, a, "reverse")
        require(rev == (n, [(-y, -x) for x, y in reversed(spans)]), "Reflection")
    require(audit.agreement([(0, 0), (801, 801)], Decimal("400.5")) == "none", "Hole")
    require(audit.agreement([(0, 0), (801, 801)], 400) == "some", "Touch")
    require(audit.agreement([(0, 800)], 400) == "all", "Inclusive")


def verify():
    fixtures()
    delays = {i: Decimal(row["C"]) for i, row in enumerate(audit.parent.read("who-clicks/delays.csv.gz"), 2)
              if row["C"]}
    output = Path(__file__).with_name("cases.csv")
    saved = []
    for name, trains in load().items():
        choices = prior.choices_for_panel(trains)
        require(choices == audit.parent.roster(trains)[0], f"Roster {name}")
        _, rows, comparisons = audit.panel(name, trains, defaultdict(lambda: None, delays))
        saved.extend(rows)
        table, probes = {}, 0
        for r in rows:
            i, j = r["A"], r["B"]
            a, b = trains[i].local, trains[j].local
            require(trains[i].site + trains[j].site == "AB", "Orientation")
            key = name, i, j
            (n, spans), distance, near = check_pair(a, b, key)
            probes += len(a) + len(b)
            h = min(median([y-x for x, y in zip(t, t[1:])]) for t in (a, b)) / 2
            instant = datetime.fromtimestamp(trains[i].minute, timezone.utc)
            require((instant - timedelta(hours=12)).date().isoformat() == r["night"], "Date")
            require((r["matches"], r["D"], r["flag"], r["certified"], r["H"]) ==
                    (n, distance, distance >= h, near[1] - near[0] < h, h), str(key))
            if name == "2942" and r["role"] == "link" and {i, j} <= delays.keys():
                for field, sign in (("direct", 1), ("reverse", -1)):
                    residuals = [abs(Decimal(k) / 10 + sign * (delays[i] - delays[j]))
                                 for l, u in spans for k in range(l, u + 1)]
                    expected = "all" if max(residuals) <= 40 else "none" if min(residuals) > 40 else "some"
                    require(r[field] == expected, f"C sign or gaps {key}")
            table[i, j] = table[j, i] = (n, max(len(a), len(b)), distance >= h, r["night"])
        groups = defaultdict(list)
        for q, refs, target in choices:
            n, size, flag, night = table[q, target]
            m, length, other, day = table[q, next(x for x in refs if x != target)]
            require(n * length > m * size and night == day, "Earlier rank or date changed")
            groups[night].append((flag, other))
        for day, flags in groups.items():
            part = audit.summary([r for r in rows if r["night"] == day],
                                 [p for p in comparisons if p[0]["night"] == day])
            require((part["choices"], part["link_flags"], part["rival_flags"]) ==
                    (len(flags), sum(x for x, _ in flags), sum(y for _, y in flags)), day)
        print(name, len(choices), "choices,", len(rows), "pairs,", probes, "single deletions OK")
    if output.exists():
        with output.open(encoding="ascii", newline="") as f:
            require(list(csv.DictReader(f)) == [{k: str(v) for k, v in r.items()} for r in saved],
                    "Stale cases.csv")
        print("cases.csv OK")


if __name__ == "__main__":
    verify()

"""Audit every optimal offset of the two local click series in #3029."""
import csv
import sys
from collections import Counter
from datetime import datetime, timezone
from fractions import Fraction
from itertools import pairwise
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recheck-pulse-after-arrival-order"))
import score as parent

# The parent verifies Git bytes against all six hashes in plan.md.
parent.BASE = "HEAD"
BOUND, TOL = 30000, 400  # tenths of a millisecond


def maximum(segments):
    """Coalesce neighboring closed tick intervals with the best count."""
    peak = max(n for lo, hi, n in segments)
    spans = []
    for lo, hi, n in segments:
        if n == peak:
            if spans and lo == spans[-1][1] + 1:
                lo = spans.pop()[0]
            spans.append((lo, hi))
    return peak, spans


def solve(a, b):
    # A given edge exists throughout [x-y-TOL, x-y+TOL]. Removing a mark
    # removes edges, so the same partition works for all the deletions.
    starts = {-BOUND, BOUND + 1}
    for x in a:
        for y in b:
            for z in (x - y - TOL, x - y + TOL + 1):
                if -BOUND < z <= BOUND:
                    starts.add(z)
    grid = [(lo, stop - 1, parent.count_at_lag(a, b, lo, TOL))
            for lo, stop in pairwise(sorted(starts))]
    peak, best = maximum(grid)
    near = [(lo, hi) for lo, hi, n in grid if n >= peak - 1]
    fits = {("-", -1): (peak, best)}
    for side, seq in (("A", a), ("B", b)):
        for i in range(len(seq)):
            cut = seq[:i] + seq[i+1:]
            x, y = (cut, b) if side == "A" else (a, cut)
            fits[side, i] = maximum([(lo, hi, parent.count_at_lag(x, y, lo, TOL))
                                     for lo, hi in near])
    return (near[0][0], near[-1][1]), fits


def witness(fits):
    best = fits["-", -1][1]
    # Insertion order gives intact, A, B, then ascending index on that side.
    return max(((abs(old - new), side, index, old, new, count)
                for (side, index), (count, spans) in fits.items()
                for old in (best[0][0], best[-1][1])
                for new in (spans[0][0], spans[-1][1])), key=lambda item: item[0])


def agreement(spans, estimate):
    if estimate is None:
        return "missing"
    lo, hi = estimate - TOL, estimate + TOL
    if lo <= spans[0][0] and spans[-1][1] <= hi:
        return "all"
    # A bridge estimate can lie between grid ticks.
    if any(left <= hi and right >= lo for left, right in spans):
        return "some"
    return "none"


def measure(a, b, bridge):
    near, fits = solve(a, b)
    n, spans = fits["-", -1]
    distance, side, i, old, new, remaining = witness(fits)
    h = min(Fraction(median([y - x for x, y in pairwise(seq)])) for seq in (a, b)) / 2
    width = spans[-1][1] - spans[0][0]
    return dict(matches=n, optima=" ".join(f"{x}:{y}" for x, y in spans),
                span=width, near_lo=near[0], near_hi=near[1],
                H=float(h), D=distance, intact=int(width >= h), flag=int(distance >= h),
                certified=int(near[1] - near[0] < h), removed=side, index=i,
                before=old, after=new, remaining=remaining,
                bridge="" if bridge is None else str(bridge),
                direct=agreement(spans, bridge),
                reverse=agreement(spans, None if bridge is None else -bridge))


def panel(name, trains, delays):
    choices, funnel = parent.roster(trains)
    rows, comparisons = {}, []
    for query, refs, target in choices:
        tr = trains[query]
        night = datetime.fromtimestamp(tr.minute - 43200, timezone.utc).date().isoformat()
        options = {}
        for ref in refs:
            a, b = (query, ref) if tr.site == "A" else (ref, query)
            role = "link" if ref == target else "rival"
            key = (role, a, b)
            if key not in rows:
                x, y = trains[a].local, trains[b].local
                bridge = None
                if name == "2942" and role == "link" and None not in (delays[a], delays[b]):
                    bridge = 10 * (delays[b] - delays[a])
                row = dict(panel=name, night=night, minute=tr.minute, role=role,
                           A=a, B=b, queries="", nA=len(x), nB=len(y))
                if min(len(x), len(y)) >= 2:
                    row.update(measure(x, y, bridge))
                rows[key] = row
            item = rows[key]
            item["queries"] += tr.site
            options[role] = item
        comparisons.append((options["link"], options["rival"]))
    return funnel, list(rows.values()), comparisons


def rate(row):
    return Fraction(row["matches"], max(row["nA"], row["nB"]))


def summary(rows, comparisons):
    links = [r for r in rows if r["role"] == "link"]
    valid = [r for r in links if "flag" in r]
    pairs = [(l, r) for l, r in comparisons if "flag" in l and "flag" in r]
    out = dict(links=len(links), lost=len(links)-len(valid),
               minutes=len({r["minute"] for r in links}),
               deletions=sum(r["nA"] + r["nB"] for r in valid),
               choices=len(comparisons), complete=len(pairs),
               wins=sum(rate(l) > rate(r) for l, r in pairs),
               ties=sum(rate(l) == rate(r) for l, r in pairs),
               intact=sum(r["intact"] for r in valid),
               flagged=sum(r["flag"] for r in valid),
               certified=sum(r["certified"] for r in valid),
               link_flags=sum(l["flag"] for l, _ in pairs),
               rival_flags=sum(r["flag"] for _, r in pairs),
               link_only=sum(l["flag"] > r["flag"] for l, r in pairs),
               rival_only=sum(l["flag"] < r["flag"] for l, r in pairs))
    if links and links[0]["panel"] == "2942":
        for k in ("direct", "reverse"):
            out[k] = dict(sorted(Counter(r[k] for r in valid).items()))
    return out


def report(rows, comparisons):
    print("all", summary(rows, comparisons))
    nights = sorted({r["night"] for r in rows})
    groups = []
    for omit in (False, True):
        for night in nights:
            group = summary([r for r in rows if (r["night"] == night) != omit],
                            [p for p in comparisons if (p[0]["night"] == night) != omit])
            print("omit" if omit else "night", night, group)
            if not omit:
                groups.append(group)
    for field in ("flagged", "link_flags", "rival_flags"):
        totals = [g["links"] - g["lost"] if field == "flagged" else g["complete"]
                  for g in groups]
        value = [Fraction(g[field], t) for g, t in zip(groups, totals) if t]
        print("equal evening", field, sum(value) / len(value) if value else "-", len(value))


def main():
    if sys.argv[1:] not in ([], ["--cases"]):
        raise SystemExit("Use no arguments or --cases")
    data = parent.load()
    delays = {i: parent.number(r["C"]) for i, r in enumerate(parent.read("who-clicks/delays.csv.gz"), 2)}
    cases = []
    for name, trains in data.items():
        funnel, rows, comparisons = panel(name, trains, delays)
        if len(sys.argv) == 1:
            print(name, funnel)
            report(rows, comparisons)
        cases.extend(rows)
    writer = csv.DictWriter(sys.stdout, fieldnames=list(dict.fromkeys(k for r in cases for k in r)),
                            lineterminator="\n")
    writer.writeheader()
    writer.writerows(cases)


if __name__ == "__main__":
    main()

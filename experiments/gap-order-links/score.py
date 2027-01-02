"""How much gap order is needed to link two detections? Run from the Git root."""
import hashlib
import json
import sys
from bisect import bisect_left, bisect_right
from collections import Counter
from datetime import datetime, timezone
from itertools import accumulate, pairwise
from pathlib import Path
from statistics import median

# Reuse the six SHA-256 checks, parser and roster from #3029. A shallow
# checkout has the same tables at HEAD but may lack their historical commit.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recheck-pulse-after-arrival-order"))
import score as parent

parent.BASE = "HEAD"
N = 99
TOL = 400  # units of 0.1 ms
LIMIT = 30000
ARMS = ("original", "within", "whole")


def gaps(times):
    return [b - a for a, b in pairwise(times)]


def perturb(times, panel, line, rep, within):
    """Reorder gap lengths, preserving all endpoints of the chosen blocks."""
    d = gaps(times)
    if len(d) < 2:
        return times
    stop = 3 * median(d) if within else None
    prefix = f"{panel}/{line}/{rep}/".encode("ascii")
    keys = [hashlib.sha256(prefix + str(k).encode("ascii")).digest() for k in range(len(d))]
    result = d.copy()
    start = 0
    for k in range(len(d) + 1):
        if k == len(d) or (within and 2 * d[k] > stop):
            result[start:k] = [d[j] for j in sorted(range(start, k), key=keys.__getitem__)]
            start = k + 1
    return list(accumulate(result, initial=times[0]))


def matches(query, ref):
    # For separated marks, at a given lag all compatible edges are
    # disjoint and ordered. Find the largest number of lag intervals
    # covering one point. Close marks require the full greedy matcher.
    if any(d <= 2 * TOL for series in (query, ref) for d in gaps(series)):
        return parent.best(query, ref, TOL)[0]
    span = LIMIT + TOL
    offsets = sorted(q - r for q in query for r in
                     ref[bisect_left(ref, q - span):bisect_right(ref, q + span)])
    left = best = 0
    for right, x in enumerate(offsets):
        while x - offsets[left] > 2 * TOL:
            left += 1
        best = max(best, right - left + 1)
    return best


def predict(query, refs):
    """Return two support counts and a candidate slot, without the C label."""
    if not query or not all(refs):
        return [0, 0, None]
    a, b = (matches(query, ref) for ref in refs)
    margin = a * max(len(query), len(refs[1])) - b * max(len(query), len(refs[0]))
    return [a, b, 0 if margin > 0 else 1 if margin < 0 else None]


def displaced(original, altered):
    return sum(bisect_left(original, t - TOL) == bisect_right(original, t + TOL)
               for t in altered)


def baseline(panel, trains):
    choices, funnel = parent.roster(trains)
    rows = []
    for q, options, label in choices:
        train = trains[q]
        refs = [trains[k].local for k in options]
        answer = predict(train.local, refs)
        if not train.local or not all(refs) or answer[2] != options.index(label):
            raise ValueError(f"Cannot reproduce {panel} query {q}")
        rows.append(dict(panel=panel, minute=train.minute, query=q, refs=list(options),
                         linked=label, site=trains[label].site, sizes=list(map(len, [train.local, *refs])),
                         evening=datetime.fromtimestamp(train.minute - 43200, timezone.utc).date().isoformat(),
                         original=[answer + [0, False]]))
    if len(rows) != {"2942": 80, "2956": 8}[panel]:
        raise ValueError(f"Check {panel} roster")
    return rows, funnel


def simulate():
    data = parent.load()
    panels = {name: baseline(name, trains) for name, trains in data.items()}
    for panel, (rows, _) in panels.items():
        trains = data[panel]
        for row in rows:
            q = row["query"]
            original = trains[q].local
            refs = [trains[k].local for k in row["refs"]]
            for arm in ARMS[1:]:
                row[arm] = []
                for rep in range(1, N + 1):
                    alt = perturb(original, panel, q, rep, arm == "within")
                    row[arm].append(predict(alt, refs) + [displaced(original, alt), alt != original])
    return panels


def link(row):
    return tuple(sorted((row["query"], row["linked"])))


def one_direction(rows):
    repeated = Counter(map(link, rows))
    return [r for r in rows if r["site"] == "A" or repeated[link(r)] == 1]


def tally(rows, arm):
    by_rep = [0] * len(rows[0][arm])
    ties = moved = total = unchanged = 0
    count_change = Counter()
    for row in rows:
        hit = row["refs"].index(row["linked"])
        unchanged += not any(v[4] for v in row[arm])
        for index, result in enumerate(row[arm]):
            by_rep[index] += result[2] == hit
            ties += result[2] is None
            moved += result[3]
            total += row["sizes"][0]
            delta = result[hit] - row["original"][0][hit]
            count_change[(delta > 0) - (delta < 0)] += 1
    trials = len(rows) * len(by_rep)
    wins = sum(by_rep)
    return dict(n=len(rows), correct=wins, wrong=trials-wins-ties, ties=ties,
                fraction=wins/trials, hit_range=[min(by_rep), max(by_rep)],
                unchanged=unchanged, displaced=moved, marks=total,
                drop_same_rise=[count_change[d] for d in (-1, 0, 1)])


def summary(rows):
    dates = sorted({r["evening"] for r in rows})
    subsets = {"all": rows, "one direction": one_direction(rows)}
    for day in dates:
        subsets[day] = [r for r in rows if r["evening"] == day]
        subsets["omit " + day] = [r for r in rows if r["evening"] != day]
    tables = {key: {arm: tally(sub, arm) for arm in ARMS} for key, sub in subsets.items()}
    equal = {arm: sum(tables[day][arm]["fraction"] for day in dates)/len(dates) for arm in ARMS}
    return tables, equal


def verdict(tables):
    def passes(key):
        t = tables[key]["within"]
        return 10 * t["correct"] <= 9 * t["n"] * N

    if not passes("all"):
        return "failed"
    keys = ["one direction"] + [k for k in tables if k.startswith("omit ")]
    return "held on this roster" if all(map(passes, keys)) else "inconclusive"


def cases_by_query(rows):
    """Locate fragile wins and report the post-score displacement subset."""
    losses = []
    subset = []
    for r in rows:
        hit = r["refs"].index(r["linked"])
        kept = sum(x[2] == hit for x in r["within"])
        if kept < N:
            ties = sum(x[2] is None for x in r["within"])
            losses.append((r["query"], kept, ties, N-kept-ties))
        subset.extend(x[2] == hit for x in r["within"] if 2*x[3] >= r["sizes"][0])
    print("Within-run exceptions (query, hits, ties, errors)", losses)
    print("Queries winning every draw", len(rows)-len(losses))
    print("Post-score: at least half displaced, hits / versions", sum(subset), len(subset))


def report(panels):
    for name, (rows, funnel) in panels.items():
        print(name, len({r["minute"] for r in rows}), "minutes,", len(set(map(link, rows))), "links")
        print("Selection", funnel)
        tables, equal = summary(rows)
        for arm, values in tables["all"].items():
            print(arm, values)
        print("Subset              n  Original   Within    Whole   (% correct)")
        for key, block in tables.items():
            rates = [100 * block[arm]["fraction"] for arm in ARMS]
            print(f'{key:18} {block["within"]["n"]:2}',
                  " ".join(f"{r:8.3f}" for r in rates))
        print("Equal evenings", equal)
        if name == "2942":
            print("Primary verdict", verdict(tables))
        cases_by_query(rows)


if __name__ == "__main__":
    if sys.argv[1:] == ["--cases"]:
        print(json.dumps(simulate(), separators=(",", ":")))
    elif len(sys.argv) == 1:
        report(simulate())
    else:
        raise SystemExit("Run score.py with no argument or --cases")

"""A lower and upper bound on errors of a timing-only ending detector."""
import argparse
import csv
import hashlib
from collections import Counter, deque
from datetime import datetime
from decimal import Decimal
from itertools import accumulate
from pathlib import Path

R = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
D = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
P = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
RADII = (0, 500, 1000, 2000, 5000)  # microseconds
US = 10**10  # units of 10^-16 seconds per microsecond
WAITS = (0, 100, 200)  # milliseconds


def read(path, pin):
    if hashlib.sha256(path.read_bytes()).hexdigest() != pin:
        raise ValueError(f"unexpected input: {path.name}")
    with path.open(encoding="utf-8-sig", newline="") as f:
        return dict(enumerate(csv.DictReader(f), 2))


def exclusions(pairs):
    omit, touched = set(), set()
    for p in pairs:
        a, b = int(p["line"]), int(p["other_line"])
        touched.update([a, b])
        omit.add(int(p["click_twice"]) if p["click_twice"] else max(a, b))
    return omit, touched


def ticks(value):
    count = Decimal(value or 0) * 10**16
    if int(count) != count:
        raise ValueError("precision below one tick")
    return int(count)


def prefix(row):
    gaps = [ticks(row["ICI"+i]) for i in "1234"]
    if min(gaps) <= 0:
        return None
    return tuple(accumulate(gaps, initial=0))


def roster(rows, omit):
    endings, longer, sixth, flow = {}, {}, {}, Counter()
    for i, r in rows.items():
        n = int(r["nClicks"])
        if i in omit:
            flow["removed"] += 1
        elif n < 5:
            flow["short"] += 1
        elif not (times := prefix(r)):
            flow["bad_prefix"] += 1
        elif n == 5:
            endings[i] = times
        elif (gap := ticks(r["ICI5"])) <= 0:
            flow["bad_sixth"] += 1
        else:
            longer[i], sixth[i] = times, gap
    assert sum(flow.values()) + len(endings) + len(longer) == len(rows)
    return endings, longer, sixth, flow


def distance(a, b):
    """Four times the smallest shared radius, in ticks."""
    offsets = [x-y for x, y in zip(a, b)]
    return max(offsets) - min(offsets)


def catalogue(ends, longer, sixth):
    # A single traversal records all edges within the largest radius
    # and exact closest conflicts even if outside that radius.
    edges = []
    closest = {}
    limit = 4 * US * max(RADII)
    for j, b in longer.items():
        nearest = None
        for i, a in ends.items():
            diff = distance(a, b)
            if diff <= limit:
                edges.append((i, j, diff))
            if nearest is None or (diff, i, j) < nearest:
                nearest = (diff, i, j)
        if nearest is not None:
            for lag in WAITS:
                if sixth[j] > lag * 1000 * US:
                    closest[lag] = min(closest.get(lag, nearest), nearest)
    edges.sort()
    return edges, closest


def certify(pairs):
    """Return a matching and equal-size vertex cover. The sides can reuse IDs."""
    adj = {}
    for i, j in pairs:
        adj.setdefault(i, []).append(j)
    left, right = {}, {}
    for root in adj:
        via = {}
        queue = deque([root])
        while queue:
            i = queue.popleft()
            for j in adj[i]:
                if j in via:
                    continue
                via[j] = i
                if j in right:
                    queue.append(right[j])
                    continue
                while j is not None:
                    i = via[j]
                    old = left.get(i)
                    left[i], right[j] = j, i
                    j = old
                queue.clear()
                break

    # Reach from every unmatched left vertex, crossing back on matched edges.
    seen, cover_right = set(adj) - set(left), set()
    queue = deque(seen)
    while queue:
        i = queue.popleft()
        for j in adj[i]:
            cover_right.add(j)
            if j not in right:
                raise ValueError("an augmenting path remains")
            if right[j] not in seen:
                seen.add(right[j])
                queue.append(right[j])
    cover_left = set(adj) - seen

    if not (len(set(left.values())) == len(left) == len(cover_left) + len(cover_right)
            and all(j in adj[i] for i, j in left.items())
            and all(i in cover_left or j in cover_right for i, j in pairs)):
        raise ValueError("inconclusive: certificate failed")
    return left, cover_left, cover_right


def summarize(label, ends, longer, delayed, pairs):
    match, _, _ = certify(pairs)
    baseline = min(len(ends), len(delayed))
    count = len(match)
    print(label, "total", len(ends)+len(longer), "ends", len(ends),
          "continuations still hidden", len(delayed), "edges", len(pairs),
          "errors", count, "constant", baseline)
    return count, baseline


def scale(rows, pairs):
    radii = []
    for p in pairs:
        if p["click_twice"] or int(p["part"]):
            continue
        a, b = rows[int(p["line"])], rows[int(p["other_line"])]
        if int(a["nClicks"]) != int(b["nClicks"]) or int(a["nClicks"]) < 5:
            continue
        if prefix(a) and prefix(b):
            radii.append(distance(prefix(a), prefix(b)))
    print("paired views", len(radii), "fits by radius (us)",
          [(r, sum(x <= 4 * US * r for x in radii)) for r in RADII])


def encounter_dates(r, d):
    lookup = {}
    for row in r.values():
        date = row["Date"].replace("מרץ", "03").replace("מאי", "05").replace("/", "-")
        day = datetime.strptime(date, "%d-%m-%Y").date().isoformat()
        if lookup.setdefault(row["Tag"], day) != day:
            raise ValueError("ambiguous date")
    for rows in (r, d):
        days = {i: lookup[row["REC"].strip()[:6]] for i, row in rows.items()}
        yield {i: ("2015-03-31" if date == "2015-04-01" else date)
               for i, date in days.items()}


def run(name, rows, days, links, edge_mode):
    omit, touched = exclusions(links)
    ends, longer, sixth, flow = roster(rows, omit)
    candidates, closest = catalogue(ends, longer, sixth)
    if not edge_mode:
        print(name, "original", len(rows), "exclusions", sorted(flow.items()),
              "ends", len(ends), "longer", len(longer))
    tests = []
    for lag in WAITS:
        hidden = {j for j, t in sixth.items() if t > lag * 1000 * US}
        if not edge_mode and lag in closest:
            dif, i, j = closest[lag]
            print(name, lag, "ms: first radius (us)", Decimal(dif)/(4*US),
                  "end line", i, "continuation line", j)
        elif not edge_mode:
            print(name, lag, "ms: no rival")
        for us in RADII:
            pairs = [(i,j) for i,j,w in candidates if w <= 4 * US * us and j in hidden]
            if edge_mode:
                for i,j in pairs:
                    print(name, lag, us, i, j, sep="\t")
            else:
                value = summarize(f"{name} lag={lag}ms radius={us}us", ends, longer, hidden, pairs)
                if lag == 0 and us == 5000:
                    tests.append(value)

    if name != "R" or edge_mode:
        return
    scale(rows, links)

    def subset(label, keep):
        a, b = set(ends) & keep, set(longer) & keep
        pairs = [(i,j) for i,j,w in candidates if i in keep and j in keep]
        return summarize(label, a, b, b, pairs)

    subset("exclude all linked rows", set(rows) - touched)
    total = 0
    for day in sorted(set(days.values())):
        ids = {i for i in rows if days[i] == day}
        total += subset("only " + day, ids)[0]
        tests.append(subset("omit " + day, set(rows)-ids))
    print("R sum of within-encounter minima", total)
    if any(not m for n,m in tests):
        print("inconclusive: empty class")
    elif all(10*n >= m for n,m in tests):
        print("primary 10% criterion met on reused rows")
    else:
        print("primary 10% criterion failed")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("R", type=Path)
    parser.add_argument("D", type=Path)
    parser.add_argument("--edges", action="store_true", help="write diagnostic TSV only")
    args = parser.parse_args()
    r, d = read(args.R, R), read(args.D, D)
    links = read(Path("tools/coda-pairs.csv"), P)
    for name, table, rows, days in zip("RD", ["S19A", "dialogues"], [r, d], encounter_dates(r, d)):
        run(name, rows, days, [p for p in links.values() if p["table"] == table], args.edges)

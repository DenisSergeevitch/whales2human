"""Bound same-type tempo persistence over mergers of two ordered lists.

From the repository root, Python 3.10 or later, standard library only.
Optional traces contain private event indices. Keep them outside the checkout.
"""
import argparse
import csv
import hashlib
import io
import math
import statistics
from collections import Counter, defaultdict
from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from itertools import groupby, product
from pathlib import Path


R = "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
C = "53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45"
PAIRS = "61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b"
TAGS = {
    t: date(y, 1, 1) + timedelta(days=int(t[2:5]) - 1)
    for y, names in (
        (2014, "sw106a sw114b sw119a"),
        (2015, "sw061b sw078a sw085a sw090a sw091a sw097a sw100a"),
        (2016, "sw103a sw115b sw133a sw134a"),
    ) for t in names.split()
}
MISSING = {"", "NA", "#N/A", "NAN", "NONE"}
SCORES = "timed key low high bin_low bin_high".split()


def read(path, digest):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise SystemExit(f"Incorrect SHA-256 for {path.name}")
    rows = csv.DictReader(io.StringIO(data.decode("utf-8-sig"), newline=""))
    return {i: {k: v.strip() for k, v in row.items()} for i, row in enumerate(rows, 2)}


def number(s):
    try:
        x = Decimal(s)
        return x if x.is_finite() else None
    except InvalidOperation:
        return None


def integer(s):
    x = number(s)
    return int(x) if x is not None and x == int(x) else None


def parse_date(s):
    try:
        d, m, y = s.replace("/", "-").split("-")
        m = {"מרץ": "3", "אפר": "4", "מאי": "5"}.get(m, m)
        return date(int(y), int(m), int(d))
    except ValueError:
        return None


def index(table):
    by_key = defaultdict(list)
    for i, row in table.items():
        day = parse_date(row["Date"])
        k = integer(row["codaNUM2018"])
        if day and k and k > 0:
            by_key[day, k].append(i)
    return by_key


def flagged(pairs):
    bad, linked = set(), []
    for row in pairs.values():
        table = row["table"]
        if table not in ("S19A", "DominicaCodas"):
            continue
        edges = [(table, int(row[field])) for field in ("line", "other_line")]
        linked.append(edges)
        if row["part"] == "1":
            bad.update(edges)
        if row["click_twice"]:
            bad.add((table, int(row["click_twice"])))
    return bad, linked


@dataclass(frozen=True)
class Event:
    time: Decimal
    key: int
    role: int
    rline: int
    cline: int
    value: float


def centered(events):
    mu = statistics.fmean(x.value for x in events)
    z = [x.value - mu for x in events]
    return z, math.fsum(a*a for a in z)


def roster(roles, calls, pairs):
    r_keys, c_keys = index(roles), index(calls)
    reject, edges = flagged(pairs)
    counts = Counter()
    groups = defaultdict(list)
    for i, r in roles.items():
        tag = r["Tag"]
        if tag not in TAGS:
            counts["unselected tag"] += 1
            continue
        day = parse_date(r["Date"])
        k = integer(r["codaNUM2018"])
        if day != TAGS[tag] or not k or k <= 0:
            counts["date or key"] += 1
            continue
        if len(r_keys[day, k]) != 1 or len(c_keys[day, k]) != 1:
            counts["not one to one"] += 1
            continue
        j, = c_keys[day, k]
        c = calls[j]
        role = integer(r["Focal"])
        t = number(r["TsTo"])
        if role not in (0, 1) or t is None:
            counts["role or time"] += 1
            continue
        if ("S19A", i) in reject or ("DominicaCodas", j) in reject:
            counts["pair flags"] += 1
            continue
        n = integer(c["nClicks"])
        if n is None or not 3 <= n <= 10 or n != integer(r["nClicks"]):
            counts["click count"] += 1
            continue
        intervals = [(number(r[f"ICI{a}"]), number(c[f"ICI{a}"])) for a in range(1, n)]
        if any(not x or not y or min(x, y) <= 0 or abs(x-y) > Decimal(".00101")
               for x, y in intervals):
            counts["intervals"] += 1
            continue
        u, kind = c["Unit"], c["CodaType"]
        if u.upper() in MISSING or kind.upper() in MISSING:
            counts["unit or type"] += 1
            continue
        value = math.log(float(sum(y for x, y in intervals)))
        groups[day, u, kind, n].append(Event(t, k, role, i, j, value))
        counts["valid linked rows"] += 1
    assert sum(counts.values()) == len(roles)
    print("Rows from R", len(roles), dict(counts))
    keep, checks = {}, Counter()
    for key, events in sorted(groups.items()):
        if len(events) < 10:
            checks["under ten"] += 1
        elif len({e.role for e in events}) != 2:
            checks["one role"] += 1
        elif len({e.key for e in events}) != len(events) or len({e.time for e in events}) != len(events):
            checks["ties"] += 1
        elif centered(events)[1] <= 1e-18:
            checks["constant"] += 1
        else:
            checks["eligible"] += 1
            # Lexical first wins a size tie.
            day = key[0]
            if day not in keep or len(keep[day][1]) < len(events):
                keep[day] = key, sorted(events, key=lambda e: e.time)
    retained = set()
    for key, events in keep.values():
        for e in events:
            retained.update([("S19A", e.rline), ("DominicaCodas", e.cline)])
    assert all(a not in retained or b not in retained for a, b in edges)
    print("Cells", len(groups), dict(checks))
    print("Selected", len(keep), "cells,", len(retained)//2, "events")
    return list(keep.values())


def switches(word):
    return sum(a != b for a, b in zip(word, word[1:]))


def queues(items, roles):
    return tuple([i for i in items if roles[i] == r] for r in (0, 1))


def merge(q, word):
    heads = [iter(s) for s in q]
    return tuple(next(heads[r]) for r in word)


def edge_sum(order, z):
    return math.fsum(z[i] * z[j] for i, j in zip(order, order[1:]))


def paths(items, roles, z):
    """Return two feasible sequences attaining the minimum and maximum edge sum.

    Advance on diagonals i+j=length to keep only two frontiers. Store each
    attaining role word as a bit string of known length. A prefix with the
    same two queue sizes, last role and switch count has the same possible
    continuations, whatever its earlier order.
    """
    n = len(items)
    word = [roles[i] for i in items]
    k = switches(word)
    if k <= 1 or k == n-1:
        return items, items
    q = queues(items, roles)
    size = tuple(map(len, q))
    front = {(1-word[0], word[0], 0): (0., word[0], 0., word[0])}
    for length in range(1, n):
        nxt = {}
        for (i, last, s), (lo, a, hi, b) in front.items():
            used = i, length-i
            u = q[last][used[last]-1]
            for r in (0, 1):
                if used[r] == size[r]:
                    continue
                changes = s + int(r != last)
                left = k - changes
                # Each further switch needs one further run of the other
                # role, alternating. With no switch left all rows must match r.
                same = size[r] - used[r] - 1
                other = size[1-r] - used[1-r]
                if (left < 0 or same < left//2 or other < (left+1)//2
                        or (left == 0 and other > 0)):
                    continue
                v = q[r][used[r]]
                w = z[u]*z[v]
                state = i + 1-r, r, changes
                lower, upper = lo+w, hi+w
                if state in nxt:
                    l, x, h, y = nxt[state]
                    if lower < l:
                        l, x = lower, a*2+r
                    if upper > h:
                        h, y = upper, b*2+r
                    nxt[state] = l, x, h, y
                else:
                    nxt[state] = lower, a*2+r, upper, b*2+r
        front = nxt
    assert len(front) == 1
    lo, a, hi, b = front[size[0], word[-1], k]
    result = []
    for target, code in ((lo, a), (hi, b)):
        w = [(code >> bit) & 1 for bit in reversed(range(n))]
        path = merge(q, w)
        assert queues(path, roles) == q and switches(w) == k
        assert path[0] == items[0] and path[-1] == items[-1]
        assert math.isclose(edge_sum(path, z), target, abs_tol=1e-10, rel_tol=1e-11)
        result.append(path)
    return tuple(result)


def controls():
    tested = 0
    for n in range(2, 11):
        words = defaultdict(list)
        for w in product((0, 1), repeat=n):
            if 0 < sum(w) < n:
                words[sum(w), w[0], w[-1], switches(w)].append(w)
        x = [(i*i + 7*i + 3) % 17 for i in range(n)]
        z = [v-statistics.fmean(x) for v in x]
        ix = tuple(range(n))
        for alternatives in words.values():
            for w in alternatives:
                q = queues(ix, w)
                brute = [edge_sum(merge(q, labels), z) for labels in alternatives]
                low, high = [edge_sum(p, z) for p in paths(ix, w, z)]
                assert abs(min(brute)-low) < 1e-9 and abs(max(brute)-high) < 1e-9
                tested += 1
    print("Exhaustive checks passed on", tested, "binary sequences")


def evaluate(key, events):
    day, unit, kind, clicks = key
    n = len(events)
    z, Q = centered(events)
    timed = tuple(range(n))
    by_key = sorted(timed, key=lambda i: events[i].key)
    role = [e.role for e in events]
    key_roles = [role[i] for i in by_key]
    flags = (queues(by_key, role) == queues(timed, role),
             role[0] == key_roles[0] and role[-1] == key_roles[-1],
             switches(role) == switches(key_roles))
    low, high = paths(timed, role, z)
    bins = [int((e.time-events[0].time)//10) for e in events]
    tight = [[], []]
    for _, run in groupby(timed, key=lambda i: bins[i]):
        for dest, path in zip(tight, paths(tuple(run), role, z)):
            dest.extend(path)
    for path in tight:
        assert queues(path, role) == queues(timed, role)
        assert switches([role[i] for i in path]) == switches(role)
        assert [bins[i] for i in path] == bins
    orders = timed, by_key, low, high, *tight
    scores = [1/n + edge_sum(order, z)/Q for order in orders]
    actual, _, lo, hi, blo, bhi = scores
    tol = 1e-10
    assert lo <= blo+tol and blo <= actual+tol and actual <= bhi+tol and bhi <= hi+tol
    if all(flags):
        assert lo-tol <= scores[1] <= hi+tol
    return (day.isoformat(), unit, kind, clicks, n, switches(role), len(set(bins)),
            *scores), orders, bins, flags


def report(rows):
    units = defaultdict(list)
    for row in rows:
        day = row[0] if row[0] != "2015-04-01" else "2015-03-31"
        units[day].append(row[7:])
    print("Units", len(units))
    if not units:
        print("No eligible unit, inconclusive")
        return
    by_unit = [[statistics.fmean(values) for values in zip(*group)]
               for group in units.values()]
    print("Score, mean, omit-one min and max, positive units")
    summary = {}
    for label, x in zip(SCORES, zip(*by_unit)):
        mean = statistics.fmean(x)
        deletions = [statistics.fmean(x[:i]+x[i+1:]) for i in range(len(x)) if len(x)>1]
        low, high = (min(deletions), max(deletions)) if deletions else (math.nan, math.nan)
        summary[label] = mean, low, high
        print(f"{label:10s} {mean: .8f} {low: .8f} {high: .8f}", sum(y > 0 for y in x))
    for j, label in ((9, "merge"), (11, "ten seconds")):
        print(label, "cells spanning zero", sum(r[j] < -1e-9 and r[j+1] > 1e-9 for r in rows))
    if len(units) < 8:
        print("Inconclusive, fewer than eight units")
    elif max(summary["low"]) < -1e-9 and min(summary["high"]) > 1e-9:
        print("Both signs attainable including all omissions")
    else:
        print("Both-sign prediction failed")


def save(directory, cases):
    directory.mkdir(exist_ok=False)
    with (directory/"cells.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["date", "unit", "type", "clicks", "n", "switches", "bins", *SCORES])
        for row, *_ in cases:
            writer.writerow(row)
    with (directory/"events.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["date", "key", "rline", "cline", "role", "bin"])
        for row, events, _, bins in cases:
            for e, b in zip(events, bins):
                writer.writerow([row[0], e.key, e.rline, e.cline, e.role, b])
    with (directory/"orders.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["date", "rank", *SCORES])
        for row, events, orders, _ in cases:
            for rank, ids in enumerate(zip(*orders), 1):
                writer.writerow([row[0], rank, *(events[i].key for i in ids)])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("roles", type=Path)
    ap.add_argument("calls", type=Path)
    ap.add_argument("directory", type=Path, nargs="?")
    args = ap.parse_args()
    if not __debug__:
        raise SystemExit("Please enable assertions")
    controls()
    selected = roster(read(args.roles, R), read(args.calls, C),
                      read(Path("tools/coda-pairs.csv"), PAIRS))
    cases, checks = [], []
    for key, events in selected:
        row, orders, bins, flags = evaluate(key, events)
        checks.append((*flags, all(flags)))
        cases.append((row, events, orders, bins))
    print("Key preserves queues, role endpoints, switch count, all",
          *[sum(v) for v in zip(*checks)])
    report([x[0] for x in cases])
    if args.directory:
        save(args.directory, cases)


if __name__ == "__main__":
    main()

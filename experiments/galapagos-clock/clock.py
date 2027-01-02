"""Count disjoint matched comparisons, granting arbitrary coda times. See plan.md."""
import csv
import sys
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, count
from math import comb
from pathlib import Path
from typing import NamedTuple


S03 = "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
S1645E = "1c17b2209f71e93c7dde938efbfdc4c54fa8c6fc98ccc492d0d3bcfc3c398a18"


def verified(path, expected):
    raw = Path(path).read_bytes()
    if sha256(raw).hexdigest() != expected:
        raise ValueError(f"Wrong version of {path}")
    return list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))


def calls(rows):
    by_day = defaultdict(list)
    for row in rows:
        day = datetime.strptime(row["date"], "%Y%m%d").date()
        gaps = tuple(Decimal(row[f"ICI{i}"]) for i in range(1, 26) if row[f"ICI{i}"])
        by_day[day].append((row["autovbycoda"], gaps))
    return by_day


def suspect(records):
    bad = {k for k, (_, g) in enumerate(records) if any(x < Decimal(".015") for x in g)}
    for (j, (_, g)), (k, (_, h)) in combinations(enumerate(records), 2):
        if len(g) == len(h) and all(abs(x-y) <= Decimal(".002") for x, y in zip(g, h)):
            bad.update([j, k])
    return bad


def supply(records, same_count=True, clean=False):
    drop = suspect(records) if clean else set()
    strata = defaultdict(Counter)
    for k, (vowel, gaps) in enumerate(records):
        if k not in drop:
            strata[len(gaps)+1 if same_count else 0][vowel] += 1
    return sum(min(v["a"], v["i"]) for v in strata.values())


class Scan(NamedTuple):
    adults: int
    social: bool | None
    positive: bool
    began: datetime
    ended: datetime
    boundary: datetime


def scans(rows):
    bins = defaultdict(list)
    for row in rows:
        t = datetime.fromisoformat(row["interval_start"])
        end = datetime.fromisoformat(row["interval_end"])
        assert t.date().isoformat() == row["Date"] and end == t + timedelta(minutes=5)
        assert not (t.minute % 5 or t.second or t.microsecond)
        bins[t].append(row)
    by_day = defaultdict(dict)
    for t, group in bins.items():
        state = [r["Behaviour.state"] for r in group if r["Behaviour.state"] != "NA"]
        adults = [int(r["Ad"]) for r in group]
        flukes = [int(r["fluke_ups"]) for r in group]
        by_day[t.date()][12*t.hour + t.minute//5] = Scan(
            max(adults), any("Soc" in v for v in state) if state else None,
            any(x > 0 for x in flukes),
            min(datetime.fromisoformat(r["Date.time.began.f"]) for r in group),
            max(datetime.fromisoformat(r["Date.time.ended.f"]) for r in group),
            t + timedelta(minutes=5))
    return by_day


def candidate_pairs(day, match=True, max_lag=12, allow_positive=False, guard=False):
    eligible = {}
    stats = Counter(bins=len(day))
    for t, cue in sorted(day.items()):
        nxt = day.get(t+1)
        if nxt is None:
            stats["no_next"] += 1
        elif match and cue.social is None:
            stats["unknown"] += 1
        elif not allow_positive and cue.positive:
            stats["already_positive"] += 1
        elif guard and not (cue.ended <= cue.boundary <= nxt.began):
            stats["straddling"] += 1
        else:
            eligible[t] = nxt.positive
            stats["positive" if nxt.positive else "zero"] += 1
    edges = [(t, u) for t, u in combinations(eligible, 2)
             if 2 <= u-t <= max_lag and eligible[t] != eligible[u]
             and (not match or day[t][:2] == day[u][:2])]
    stats["edges"] = len(edges)
    return edges, stats


def packing(edges):
    """At each start, retain the best total per pattern of occupied future bins."""
    if not edges:
        return 0
    masks = defaultdict(list)
    for t, u in edges:
        masks[t].append(3 | (3 << (u-t)))  # two adjacent pairs of bits
    best = {0: 0}
    for t in range(min(masks), max(masks)+1):
        advance = defaultdict(int)
        for used, total in best.items():
            for mask in [0, *masks.get(t, [])]:  # zero means skip this start
                if not (mask & used):
                    key = (used | mask) >> 1
                    advance[key] = max(advance[key], total + (mask != 0))
        best = advance
    return max(best.values())


def power(n, percent=65):
    """Best randomized 5% test of 50% versus percent. Exact integer masses."""
    # Units of 1/(20 * 2**n) under the null.
    left, hits = 2**n, 0
    for k in range(n, -1, -1):
        take = min(left, 20*comb(n, k))
        hits += take * percent**k * (100-percent)**(n-k)
        left -= take
        if not left:
            return Fraction(hits, 20 * 100**n)
    raise AssertionError


def main(call_file, scan_file):
    a, b = verified(call_file, S03), verified(scan_file, S1645E)
    codas, days = calls(a), scans(b)
    assert codas.keys() <= days.keys()
    print("Calls, days, labels", len(a), len(codas), dict(Counter(r["autovbycoda"] for r in a)))
    print("Behaviour rows, days, bins", len(b), len(days), sum(map(len, days.values())))
    print("Rows in hygiene screen", sum(len(suspect(c)) for c in codas.values()))
    print("day         calls   a   i  supply  bins zero pos edges  packed joint")
    totals, counts, caps = Counter(), Counter(), {}
    for d, c in sorted(codas.items()):
        labels = Counter(v for v, _ in c)
        edges, s = candidate_pairs(days[d])
        total, limit = supply(c), packing(edges)
        caps[d] = min(total, limit)
        print(d, *(f"{v:3d}" for v in (len(c), labels["a"], labels["i"], total,
                                       s["bins"], s["zero"], s["positive"],
                                       s["edges"], limit, caps[d])))
        totals.update(s)
        counts.update(supply=total, behaviour=limit, primary=caps[d],
                      hygiene=min(supply(c, clean=True), limit),
                      any_count=min(supply(c, same_count=False), limit))
        for label, options in [("no_state_or_adults", dict(match=False)),
                               ("30_min", dict(max_lag=6)),
                               ("positive_cue_allowed", dict(allow_positive=True)),
                               ("boundary_guard", dict(guard=True))]:
            relaxed, _ = candidate_pairs(days[d], **options)
            counts[label] += min(total, packing(relaxed))
    print("Shared days, exclusion in order", dict(sorted(totals.items())))
    largest = max(caps, key=caps.get)
    print("Largest contribution (first tie)", largest, caps[largest])
    counts["omit_largest"] = counts["primary"] - caps[largest]
    counts["one_per_day"] = sum(v > 0 for v in caps.values())
    counts["all_behaviour"] = sum(packing(candidate_pairs(x)[0]) for x in days.values())
    print("Design                   n  power at 60%, 65%, 75%")
    for label, n in counts.items():
        print(f"{label:22} {n:3}", *(f"{float(power(n, p)):.6f}" for p in (60, 65, 75)))
    for p in (60, 65, 75):
        n = next(n for n in count() if power(n, p) >= Fraction(4, 5))
        print(f"{p}% needs {n}: {float(power(n-1,p)):.6f} -> {float(power(n,p)):.6f}")


if __name__ == "__main__":
    main(*sys.argv[1:])

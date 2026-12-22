"""Sign-blind panel screen, two separate decisions. See README before use."""
import csv
import sys
from collections import defaultdict
from fractions import Fraction as Q
from math import log, prod
from statistics import mean

FIELDS = "group visit scheduled_s usable_s annotated_s pairs unequal abs_sum_ms".split()


def screen(reader):
    groups = defaultdict(list)
    seen = set()
    n = different = scheduled = usable = annotated = 0
    for row in reader:
        if set(row) != set(FIELDS) or any(v is None or not v.strip() for v in row.values()):
            raise ValueError("One complete row per attempted group visit is required")
        group, visit = (row[f].strip() for f in FIELDS[:2])
        if (group, visit) in seen:
            raise ValueError("Duplicate group and visit")
        seen.add((group, visit))
        s, u, a = [Q(row[f]) for f in FIELDS[2:5]]
        m, k = [int(row[f]) for f in FIELDS[5:7]]
        total = Q(row["abs_sum_ms"])
        if (not 0 <= a <= u <= s or s <= 0 or (m and a == 0)
                or not 0 <= k <= m or not 0 <= total <= 2000*k or (k and total == 0)):
            raise ValueError("Check coverage, pair counts or the sum in milliseconds")
        scheduled += s
        usable += u
        annotated += a
        n += m
        different += k
        g = groups[group]
        if m:
            g.append(total/(1000*m))
    if not seen:
        raise ValueError("No visits recorded")
    active = [mean(v) for v in groups.values() if v]
    supported = n >= 10 and len(active) >= 5
    stats = dict(scheduled_visits=len(seen), scheduled_groups=len(groups), contributing=len(active),
                 empty_visits=len(seen)-sum(map(len, groups.values())), pairs=n, unequal=different,
                 scheduled_h=round(float(scheduled/3600), 6), usable_h=round(float(usable/3600), 6),
                 annotated_h=round(float(annotated/3600), 6),
                 per_annotated_h=round(float(3600*n/annotated), 6) if annotated else "NA",
                 enough_support=supported)
    for t in (0, 100):
        cap = prod(1+Q(9, 20)*(x-Q(t, 1000)) for x in active)
        stats[f"log_max_{t}"] = round(log(cap.numerator)-log(cap.denominator), 9)
        stats[f"possible_{t}"] = supported and cap >= 20
    return stats


def read(stream):
    r = csv.DictReader(stream)
    if r.fieldnames != FIELDS:
        raise ValueError("Expected CSV header "+",".join(FIELDS))
    return screen(r)


if __name__ == "__main__":
    for field, value in read(sys.stdin).items():
        print(field, value)
    print("False rules out this test on fixed counts and magnitudes. True does not predict success.")

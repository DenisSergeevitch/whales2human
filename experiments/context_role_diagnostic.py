"""Post hoc check of the original T-92 --details --transfer output."""
import json
import math
import statistics as st
import sys
from collections import defaultdict

DEVELOPMENT = {"061", "078", "085", "090", "106", "119"}
TRANSFER = {"103", "140", "143"}


def scores(row):
    k = row["target"]
    # The first two classes are wearer starts. The remaining two pool other starts.
    wearer = k < 2
    bag, order = row["bag"], row["order"]
    p, q = sum(bag[:2]), sum(order[:2])
    role = math.log2(q / p if wearer else (1 - q) / (1 - p))
    joint = math.log2(order[k] / bag[k])
    return (role, joint - role, joint, (p - wearer)**2 - (q - wearer)**2,
            int((p >= 0.5) == wearer), int((q >= 0.5) == wearer))


def summarize(observations):
    return [st.mean(col) for col in zip(*observations)]


def report(name, rows, dates, expected):
    stage = [r for r in rows if r["day"] in dates]
    by_day = defaultdict(list)
    for row in stage:
        if row["target"] is not None:
            by_day[row["day"]].append(scores(row))
    pooled = [v for group in by_day.values() for v in group]
    assert (len(pooled), len(stage)) == expected and set(by_day) == dates
    print(name, len(pooled), "/", len(stage))
    print("day count role timing joint Brier BagHits OrderHits omittedRole")
    days = {d: summarize(group) for d, group in sorted(by_day.items())}
    for d, v in days.items():
        omitted = st.mean(m[0] for other, m in days.items() if other != d)
        hits = [sum(v[i] for v in by_day[d]) for i in (4, 5)]
        print(d, len(by_day[d]), *(f"{x:+.6f}" for x in v[:4]), *hits, f"{omitted:+.6f}")
    print("equal-date gains", *(f"{x:+.6f}" for x in summarize(days.values())[:4]))
    print("pooled role gain", f"{summarize(pooled)[0]:+.6f}",
          "hits Bag, Order", *(sum(v[i] for v in pooled) for i in (4, 5)))


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as stream:
        rows = [json.loads(line) for line in stream if line.startswith("{")]
    assert len(rows) == len({r["id"] for r in rows}) == 206
    report("Development", rows, DEVELOPMENT, (142, 155))
    report("Transfer", rows, TRANSFER, (42, 51))

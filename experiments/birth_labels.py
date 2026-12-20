"""T-88: reconstruct S05 numbers from annotation timing, without a voice column."""
import argparse
from bisect import bisect_right
from collections import defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from itertools import accumulate
from pathlib import Path

SHA = "a5be2fc8c5f35efd3b5f815de7c9fcd4791e1e1e1e7eda8c116e399372f1e5b7"


def ns(text):
    return round(Decimal(text or "0") * 1_000_000_000)


def timings(path, convert=ns):
    """Use full spans, including gaps after internal zeros, only for this audit."""
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Expected the pinned S05 Haifa CSV")
    recordings = defaultdict(list)
    with path.open(encoding="utf-8-sig", newline="") as stream:
        for row, d in enumerate(csv.DictReader(stream), 2):
            gaps = [convert(d[f"ICI{i}"] or "0") for i in range(1, 40)]
            while gaps and not gaps[-1]:
                gaps.pop()
            times = tuple(accumulate(gaps, initial=convert(d["TfS"])))
            recordings[d["Recording"]].append((times[0], row, times))
    return {rec: sorted(items) for rec, items in recordings.items()}


def reconstruct(events, *, touching=True, count=False, cutoff=None):
    """Only inputs: start time, row number (break ties) and marked click times."""
    active = []
    for start, row, times in events:
        if cutoff is not None and start > cutoff:
            break
        active = [(end, k) for end, k in active if end > start or (touching and end == start)]
        number = 1 + (len(active) if count else max((k for _, k in active), default=0))
        last = times[-1] if cutoff is None else times[bisect_right(times, cutoff)-1]
        active.append((last, number))
        yield row, number


def labels(records, **options):
    return dict(pair for events in records.values() for pair in reconstruct(events, **options))


def audit(records, path):
    computed = {}
    for touching in (False, True):
        for count in (False, True):
            computed[touching, count] = labels(records, touching=touching, count=count)
    reverse = {rec: sorted(events, key=lambda x: (x[0], -x[1])) for rec, events in records.items()}
    reversed_ties = labels(reverse)
    # Arithmetic sensitivity: retain the decimal tails, or round both endpoints.
    full = timings(path, Decimal)
    rounded = {rec: [(round(start, 6), row, (round(times[-1], 6),))
                     for start, row, times in events] for rec, events in full.items()}
    raw_labels = labels(full)
    micro_labels = labels(rounded)
    # Read the comparison column only after generating the numbers.
    with path.open(encoding="utf-8-sig", newline="") as stream:
        marked = {row: int(d["SegmentWhale"]) for row, d in enumerate(csv.DictReader(stream), 2)}
    for (touching, count), prediction in computed.items():
        misses = [i for i in marked if marked[i] != prediction[i]]
        print("count" if count else "max", "inclusive" if touching else "strict",
              "matches", len(marked)-len(misses), "of", len(marked), "first misses", misses[:5])
    print("Unrounded decimal misses:", [i for i,k in marked.items() if raw_labels[i] != k])
    print("Microsecond endpoint misses:", [i for i,k in marked.items() if micro_labels[i] != k])
    print("Reverse tied starts, matches:", sum(reversed_ties[i] == k for i, k in marked.items()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    audit(timings(args.csv), args.csv)

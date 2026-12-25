"""T-742. Independent exact-fraction parser and interval dynamic programming."""
import csv
import sys
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from io import TextIOWrapper
from pathlib import Path
from zipfile import ZipFile


def count(events, offset):
    # Index a clock by its minutes, using rational seconds throughout.
    bins = defaultdict(int)
    for x in events:
        for clock, shift in enumerate([0, offset]):
            index = (x-shift)//60
            bins[clock, index*60+shift] += 1
    observed = sum(n >= 2 for n in bins.values())
    if not bins:
        return 0, 0
    # Deduplicate geometric edges only. On aligned grids there are
    # two observations for a single bin and both constrain the path.
    earliest = min(t for k,t in bins)
    end = max(t for k,t in bins)
    starts = sorted({60*k+s for k in range(earliest//60-2,end//60+3)
                     for s in (0,offset)})
    previous = {0: 0}
    span = 2 if offset else 1
    for i in range(1, len(starts)):
        next_cost = {}
        for last, cost in previous.items():
            for bit in [0, 1]:
                score = cost
                if i >= span:
                    edge = starts[i]-60
                    hits = bit+last if span == 2 else bit
                    clocks = [0, 1] if not offset else [int(edge%60 != 0)]
                    if any(bool(bins.get((k, edge))) != bool(hits) for k in clocks):
                        continue
                    score += len(clocks)*int(hits > 1)
                next_cost[bit] = min(next_cost.get(bit, 10**9), score)
        previous = next_cost
    floor = min(previous.values())
    assert floor <= observed
    return observed, floor


def main(path):
    if sha256(path.read_bytes()).hexdigest() != (
            "2b11e1a81e552916a49a3a494ad588dddaa992a8d728b25bd2f1cdc9897b7be5"):
        raise ValueError("S101B")
    rows = defaultdict(list)
    with ZipFile(path) as z, z.open("IsojunnoMiller_2018_btab.csv") as raw:
        table = csv.reader(TextIOWrapper(raw))
        keys = next(table)
        pos = [keys.index(s) for s in ("ind", "sfromtot", "filtBool1")]
        for row in table:
            tag, stamp, passed = (row[i] for i in pos)
            if tag.startswith("sw") and stamp != "NA":
                rows[tag].append((Fraction(stamp), passed == "TRUE"))
    for fine, phase in [(False, "35.2"), (False, "0"), (False, "10"),
                        (False, "20"), (False, "30"), (True, "35.2")]:
        values = {tag: count({t for t, keep in records if keep or not fine}, Fraction(phase))
                  for tag, records in rows.items()}
        print("fine", fine, "phase", phase, "observed/minimum", *map(sum, zip(*values.values())),
              "pass", sum(b > 0 and 2*f >= b for b, f in values.values()),
              "informative", sum(b > 0 for b, _ in values.values()))
        if not fine and phase == "35.2":
            for tag, (known, lower) in sorted(values.items()):
                print(tag, known, lower)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

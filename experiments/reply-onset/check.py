import ast
import csv
import statistics
import sys
from collections import defaultdict
from decimal import Decimal as D
from math import isclose

with open(sys.argv[1]) as stream:
    data = dict(enumerate(csv.DictReader(stream), 2))
focal = defaultdict(list)
for i, r in data.items():
    if r["Whale"] == "1":
        focal[r["Tag"], r["REC"]].append(i)

gains = defaultdict(list)
responses = set()
seen = set()
hits = 0
with open(sys.argv[2]) as stream:
    for line in stream:
        if not line.startswith("case "):
            continue
        prefix, numbers = line.rsplit(" ", 8)[0], line.rsplit(" ", 8)[1:]
        _, tag, index, first, second, marked = prefix.split(maxsplit=5)
        row = int(index)
        assert row not in seen
        seen.add(row)
        a = data[row]
        assert a["Tag"] == tag and D(a["Focal"]) == 0
        start = D(a["TsTo"])
        gap = D(a["ICI1"])
        decision = start + gap + D(".1")
        starts = sorted((D(data[k]["TsTo"]), k) for k in focal[tag, a["REC"]])
        previous = [k for t, k in starts if t < start][-2:]
        assert previous == [int(first), int(second)]
        distances = [abs(D(data[k]["ICI1"])-gap) for k in previous]
        cue = max(-1, min(1, 20*(distances[0]-distances[1])))
        assert isclose(float(cue), float(numbers[1]), abs_tol=1e-7)
        future = [k for t, k in starts if decision < t <= decision+2]
        assert future == ([] if marked == "-" else ast.literal_eval(marked))
        responses.update(future)
        y = int(bool(future))
        assert y == int(numbers[0])
        hits += y
        base, full, shifted = map(float, numbers[2:5])
        odds = base/(1-base)
        assert isclose(full/(1-full), odds*float((D(".4")*D(cue)).exp()), rel_tol=1e-5)
        gains[tag].append((base-y)**2-(full-y)**2)

means = [statistics.mean(values) for values in gains.values()]
assert (len(seen), hits, len(means)) == (308, 143, 7)
assert abs(statistics.mean(means)-.00616453) < 1e-7
print(len(seen), hits, len(responses), "distinct response rows", statistics.mean(means))

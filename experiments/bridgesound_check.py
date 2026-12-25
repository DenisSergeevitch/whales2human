"""Independent exact-fraction reconstruction from S03. No fitting code imported."""
from collections import Counter, defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys


def average(values):
    return sum(values, F(0))/len(values)


def predictions(s, training):
    neighbors = [w for w in training if w[1::2] == s[1::2]]
    base = F(1+sum(w[2] == "a" for w in neighbors), 2+len(neighbors))

    def update(group):
        return (sum(w[2] == "a" for w in group)+8*base)/(len(group)+8)

    count = update([w for w in neighbors if sorted(w[::4]) == sorted(s[::4])])
    order = update([w for w in neighbors if w[::4] == s[::4]])
    return base, count, order


source = Path(sys.argv[1])
assert sha256(source.read_bytes()).hexdigest() == "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
with source.open(encoding="utf-8-sig") as f:
    data = list(csv.reader(f))[1:]
days = sorted({row[12] for row in data})
assert len(days) == 23
items = {i: (row[12], row[1][:5]) for i, row in enumerate(data, 2)
         if len(row[1]) >= 5 and all(c in "ai" for c in row[1][:5])}
train = [word for d, word in items.values() if d in days[:12]]
left = {i: pair for i, pair in items.items() if pair[0] in days[12:]}
print("train, test", len(train), len(left))
byday = {k: defaultdict(list) for k in ("all", "inner-disagree", "outer-disagree")}
mutable = defaultdict(list)
with open(sys.argv[2]) as f:
    for row in csv.DictReader(f, delimiter="\t"):
        d, s = left.pop(int(row["line"]))
        assert row["day"].replace("-", "") == d
        assert row["pair"] == s[1::2] and row["outer"] == s[::4]
        y = int(s[2] == "a")
        assert int(row["target"]) == y
        p = predictions(s, train)
        for key, value in zip(("adjacent", "count", "ordered"), p):
            assert abs(float(value)-float(row[key])) < 1e-14
        errors = [(v-y)**2 for v in p]
        byday["all"][d].append(errors)
        if s[1] != s[3]:
            byday["inner-disagree"][d].append(errors)
        if s[0] != s[4]:
            byday["outer-disagree"][d].append(errors)
            mutable[d, s[1::2]].append((p[2], y))
        else:
            assert p[1] == p[2]
assert not left
for name, groups in byday.items():
    daily = [list(map(average, zip(*v))) for v in groups.values()]
    b, c, o = map(average, zip(*daily))
    print(name, sum(map(len, groups.values())), len(groups), *map(float, (b, c, o)))
    if name == "all":
        print("fraction of initial gain from counts", float((b-c)/(b-o)))

# Additional numerical check of the orientation shuffle. For each date
# and inner pair, exactly enumerate placements of one of the two scores.
# The sum of squared predictions is constant, so only y times p varies.
support = Counter({F(0): 1})
for (day, pair), cases in mutable.items():
    values = Counter(p for p, y in cases)
    if len(values) < 2:
        continue
    lo, hi = sorted(values)
    observed = sum(y for p, y in cases if p == hi)
    scale = (hi-lo)/len(byday["outer-disagree"][day])
    one = Counter((sum(cases[j][1] for j in indices)-observed)*scale
                  for indices in combinations(range(len(cases)), values[hi]))
    advanced = Counter()
    for a, u in support.items():
        for b, v in one.items():
            advanced[a+b] += u*v
    support = advanced
tail = sum(count for v, count in support.items() if v >= 0)
print("exact shuffle as good or better", tail, support.total(), tail/support.total())

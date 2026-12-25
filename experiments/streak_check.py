"""Separate S03 recount with exact fractions and a direct prefix lookup."""
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import sys


path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
with path.open(encoding="utf-8-sig") as f:
    source = list(csv.reader(f))[1:]
days = sorted({r[12] for r in source})
assert len(days) == 23
valid = {i: (r[12], r[1][:5]) for i, r in enumerate(source, 2)
         if len(r[1]) >= 5 and all(x in "ai" for x in r[1][:5])}
train = [word for day, word in valid.values() if day < days[12]]
later = {line: item for line, item in valid.items() if item[0] >= days[12]}
assert len(train) == 213


def size(word):
    return len(word[:4])-len(word[:4].rstrip(word[3]))


def p(words, prior=Fraction(1, 2), k=2):
    return (sum(w[4] != w[3] for w in words)+k*prior)/(len(words)+k)


losses = {d: [] for d in days[12:]}
with open(sys.argv[2]) as f:
    for row in csv.DictReader(f, delimiter="\t"):
        day, word = later.pop(int(row["line"]))
        pair, run, y = word[2:4], size(word), int(word[4] != word[3])
        assert day == row["date"].replace("-", "") and pair == row["pair"]
        assert run == int(row["run"]) and y == int(row["switch"])
        matches = [w for w in train if w[2:4] == pair]
        b = p(matches)
        r = b if run == 1 else p([w for w in matches if size(w) == run], b, 8)
        assert abs(float(p(train))-float(row["pooled"])) < 1e-14
        assert abs(float(b)-float(row["baseline"])) < 1e-14
        assert abs(float(r)-float(row["refined"])) < 1e-14
        losses[day].append((run, (y-p(train))**2, (y-b)**2, (y-r)**2))
assert not later
for lo in (1, 2):
    daily = [[r for r in calls if r[0] >= lo] for calls in losses.values()]
    print(sum(map(len, daily)), len(daily), "pooled pair run",
          *[fmean(fmean(r[i] for r in calls) for calls in daily) for i in (1, 2, 3)])

"""Independent location check, matching only the six possible code strings."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import sys

path = Path(sys.argv[1])
assert sha256(path.read_bytes()).hexdigest() == "7836c5e6c051927f2f4ead31414ad3250603664ceaadcb43edde3c5aa34c638d"
with path.open(encoding="utf-8-sig") as f:
    rows = list(csv.reader(f))[1:]
cut = sorted({r[12] for r in rows})[12]
patterns = {a*i+b*(4-i): (a+b, i) for a, b in ("ai", "ia") for i in (1, 2, 3)}
train, test = defaultdict(Counter), {}
for line, row in enumerate(rows, 2):
    gaps = [Decimal(v or "0") for v in row[13:16]]
    if row[1][:4] in patterns and min(gaps) > 0:
        k, pos = patterns[row[1][:4]]
        if row[12] < cut:
            train[k].update([pos])
        else:
            test[line] = row[12], k, pos, gaps
summary = defaultdict(list)
with open(sys.argv[2]) as f:
    for row in csv.DictReader(f, delimiter="\t"):
        d, k, pos, g = test.pop(int(row["line"]))
        assert k == row["direction"] and pos == int(row["transition"])
        assert d == row["date"].replace("-", "")
        mode = [j for j, n in train[k].items() if n == max(train[k].values())]
        scores = [(pos in mode)/len(mode), (g[pos-1] == max(g))/g.count(max(g)),
                  (g[pos-1] == min(g))/g.count(min(g))]
        assert scores == [float(row[key]) for key in ("mode", "longest", "shortest")]
        summary[d].append(scores)
assert not test
print(sum(map(len, summary.values())), len(summary), "mode longest shortest")
print(*map(fmean, zip(*[list(map(fmean, zip(*v))) for v in summary.values()])))

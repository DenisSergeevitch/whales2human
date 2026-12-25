"""A second count from final.csv, without the code of luck.py and without packages. python3 second.py"""
import csv
from math import comb, sqrt
from pathlib import Path
from statistics import NormalDist

T5 = 3.1634                                                  # Student's t, 5 degrees of freedom, 98.75%
f = lambda v: float(v.strip("<>="))
L = [r for r in csv.DictReader(open(Path(__file__).parent / "final.csv")) if (r["question"], r["planned"]) == ("listener", "yes") and r["p"] != "none"]
D = []
for r in L:
    lim, two, p = .05 if r["limit"] == "none" else f(r["limit"]), r["sides"] == "two", f(r["p"])
    z = None
    if not two:
        z = p
    elif r["direction"] != "unclear":
        z = p / 2 if r["direction"] == "predicted" else 1 - p / 2
    z = None if z is None else NormalDist().inv_cdf(1 - min(max(z, .0005), .9995))
    D.append((r["recordings"], p <= lim and r["direction"] != "opposite", lim / 2 if two else lim, z))
kinds = sorted({d[0] for d in D})


def span(pick):
    v = [(d[0], pick(d)) for d in D if pick(d) is not None]
    mean = lambda x: sum(b for _, b in x) / len(x)
    out = [mean([q for q in v if q[0] != k]) for k in kinds]
    m = sum(out) / len(out)
    h = T5 * sqrt((len(out) - 1) / len(out) * sum((o - m) ** 2 for o in out))
    return mean(v), mean(v) - h, mean(v) + h


k, n, luck = sum(d[1] for d in D), len(D), [d[2] for d in D]
print(f"{n} tests, {k} passed, luck {sum(luck):.2f}, {len(kinds)} kinds of recording")
print("passes less luck, in 100: %+.1f (%+.1f to %+.1f)" % tuple(100 * x for x in span(lambda d: d[1] - d[2])))
print("lean, sd: %+.2f (%+.2f to %+.2f)" % span(lambda d: d[3]))
for x in kinds:
    print(f"   {x:9s} {sum(d[0] == x for d in D):3d} tests, {sum(d[1] for d in D if d[0] == x)} passed, luck {sum(d[2] for d in D if d[0] == x):.5f}")
chance = [1.]
for a in luck:
    chance = [(chance[i] if i < len(chance) else 0) * (1 - a) + (chance[i - 1] * a if i else 0) for i in range(len(chance) + 1)]
print(f"chance of {k} or more if no test had anything to find and all were independent: {sum(chance[k:]):.0e}")
for q in (.08, .10, .12, .13, .15):
    print(f"   the same if a test passed by mistake in {q:.0%}: {sum(comb(n, i) * q ** i * (1 - q) ** (n - i) for i in range(k, n + 1)):.3f}")

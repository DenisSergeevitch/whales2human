"""Independent exact check by paths through endpoint ranks."""
import csv
from fractions import Fraction as Q
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SOURCE = HERE.parent / "six-in-mixtures"


def read(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def ranks(indices):
    result = {}
    for j in indices:
        result[j] = 1 + max((v for i, v in result.items() if abs(i-j) >= 6), default=0)
    return result


def combine(options):
    # Number of paths, total saving, least and greatest (saving, path).
    n, total, low, high = zip(*options)
    return sum(n), sum(total), min(low), max(high)


def extend(state, delta, suffix):
    n, total, (a, left), (b, right) = state
    return n, total+n*delta, (a+delta, left+suffix), (b+delta, right+suffix)


def solve(data, baseline, c):
    forward = ranks(sorted(data))
    backward = ranks(sorted(data, reverse=True))
    m = max(forward.values())
    states = {(-6, 0): (1, 0, (0, ()), (0, ()))}
    for rank in range(1, m+1):
        layer = {}
        for j, (p, d, y) in data.items():
            if forward[j] != rank or backward[j] != m+1-rank:
                continue
            cost = ((c-y)**2, (d-y)**2, 0)[baseline] - (p-y)**2
            for (prev, k), state in states.items():
                if j-prev >= 6:
                    layer.setdefault((j, k+y), []).append(extend(state, cost, (j,)))
        states = {key: combine(group) for key, group in layer.items()}
    n, total, low, high = combine(
        extend(state, Q(k*(m-k), m) if baseline == 2 else 0, ())
        for (_, k), state in states.items())
    for score, path in (low, high):
        assert len(path) == m and all(b-a >= 6 for a, b in zip(path, path[1:]))
        rate = Q(sum(data[j][2] for j in path), m)
        assert score == sum(((c, d, rate)[baseline]-y)**2 - (p-y)**2
                            for p, d, y in (data[j] for j in path))
    return m, n, low, high, total/(n*m)


train = read(SOURCE/"counts.csv")
constant = mean(Q(r["intact"]+"/"+r["histories"]) for r in train if r["mode"] == "main")
rows = read(SOURCE/"outcomes.csv")
checks = read(HERE/"ranges.csv")
assert len(checks) == 18 and len(rows) == 1073
expected = [[], [], []]
print("clip,min_hindsight_endpoints,max_hindsight_endpoints")
for i, check in enumerate(checks, 1):
    assert i == int(check["clip"])
    data = {int(r["j"]): (Q(r["P"]), int(r["D"]), int(r["intact"]))
            for r in rows if int(r["clip"]) == i}
    for b, label in enumerate(("C", "D", "oracle")):
        m, n, low, high, uniform = solve(data, b, constant)
        assert (m, n) == (int(check["size"]), int(check["choices"]))
        for key, (score, path) in zip(("_low", "_high"), (low, high)):
            assert f"{float(score/m):.7f}" == check[label+key]
        expected[b].append(uniform)
    print(i, *(" ".join(map(str, path)) for _, path in (low, high)), sep=",")
print("Uniform C D hindsight", *(f"{float(mean(col)):.7f}" for col in expected))

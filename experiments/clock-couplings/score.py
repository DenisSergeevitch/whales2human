"""Run from the repository root, with the S429C path as the only argument."""
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from coupling import Triangle, pair

S429C = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
SCORER = "d2da983c70e441029dc44471fbaa7e294741679bddf6a72fcdc3ab345c698b42"
MARCH = "sw15_078"
ORDER = [("sw15_078a", "sw15_078b"), ("sw15_078b", "sw15_078c"),
         ("sw15_078a", "sw15_078c"), ("sw15_078c2", "sw15_078d")]


def verify(path, expected):
    sha = hashlib.sha256()
    with open(path, "rb") as source:
        for block in iter(lambda: source.read(2**20), b""):
            sha.update(block)
    if sha.hexdigest() != expected:
        raise ValueError("SHA-256 mismatch")


def replay(path, extension=None):
    verify(path, S429C)
    verify("experiments/next_click.py", SCORER)
    sys.path.insert(0, str(Path("experiments").resolve()))
    import next_click as nc

    raw = nc.read(path, {t for e in nc.EXACT for t in e})
    roster, clicks = nc.known({k: nc.usual(t) for k, t in raw.items()})
    directions, ear = nc.setup(roster, clicks, exact=True)
    functions = nc.measures(directions, ear, clicks, np.arange(-2., 5))
    grid = nc.WRONG
    graph = Triangle(grid)
    print("directions", len(directions), "shifts", len(grid), "closed triples", len(graph.triples))
    for name in (("level", "pace") if extension is None else ("level",)):
        f = functions[name]
        v = np.array([[f(d, s) for s in [0] + grid] for d in range(len(directions))])
        sd = v[:, 1:].std(axis=1, keepdims=True)
        bad, flat = np.sum(~np.isfinite(v)), np.sum(sd == 0)
        print(name, "nonfinite", bad, "constant", flat)
        if bad or flat:
            print("abstain")
            continue
        z = (v - v[:, 1:].mean(axis=1, keepdims=True)) / sd
        audit(directions, grid, graph, z, name, extension)


def audit(directions, grid, graph, z, name, extension):
    first = len(directions) // 2
    ordinary, opposite = {}, {}
    for k, (x, y, off) in enumerate(directions[:first]):
        assert directions[first + k] == (y, x, -off)
        ordinary[x, y], opposite[x, y] = pair(z[k, 1:], z[k + first, 1:], grid)

    dates = sorted({x[:8] for x, _, _ in directions})
    assert len(dates) == 8 and len(ordinary) == 11
    true = {}
    same, rev, variances = {}, {}, {}
    for date in dates:
        edges = [edge for edge in ordinary if edge[0][:8] == date]
        same[date] = np.mean([ordinary[e] for e in edges], axis=0)
        rev[date] = np.mean([opposite[e] for e in edges], axis=0)
        true[date] = np.mean([row[0] for (x, _, _), row in zip(directions, z) if x[:8] == date])
        if date != MARCH:
            assert len(edges) == 1
            variances[date] = np.repeat(rev[date].var(), 2)
        else:
            assert set(edges) == set(ORDER)
            abc = [opposite[e] for e in ORDER[:3]]
            leaf = opposite[ORDER[-1]]
            if extension is not None:
                continue
            limits = graph.extrema(*abc)
            print("LP squared sum", *(f"{opt.cost:.9f}" for opt in limits))
            print("both LPs pass margin, nonnegativity, objective gap and dual feasibility checks")
            variances[date] = (np.array([opt.cost for opt in limits]) + leaf.var()) / 16

    if extension is not None:
        return extension(graph, true, rev, abc, leaf)

    print("date true sameSD reverseSD lowSD highSD")
    for date in dates:
        print(date, numbers(true[date], same[date].std(), rev[date].std(),
                            *np.sqrt(variances[date])))
    print("omitted true publishedRank publishedSD sameSD reverseSD lowSD highSD lowRatio highRatio")
    for dropped in [None] + dates:
        kept = [d for d in dates if d != dropped]
        n = len(kept)
        actual = np.mean([true[d] for d in kept])
        published = np.mean([same[d] for d in kept], axis=0)
        rank = 1 + int(np.sum(published >= actual))
        common = np.sqrt(sum(same[d].var() for d in kept)) / n
        reverse = np.sqrt(sum(rev[d].var() for d in kept)) / n
        bounds = np.sqrt(sum(variances[d] for d in kept)) / n
        ratios = bounds / common
        print(dropped or "none", numbers(actual), f"{rank}/{len(grid)+1}",
              numbers(published.std(), common, reverse, *bounds, *ratios))
        if dropped is None and name == "level":
            ratio = ratios[0]
            decision = "inconclusive" if abs(ratio - 1.15) <= 1e-6 else (
                "held" if ratio > 1.15 else "failed")
            print("15 percent design prediction", decision)


def numbers(*xs):
    return " ".join(f"{x:.9f}" for x in xs)


if __name__ == "__main__":
    replay(sys.argv[1])

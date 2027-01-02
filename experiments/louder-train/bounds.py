"""Minimum Hamming discrepancy for each donor coverage count."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import read, HASHES, curve  # noqa: E402
from reuse import attach, coarsen, mismatch  # noqa: E402


def common(groups):
    best = {0: 0}
    for g in groups:
        add = {}
        for level in range(1, 5):
            extra = sum(mismatch(c.pattern(), level) for c in g)
            for n, v in best.items():
                result = n + len(g)*(level <= 2)
                cost = v + extra
                if result not in add or cost < add[result]:
                    add[result] = cost
        best = add
    return best


def report(sample):
    independent = dict(enumerate(curve([c for _, c in sample])))
    assert independent == common([[c] for _, c in sample])
    shared = common(coarsen(sample))
    n = len(sample)
    for key, graph in (("host", independent), ("donor", shared)):
        lower = min(graph.values())
        for cost in (lower, lower+1, lower+(n+9)//10):
            support = {k for k, y in graph.items() if y <= cost}
            holes = sorted(set(range(min(support), max(support)+1)) - support)
            print(key, cost, "range", min(support), max(support), "holes", holes,
                  "all / some >=.8", 5*min(support) >= 4*n, 5*max(support) >= 4*n)


if __name__ == "__main__":
    for (name, hashes), root in zip(HASHES.items(), sys.argv[1:], strict=True):
        combined = [item for h, rows in read(root, hashes).items() for item in attach(root, h, rows)]
        print(name, len(combined), "middle thresholds attained")
        report(combined)

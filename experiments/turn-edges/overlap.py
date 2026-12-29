"""Recheck which chains can vary after review of T-4402."""
from fractions import Fraction
from itertools import permutations, product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from turns import Sample


def scores(roles, counts):
    patterns = [set(permutations(x)) for x in counts]
    for first, second in product(*patterns):
        remaining = (iter(first), iter(second))
        seq = [next(remaining[i]) for i in roles]
        by_role = ([], [])
        for i in range(1, len(seq)-2):
            by_role[roles[i]].append(seq[i] == seq[i+1])
        a, b = by_role
        yield Fraction(sum(a), len(a)) - Fraction(sum(b), len(b))


def main(path):
    runs = Sample(path).chains("main")[0]
    active = [len(r) for r in runs if len(r) >= 3]
    centers = sum(n-2 for n in active)
    print("Chain positions", centers-len(active), "/", centers)
    total = eligible = variable = 0
    for run in runs:
        if len(run) < 5:
            continue
        total += 1
        by_role = [[x.n for x in run if x.role == v] for v in (0, 1)]
        match = bool(set(by_role[0]) & set(by_role[1]))
        mixed = any(len(set(c)) > 1 for c in by_role)
        if match and mixed:
            eligible += 1
        outcomes = set(scores([x.role for x in run], by_role))
        if len(outcomes) > 1:
            assert match and mixed
            variable += 1
    print("Chains, both conditions, variable", total, eligible, variable)
    assert (centers, len(active), total, eligible, variable) == (174, 89, 24, 7, 2)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

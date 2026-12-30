"""Exhaustive short words. Compare the optimizer with direct strings."""
from itertools import combinations, product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from bounds import table, allocate

UNIT = lcm(*range(1, 10))


def direct(s):
    if not s:
        return 0
    changes = sum(int(s[i]) ^ int(s[i-1]) for i in range(1, len(s)))
    unlike = sum(a != b for a in s for b in s)
    return changes*UNIT - unlike*UNIT//len(s)


def step(strings, mode):
    for w in strings:
        if mode in ("flip", "mixed"):
            for i in range(len(w)):
                yield w[:i] + str(1-int(w[i])) + w[i+1:]
        if mode in ("missing", "mixed"):
            for i in range(1, len(w)):
                for bit in "01":
                    yield w[:i] + bit + w[i:]
        if mode == "remove":
            for i in range(len(w)):
                yield w[:i]+w[i+1:]


def orders(w, mask):
    if len(w) < 2:
        yield w
        return
    for s in orders(w[1:], mask[1:]):
        yield w[0]+s
    if mask[0] == "1":
        for s in orders(w[2:], mask[2:]):
            yield w[1]+w[0]+s


def check():
    count = 0
    for n in range(1, 7):
        for bits in product("01", repeat=n):
            word = "".join(bits)
            for mask in sorted({"0"*(n-1), "1"*(n-1), ("10"*3)[:n-1]}):
                for mode in ("missing", "flip", "mixed", "remove"):
                    found = table(word, mask, mode, 3, UNIT)
                    seen = set(orders(word, mask))
                    edited = seen.copy()
                    for budget in range(4):
                        # The reference allows reversals of a flip at higher
                        # budgets. Compare minima at *at most* this cost.
                        expected = min(direct(w) for w in seen)
                        got = min(v for v, _, _ in found[:budget+1])
                        assert expected == got, (word, mask, mode, budget, expected, got)
                        if budget < len(found):
                            v, witness, _ = found[budget]
                            assert witness in seen and direct(witness) == v
                        count += 1
                        if budget < 3:
                            edited = set(step(edited, mode)) - seen
                            seen.update(edited)
    # Independent cost allocation check, including nonmonotonic costs.
    costs = [[3, -2, 1], [2, 2, -1, -3], [1, 0]]
    for k, (value, witness) in enumerate(allocate(costs, 5)):
        direct_min = min(sum(costs[i][v] for i,v in enumerate(ix))
                         for ix in product(*(range(len(c)) for c in costs))
                         if sum(ix) == k)
        assert value == direct_min and sum(witness) == k
    print(count, "short-word comparisons and six allocations passed")


if __name__ == "__main__":
    check()

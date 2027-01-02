"""Test each short-case plan against exhaustive insertions, including both labels."""
from fractions import Fraction as F
from itertools import pairwise, product
from math import lcm
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from find import local


def test():
    # Each gap is short, a long gap left unchecked, or a fully checked long gap.
    unit = lcm(*range(1, 10))
    checked = trials = 0
    for labels in product("01", repeat=5):
        for pattern in product("suc", repeat=4):
            blocks = [labels[0]]
            available = 0
            for flag, x in zip(pattern, labels[1:]):
                if flag != "s":
                    if flag == "u":
                        available |= 1 << (len(blocks)-1)
                    blocks.append("")
                blocks[-1] += x
            _, get = local(blocks, unit, 4, 0)
            row = get(available)
            expected = [None]*5
            for additions in product(*[("",) if c == "c" else ("", "0", "1") for c in pattern]):
                final = [labels[0]]
                used = joins = left = 0
                for c, extra, x in zip(pattern, additions, labels[1:]):
                    if c != "s":
                        if not extra:
                            final.append("")
                        else:
                            joins |= 1 << left
                        left += 1
                    final[-1] += extra+x
                    used += bool(extra)
                value = sum(sum(a != b for a, b in pairwise(v))
                            - F(2*v.count("0")*v.count("1"), len(v)) for v in final)
                val = (value, joins)
                for k in range(used, 5):
                    if expected[k] is None or val < expected[k]:
                        expected[k] = val
                trials += 1
            for k, target in enumerate(expected):
                x = min(v for i, v in row if i <= k)
                assert (F(x >> 32, unit), x % (1 << 32)) == target
                checked += 1
    print("five-start cases", 32*81, "assignments", trials, "budgets checked", checked)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    test()

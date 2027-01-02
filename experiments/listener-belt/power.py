"""Post-review check of which lower endpoints can exclude zero."""

from fractions import Fraction as Q
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from belt import interval


def check():
    # Independent separation of critical tail counts using rational probes.
    # Allow for rounding down a lower p endpoint by one bisection cell.
    a, b = Q(63, 100), Q(64, 100)
    assert 13*(2*a-1)**2 < 1 < 13*(2*(b-Q(1, 2**48))-1)**2
    assert b**10 < Q(1, 40) < (11-10*a)*a**10
    for j, k in product(range(11), repeat=2):
        j_pos = interval(j, 10, "J")[0] > 0
        z_pos = interval(10*j+k, 110, "Z")[0] > 0
        assert j_pos == (j in (0, 10))
        assert z_pos == (j_pos and j+k != 10)
    p = Q(3, 4)
    j_chance = p**10 + (1-p)**10
    for law, loss in (("independent", 2*(p*(1-p))**10),
                      ("copied", p**10*(1-p)+(1-p)**10*p)):
        print(f"{law} J {float(j_chance):.8f} Z {float(j_chance-loss):.8f}")
    # Separate direct calculation for the paired stress test.
    j = Q(2, 2**5)
    z = j*(1-Q(1, 2**10))
    print(f"paired lower positive J {float(j):.8f} Z {float(z):.8f}")


if __name__ == "__main__":
    check()

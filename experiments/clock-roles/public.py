"""Regenerate a small, anonymous upper certificate. No tag times or source keys."""

import json
from math import floor
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from observations import require
from order import base, optimal, restrictions, SCALE


def build(root):
    obs, values, n = base(root)
    table = values["activity"]
    sub = [s for s in obs if s.key in table]
    system = restrictions(sub, False, False)
    total, gross, paid, left, weights = optimal(system, 50, table, False)
    # Re-rank only by the two released ceilings. Throw away tag and recording order.
    keys = sorted(weights, key=lambda k: sorted(weights[k]))
    require(len(set(tuple(sorted(v)) for v in weights.values())) == 44, "ceiling tie")
    names = {k: i for i, k in enumerate(keys)}
    choices = []
    for k in keys:
        a, b = weights[k]
        require(a != b, "break a tie explicitly")
        choices.append([max(a, b), min(a, b), int((a > b) != (k in left))])
    arcs = []
    for (i, j), amount in paid.items():
        if min(i, j) < 0:
            continue
        a, b = weights[i]
        p, q = weights[j]
        require(a > b and p < q, "not a direct conflict")
        # A lower ppm bound on the conflict rate, not a source delay.
        rate = floor(system[1][i, j] * 1000)
        require(rate > 50000, "edge not strict at 50 ppm after rounding")
        arcs.append([names[i], names[j], amount, rate])
    require(len(arcs) == 25 and sum(e[2] for e in arcs) == gross - total, "wrong charge")
    return {
        "choices": choices,
        "conflicts": sorted(arcs),
        "decisions": n,
        "scale": SCALE,
        "ceiling_numerator": total,
        "gross": gross,
    }


if __name__ == "__main__":
    print(json.dumps(build(Path(sys.argv[1])), sort_keys=True, indent=2))

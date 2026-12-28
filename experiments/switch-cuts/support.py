"""Post hoc. How much of the full rotation mass survives projection? What if all anchors turn?"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import prepare, simulate


def main():
    rows = prepare(*map(Path, sys.argv[1:]))
    from joint_switch import Steps
    steps = Steps(rows)
    code = np.unique([r["guy_coda_type"] for r in rows], return_inverse=True)[1]
    paired = set(steps.owner[steps.pairs.ravel()])
    for which in ("all", "paired"):
        before, after, unique, total = 1., 1., 0, 0
        for k in steps.turn:
            if which == "paired" and k not in paired:
                continue
            x = code[steps.voices[k]]
            total += 1
            before *= 1 - 1 / len(x)
            y = np.diff(x) != 0
            if not any(np.array_equal(np.diff(np.roll(x, j)) != 0, y) for j in range(1, len(x))):
                unique += 1
                after *= 1 - 1 / len(x)
        print(f"{which} free={total} unique switch pattern at observed cut={unique}"
              f" full mass reachable with nonzero shifts only: phase={before:.8g} switches={after:.8g}")

    raw = steps.score(code, each=True)
    g = np.unique(steps.date, return_inverse=True, return_counts=True)
    simulate((steps, code, raw, *g), "all", 19999, move_first=True)


if __name__ == "__main__":
    main()

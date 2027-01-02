"""Post hoc. Who anchors the sequence, and do the two fits agree on identical draws?"""
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from score import prepare, panel, allowed
from verification import design, rows, evaluate


def main(first, second):
    records = prepare(first, second)
    steps, code, *_ = panel(records, "guy_coda_type", False)
    other = design(list(rows(first, second, Path.cwd())), "primary")
    first_times = defaultdict(list)
    paired = set(steps.owner[steps.pairs].ravel())
    for k, v in enumerate(steps.voices):
        first_times[records[v[0]]["rec"]].append((k, min(records[i]["t"] for i in v)))
    multiple = [v for v in first_times.values() if len(v) > 1]
    print("multiple", len(multiple), "paired", sum(any(j in paired for j, t in v) for v in multiple))
    print("first earliest", sum(v[0][1] == min(t for j, t in v) for v in multiple))
    print("last latest", sum(v[-1][1] == max(t for j, t in v) for v in multiple))
    assert np.array_equal(steps.turn, np.flatnonzero(~other[5]))
    rng = np.random.default_rng(31061752)
    for mode in ("all", "nonzero", "conditional"):
        options = [allowed(code[steps.voices[k]], mode) for k in steps.turn]
        worst = 0.
        for _ in range(35):
            rolls = np.zeros(len(steps.voices), int)
            draws = rng.integers(list(map(len, options)))
            rolls[steps.turn] = [s[j] for s, j in zip(options, draws)]
            moved = code.copy()
            for j in steps.turn:
                v = steps.voices[j]
                moved[v] = np.roll(code[v], rolls[j])
            x = steps.score(moved, each=True).mean()
            y = evaluate(other, rolls)[0].mean()
            worst = max(worst, abs(x-y))
        assert worst < 1e-12
        print(mode, "35 comparisons within 1e-12")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))

"""Post-review sensitivity checks using the original scorer and both donor directions."""

import sys
from dataclasses import replace
from decimal import Decimal
from itertools import accumulate
from pathlib import Path
from unittest.mock import patch

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import run


def every_click(c, marks, decision, radius):
    # For the competing-row exclusion, check each known click as a centre.
    if radius != run.parent.CLOSE:
        return onset(c, marks, decision, radius)
    return any(
        onset(replace(c, start=t), marks, decision, radius)
        for t in accumulate(c.gaps, initial=c.start)
        if t <= decision
    )


def shifted(rows, direction):
    days, chains, signs, _ = run.arrays(rows)
    out = list(rows)
    for day in np.unique(days):
        keys = np.unique(chains[days == day])
        for pos, k in enumerate(keys):
            donor = signs[chains == keys[(pos + direction) % len(keys)]]
            cases = np.flatnonzero(chains == k)
            for j, i in enumerate(cases):
                out[i] = replace(rows[i], sign=int(donor[j * len(donor) // len(cases)]))
    return out


onset = run.parent.competes
if __name__ == "__main__":
    root = Path(sys.argv[1])
    rows = list(run.cases(root, True))
    calls = run.parent.read_calls(root, run.TAGS)
    starts = {c.line: c.start for seq in calls.values() for c in seq}
    projected = {
        cue.line: t
        for seq in calls.values()
        for t, _, _, cue in run.parent.scheduled(seq, run.Counter())
        if cue
    }
    print(
        "Within 100 ms",
        sum(abs(starts[r.line] - projected[r.line]) <= Decimal(".10") for r in rows),
    )
    first = {}
    for r in rows:
        first.setdefault(r.chain, r)
    run.summarize(shifted(rows, -1), "previous chain")
    run.sign_only(shifted(list(first.values()), 1), "next chain")
    with patch.object(run.parent, "competes", every_click):
        alternative = list(run.cases(root, True))
    run.summarize(alternative, "every click")

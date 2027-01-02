"""Reproduce the annotation sensitivity raised on #5330. See review.md."""
from collections import defaultdict
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from statistics import fmean
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import gate


def grid(minutes, sounds, blocks, rule):
    # Work on a copy. Change only which final CODA rows pass the original screen.
    table = {k: v.copy() for k, v in sounds.items()}
    final = table["label"] == "CODA"
    original = table["label_orig"]
    clang = np.flatnonzero(final & (original == "clang"))
    assert final.sum() == 324 and len(clang) == 2
    if rule == "second":
        original[clang[1]] = "ok"
    elif rule == "all":
        original[final] = "ok"
    elif rule == "drop uncertain":
        uncertain = final & (original == "coda?")
        assert uncertain.sum() == 3
        original[uncertain] = "clang"
    else:
        assert rule == "planned"
    with redirect_stdout(StringIO()):
        rows = gate.parent.roster(minutes, table, True)
        model = gate.Surface(rows, blocks)
        result = gate.grid(model, frozenset())
        model.matches.cache_clear()
        gate.parent.Forecast.profile.cache_clear()
    return result


def compare(rows, marks, expected):
    by_block = defaultdict(list)
    factored = defaultdict(list)
    keys = sorted(rows.keys() & marks.keys())
    marked = changed = 0
    for key in keys:
        block, _, y, support, p, shift = rows[key]
        active = marks[key][1]
        assert (block, y) == (marks[key][0], marks[key][2])
        q = min(1, max(0, p + shift)) if active and support else p
        marked += int(active)
        changed += int(q != p)
        by_block[block].append((y - p)**2 - (y - q)**2)
        factored[block].append((q - p) * (2*y - p - q))
    assert len(by_block) == 27
    gain = fmean(map(fmean, by_block.values()))
    assert abs(gain - fmean(map(fmean, factored.values()))) < 1e-14
    assert (len(keys), marked, changed) == expected[:3]
    assert abs(gain - expected[3]) < 1e-10
    return len(keys), marked, changed, f"{gain:+.10f}"


def main(path):
    minutes, sounds = gate.parent.read(path)
    with redirect_stdout(StringIO()):
        blocks = gate.parent.blocks(minutes)
    expected = {
        "planned": (9004, 18, 6, .0000156213),
        "second": (8997, 19, 7, -.0000255067),
        "all": (8990, 19, 7, -.0000255848),
        "drop uncertain": (9015, 17, 5, .0000014758),
    }
    print("rule / supported minutes / marks / changes / equal-block Brier gain")
    grids = {}
    for rule, target in expected.items():
        rows = grids[rule] = grid(minutes, sounds, blocks, rule)
        print(rule, *compare(rows, rows, target))
    first, second = grids["planned"], grids["second"]
    common = {k: first[k] for k in first.keys() & second.keys()}
    assert sum(common[k][1] != second[k][1] for k in common) == 1
    print("fixed original", *compare(common, common, (8997, 18, 6, .0000156213)))
    print("fixed relabelled", *compare(common, second, (8997, 19, 7, -.0000195002)))


if __name__ == "__main__":
    main(sys.argv[1])

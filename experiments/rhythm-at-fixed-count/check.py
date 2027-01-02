"""Check the forecast cutoff on synthetic boundaries and the pinned records."""

import argparse
from collections import defaultdict
from dataclasses import replace
from itertools import pairwise
from math import isclose, log
from pathlib import Path
from runpy import run_path

run = run_path(str(Path(__file__).with_name("run.py")))
Call, freeze = run["Call"], run["freeze"]


def boundaries():
    def opening(row, start):
        return Call(row, "", "", "", row == 2, start, start + .5, 4, (.125, .25, .125), True)

    c, p, a = opening(1, 0), opening(2, 30), opening(3, 31)
    assert isclose(run["bend"](p), log(2))
    assert run["bend"](replace(p, gaps=(.125, .25, .5))) == 0
    assert freeze(p, 31.5, [c, a]) == "A"  # fourth exactly at Q
    assert freeze(p, 32, [opening(1, 29.5), a]) == "C"
    assert freeze(p, 32, [c, opening(3, 30.5)]) == "A"
    assert freeze(p, 32, [c, replace(a, gaps=(.125, .25))]) == "A"
    assert freeze(p, 60, [c, a, opening(4, 31)])[1].row == 4
    assert freeze(p, 60.01, [c, a]) == "time"


def check(root):
    groups = defaultdict(list)
    calls, _ = run["source"]["read"](root)
    for x in calls:
        if x.tag == run["DATES"][run["DAY"][x.tag]][1]:
            groups[x.tag, x.section].append(x)

    def decision(p, start, others):
        result = freeze(p, start, others)
        if isinstance(result, str):
            return result
        c, a, estimates = result
        return c.row, a.row, estimates

    def mask(x, cutoff):
        gaps = x.gaps[:3]
        while gaps and x.start + sum(gaps) >= cutoff:
            gaps = gaps[:-1]
        return replace(x, gaps=gaps, end=None, complete=None, n=None)

    checked = issued = 0
    for group in groups.values():
        own = sorted((x for x in group if x.focal), key=lambda x: (x.start, x.row))
        others = [x for x in group if not x.focal]
        for p, q in pairwise(own):
            before = decision(p, q.start, others)
            visible = [mask(x, q.start) for x in others if x.start < q.start]
            assert decision(mask(p, q.start), q.start, visible) == before, (p.row, q.row)
            checked += 1
            issued += not isinstance(before, str)
    assert (checked, issued) == (782, 181)
    print(checked, "pairs,", issued, "forecasts, no changes after masking")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    boundaries()
    check(parser.parse_args().root)

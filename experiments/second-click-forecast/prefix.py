"""From the repo root: python experiments/second-click-forecast/prefix.py INPUT_ROOT"""
from bisect import bisect_left
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys
import numpy as np

scheduler = Path(__file__).resolve().parents[1]/'shared-tempo-audit'
assert sha256((scheduler/'field.py').read_bytes()).hexdigest() == '2fcfc70f362ac79f4e83a015c0fa4e9fee5834455fca724be5344268a523160c'
sys.path.insert(0, str(scheduler))
import field


def prefix(call, d):
    # field.Call stores nClicks implicitly as len(marks) for a complete row.
    n = bisect_left(call.marks, d)
    return replace(call, marks=call.marks[:n], gaps=call.gaps[:n-1], complete=True)


def contrast(call):
    x, y = call.gaps[:2]
    return (y-x)/(x+y)


def sign(call):
    c = contrast(call)
    return (c > 0) - (c < 0)


def fixed(x):
    a = x.cue
    v = prefix(a, a.start+1)
    return (a.line, x.prior.line, x.history, x.motion, contrast(x.prior), a.pace(),
            abs(contrast(a)), len(v.marks), v.marks[-1]-a.start,
            (x.stale.line, sign(x.stale)) if x.stale else None)


def run(root):
    tags = field.read(root/'S19A'/'dswp-2014-2016-retagged-maor-2025.csv')
    bounds, _ = field.intervals()
    total = flips = ties = 0
    error = 0.
    for tag in field.TAGS:
        calls = tags[tag]
        clock, p, acc = field.sensor(root/'S06', tag)
        issued = field.issue(calls, (clock, p, acc), *bounds[tag], Counter())
        for i, issue in enumerate(issued):
            a = issue.cue
            d = a.start+1
            history = [prefix(c, d) for c in calls if c.start < d]
            assert history[-1].line == a.line  # collision veto
            trace = (clock, p.copy(order='K'), acc.copy(order='K'))  # retain reduction order
            cut = np.searchsorted(clock, a.start-.5)
            trace[1][cut:] = trace[2][cut:] = np.nan

            def replay():
                rows = field.issue(history, trace, *bounds[tag], Counter())
                assert list(map(fixed, rows)) == list(map(fixed, issued[:i+1]))
                return sign(rows[-1].cue)

            before = replay()
            assert before == sign(a)
            v = history[-1]
            gaps = v.gaps[:2][::-1] + v.gaps[2:]
            times = tuple(accumulate(map(float, gaps), initial=v.start))
            # Independent binary64 reconstruction vs. the fixed endpoints.
            error = max(error, max(abs(t-u) for t,u in zip(times[2:], v.marks[2:])))
            assert times[1] < v.marks[2] and times[-1] < d
            history[-1] = replace(v, gaps=gaps, marks=times[:2]+v.marks[2:])
            after = replay()
            assert after == -before
            total += 1
            flips += after != before
            ties += before == 0
    print(f'prefix and mirror passed {total}, signs flipped {flips}/{total} '
          f'({flips/total:.2%}), ties {ties}, max rebuilt endpoint error {error:.12g} s')
    assert total == flips+ties == 287 and error < 1e-10


if __name__ == '__main__':
    run(Path(sys.argv[1]))

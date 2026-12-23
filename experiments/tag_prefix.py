"""T-751. Post hoc pairing from openings after one reference."""
from collections import Counter
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from tag_order import links, may_inputs, measure, score


def audit(files, group, calls, audio):
    a, b = files
    r, s, _ = min(group, key=lambda link: link[0].marks[0])
    u, v = measure(audio, r), measure(audio, s)
    offset = s.marks[2]-r.marks[2]
    reference = v[1][2]-u[1][2]
    ratio = u[0]/v[0]
    print("seed", a, r.row, b, s.row)
    n = Counter()
    known = {(x.row, y.row) for x, y, _ in group}

    def matches(x, y):
        first, second = y.marks[:2]-x.marks[:2]-offset
        return max(abs(first), abs(second)) <= 900 and abs(second-first) <= 120

    left = [x for x in calls[a] if len(x.marks) >= 2 and x.marks[0] > r.marks[2]]
    right = [y for y in calls[b] if len(y.marks) >= 2 and y.marks[0] > s.marks[2]]
    print("total and later", len(calls[a]), len(left), len(calls[b]), len(right))
    for x in left:
        cutoff = x.marks[1]+1200
        candidates = [y for y in right if matches(x, y)]
        if len(candidates) != 1:
            n["ambiguous" if candidates else "absent"] += 1
            continue
        y = candidates[0]
        if sum(matches(z, y) for z in left if z.marks[1] <= cutoff) != 1:
            n["reverse"] += 1
            continue
        if min(len(x.marks), len(y.marks)) < 3:
            n["missing"] += 1
            continue
        if min(x.marks[2], y.marks[2]-offset)-120 <= cutoff:
            n["early"] += 1
            continue
        p, q = measure(audio, x), measure(audio, y)
        lag = q[1]-p[1]-reference
        loud = score(p[0]/q[0]-ratio, lag[2])
        repeat = score(sum(lag[:2]), lag[2])
        linked = (x.row, y.row) in known
        n.update(scored=1, loud=loud, repeat=repeat, linked=int(linked))
        print("prefix", x.row, y.row, lag[2], loud, repeat, linked)
    print(dict(n))


calls, audio = may_inputs(Path(sys.argv[1]))
for files, group in links(calls, False):
    audit(files, group, calls, audio)

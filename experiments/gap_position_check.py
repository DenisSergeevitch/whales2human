import sys
from collections import defaultdict
from fractions import Fraction
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from partner_shape_release_check import DAYS, double_credit, read_marks
from partner_shape_release import FLAGS
from gap_position import disputed, opportunities, read


def distinct(x, y):
    return len(x.gaps) != len(y.gaps) or any(
        abs(a-b)*500 > 1 for a, b in zip(x.gaps, y.gaps))


def peak(x):
    indices = [i for i, gap in enumerate(x.gaps) if gap == max(x.gaps)]
    return Fraction(sum(indices), len(indices)*(len(x.gaps)-1))


path = Path(sys.argv[1])
data = list(read_marks(path))
bad = double_credit(data)
groups = defaultdict(list)
for c in data:
    if c.tag in DAYS:
        groups[c.rec].append(c)

found = {}
for group in groups.values():
    seq = sorted(group, key=lambda c: c.t)
    stop = FLAGS.get(seq[0].tag, float('inf'))
    wearers = [c for c in seq if c.role == 1]
    for p, b in zip(wearers, wearers[1:]):
        if {p.id, b.id} & bad or b.end >= stop or b.t <= p.t:
            continue
        between = [c for c in seq if p.t < c.t < b.t]
        if not between or between[0].role != 2:
            continue
        a = between[0]
        if a.t <= p.end or a.t-p.t > 20 or not 1 < 2*(b.t-a.end) <= 21:
            continue
        if sum(p.t <= c.t <= a.end+Fraction(1, 2) for c in seq) != 2:
            continue
        if sum(c.t == b.t for c in seq) != 1 or min(len(c.gaps) for c in (p, a, b)) < 2:
            continue
        if distinct(p, a) and distinct(a, b):
            found[p.id, a.id, b.id] = (peak(p), peak(a), peak(b))

marks = read(path)
rows = opportunities(marks, disputed(marks))
assert len(rows) == len(found)
for _, key, x, cue, _, y, *_ in rows:
    assert all(abs(v-w) < 1e-12 for v, w in zip(found[key], (x[0], cue, y)))
used = {i for key in found for i in key}
print(len(found), 'matched triples', len(used), 'codas',
      sum(len(c.gaps)+1 for c in data if c.id in used), 'clicks')

"""Perturb both futures at each decision, keeping future pressure coverage."""
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import score as s


def change_future(tag, t):
    z = tag.z.copy()
    z[t+1:] = 1.
    x = np.r_[tag.t[tag.t <= t*s.US], t*s.US + 1]
    return s.tags.Tag(tag.name, tag.offset, x, z, (tag.start, tag.stop))


def check(days):
    source = {day: (block, group, pair) for day, block, group, pair in days}
    rows, _ = s.panel(days)
    for r in rows:
        block, group, pair = source[r.day]
        a, b = pair[:2] if pair[0].name == r.direction else pair[:2][::-1]
        cutoff = (r.tick*s.US+b.offset-a.offset-15*s.US)//s.US
        changed = [change_future(a, cutoff), change_future(b, r.tick)]
        alternatives, _ = s.panel([(r.day, block, group, changed)])
        alt, = [v for v in alternatives if v.direction == a.name and v.tick == r.tick]
        assert alt.wait == 1 and alt.wait != r.wait
        assert np.array_equal(alt.x, r.x)
        for key in ('clock', 'gap', 'old', 'strict', 'rising', 'copied', 'start'):
            assert getattr(alt, key) == getattr(r, key), (key, r.day)
    print("changed targets with identical prediction inputs", len(rows))


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check(s.load(sys.argv[1]))

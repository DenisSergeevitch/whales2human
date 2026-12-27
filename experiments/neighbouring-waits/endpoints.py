"""Three clocks suffice for an accounting on every strict edge."""
from bisect import bisect_left, bisect_right
from collections import defaultdict
from pathlib import Path
import sys

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from boundary import earlier_state
from score import L, M, Panel, matching


def three(events, a, b, s, length, sec, mode):
    def flag(t):
        if mode == '1810':
            return int(bisect_left(events, t) > bisect_left(events, t-sec))
        hi = t-(sec//5 if mode == 'buffer' else 0)
        return int(bisect_right(events, hi) > bisect_right(events, t-sec))

    short, long, early = flag(a+s), flag(b+length), flag(b+s)
    return short, long, early, s >= sec+length-s, s >= sec


def table(name, values):
    if not values:
        print(name, 'empty')
        return
    x = np.array(values, int)
    s, l, e = x[:, :3].T
    f, ends, change = s-e, s-l, l-e
    assert np.array_equal(f, ends+change)
    print(name, len(x), s.sum(), l.sum(), e.sum(), '|', f.sum(), ends.sum(), change.sum(),
          '|', *(f'{u.mean():+.6f}' for u in (f, ends, change)),
          '|', sum(ends == 1), sum(ends == -1))


def show(name, vals):
    print('sample N S0 L0 L- | F end change totals | averages | short-only long-only')
    table(name, vals)
    table('mirror', [v for v in vals if v[3]])
    table('omitted', [v for v in vals if not v[3]])
    table('>=1s', [v for v in vals if v[4]])


def run(root, name):
    p = Panel(root, name)
    rows = L.load(root)[0] if name == 'home' else M.load(root)
    by_unit = defaultdict(list)
    for w in rows:
        by_unit[w.unit].append(w)
    raw = {u: L.Tag(v).on for u, v in by_unit.items()}
    screen = L.screened(rows, by_unit)
    samples = defaultdict(list)
    delta = np.zeros_like(p.mate, float)
    for i, j in zip(*np.where(p.strict)):
        a, b = p.iv[p.case[i]], p.iv[p.opp[i, j]]
        args = a[1], b[1], a[2], b[2], p.sec
        unit = a[0]
        v = three(raw[unit], *args, 'raw')
        assert v[0] == p.x[p.first[i], 4] and v[2] == p.x[p.mate[i, j], 4]
        delta[i, j] = v[0]-v[1]
        samples[name].append(v)
        samples['screen'].append(three(screen[unit].on, *args, 'raw'))
        samples['buffer'].append(three(raw[unit], *args, 'buffer'))
        samples[p.date[i]].append(v)
        samples['offset'+str(j)].append(v)
    show(name, samples.pop(name))
    for k, vals in samples.items():
        table(k, vals)
    matching(p, delta)


if __name__ == '__main__':
    folder = Path(sys.argv[1])
    run(folder, 'home')
    run(folder, 'may')
    fixed = earlier_state(folder, three)
    show('1810', fixed)
    print('1810 disjoint', len(fixed), 'fixed mean', f'{np.mean([v[0]-v[1] for v in fixed]):+.8f}')

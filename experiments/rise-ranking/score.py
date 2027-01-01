"""Rank the held-out rise above a non-rise. Model order is B, C, L, M."""
import sys
from collections import defaultdict
from itertools import combinations
from pathlib import Path

import numpy as np

PARENT = Path(__file__).resolve().parents[1] / 'rise-clock'
sys.path.insert(0, str(PARENT))
from clockdata import build
from forecast import fit


def forecasts(rows):
    x = np.array([r.x for r in rows], float)
    y = np.array([r.side == 1 for r in rows], float)
    tags = np.array([r.tag for r in rows])
    dates = np.array([t[:-1] for t in tags])
    out = np.empty((len(rows), 4))
    for date in np.unique(dates):
        test = dates == date
        for col, extra in enumerate(([], [14], [15])):
            data = x[:, [*range(14), *extra]]
            held = data[test]
            if col == 1:
                masked = held.copy()
                masked[:, 14] = 0
                held = np.vstack([held, masked])
            p = fit(data[~test], y[~test], tags[~test], held)
            if col == 1:
                out[test, 1], out[test, 3] = np.split(p, 2)
            else:
                out[test, col] = p
    return out


def verify(rows, p):
    saved = [s.split() for s in (PARENT/'results.txt').read_text().splitlines()
             if s.startswith('case sw')]
    by_key = {(s[1], int(s[2])): s for s in saved}
    assert len(rows) == len({r.key for r in rows}) == len(by_key) == len(saved) == 194
    for r, v in zip(rows, p):
        s = by_key[r.tag, r.i//100]
        assert [int(r.cue), r.side, int(r.low_gain)] == list(map(int, s[3:6]))
        np.testing.assert_allclose(v[:3], list(map(float, s[7:10])), atol=2e-7, rtol=0)


def pairs(rows, p, subset):
    by_tag = defaultdict(list)
    for j, r in enumerate(rows):
        if subset == 'low' and not r.low_gain:
            continue
        if subset.startswith('grid') and r.i//100 % 3 != int(subset[-1]):
            continue
        by_tag[r.tag].append(j)
    for tag, ids in sorted(by_tag.items()):
        for a, b in combinations(ids, 2):
            gap = abs(rows[a].i - rows[b].i)
            if gap < 300 or (subset == 'near' and gap > 3000):
                continue
            if (rows[a].cue == rows[b].cue) != (subset == 'same'):
                continue
            if (rows[a].side == 1) == (rows[b].side == 1):
                continue
            up, other = (a, b) if rows[a].side == 1 else (b, a)
            points = (np.sign(p[up] - p[other]) + 1)/2
            yield tag, rows[up].i//100, rows[other].i//100, int(rows[up].cue), points


def grouped(items):
    tags, dates = defaultdict(list), defaultdict(list)
    for tag, *_, points in items:
        tags[tag].append(points)
    for tag, scores in tags.items():
        dates[tag[:-1]].append(np.mean(scores, axis=0))
    return {d: np.mean(v, axis=0) for d, v in dates.items()}


def report(name, items):
    dates = grouped(items)
    if not dates:
        print(name, 'unsupported')
        return False
    score = np.mean(list(dates.values()), axis=0)
    raw = np.array([x[-1] for x in items])
    print(name, len(dates), len({x[0] for x in items}), len(items),
          *(f'{s:.6f}' for s in score), *(f'{s:g}' for s in raw.sum(axis=0)),
          *(n for k in (0, 2, 3) for n in
            (sum(raw[:, 1] > raw[:, k]), sum(raw[:, 1] < raw[:, k]))))
    return len(dates) >= 2 and score[1] > max(score[0], score[2], score[3])


def main(folder):
    _, runs, flow = build(folder)
    print('flow', *[f'{k}={v}' for k, v in sorted(flow.items())])
    rows = runs['main']
    p = forecasts(rows)
    verify(rows, p)
    print('tag ticks marked rises possible disjoint opposite informative')
    for tag in sorted({r.tag for r in rows} | {'sw15_078c'}):
        part = [r for r in rows if r.tag == tag]
        all_pairs = list(combinations(part, 2))
        apart = [(a,b) for a,b in all_pairs if abs(a.i-b.i) >= 300]
        opp = [(a,b) for a,b in apart if a.cue != b.cue]
        print(tag, len(part), sum(r.cue for r in part), sum(r.side == 1 for r in part),
              len(all_pairs), len(apart), len(opp), sum((a.side == 1) != (b.side == 1) for a,b in opp))
    print('run dates tags pairs B C L M raw_B raw_C raw_L raw_M fix_B break_B fix_L break_L fix_M break_M')
    primary = list(pairs(rows, p, 'main'))
    won = report('main', primary)
    guards = []
    for day in sorted({r.tag[:-1] for r in rows}):
        report(day, [x for x in primary if x[0][:-1] == day])
        part = [r for r in rows if r.tag[:-1] != day]
        guards.append(report('omit-'+day, list(pairs(part, forecasts(part), 'main'))))
    for name in ('early', 'late', 'clear'):
        part = runs[name]
        keys = {r.key: r.cue for r in part}
        print(name, 'ticks', len(part), 'changed_flags_on_common_ticks',
              sum(r.key in keys and keys[r.key] != r.cue for r in rows))
        guards.append(report(name, list(pairs(part, forecasts(part), 'main'))))
    for name in ('near', 'low', 'grid0', 'grid1', 'grid2'):
        guards.append(report(name, list(pairs(rows, p, name))))
    same = list(pairs(rows, p, 'same'))
    assert all(s[1] == s[3] for *_, s in same)
    report('same', same)
    verdict = ('unsupported' if len(grouped(primary)) < 4 else 'failed' if not won
               else 'candidate' if all(guards) else 'inconclusive')
    print('verdict', verdict)
    print('pair tag rise_tick other_tick rise_marked B C L M')
    for tag, up, other, cue, points in primary:
        print('pair', tag, up, other, cue, *(f'{s:g}' for s in points))


if __name__ == '__main__':
    main(Path(sys.argv[1]))

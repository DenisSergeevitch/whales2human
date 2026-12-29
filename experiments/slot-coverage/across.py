"""Conditional test between different blocks, after the fixed-block analysis."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys
from audit import anchors, survivors
from bridges import bridges, next_to_old
from bridge_check import independent
from catalogue import Panel


def cuts(rows):
    kept = [i for i, x in enumerate(rows) if x.block is not None]
    split = [(i, j) for i, j in pairwise(kept) if rows[i].block != rows[j].block]
    movable = {i for i, j in split if j == i+1 and rows[i].rec == rows[j].rec}
    assert all(rows[i+1].time-rows[i].time > 10 for i in movable)
    return len(split), movable


def day(data, a, b, mode):
    A = data.table[a]
    n, eligible = cuts(A)
    out = Counter(all_cuts=n, all_movable=len(eligible))
    if not b:
        return out
    B = data.table[b]
    links = anchors(data, a, b, Counter())
    path = Q(2, 5)
    for (i, j), (k, l) in pairwise(links):
        if A[i].block == A[k].block:
            continue
        left = (A[i].time, B[j].time)
        right = (A[k].time, B[l].time)
        da = right[0]-left[0]
        db = right[1]-left[1]
        if abs(da-db) > path+db/50000:
            continue
        out['all_across'] += 1
        out['all_B'] += l-j-1
        if mode == 'one_file' and len({x.rec for x in B[j:l+1]}) != 1:
            out['deleted'] += 1
            out['deleted_B'] += l-j-1
            continue
        out['brackets'] += 1
        out['records'] += l-j-1
        boxes = survivors(data, b, left, right, B[j+1:l], path, mode, out)
        times = [x.time for x in A[i:k+1]]
        count, movable = cuts(A[i:k+1])
        out['N'] += len(boxes)
        out['cuts'] += count
        out['movable'] += len(movable)
        inside, close = next_to_old(times, boxes, movable)
        out['inside'] += inside
        out['near'] += close
        extent = bridges(times, boxes, movable)
        assert extent == independent(times, boxes, movable)
        # A direct field check even without the full optimization.
        for g in movable:
            x, y = times[g:g+2]
            contact = [(lo, hi) for lo, hi in boxes if lo < y and hi > x]
            if not contact:
                out['no_contact'] += 1
                assert not extent.ever & (1 << g)
            elif any(y-10 <= lo and hi <= x+10 for lo, hi in contact):
                out['direct'] += 1
                assert extent.always & (1 << g)
            else:
                out['other'] += 1
        out['min'] += extent.least
        out['max'] += extent.most
        out['forced'] += extent.always.bit_count()
        out['optional'] += extent.ever.bit_count()-extent.always.bit_count()
        out['impossible'] += len(movable)-extent.ever.bit_count()
    out['covered_dates'] = int(out['brackets'] > 0)
    out['dates_movable'] = int(out['movable'] > 0)
    out['dates_with_marks'] = int(out['N'] > 0)
    assert out['records'] == out['N'] + sum(out[k] for k in (
        'invalid', 'late', 'inconsistent', 'point', 'boundary', 'overlap', 'no_support'))
    return out


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        raise SystemExit('python across.py S19A.csv S01.csv [path to tools/]')
    root = Path(sys.argv[3]) if len(sys.argv) == 4 else Path(__file__).resolve().parents[2]/'tools'
    data = Panel(*sys.argv[1:3], root)
    for mode in ('main', 'one_file', 'S01'):
        total = Counter()
        grouped = defaultdict(Counter)
        for group, tags in data.groups.values():
            part = day(data, tags[0], data.partner(tags), mode)
            grouped[group].update(part)
            total.update(part)
        assert (total['all_cuts'], total['all_across'], total['all_B']) == (207, 32, 152)
        print(mode, ' '.join(f'{k}={v}' for k, v in sorted(total.items())))
        if mode == 'main':
            for key in ('N', 'movable', 'inside', 'near', 'min', 'max', 'forced', 'optional'):
                values = [total[key]-v[key] for v in grouped.values()]
                print(' delete one group', key, min(values), max(values))

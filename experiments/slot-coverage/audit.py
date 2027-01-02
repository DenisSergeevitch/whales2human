"""Conditional interval bounds, by calendar group. Only pooled outputs."""
from collections import Counter
from fractions import Fraction as Q
from itertools import pairwise
from pathlib import Path
import sys

from bounds import more_needed, window
from catalogue import Panel
from check import checked


def anchors(data, a, b, counts):
    links = data.links[a, b]
    counts['links'] = len(links)
    degree_a = Counter(i for i, _, _ in links)
    degree_b = Counter(j for _, j, _ in links)
    candidates = []
    for i, j, part in links:
        x = data.table[a][i]
        y = data.table[b][j]
        if part or degree_a[i] != 1 or degree_b[j] != 1:
            counts['part_or_degree'] += 1
        elif x.block is None:
            counts['outside_panel'] += 1
        elif not (x.valid and y.valid):
            counts['invalid_anchor'] += 1
        elif data.late(a, x) or data.late(b, y):
            counts['late_anchor'] += 1
        else:
            candidates.append((i, j))
    result = [(i, j) for i, j in sorted(candidates)
              if all((i-k)*(j-l) >= 0 for k, l in candidates)]
    counts['inversions'] = len(candidates) - len(result)
    counts['anchors'] = len(result)
    return result


def view(group):
    kept = [x for x in group if x.block is not None]
    blocks = len({x.block for x in kept})
    changes = sum(x.role != y.role and x.block == y.block for x, y in pairwise(kept))
    return Counter(days=1, raw=len(group), kept=len(kept), blocks=blocks, changes=changes,
                   internal=len(kept)-blocks, slots=len(kept)+blocks)


def survivors(data, b, left, right, interior, path, mode, c):
    intervals = []
    for item in interior:
        if not item.valid:
            c['invalid'] += 1
            continue
        if data.late(b, item):
            c['late'] += 1
            continue
        if mode == 'order':
            box = (left[0], right[0])
        else:
            box = window(left, right, item.time, path)
        if isinstance(box, str):
            c[box] += 1
            continue
        if mode in ('isolated', 'S01', 'plus30', 'minus30'):
            if any(x is not item and x.time <= item.end and item.time <= x.end for x in data.table[b]):
                c['overlap'] += 1
                continue
            if mode != 'isolated':
                shift = {'S01': 0, 'plus30': 30, 'minus30': -30}[mode]
                if not data.both(b, item, shift):
                    c['no_support'] += 1
                    continue
        intervals.append(box)
    return intervals


def audit(data, a, b, mode):
    A = data.table[a]
    stats = view(A)
    cases = []
    if not b:
        stats['single_view'] += 1
        stats['A_no_partner'] += len(A)
        return stats, cases
    B = data.table[b]
    stats['other_view'] = 1
    stats['B_rows'] = len(B)
    pairs = anchors(data, a, b, stats)
    stats['linked_day'] = int(bool(stats['links']))
    if not pairs:
        stats['A_no_anchor'] = len(A)
        stats['B_no_anchor'] = len(B)
        return stats, cases
    stats['B_before'] = pairs[0][1]
    stats['B_after'] = len(B)-1-pairs[-1][1]
    stats['A_before'] = pairs[0][0]
    stats['A_after'] = len(A)-1-pairs[-1][0]
    path = Q(4 if mode == 'wide' else 2, 5)
    blocks = set()
    for (i, j), (k, l) in pairwise(pairs):
        stats['brackets'] += 1
        left = (A[i].time, B[j].time)
        right = (A[k].time, B[l].time)
        da, db = right[0]-left[0], right[1]-left[1]
        assert min(da, db) > 0
        ok = abs(da-db) <= path+db/50000
        if A[i].block != A[k].block:
            kind = 'across' if ok else 'across_clock'
        elif len({x.rec for x in B[j:l+1]}) > 1:
            kind = 'recording'
        elif not ok:
            kind = 'clock'
        else:
            kind = 'inside'
        stats[kind] += 1
        stats[kind+'_A'] += k-i-1
        stats[kind+'_kept'] += sum(x.block is not None for x in A[i+1:k])
        stats[kind+'_B'] += l-j-1
        if kind != 'inside':
            continue
        assert all(x.block == A[i].block for x in A[i:k+1])
        blocks.add(A[i].block)
        stats['tested'] += k-i
        stats['empty_B'] += int(l == j+1)
        intervals = survivors(data, b, left, right, B[j+1:l], path, mode, stats)
        result = checked([x.time for x in A[i:k+1]], intervals)
        cases.append((k-i, *result))
        stats['N'] += result.witnesses
        stats['L0'] += result.least_new
        stats['L1'] += result.least_extra
        stats['U1'] += result.most_extra
        stats['positive'] += int(bool(intervals))
    stats['tested_blocks'] = len(blocks)
    stats['tested_dates'] = int(bool(blocks))
    stats['witness_dates'] = int(bool(stats['N']))
    assert stats['tested'] <= stats['internal']
    categories = ('across', 'across_clock', 'recording', 'clock', 'inside')
    for prefix, rows in (('A', A), ('B', B)):
        assert (len(rows) == stats[prefix+'_before'] + stats[prefix+'_after'] + len(pairs)
                + sum(stats[k+'_'+prefix] for k in categories))
    assert stats['inside_B'] == stats['N'] + sum(stats[k] for k in (
        'invalid', 'late', 'inconsistent', 'point', 'boundary', 'overlap', 'no_support'))
    return stats, cases


FIELDS = ('tested', 'N', 'L0', 'L1', 'U1')


def run(data, mode):
    total = Counter()
    groups = []
    cases = []
    last = None
    run_id = 0
    for day, (encounter, tags) in data.groups.items():
        a = tags[0]
        b = data.partner(tags)
        if mode == 'reverse':
            if not b:
                continue
            a, b = b, a
        if last is None or (day-last).days != 1:
            run_id += 1
        last = day
        c, current = audit(data, a, b, mode)
        cases.extend(current)
        total.update(c)
        groups.append((encounter, run_id, c))
    if mode != 'reverse':
        assert [total[k] for k in ('days', 'blocks', 'kept', 'changes', 'internal', 'slots')] == [
            14, 221, 2888, 1278, 2667, 3109]
    print(mode, *(total[k] for k in FIELDS), 'largest bracket losses',
          *(max((row[i] for row in cases), default=0) for i in range(len(FIELDS))))
    for idx, name in enumerate(('encounters', 'runs')):
        ids = {group[idx] for group in groups}
        bounds = []
        for field in FIELDS:
            scores = [sum(group[2][field] for group in groups if group[idx] != key) for key in ids]
            bounds.append(f'{min(scores)}-{max(scores)}')
        print('  delete one of', len(ids), name, *bounds)
    if mode in ('main', 'reverse'):
        print('  drop one witness, minimum L1', max(0, total['L1']-1))
        print('  new starts to permit 3 extras, tested and unrestricted',
              more_needed(total['N'], total['U1'], total['tested']),
              more_needed(total['N'], total['U1'], total['slots']))
    cited = ('boundary', 'overlap', 'no_support', 'invalid', 'positive', 'witness_dates')
    fields = sorted(total) if mode in ('main', 'reverse') else cited
    print('  counts', ' '.join(f'{k}={total[k]}' for k in fields if total[k]))


if __name__ == '__main__':
    if len(sys.argv) not in (3, 4):
        raise SystemExit('python audit.py S19A.csv S01.csv [path to tools/]')
    root = Path(sys.argv[3]) if len(sys.argv) == 4 else Path(__file__).resolve().parents[2]/'tools'
    data = Panel(*sys.argv[1:3], root)
    print('Slots, witnesses, minimum new, minimum extra, maximum extra')
    for mode in ('main', 'wide', 'order', 'isolated', 'S01', 'plus30', 'minus30', 'reverse'):
        run(data, mode)

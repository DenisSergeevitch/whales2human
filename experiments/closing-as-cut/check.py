"""Remove S01 row dividers while keeping the first mark as an anchor."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from itertools import accumulate, pairwise
from pathlib import Path
import runpy
import sys

w = runpy.run_path(str(Path(__file__).absolute().parents[1] / 'closing.py'))
T = 10_000_000


def warn(gaps):
    if w['opening'](gaps) is not None:
        return next((i+1 for i in range(7, len(gaps)) if gaps[i] >= .1), None)


def run(src):
    anchors = list(w['numbered_calls']('dominica', src))
    rows, streams, ids = {}, defaultdict(list), [None, None]
    with src.open(encoding='utf-8-sig', newline='') as f:
        for row, x in enumerate(csv.DictReader(f), 2):
            tag, n = x['REC'][:6], int(x['nClicks'])
            if tag not in w['DATES']:
                continue
            if n >= 9:
                ids.append(row)
            g = [float(x[f'ICI{i}']) for i in range(1, n)]
            marks = [(round((float(x['TsTo'])+s)*T), row, i)
                     for i, s in enumerate(accumulate(g, initial=0), 1)]
            rows[row] = tag, marks
            streams[tag].extend(marks)
    for stream in streams.values():
        stream.sort()
    rem = Counter()
    for _, (_, g, _) in anchors:
        k = warn(g)
        rem['none' if k is None else str(len(g)-k)] += 1
    print('intact', len(anchors), sorted(rem.items()))
    for mask in (False, True):
        summary = defaultdict(Counter)
        errors = []
        for ix, (day, _, _) in anchors:
            row = ids[ix]
            tag, marks = rows[row]
            stream = streams[tag]
            a, end = marks[0], marks[-1]
            j = bisect_left(stream, a)
            hi = bisect_right(stream, (end[0], float('inf')))
            # Nine opening marks and a through-end overlap flag are separate.
            overlap = any(r != row for _, r, _ in stream[bisect_left(stream,(a[0],)):hi])
            s = stream[j:]
            c = summary[day]
            c['n'] += 1
            c['all_mixed'] += overlap
            if mask and len(marks) > 10:
                s.remove(marks[9])
                c['masked'] += 1
            g = [(b[0]-a[0])/T for a, b in pairwise(s)]
            k = warn(g)
            if k is None or len(s) < k+4:
                c['abstain'] += 1
                c['opening' if w['opening'](g) is None else 'no trigger' if k is None else 'short'] += 1
                errors.append((row, 'no decision'))
                continue
            c['past'] += s[k] > end
            c['foreign'] += s[k][1] != row
            p = max(range(k,k+3), key=g.__getitem__)
            q = max(range(k-1,k+3), key=g.__getitem__)
            new, old = s[p] == end, s[q] == end
            c.update({'cut':new, 'rival':old, 'fixed':s[k+1] == end,
                      'early':s[p]<end, 'late':s[p]>end,
                      'won':new and not old, 'lost':old and not new})
            if not new:
                errors.append((row, p-s.index(end)))
            if overlap:
                c.update({'mixed':1, 'mixed_hit':new})
        total = sum(summary.values(), Counter())
        print('mask', mask)
        for day, c in sorted(summary.items()):
            print(day, dict(c), 'omit difference',
                  total['cut']-total['rival']-c['cut']+c['rival'])
        print('total', dict(total))
        print('cut errors (CSV row, signed marks)', errors)


if __name__ == '__main__':
    run(Path(sys.argv[1]))

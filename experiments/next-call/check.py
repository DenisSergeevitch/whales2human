"""A second count with the standard library only, written apart from the first.
  python3 -I check.py planted TRIALS       rows "both", "after" and "before" of part 1, all days together
  python3 -I check.py missed LISTS         part 2 by another road: only pairs of recorders, no places
"""
import sys, json, csv, glob, os, bisect
from collections import defaultdict
B = [(0, 2), (2, 5), (5, 10), (10, 20), (20, 30), (30, 60)]
def planted(path):
    lone = defaultdict(lambda: [0, 0]); rows = [json.loads(l) for l in open(path)]
    for name in ('file', 'run', 'gpl'):
        lone.clear()
        for r in rows:
            if r['kind'] == 'lone': lone[r['day'], r['rec']][0] += r[name]; lone[r['day'], r['rec']][1] += 1
        for kind in ('both', 'after', 'before'):
            out = []
            for k in range(6):
                got = due = 0.
                for r in rows:
                    if r['kind'] != kind or r['bin'] != k: continue
                    if kind == 'both': got += r[name]; due += r[name + '0']
                    else:
                        a, b = lone[r['day'], r['rec']]
                        if b >= 10: got += r[name]; due += a / b
                out.append('%5.1f' % (100 - 100 * got / due))
            print('%-5s %-7s loss in %%:' % (name, kind), '  '.join(out))
def missed(folder):
    """a call listed at a corner recorder and again, at a steady delay, is not needed: here we take couples of entries of two recorders at most 9.6 s apart
    and ask how often a third recorder lists anything within 10 s, by the time since its last entry before that window and to its next after it"""
    after = [[0, 0] for _ in B]; before = [[0, 0] for _ in B]
    for p in sorted(glob.glob(os.path.join(folder, '*.selections.txt'))):
        if os.path.basename(p)[:8] in ('20190228', '20190328', '20190425'): continue
        E = defaultdict(list)
        for r in csv.DictReader(open(p), delimiter='\t'):
            if float(r['Score']) >= .75: E[int(r['Channel'])].append((float(r['Begin Time (s)']) + float(r['End Time (s)'])) / 2)
        for c in E: E[c].sort()
        mid = E[5]                                                                      # recorder 5 stands in the middle, at most 7.6 s from the others
        for x in (1, 2, 3, 4):
            for t in E[x]:
                o = [c for c in (1, 2, 3, 4) if c != x and bisect.bisect(E[c], t + 9) > bisect.bisect_left(E[c], t - 9)]
                if len(o) < 2: continue
                u, v = t - 8, t + 8; i, j = bisect.bisect_left(mid, u), bisect.bisect(mid, v); hit = j > i
                l = u - mid[i - 1] if i else 1e9; n = mid[j] - v if j < len(mid) else 1e9
                for k, (a, b) in enumerate(B):
                    if a <= l < b: after[k][0] += hit; after[k][1] += 1
                    if a <= n < b: before[k][0] += hit; before[k][1] += 1
    print('middle recorder lists something within 8 s of a call heard at three corners; by seconds between its last entry and that window, and its next entry and the window')
    print('after ', '  '.join('%.3f of %d' % (a / b, b) for a, b in after)); print('before', '  '.join('%.3f of %d' % (a / b, b) for a, b in before))
{'planted': planted, 'missed': missed}[sys.argv[1]](sys.argv[2])

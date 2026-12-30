"""Written in review, after the score, from the plan. Standard library only, public files only.
After a diving call of the tag wearer, do other whales start more calls than after the same whale's other calls?
Usage: python3 -I answer.py S19A.csv retag_context.csv"""
import bisect, csv, random, sys
from collections import defaultdict
from statistics import mean
G = [f'ICI{i}' for i in range(1, 41)]
ctx = {int(r['row']): r for r in csv.DictReader(open(sys.argv[2]))}
own, other, every = defaultdict(list), defaultdict(list), defaultdict(set)
for k, r in enumerate(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')), 2):
    t, s, tag = float(r['TsTo']), None, r['Tag']; every[tag].add(t)
    g = [float(r[c] or 0) for c in G]; n = float(r['nClicks'] or 0)
    if float(r['Focal'] or -1) == 1: own[tag].append((t, n, g, k, r['Name'].strip().upper()))
    elif float(r['Focal'] or -1) == 0: other[tag].append((t, n, g))
dropped = 0
for tag, O in other.items():                 # another whale's call that is a wearer's call listed twice
    keep = {}
    for t, n, g in O:
        twice = any(abs(t - u) < .001 or (abs(t - u) < 2 and n == m and max(abs(a - b) for a, b in zip(g, h)) < .01) for u, m, h, _, _ in own[tag])
        dropped += twice
        if not twice: keep[t] = 1
    other[tag] = sorted(keep)
rows = []
for tag, W in own.items():
    A = sorted(every[tag]); S = [[A[0]]]     # stretches of calling, a pause over 60 s ends one
    for t in A[1:]: S.append([t]) if t - S[-1][-1] > 60 else S[-1].append(t)
    start = [s[0] for s in S]; O = other[tag]
    for t, n, g, k, name in W:
        c = ctx.get(k)
        if not c or c['dual_credit'] != '0' or c['motion'] != 'ok': continue
        s = S[bisect.bisect_right(start, t) - 1]; a, L = s[0], s[-1] - s[0] + 4
        m = [u for u in O if s[0] <= u <= s[-1]]
        def more(p, z):                      # starts in (t+p, t+z] less what turning the others round in the stretch gives on average
            lo, hi = max(t + p, a), min(t + z, a + L)
            return sum(t + p < u <= t + z for u in m) - len(m) * max(0, hi - lo) / L
        rows.append((name if name not in ('', 'NAN', 'UNKNOWN', 'UNK', '0') else 'tag ' + tag, float(c['vertical_ms']) > .2, more(0, 4), more(0, 10) - more(-10, 0), tag))
print('other whales\' calls that repeat a wearer call, left out:', dropped, '| usable wearer calls', len(rows), 'diving', sum(r[1] for r in rows))
def score(i, rows):
    B = defaultdict(lambda: ([], []))
    for r in rows: B[r[0]][not r[1]].append(r[i])
    return {w: (mean(d) - mean(o), (1 / (1 / len(d) + 1 / len(o))) ** .5) for w, (d, o) in B.items() if len(d) >= 5 and len(o) >= 5}
avg = lambda E: sum(e * w for e, w in E) / sum(w for _, w in E)
rng = random.Random(1)
for i, name in ((2, '4 s after'), (3, '10 s after minus 10 s before')):
    E = score(i, rows); V = list(E.values()); B = sorted(avg(rng.choices(V, k=len(V))) for _ in range(10000))
    out = [avg([v for x, v in E.items() if x != w]) for w in E]
    print(f'{name:29s} {avg(V):+.3f} ({B[250]:+.3f} to {B[9750]:+.3f}), {len(E)} whales, {sum(e > 0 for e, _ in V)} above 0, without each whale {min(out):+.3f} to {max(out):+.3f}')

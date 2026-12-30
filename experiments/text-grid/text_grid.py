"""Codas written as text on a time grid: how often is the call type still told? Standard library only, written in review.
Usage: python3 -I text_grid.py DominicaCodas.csv [coda-pairs.csv]
With tools/coda-pairs.csv, the second row of a call that two tags recorded is left out, after the types were chosen.
A call gets the commonest type among the 5 nearest calls of OTHER days with the same number of clicks seen (sum of gap differences).
Score: share told rightly, mean over types. 'Text' = one sign per cell, so two clicks in one cell become one. 'Gaps' = each gap rounded alone, no click lost."""
import csv, random, sys
from collections import Counter, defaultdict
from datetime import datetime
def day(s):
    for f in ('%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y', '%Y-%m-%d'):
        try: return datetime.strptime(s.strip(), f).date()
        except ValueError: pass
    raise ValueError(s)
R, lines = [], []
for line, r in enumerate(csv.DictReader(open(sys.argv[1], encoding='utf-8-sig')), 2):
    n = int(float(r['nClicks']))
    if 'NOISE' in r['CodaType'] or not 3 <= n <= 10: continue
    g = [1000 * float(r[f'ICI{i}']) for i in range(1, n)]
    R.append((r['CodaType'], day(r['Date']), g)); lines.append(line)
size, days, second = Counter(t for t, _, _ in R), defaultdict(set), set()
for t, d, _ in R: days[t].add(d)
if len(sys.argv) > 2:
    P = [r for r in csv.DictReader(open(sys.argv[2], encoding='utf-8')) if r['table'] == 'DominicaCodas']
    for r in P: second.add(int(r['line']) if r['click_twice'] == r['line'] else int(r['other_line']))
R = [r for r, k in zip(R, lines) if size[r[0]] >= 50 and len(days[r[0]]) >= 5 and min(r[2]) > 0 and k not in second]
types = sorted({t for t, _, _ in R}); print(len(R), 'rows,', len(types), 'types,', len({d for _, d, _ in R}), 'days')
rng = random.Random(9)
def text(g, step):
    x = rng.random() * step; c = [0]
    for v in g: x += v; k = int(x // step); c.append(k)
    c[0] = 0; c = sorted(set(c)); return [(b - a) * step for a, b in zip(c, c[1:])]
def told(V):
    by = defaultdict(list)
    for i, v in enumerate(V): by[len(v)].append(i)
    ok = {}
    for ix in by.values():
        for i in ix:
            a = V[i]; near = sorted((sum(abs(p - q) for p, q in zip(a, V[j])), rng.random(), R[j][0]) for j in ix if R[j][1] != R[i][1])[:5]
            ok[i] = bool(near) and Counter(t for *_, t in near).most_common(1)[0][0] == R[i][0]
    return {t: sum(ok[i] for i in ok if R[i][0] == t) / sum(r[0] == t for r in R) for t in types}
G = [g for *_, g in R]; out = {}
for name, V in (('exact gaps', G), ('text, 31.25 ms', [text(g, 31.25) for g in G]), ('text, 10 ms', [text(g, 10) for g in G]), ('gaps rounded, 31.25 ms', [[31.25 * round(v / 31.25) for v in g] for g in G])):
    out[name] = s = told(V); print(f'{name:24s} {sum(s.values()) / len(s):.3f}', flush=True)
a, b = out['exact gaps'], out['text, 31.25 ms']; print('types that lose most on 31.25 ms:', ', '.join(f'{t} {a[t]:.0%} to {b[t]:.0%}' for t in sorted(types, key=lambda t: b[t] - a[t])[:5]), '| 5R1', f"{a['5R1']:.1%} to {b['5R1']:.1%}" if '5R1' in a else '')

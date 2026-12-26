"""The shared depth at Savannah Deep and Wilmington, measured again from the sound (#2559): the posted numbers, from the tables here.

    python3 experiments/depth-elsewhere/from-sound/check.py        about a minute, Python 3 with numpy, pandas and scipy, no download"""
import json, math, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'aeon' / 'from-sound'))
from recalc import Check, lines

c = Check(__file__, 'T-2559 from the sound: posted numbers beside those from the tables of this folder')
c.project({'depth-elsewhere/elsewhere.csv': 'f8af1942dd0ee5ee5f1e9cb0b67ad1c671f9f78a1b66052b608c37ddad77fdda'})
c.copy(*[f'programs/{n}.py' for n in 'compare score score2 extras repair strict falsecheck unmatched firstscore'.split()], 'sample.csv')

# whales.csv.gz also has tracks for which the echo was sought in a wrong direction (an early check); our whales are those with turn 0
rows = lines(c.here / 'whales.csv.gz')
(c.w / 'whales-2-all.csv').write_text('\n'.join(rows) + '\n')
head, *body = [x.split(',') for x in rows]
t = head.index('turn')
(c.w / 'whales-2.csv').write_text('\n'.join(','.join(r[:t] + r[t + 1:]) for r in [head] + [r for r in body if float(r[t]) == 0]) + '\n')
(c.w / 'whales-1.csv').write_text('\n'.join(lines(c.here / 'whales-first.csv.gz')) + '\n')
(c.w / 'gh-all.csv').write_text('\n'.join(lines(c.here / 'late-echo.csv.gz')) + '\n')

# our whales beside the table's, first and second run; then everything that reads these
c.run({'first run': ['compare.py', 'whales-1.csv'], 'second run': ['compare.py', 'whales-2.csv']})
for n in ('first', 'second'):
    (c.w / f'{n}-run.txt').write_text(c.text[f'{n} run'])
c.run({'extras': ['extras.py', 'whales-2.csv']})
c.run({'repair': ['repair.py', '.'], 'falsecheck': ['falsecheck.py', '.'], 'firstscore': ['firstscore.py'], 'strict': ['strict.py'], 'unmatched': ['unmatched.py', 'pairs']})

r, q = 'repair', 'firstscore'
FROZEN = ("plan's frozen score: plain N (N to N)", "plan's frozen score: ... less strangers N (N to N)")
PAGE = ("page's definitions: ... plain N (N to N)", "page's definitions: ... less strangers N (N to N)")
two = lambda pats, after: [(r, p, after) for p in pats]
OURS, OUT, LEFT = 'my whales, second run', 'without them, usual fitted again', 'left out altogether'
c.section('THE TWO SCORES, second run')
c.item('score fixed beforehand: plain; less strangers', '+0.20 (0.08 to 0.35); +0.28 (0.14 to 0.41)', *two(FROZEN, OURS))
c.item('definitions of the page', '+0.29 (0.17 to 0.44); +0.23 (0.06 to 0.42)', *two(PAGE, OURS))
c.item('the table', '+0.43 (0.27 to 0.58); +0.37 (0.18 to 0.54)', *two(PAGE, 'the table, the 70 recordings'))
c.item('never turned to the table: fixed score', '+0.20, +0.28', (r, FROZEN[0][:-9], 'never turned'), (r, FROZEN[1][:-9], 'never turned'))
c.item('  definitions of the page', '+0.27, +0.30', (r, PAGE[0][:-9], 'never turned'), (r, PAGE[1][:-9], 'never turned'))

c.section('WHAT THE PLAN ASKED FOR')
smp = [x.split(',') for x in lines(c.here / 'sample.csv')]
g = [x[smp[0].index('group')] for x in smp[1:]]
c.item('recordings: scored pair, others of the table, outside it', '70, 30, 60', [g.count('pairs'), g.count('table'), g.count('near') + g.count('far')])
c.item('recorders', '8', [len({x[smp[0].index('deployment')] for x in smp[1:]})])
R2 = 'second run: '
found = c.get(q, R2 + 'found N of N')
near, close, deep = [c.get(q, R2 + p)[0] for p in ('... bearing within 3 deg N', '... within 20% N', '... within 100 m N')]
pc = lambda a, b: 100 * a / b
c.item('whales of the table found', '236 of 336, 70%, chance 14%', found, [pc(*found)], ('strict', 'full whales only: ... by chance N%'))
c.item('bearings within 3 degrees', '177 of 236, 75%', [near, found[0], pc(near, found[0])])
c.item('distance: middle ratio, within 20%', '1.01, 211 of 236, 89%', (q, R2 + '... distance ratio median N'), [close, found[0], pc(close, found[0])])
c.item('depth: middle difference, within 100 m', '26 m, 201 of 236, 85%', (q, R2 + '... |difference| N m'), [deep, found[0], pc(deep, found[0])])
A = json.loads((c.here / 'arrays.json').read_text())
tilt = {k: math.degrees(math.acos(v['up'][0])) for k, v in A.items()}
over = sorted(v for v in tilt.values() if v > 15)
c.item('vertical more than 15 degrees from the mast: recorders, from, to', '3 of 8, 18.5 to 20.5', [len(over), len(tilt), over[0], over[-1]])
c.note('    ' + ', '.join(f'{k} {v:.1f}' for k, v in tilt.items()))

c.section('AFTERWARDS')
by = {k: c.get('falsecheck', f'{k} N N N') for k in tilt}
c.item('whales at the three tilted recorders, all', '181 of 465', [sum(by[k][0] for k in tilt if tilt[k] > 15), sum(v[0] for v in by.values())])
c.item('  without them', '+0.26 (0.08 to 0.52); +0.30 (0.14 to 0.52)', *two(PAGE, OUT))
c.item('one depth from the table, one from us', '+0.40 (0.25 to 0.55)', (r, 'table against mine, res: N (N to N)'))
c.item('first run, fixed score', '+0.20 (0.06 to 0.35); +0.28 (0.13 to 0.43)', *[('first run', f'{k}: N (N to N)', '--- my whales alone') for k in ('res', 'less')])
c.item('  definitions of the page', '+0.21 (0.07 to 0.39); +0.16 (-0.01 to 0.37)', (q, 'first run, my whales: ... plain N (N to N)'), (q, 'first run, my whales: ... less strangers N (N to N)'))
c.item('  first, looser matching', '304 of 336', ('second run', 'ALL: ... found N'), ('second run', 'ALL: table whales N'))
c.item('our whales without a partner', '262 of 465, 56%', ('unmatched', 'mine, ... partner, N without'), ('unmatched', 'table: N full'), (lambda a, b: [pc(a[0], b[0])])(c.get('unmatched', 'mine, ... partner, N without'), c.get('unmatched', 'table: N full')))
c.item('  with a whale of the table within 6 degrees', '152', ('unmatched', 'of these N have'))
c.item('echo sought 4.3 and 6.9 s late: whales', '141 and 144', ('falsecheck', '4.3: N, 6.9: N'))
c.item('  in recordings, of those with a whale of ours', '19 of 68', ('falsecheck', 'false whales N of N'))
c.item('  for every 100 real ones', '30 and 31', [pc(v, sum(b[0] for b in by.values())) for v in c.get('falsecheck', '4.3: N, 6.9: N')])
c.item('  at wil532, beside the real ones', '92 and 94, beside 159', by['wil532'][1:] + by['wil532'][:1])
c.item('  without these recordings', '+0.35 (0.14 to 0.55); +0.41 (0.24 to 0.57)', *two(PAGE, LEFT))
S2 = ('... plain N', '... less strangers N')
worse = [c.get('falsecheck', f'table, recordings {k} false ones: {p}')[0] for p in S2 for k in ('without', 'with')]
c.item('  scores of the table that are lower in the 19 recordings than in the others (posted in words)', '2', [(worse[1] < worse[0]) + (worse[3] < worse[2])])
c.item('Wilmington alone', '+0.20; +0.14 (-0.05 to 0.36)', (r, PAGE[0][:-9], 'my whales wil'), (r, PAGE[1], 'my whales wil'))
ex = [x.split(',') for x in (c.w / 'extras-2.csv').read_text().splitlines()]
i, j, k = (ex[0].index(n) for n in ('group', 'deployment', 'file'))
out = sorted({(x[j], x[k]) for x in ex[1:] if x[i] in ('near', 'far')})
c.item('recordings outside the table with whales by our rules', '3 of 60', [len(out), g.count('near') + g.count('far')])
want = [('wil379', '20180806T005759'), ('wil511', '20180122T080656'), ('wil532', '20200107T095730')]
c.item('  the three that were named', '3', [len(set(out) & set(want))])

c.finish(['the tracks themselves, the arrays and the whales with a late echo: clicks, echoes and depths need the sound (README, "From the sound")',
          'that the last score of the first run rose through wil379 and not sav679: a trial of a critic, its program is not here'])

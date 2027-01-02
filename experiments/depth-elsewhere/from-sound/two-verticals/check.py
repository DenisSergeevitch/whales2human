"""T-2559 again with two verticals for the recorder wil532, one before 6 April 2020 and one from then on: every score of ../README.md that this changes.

    python3 experiments/depth-elsewhere/from-sound/two-verticals/check.py        about a minute, Python 3 with numpy, pandas and scipy, no download

Only the rows of wil532 change. The programs of ../programs are run as they are."""
import json, math, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2] / 'aeon' / 'from-sound'))
import numpy as np
import pandas as pd
from recalc import Check, lines

c = Check(__file__, 'T-2559 with two verticals at wil532: written numbers beside those from the tables')
c.project({'depth-elsewhere/elsewhere.csv': 'f8af1942dd0ee5ee5f1e9cb0b67ad1c671f9f78a1b66052b608c37ddad77fdda'})
c.copy(*[f'../programs/{n}.py' for n in 'compare score score2 extras repair strict'.split()], '../sample.csv', 'leave.py', 'followed.py', 'followed-2986.csv')

old, new = lines(HERE.parent / 'whales.csv.gz'), lines(HERE / 'whales-wil532.csv.gz')
assert old[0] == new[0]
head = old[0].split(',')
t, d, e = (head.index(k) for k in ('turn', 'deployment', 'enter'))
rows = [r for r in old[1:] if r.split(',')[d] != 'wil532'] + new[1:]
(c.w / 'whales-2-all.csv').write_text('\n'.join([old[0]] + rows) + '\n')
(c.w / 'whales-2.csv').write_text('\n'.join(','.join(x[:t] + x[t + 1:]) for x in [head] + [r.split(',') for r in rows] if x[t] == 'turn' or float(x[t]) == 0) + '\n')
(c.w / 'posted.csv').write_text('\n'.join(old) + '\n')
(c.w / 'gh-all.csv').write_text('\n'.join(lines(HERE.parent / 'late-echo.csv.gz')) + '\n')
c.run({'second run': ['compare.py', 'whales-2.csv']})
(c.w / 'second-run.txt').write_text(c.text['second run'])
c.run({'extras': ['extras.py', 'whales-2.csv']})
c.run({'repair': ['repair.py', '.'], 'strict': ['strict.py'], 'leave': ['leave.py'], 'followed': ['followed.py']})

FROZEN = ("plan's frozen score: plain N (N to N), N pairs, N days", "plan's frozen score: ... less strangers N (N to N)")
PAGE = ("page's definitions: ... plain N (N to N)", "page's definitions: ... less strangers N (N to N)")
two = lambda pats, after: [('repair', p, after) for p in pats]
OURS = 'my whales, second run'
c.section('THE TWO SCORES')
c.item('score fixed beforehand: plain, pairs, days; less strangers', '+0.09 (-0.10 to 0.33), 1,115 pairs, 39 days; +0.22 (0.03 to 0.42)', *two(FROZEN, OURS))
c.item('definitions of the page', '+0.22 (0.05 to 0.43); +0.25 (0.09 to 0.43)', *two(PAGE, OURS))
c.item('  every pair alike', '+0.10 (-0.08 to 0.35)', ('repair', "page's definitions: ... every pair weighs the same N (N to N)", OURS))
c.item('  never turned to the table', '+0.20 (0.03 to 0.41); +0.30 (0.13 to 0.50)', *two(PAGE, 'never turned'))
c.item('fixed score with "usual" fitted on the table', '+0.19 (-0.00 to 0.43); +0.25 (0.08 to 0.44)', *[('second run', f'{k}: N (N to N)', 'usual from the table') for k in ('res', 'less')])
c.item('the table, cut to the whales we found, fixed score', '+0.44 (0.25 to 0.59); +0.32 (0.09 to 0.54)', *[('second run', f'{k}: N (N to N)', '--- the same, only whales I found') for k in ('res', 'less')])
c.item('Savannah Deep alone, fixed score', '+0.39 (0.09 to 0.61); +0.36 (0.06 to 0.63)', ('repair', "plan's frozen score: plain N (N to N)", 'my whales sav'), ('repair', FROZEN[1], 'my whales sav'))
c.item('  definitions of the page', '+0.53 (0.26 to 0.73); +0.60 (0.45 to 0.75)', *two(PAGE, 'my whales sav'))
c.item('Wilmington alone, fixed score', '-0.03 (-0.20 to 0.23); +0.13 (-0.07 to 0.41)', ('repair', "plan's frozen score: plain N (N to N)", 'my whales wil'), ('repair', FROZEN[1], 'my whales wil'))
c.item('  definitions of the page', '+0.11 (-0.06 to 0.35); +0.18 (0.00 to 0.38)', *two(PAGE, 'my whales wil'))
c.item('one depth from the table, one from us', '+0.43 (0.29 to 0.58)', ('repair', 'table against mine, res: N (N to N)'))

c.section('WITHOUT wil532, AND wil532 ALONE')
LEAVE = lambda pats, after: [('leave', p, after) for p in pats]
PLAIN = ("plan's frozen score: plain N (N to N)", FROZEN[1])
c.item('ours without it, fixed score', '+0.29 (0.11 to 0.44); +0.35 (0.17 to 0.51)', *LEAVE(PLAIN, 'ours without wil532'))
c.item('  definitions of the page', '+0.38 (0.20 to 0.55); +0.33 (0.10 to 0.58)', *LEAVE(PAGE, 'ours without wil532'))
c.item('the table without it, fixed score', '+0.50 (0.25 to 0.69); +0.36 (0.09 to 0.63)', *LEAVE(PLAIN, 'the table without wil532'))
c.item('  definitions of the page', '+0.53 (0.36 to 0.68); +0.45 (0.24 to 0.62)', *LEAVE(PAGE, 'the table without wil532'))
c.item('ours at wil532 alone, fixed score, pairs, days', '-0.13 (-0.34 to 0.21), 458 pairs, 7 days', ('leave', FROZEN[0], 'ours, wil532 alone'))
c.item('  definitions of the page', '-0.11 (-0.28 to 0.25)', ('leave', PAGE[0], 'ours, wil532 alone'))
c.item('the table at wil532 alone, definitions of the page', '+0.11 (-0.04 to 0.23)', ('leave', PAGE[0], 'the table, wil532 alone'))

c.item('ours at wil532 alone as posted, one vertical, fixed score, pairs, days', '+0.05 (-0.04 to 0.22), 381 pairs, 7 days', ('leave', FROZEN[0], 'wil532 alone as posted'))
c.item('ours without sav509; without wil504; definitions of the page, plain', '+0.13 (-0.03 to 0.35); +0.17 (-0.02 to 0.42)', ('leave', PAGE[0], 'ours without sav509'), ('leave', PAGE[0], 'ours without wil504'))
c.item('without the three recorders over 15 degrees, fixed score', '+0.05 (-0.17 to 0.38), 698 pairs, 20 days; +0.18 (-0.05 to 0.47)', *two(FROZEN, 'without them, usual fitted again'))
c.item('  definitions of the page', '+0.14 (-0.08 to 0.50); +0.16 (-0.07 to 0.63)', *two(PAGE, 'without them, usual fitted again'))
c.item('never turned to the table, less strangers: as in the two scores', '+0.20; +0.30', ('repair', "page's definitions: ... plain N", 'never turned'), ('repair', "page's definitions: ... less strangers N", 'never turned'))
c.item('without the 19 recordings with impossible echoes, fixed score', '+0.27 (0.08 to 0.44); +0.37 (0.12 to 0.58)', ('repair', PLAIN[0], 'left out altogether'), ('repair', FROZEN[1], 'left out altogether'))
c.item('  definitions of the page', '+0.35 (0.14 to 0.55); +0.39 (0.18 to 0.58)', *two(PAGE, 'left out altogether'))

c.section('THE WHALES')
full = lambda R: [x for x in (r.split(',') for r in R) if float(x[t]) == 0 and x[e] == 'True']
A, B, W = full(old[1:]), full(rows), full(new[1:])
f = head.index('file')
c.item('whales by our rules, all recordings: before, now', '568, 584', [len(A), len(B)])
c.item('  at wil532', '194, 210', [sum(x[d] == 'wil532' for x in A), len(W)])
c.item('  of these before 6 April and after, now', '63, 147', [sum(x[f] < '20200406' for x in W), sum(x[f] >= '20200406' for x in W)])
c.item('whales of the table found, by chance', '232 of 336, 69%, 14%', ('strict', 'full whales only: found N of N (N%), by chance N%'))
c.item('  bearings within 3 degrees; distance within 20%; depth: middle difference, within 100 m', '72%; 84%; 32 m, 81%', ('strict', 'full whales only: ... within 3 deg N%'), ('strict', 'full whales only: ... within 20% N%'), ('strict', 'full whales only: ... middle difference N m, within 100 m N%'))

c.section('AT wil532, THE TABLE BESIDE US, BEFORE AND AFTER THE TILT')
E = pd.read_csv(c.w / 'extras-2.csv')
M = pd.read_csv(c.w / 'whales-2-match.csv')
from scipy.optimize import linear_sum_assignment as lsa
got = []
for name, g in M[M.deployment == 'wil532'].groupby('file'):
    w = E[(E.deployment == 'wil532') & (E.file == name)]
    if len(w):   # as in strict.py: one to one, nearest in distance within 6 degrees, our full whales only
        x = np.abs((g.bearing.values[:, None] - w.b.values + 180) % 360 - 180)
        r = np.abs(np.log(w.range.values / g.range.values[:, None]))
        for i, j in zip(*lsa(np.where(x < 6, r, 99.))):
            if x[i, j] < 6:
                got.append((name >= '20200406', w.depth.values[j] - g.depth.values[i], w.range.values[j] / g.range.values[i]))
got = pd.DataFrame(got, columns=['after', 'deeper', 'ratio'])
for after, label in ((False, 'to 5 April 2020'), (True, 'from 6 April 2020')):
    q = got[got.after == after]
    c.item(f'{label}: whales of both, ours deeper by (middle, m), our distance over theirs (middle)', {False: '12, 104, 1.37', True: '48, 15, 1.00'}[after], [len(q), q.deeper.median(), q.ratio.median()])

V = json.loads((HERE / 'verticals.json').read_text())['wil532']
lean = lambda u: [math.degrees(math.acos(u[0])), math.degrees(math.atan2(u[2], u[1]))]
c.item('verticals: degrees from the mast, toward', '20.7 toward 42; 9.5 toward 46', *[lean(v['up']) for v in V.values()])
season = json.loads((HERE.parent / 'arrays.json').read_text())['wil532']['up']
c.item('  the one vertical used before', '12.1 toward 47', lean(season))

c.section('RECORDINGS IN WHICH #2986 FOLLOWS A WHALE, AND THE OTHERS: FIXED SCORE, TWO FITS')
K = 'plain, {0}: followed N (N to N), N pairs, N days | others N (N to N), N pairs, N days | others less followed N (N to N)'
L = K.replace('plain', 'less strangers')
for who, fit, plain, less in (
        ('ours as posted', 'all whales', '+0.16 (-0.02 to 0.35), 398, 17; +0.22 (0.07 to 0.47), 640, 28; difference +0.05 (-0.18 to 0.34)', '+0.23 (-0.03 to 0.34), 264, 11; +0.30 (0.11 to 0.52), 509, 23; difference +0.07 (-0.17 to 0.45)'),
        ('ours as posted', 'fitted again', '-0.02 (-0.15 to 0.14), 398, 17; +0.06 (-0.04 to 0.24), 640, 28; difference +0.08 (-0.11 to 0.29)', '-0.14 (-0.36 to 0.40), 50, 6; +0.22 (-0.00 to 0.48), 418, 20; difference +0.35 (-0.25 to 0.78)'),
        ('ours, two verticals', 'all whales', '-0.08 (-0.31 to 0.29), 450, 17; +0.21 (0.04 to 0.50), 665, 28; difference +0.30 (-0.13 to 0.64)', '+0.25 (-0.03 to 0.37), 239, 10; +0.20 (-0.01 to 0.53), 518, 23; difference -0.05 (-0.29 to 0.39)'),
        ('ours, two verticals', 'fitted again', '-0.10 (-0.21 to 0.11), 450, 17; +0.08 (-0.04 to 0.30), 665, 28; difference +0.19 (-0.07 to 0.42)', '-0.13 (-0.36 to 0.40), 49, 5; +0.14 (-0.08 to 0.50), 459, 20; difference +0.27 (-0.33 to 0.81)'),
        ('the table of the page', 'all whales', '+0.55 (0.25 to 0.74), 123, 22; +0.36 (0.16 to 0.62), 221, 29; difference -0.19 (-0.44 to 0.18)', '+0.38 (-0.07 to 0.68), 85, 19; +0.28 (0.07 to 0.63), 182, 24; difference -0.10 (-0.46 to 0.49)'),
        ('the table of the page', 'fitted again', '+0.48 (0.25 to 0.60), 123, 22; +0.27 (0.11 to 0.47), 221, 29; difference -0.20 (-0.38 to 0.07)', '+0.22 (-0.15 to 0.37), 46, 9; +0.33 (0.06 to 0.55), 151, 22; difference +0.11 (-0.12 to 0.61)')):
    c.item(f'{who}, {fit}: followed; others', plain, ('followed', K.format(fit), who))
    c.item('  less strangers', less, ('followed', L.format(fit), who))
c.item('our whales as posted in the 70 recordings, followed, others; their recordings', '465, 167, 298; 29, 39', ('followed', 'ours as posted: whales N, in followed recordings N, in the others N; recordings N and N'))
c.item('  two verticals', '476, 172, 304; 29, 39', ('followed', 'ours, two verticals: whales N, in followed recordings N, in the others N; recordings N and N'))

c.finish(['the fits of the verticals and the whales themselves: they need the clicks (README, "From the sound")', 'the leans of the ten periods and the draws of days: leans.txt, printed by leans.py from the clicks'])

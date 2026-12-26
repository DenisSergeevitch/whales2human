"""The course inside the Gulf of Maine, measured again from the sound (#2233): the posted numbers, from the tables here.

    python3 experiments/aeon/from-sound/check.py        about a minute, Python 3 with numpy, pandas and scipy, no download"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from recalc import Check

c = Check(__file__, 'T-2233 from the sound: posted numbers beside those from the tables of this folder')
c.project({'aeon/inner-tracks.csv.gz': '43da6c1774b821b1cb6fa86f69531dfb85f053c60ff5d7c90a94ec5156e5d221',
           'aeon/course-tracks.csv.gz': 'd68fa9327ff58471a70b4d43bb29fe94779dd5e9728674c5c5dc05199041cb7a'})
P = [f'programs/{n}.py' for n in 'course compare after common round2 exchange root2 turnfree sameday cut'.split()]
c.copy(*P, into='programs')
c.copy('programs/cut.py', 'sample.csv')
c.copy(*[f'split/{n}.py' for n in 'lists split after final own more'.split()], into='split')
c.unpack('tracks.csv.gz', '{}.csv')
T, F = '../../repo/experiments/aeon/', 'first-run.txt'

# 1. the table's pairs, then our whales beside the table's; 2. everything that reads these two
c.run({'pairs of the table': ['programs/course.py', T + 'inner-tracks.csv.gz']})
c.run({'first run': ['programs/compare.py', 'mine.csv', T + 'inner-tracks.csv.gz', 'sample.csv']})
(c.w / F).write_text(c.text['first run'])
c.run({'lists': ['split/lists.py', 'lists.csv']})
own = ['mine.csv', 'lists.csv', T, F, 'sample.csv']
c.run({
    'round2': ['programs/round2.py'],
    'own': ['split/own.py', *own],
    'more': ['split/more.py', *own, 'split/own.py'],
    'sameday': ['programs/sameday.py', 'mine.csv'],
    'cut': ['programs/cut.py'],
    'exchange day': ['programs/exchange.py', 'day'],
    'exchange other': ['programs/exchange.py', 'other'],
    'after': ['-c', "import sys, runpy; sys.argv = ['programs/after.py', 'mine.csv', 'mine-match.csv']; g = runpy.run_path(sys.argv[0]); "
              "print('our score lies above', (g['obs'] > g['dr']).sum(), 'of', len(g['dr']), 'draws')"],
    'root2': ['programs/root2.py'],
    'turnfree': ['programs/turnfree.py'],
    'split after': ['split/after.py', 'mine.csv', 'lists.csv'],
    # the program of the split once more, with its unwrapping of the bearings switched off
    'split without unwrapping': ['-c', "import runpy, numpy, pandas; numpy.unwrap = lambda x: x; g = runpy.run_path('split/split.py'); L = pandas.read_csv('lists.csv'); "
                                 "M = pandas.read_csv('mine.csv'); M['day'] = M.deployment + M.recording.str.extract(r'\\.(\\d{8})')[0]; P = g['pairs'](M[M.recording.isin(set(L.recording))]).merge(L, on=['recording', 'a', 'b']); "
                                 "X, Y = P[P.matched], P[~P.matched]; g['groups'](X, 'matched 217', {}); [g['whole'](X, Y, w, 'mon', 100000, 0, w) for w in ('wsign', 'wscore')]; "
                                 "X, Y = X[X.low >= 2], Y[Y.low >= 2]; g['whole'](X, Y, 'wsign', 'mon', 100000, 0, 'clear')"],
})
c.run({'split final': ['split/final.py', 'mine.csv', 'lists.csv', '0']})  # a million draws, half a GB of memory

r, d, o = 'round2', 'exchange day', 'own'
FULL = '(N to N), N pairs'
c.section('FIRST RUN: rules fixed before the sound was opened')
c.item('our tracks, common course', '+0.20 (0.07 to 0.37), 531 pairs', (r, 'mine [Thu]: N ' + FULL, '== 9'))
c.item('the table', '+0.37 (0.24 to 0.56), 238 pairs', (r, 'table [Thu]: N ' + FULL, '== 9'))
c.item('recordings with a scored pair, others', '155, 30', ('after', "'pairs': N, 'single': N"))
c.item('whales of the table, all and in our recordings', '1,757, 436', ('cut', 'table: N whales'), ('cut', 'sample N whales'))
c.item('whales of table pairs found', '364 of 370', (r, 'whales of table pairs: found N of N'))
c.item('  in per cent', '98', (lambda a: [100 * a[0] / a[1]])(c.get(r, 'whales of table pairs: found N of N')))
c.item('all whales found', '430 of 436', (r, 'all sampled whales: found N of N'))
near = c.get(r, 'all sampled whales: ... within 3 deg N of N')
c.item('directions within 3 degrees', '416 of 430, 97', near, [100 * near[0] / near[1]])
c.item('drifts: correlation, same sign', '0.82, 166 of 170', (r, 'all sampled whales: ... drift r N, same sign N of N'))
c.item('whole tracks: score, above so many draws', '+0.15, 1,997 of 2,000', ('after', 'whole tracks N on'), ('after', 'our score lies above N of N'))
high = c.get('exchange other', 'first run | plain error : ... as high N of N')
c.item('the +0.20 itself, above so many draws', '1,998', [high[1] - high[0]])
c.item('pairs the table has too', '+0.31 (0.13 to 0.51), 215 pairs', (r, 'pairs the table has too [Thu]: N ' + FULL))
c.item('pairs the table lacks', '+0.10 (-0.04 to 0.29), 316 pairs', (r, 'pairs the table lacks [Thu]: N ' + FULL))
E = 'aeon2-ecs-AMAR507: ... drift r N, same sign N of N'
c.item('2024-25: drifts', '0.47, 24 of 27', (r, E))
c.item('  on the common half minutes', '0.83, 26 of 26', (r, '2024-25, drifts on the half minutes that both tracks have: r N, same sign N of N'))
c.item('Wilkinson Basin: drifts, directions', '-0.20, 1 of 2, 13 of 15', (r, 'wib-AMAR504: ... drift r N, same sign N of N'), (r, 'wib-AMAR504: ... within 3 deg N of N'))
c.item('Georges Basin: whales', '2', (r, 'geb-AMAR679: found N of'))
c.item('score without turning a recorder', '+0.20 (0.07 to 0.37), 531 pairs', ('turnfree', 'raw bearings: N ' + FULL))

c.item('recorders that had to be mirrored to fit the table (posted in words)', '4 of 5', [c.text['first run'].count('mirror -1'), c.text['first run'].count(' turn: mirror ')])

c.section('AFTERWARDS: with the rules of the page for a track')
c.item('all rules', '+0.41 (0.21 to 0.65), 223 pairs', (r, 'strict3 [Thu]: N ' + FULL, '== 9'))
c.item('  what they add', '+0.22 (0.06 to 0.42)', (r, '[Thu] first run to later run, ... change N (N to N)'))
c.item('  6 degrees, our "steady", no loudness limit', '+0.36, +0.37, +0.37', *[(r, f'{n} [Thu]: N', '== 9') for n in ('strict6', 'loose3', 'strict3-faint')])
c.item('first run with the loudness limit', '+0.25', (r, 'first-loud [Thu]: N', '== 9'))
c.item('error of a drift as on the page', '+0.21, +0.44', ('root2', 'mine N'), ('root2', 'strict3 N'))
c.item('without the tracks of four steps', '+0.19, 11 tracks', (r, 'five steps or more [Thu]: N'), (r, 'steps {4: N'))

c.section('AFTERWARDS: from the score of the table to ours')
c.item('the whole gap', '-0.18 (-0.36 to -0.06)', (r, '[Thu] whole gap, ... change N (N to N)'))
c.item('pairs that both have', '219', ('cut', "the table's directions: ... N pairs"))
c.item('217 of them: table, our whole tracks', '217, +0.35, +0.34', (r, '[Thu] the N pairs, your tracks to mine: N to N'))
c.item('  change', '-0.01 (-0.20 to 0.12)', (r, '[Thu] the 217 pairs, ... change N (N to N)'))
c.item('  our directions in the half minutes of the table', '+0.44', (r, 'with my directions: N'))
c.item('our further pairs, added to our 217', '314, -0.14 (-0.25 to -0.04)', (r, '[Thu] my N further pairs added to my 217: ... change N (N to N)'))
c.item('  added to the 217 of the table', '-0.16 (-0.29 to -0.06)', (r, '[Thu] my 314 further pairs added to your 217: ... change N (N to N)'))
ONE = 'one track for one whale'
c.item('one track for one whale: found, without a partner, all', '418, 182, 600', (r, 'whales with a track N', ONE + ' :'), (r, 'tracks without N', ONE + ' :'), ('first run', 'my whales N'))
c.item('  pairs with such a track', '283, +0.07', (r, 'without a partner [Thu]: ... , N pairs', ONE + ' :'), (r, 'without a partner [Thu]: N', ONE + ' :'))
c.item('planned matching: found, without a partner', '430, 186', (r, 'whales with a track N', 'first matching'), (r, 'tracks without N', 'first matching'))
c.item('  pairs with such a track', '286, +0.10', (r, 'without a partner [Thu]: ... , N pairs', 'first matching'), (r, 'without a partner [Thu]: N', 'first matching'))

c.section('AFTERWARDS: places, seasons, days')
c.item('2024-25: table', '43 pairs, +0.44', (r, 'table [Mon]: ... , N pairs', '== 8'), (r, 'table [Mon]: N', '== 8'))
c.item('  first run', '-0.00, 156 pairs', (r, 'mine [Mon]: N', '== 8'), (r, 'mine [Mon]: ... , N pairs', '== 8'))
c.item('  with the rules of the page', '+0.43, 26 pairs', (r, 'strict3 [Mon]: N', '== 8'), (r, 'strict3 [Mon]: ... , N pairs', '== 8'))
for day, a, b in (('Mon', '-0.15 to 0.51', '-0.20 to 1.00'), ('Thu', '-0.20 to 0.48', '0.12 to 1.00')):
    c.item(f'  ranges, weeks from {day}', f'{a} and {b}', *[(r, f'{n} [{day}]: ... (N to N)', '== 8') for n in ('mine', 'strict3')])
c.item('first run: 2022-23, Jordan Basin', '+0.46, 56 pairs, +0.22, 303 pairs',
       *[(r, f'first run, {n} [Thu]: {k}') for n in ('aeon2-AMAR507', 'aeon4-job-AMAR929') for k in ('N', '... , N pairs')])
low = [c.get(r, f'{a} [{w}]: ... (N to', b)[0] for w in ('Thu', 'Mon') for a, b in
       (('first run, aeon2-AMAR507', '== 11'), ('first run, aeon4-job-AMAR929', '== 11'), ('  mine', '== 9'), ('  strict3', '== 9'), ('  strict6', '== 9'), ('  loose3', '== 9'), ('  strict3-faint', '== 9'), ('  first-loud', '== 9'))]
c.item('  these two and all scores over all places, both kinds of weeks: ranges that reach 0', '0', [sum(x <= 0 for x in low)])
for n, name, posted in (('first run', 'first run', '+0.13 of +0.21, 130 of 2,000'), ('table, all recordings', 'table', '+0.21 of +0.37, 45'), ('later run', 'rules of the page', '+0.20 of +0.44, 3')):
    k = f'{n} | error of a drift as in far.py : '
    c.item(f'same day, {name}: left, score, draws as high', posted, (d, k + '... mean N'), (d, k + 'score N'), (d, k + '... as high N' + (' of N' if '2,000' in posted else '')))
c.item('  our first version', '+0.11 of +0.16, 17%', ('sameday', 'my tracks: ... middle N'), ('sameday', 'my tracks: whole tracks N'), ('sameday', 'my tracks: ... as high N%'))
c.item('  our second version', '+0.10 of +0.19, 3.6%', ('cut', 'first run: heard together ... mean N'), ('cut', 'first run: heard together N'), ('cut', 'first run: heard together ... as high N%'))
c.item('Wilkinson Basin: table', '4 pairs, -1.00', (r, '  table: N, N'))
c.item('  the same with our tracks, all of ours', '-0.23, 16 pairs, -0.02', (r, 'the pairs that the table has too: ... , N'), (r, 'my pairs there: N, N'))

c.section('LATER (split/): do large errors explain the 314 further pairs?')
f, s = 'split final', 'split after'
SG = ' pairs (N%): signs agree N (N to N)'
for n, g, posted in (('matched 217', '2 or more', '75 pairs, 35%, +0.49 (0.22 to 0.80)'), ('matched 217', '1 to 2', '66 pairs, 30%, +0.15 (-0.10 to 0.36)'), ('matched 217', 'below 1', '76 pairs, 35%, +0.05 (-0.18 to 0.26)'),
                     ('others 314', '2 or more', '57 pairs, 18%, +0.05 (-0.13 to 0.41)'), ('others 314', '1 to 2', '96 pairs, 31%, +0.08 (-0.21 to 0.32)'), ('others 314', 'below 1', '161 pairs, 51%, +0.10 (-0.04 to 0.24)')):
    c.item(f'{n}, smaller drift over its error {g}', posted, (f, f'{n} {g} N' + SG))
c.item('foretold for the 314 from the 217', '+0.49, +0.40, +0.14', *[(f, f'others 314 {g} ... by matched N') for g in ('2 or more', '1 to 2', 'below 1')])
c.item('clear pairs: difference', '0.44 (0.15 to 0.69)', (f, 'gap G N (N to N)', 'both 2 or more [mon'))
AW, PW = "all pairs, author's weight [mon", 'all pairs, posted weight [mon'
neg = lambda out, pat, after: [-v for v in (lambda a: (a[0], a[2], a[1]))(c.get(out, pat, after))]
c.item('weights of the page: 217, 314', '+0.23, +0.08', (f, 'matched N', AW), (f, 'others N', AW))
c.item('  gap, errors, rest', '0.14, 0.03 (0.01 to 0.07), 0.11 (-0.04 to 0.22)', (f, 'gap G N', AW), (f, 'errors take off N (N to N)', AW), neg(f, 'rest D N (N to N)', AW))
c.item('weights of the score: gap, errors, rest', '0.34, 0.02, 0.32 (0.11 to 0.55)', (f, 'gap G N', PW), (f, 'errors take off N', PW), neg(f, 'rest D N (N to N)', PW))
c.item('table: 260 pairs, below 1', '260, 53%', (o, 'author all N'), (o, 'author <1: ... (N%'))
c.item('  signs agree, beside our 314', '+0.25, +0.08', ('more', 'author 260 against 314, signs ... matched N'), ('more', 'author 260 against 314, signs ... others N'))
c.item('  difference', '0.16 (-0.04 to 0.34)', ('more', 'author 260 against 314, signs ... gap N (N to N)'))
c.item('clear pairs of the 314 with a track without a partner', '50 of 57', (o, 'clear others with partnerless track N'), (o, '314 >=2: N'))
c.item('week of 19 June 2023: clear pairs, 217 and 314', '31 of 75, 29 of 57', (s, 'matched N', 'that week, clear'), (s, 'matched N pairs'), (s, 'others N', 'that week, clear'), (s, 'others N pairs'))
WO = 'both 2 or more without week 2789'
c.item('  without it', '+0.65, +0.21, 0.44 (0.05 to 0.76)', (f, 'matched N', WO), (f, 'others N', WO), (f, 'gap G N (N to N)', WO))
c.item('two pairs moved to the 217', '0.40 (0.04 to 0.67)', ('more', '219/312 clear ... gap N (N to N)'))
c.item('foretold for the 314 from their own clear pairs', '+0.05, +0.04, +0.01', *[(o, f'314 {g}: ... own N', '-- mon') for g in ('>=2', '1-2', '<1')])
c.item('  from the clear pairs of the table', '+0.44, +0.36, +0.13', *[(o, f'314 {g}: ... author N', '-- mon') for g in ('>=2', '1-2', '<1')])
c.item('plain error: clear pairs', '+0.38, 104, +0.09, 101', *[(o, f'{n} >=2: {k}', '== plain') for n in ('217', '314') for k in ('... signs N', 'N')])
c.item('without the week of 17 July 2023: clear pairs', '0.33 (0.05 to 0.61)', (f, 'gap G N (N to N)', 'both 2 or more without week 2793'))
c.item('  rest, weights of the page and of the score', '0.05 (-0.08 to 0.12), 0.21 (0.07 to 0.41)', (o, 'signs ... rest N (N to N)', 'without 2023-07-17'), neg(f, 'rest D N (N to N)', 'posted weight without week 2793'))

c.item('  days of that week, June 2023', '22 and 23', ('more', "['202306N', '202306N']"))
U = 'split without unwrapping'
c.item('without unwrapping: the 217 in three groups, the middle one agrees by', '74, 66, 77, +0.16', *[(U, f'matched 217 {g} N') for g in ('2 or more', '1 to 2', 'below 1')], (U, 'matched 217 1 to 2 ... agree N'))
reach = lambda pats: sum(lo * hi <= 0 for lo, hi in (c.get(*p) for p in pats))
RO = 'rest ... (N to N)'
c.item('  ranges of the rest that reach 0: weights of the page, of the score, clear pairs (posted in words: all three readings stay)', '1, 0, 0', [reach([(U, 'rest D ... (N to N)', w)]) for w in ('wsign [', 'wscore [', 'clear [')])
c.item('plain error or weeks from Thursday: the same, of three each (posted in words: both readings stay)', '3 and 0', [reach([(o, f'{w} {RO}', k) for k in ('-- thu', '== plain', '== plain')]) for w in ('signs [217,314]: ...', 'score weight [217,314]: ...')])

c.finish(['the tracks themselves: clicks, directions and tracks need the sound (README, "From the sound")',
          'that the six recordings of the Northeast Channel gave the same tracks by every reading of "steady" (frozen.txt): their tracks are not kept here'])

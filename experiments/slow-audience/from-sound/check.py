"""Slow clicks and whales counted again from the sound (#2122): the posted numbers, from the tables here.

    python3 experiments/slow-audience/from-sound/check.py        about half a minute, Python 3 with numpy, pandas and scipy, no download"""
import csv, pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'aeon' / 'from-sound'))
from recalc import Check, lines

c = Check(__file__, 'T-2122 from the sound: posted numbers beside those from the tables of this folder')
c.project({
    'slow-listeners/2022-recordings.csv': '22ec33ad9579764df90b7f5d3177e659757175592b4c7417262e843241182fa0',
    'slow-listeners/2023-recordings.csv': 'fdcc87b1291b2166dc0f486262f3da84774782bb155b7d290681914793d95c4d',
    'slow-listeners/2024-recordings.csv': '62cef8f0a606af10ee9e07f8a38aafa64662bd86eb1b370f0af50131019fa5e9',
    'slow-listeners/2022-bouts.csv': '878f60ef1afe452a83ef5816ed780e85558904712715928db47b3d4b824498c4',
    'slow-listeners/2023-bouts.csv': '173ab1419467840f841c5035e98b006350da9f2a594736bb25e9c401c1a4456b',
    'slow-listeners/2024-bouts.csv': '65db8ffbea482673b53457f2f982d5a8b177654b8b3011293566818ab83c1c31',
    'slow-audience/2022-around.csv': '10e63583a04c8082085921377aa640be3d34ba14f85deab64fa939b9752ec8c4',
    'slow-audience/2023-around.csv': 'b502355acc0b3231861f04d2683c0fb4759122d116285d76d97c0a387f09f693',
    'slow-audience/2024-around.csv': 'c810d492cb227a1ab563a370ca8c2e90f7947df3eb05d785d908dd9e8bab7d73',
})
c.copy(*[f'programs/{n}.py' for n in 'compare audience crowd crowd2 difference sim2 sets sim-with-error'.split()], 'sample.csv', 'sets.csv')
for n in ('rec', 'rows', 'whales'):
    c.unpack(f'{n}.csv.gz', '{}-' + n + '.csv')
c.copy('beats.csv')
(c.w / 'beats.csv').rename(c.w / 's1-target4.csv')

# s1: the planned run. s3o: click rules of the page, our calibration. s3p: its calibration too. lim*: s1 with a lower loudness limit. dv5, d6p: 2022
c.run({f'compare {n}': ['compare.py', n, y] for n, y in
       [(n, '2023,2024') for n in ('s1', 's3o', 's3p', 'lim10.3', 'lim10.0', 'lim9.5')] + [('dv5', '2022'), ('d6p', '2022')]})
c.run({f'audience {n}': ['audience.py', n] for n in ('s1', 's3o', 's3p')})
c.run({'crowd s1': ['crowd.py', 's1'], 'crowd s3p': ['crowd.py', 's3p'], 'crowd s3o': ['crowd.py', 's3o'], 'crowd2 s1': ['crowd2.py', 's1'], 'difference s1': ['difference.py', 's1'],
       'sim2 s1': ['sim2.py', 's1-audience.csv', '4000'], 'first simulation': ['sim-with-error.py', 's1-audience.csv', '1000']})

table = lambda path: list(csv.DictReader(lines(path)))
sets, sample = table(c.here / 'sets.csv'), table(c.here / 'sample.csv')
calling = {r['recording'] for r in sets if r['is_caller'] == 'True'}
c.section('THE SAMPLE')
c.item('sets, recordings, with and without slow clicks', '70, 205, 70, 135', [len({r['set'] for r in sets}), len(sample), len(calling), len({r['recording'] for r in sets} - calling)])
twice = len(sets) - len({r['recording'] for r in sets})
c.item('recordings that stand in two sets, places', '7, 212', [twice, len(sets)])
c.item('sets of the whole test', '421', ('sim2 s1', ', N sets, 4000 trials'))

c.section('PLANNED RUN: our click detector, the rules of the page for a row and a whale')
L = 'listed rows N, found N'
rows, found = c.get('compare s1', L)
c.item('listed rows found', '58 of 97, 59.8%', [found, rows, 100 * found / rows])
c.item('comparison recordings with a row that the table lacks', '12 of 135, 9%', *[('compare s1', p) for p in ('row of mine N', 'without a listed row N', 'row of mine ... (N%)')])
extra, by_chance = c.get('compare s1', 'row of mine N')[0], c.get('compare s1', 'chance rows in them N')[0]
c.item('  by chance, after taking these off', 'about 3, 6%', [by_chance, 100 * (extra - by_chance) / c.get('compare s1', 'without a listed row N')[0]])
m0, m3 = c.get('crowd s1', 'missed with 0 or 1 others: N of N'), c.get('crowd s1', 'missed with 3 or more others: N of N')
e0, e3 = c.get('crowd s1', 'row of mine, 0 or 1 whales: N of N'), c.get('crowd s1', 'row of mine, 3 or more whales: N of N')
pc = lambda a: 100 * a[0] / a[1]
c.item('rows missed with 0 or 1 whale, with 3 or more', '25 of 54 and 7 of 20, 46% and 35%', m0, m3, [pc(m0), pc(m3)])
c.item('extra rows with 0 or 1 whale, with 3 or more', '3 of 16 and 6 of 92, 19% and 7%', e0, e3, [pc(e0), pc(e3)])
f0, f3 = [c.get('crowd2 s1', f'each appearance: {k} N of N') for k in ('0 or 1', '3 or more')]
c.item('  counting whales more than 90 degrees away there too', '8 of 90 and 3 of 26, 9% and 12%', f0, f3, [pc(f0), pc(f3)])
c.item('whales more than 90 degrees away: middle difference, correlation', '0 and 0.95', ('audience s1', 'middle difference N'), ('audience s1', 'r N'))
c.item('share of the beats with a click: middle; elsewhere, mean', '75%, 4%', [100 * v for v in c.get('difference s1', 'median N') + c.get('difference s1', 'chance elsewhere: mean N')])
c.item('  same direction at other times: mean, middle', '15%, 11%', [100 * v for v in c.get('difference s1', 'other times: mean N median N')])
c.item('odds in the 70 sets: table, ours', 'x1.39, x1.27', ('audience s1', 'weeks: table xN'), ('audience s1', 'mine xN'))
c.item('  difference, ratio', '-0.12 (-0.38 to 0.12), 0.91 (0.75 to 1.10)', ('difference s1', 'difference N (N to N)'), ('difference s1', 'ratio N (N to N)'))
c.item('  all 421 sets', 'x1.02', ('sim2 s1', 'table: xN'))
S = 'true x1.25, {}, chance rows {}%: ... "no audience effect" N%'
usual, other, exact = 'usual: seen with error', 'other: truth with error', 'exact counts'
c.item('a true x1.25 called "no audience effect": our counts seen, other way round, no errors', '9%, 3%, 3%', *[('sim2 s1', S.format(k, 0)) for k in (usual, other, exact)])
c.item('  our first simulation, which had an error', '10%', ('first simulation', 'true x1.25, counting error as measured: ... effect" N%'))
c.item('with 24% of the sets by chance: effect seen, and without', '67%, 89%', *[('sim2 s1', S.format(exact, k)[:-2] + '... "audience effect" N%') for k in (24, 0)])
c.item('  "no audience effect", and without', '12%, 3%', *[('sim2 s1', S.format(exact, k)) for k in (24, 0)])
c.item('loudness limit 10.3, 10.0, 9.5 dB in place of 10.6: rows found, fewest and most', '62 to 66', (lambda v: [min(v), max(v)])([c.get(f'compare {k}', 'found N')[0] for k in ('lim10.3', 'lim10.0', 'lim9.5')]))

c.section('LATER RUN, exploratory: the click rules of the page too')
c.item('listed rows found, with our calibration', '84', ('compare s3o', 'found N'))
a, b = ([r['mine'] != '' and float(r['mine']) >= 0 for r in table(c.w / f'{n}-listed.csv')] for n in ('s1', 's3o'))
c.item('  more than in the planned run, lost', '28, 2', [sum(y and not x for x, y in zip(a, b)), sum(x and not y for x, y in zip(a, b))])
c.item('  comparison recordings with a row that the table lacks', '4 of 135', ('compare s3o', 'row of mine N'), ('compare s3o', 'without a listed row N'))
c.item('with the calibration of the page: rows found, extra rows anywhere', '97 of 97, 0 of 135, 0', *[('compare s3p', p) for p in ('found N', 'listed rows N', 'row of mine N', 'without a listed row N', 'with a listed one N')])
same = [r for r in table(c.w / 's3p-counts.csv')]
c.item('  recordings with another number of whales', '0 of 205', [sum(r['table'] != r['mine'] for r in same), len(same)])
c.item('  odds in the 70 sets', 'x1.39', ('audience s3p', 'mine xN'))
late = {n: table(c.w / f'{n}-listed.csv') for n in ('s1', 's3p')}
over = lambda r: float(r['mine'] or -1) >= 0 and float(r['mbegin']) <= float(r['end']) and float(r['mend']) >= float(r['begin'])
c.item('times must overlap: rows found, planned run and this one', '58, 97', [sum(map(over, late[n])) for n in ('s1', 's3p')])

c.section('EIGHT ROWS OF 2022, on which rules could change')
tries = {}
for r in table(c.here / 'attempts.csv.gz'):
    tries.setdefault(r['run'], []).append(float(r['mine']) >= 0)
c.item('from the words of the text: first, second try', '2, 1 of 8', [sum(tries['dv3']), sum(tries['dv4']), len(tries['dv4'])])
c.item('with the rules of the page for a row and a whale', '4', ('compare dv5', 'found N'))
c.item('with its click rules, delay search corrected', '8', ('compare d6p', 'found N'))

c.finish(['the 7 of 8 rows of 2022 before the delay search was corrected: that table was overwritten',
          'that the click rules of the page had worked on seven recordings of the sample before the later run: a trial of a critic, its program is not here',
          'the clicks, the rows and whales themselves and beats.csv (is there a click on each beat of a listed row?): they need the sound (README, "From the sound")'])

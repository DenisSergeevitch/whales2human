"""Scores both readings from days.csv and clips.csv. No packages. python3 -I replay.py"""
import csv, datetime, pathlib, random, collections
H = pathlib.Path(__file__).parent; R = random.Random(4)
days = list(csv.DictReader(open(H/'days.csv'))); clips = list(csv.DictReader(open(H/'clips.csv')))
def score(name, yes):
    found = {(c['station'], c['day']) for c in clips if yes(c)}
    def share(rows):
        w = collections.defaultdict(lambda: [0, 0])
        for d in rows:
            k = datetime.date.fromisoformat(d['day']).isocalendar()[:2] if d['group'] != 'control' else (d['station'], d['day'])
            w[k][0] += (d['station'], d['day']) in found; w[k][1] += 1
        w = list(w.values()); n = sum(a for a, _ in w); b = []
        for _ in range(4000):
            s = [w[R.randrange(len(w))] for _ in w]; b.append(sum(a for a, _ in s)/sum(c for _, c in s))
        b2 = sorted(b); return n, len(rows), n/len(rows), b2[100], b2[3899], b
    g = {k: share([d for d in days if d['group'] == k]) for k in ('silent', 'heard', 'control')}
    g['silent, neighbours silent'] = share([d for d in days if d['group'] == 'silent' and d['neighbours_silent'] == '1'])
    print(name)
    for k, v in g.items(): print(f'  {k:26s} {v[0]:3d} of {v[1]:3d} = {v[2]:.1%}  ({v[3]:.1%} to {v[4]:.1%})')
    diff = sorted(a-b for a, b in zip(g['silent'][5], g['control'][5]))[100]
    m = g['silent'][3] >= .10, diff > .05, g['silent, neighbours silent'][3] >= .10
    print('  marks', m, '->', 'the table misses calls' if all(m) else 'the table is right' if g['silent'][4] < .05 else 'undecided')
score('First reading: both readers say humpback', lambda c: c['reader_A'] == c['reader_B'] == 'Y')
score('Strict reading: a sound that sea lion barking does not explain', lambda c: c['strict_C'] == c['strict_D'] == 'H' and c['blue_whale_sweep'] == '0')
q = [c for c in clips if c['live_rule'] == '1']; grp = {(d['station'], d['day']): d['group'] for d in days}
q = [c for c in q if grp[c['station'], c['day']] == 'silent']; print('Clips of silent days flagged by the live rule', len(q), '| trains only', sum('T' in (c['strict_C'], c['strict_D']) or c['blue_whale_sweep'] == '1' for c in q))
# Third part: known sea lions and seals
ref = list(csv.DictReader(open(H/'references.csv'))); print('Known sounds: live humpback rule fires on')
for g in ('pinniped', 'quiet', 'humpback'):
    x = [int(r['live_rule']) for r in ref if r['group'] == g]; print(f'  {g:9s} {sum(x):3d} of {len(x)} = {sum(x)/len(x):.1%}')
for g, w in (('pinniped', 'S'), ('humpback', 'W')):
    x = [r for r in ref if r['group'] == g and r['reader_E']]; print(f'  held out {g}: ' + ', '.join(f"reader {k} right on {sum(r['reader_'+k] == w for r in x)} of {len(x)}" for k in 'EF'))
sil = [c for c in clips if grp[c['station'], c['day']] == 'silent' and c['reader_E']]
key = lambda c: (c['station'], c['day']); strict = {key(c) for c in sil if c['strict_C'] == c['strict_D'] == 'H' and c['blue_whale_sweep'] == '0'}
S = {key(c) for c in sil if c['reader_E'] == c['reader_F'] == 'S'}; Wh = {key(c) for c in sil if c['reader_E'] == c['reader_F'] == 'W'}; tr = {key(c) for c in sil} - strict
print(f'Train days {len(tr)}: both say sea lion or seal {len(tr & S)}, both say humpback {len(tr & Wh)}. All silent days with a humpback: {len(Wh)} of 379')
sc = [c for c in sil if c['strict_C'] == c['strict_D'] == 'H' and c['blue_whale_sweep'] == '0']; both = lambda v: {key(c) for c in sc if c['reader_E'] == c['reader_F'] == v}
print(f'Strict clips {len(sc)} on {len(strict)} days. On the strict clip itself: both say sea lion or seal {len(both("S"))} days, both say humpback {len(both("W"))}, readers disagree or cannot tell {len(strict - both("S") - both("W"))}; of these, another clip of the day is sea lion or seal on {len((strict - both("S") - both("W")) & S)}')
# Coverage: 48 pieces were asked for on each day
for g in ('silent', 'heard', 'control'):
    x = [int(d['pieces']) for d in days if d['group'] == g]; print(f'Coverage {g:7s}: 48 or 49 pieces on {sum(v >= 48 for v in x)} of {len(x)} days, 36 to 47 on {sum(36 <= v < 48 for v in x)}, fewer on {sum(v < 36 for v in x)} {sorted(v for v in x if v < 36)}')
full = [d for d in days if int(d['pieces']) >= 47]; days_all, days = days, full
score('Only days with 47 or 48 pieces, first reading', lambda c: c['reader_A'] == c['reader_B'] == 'Y'); score('Only days with 47 or 48 pieces, strict reading', lambda c: c['strict_C'] == c['strict_D'] == 'H' and c['blue_whale_sweep'] == '0')

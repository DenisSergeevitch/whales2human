#!/usr/bin/env python3
"""Do the size classes of the Alaskan sperm whale table jump at midnight? Python 3.11 or newer, standard library only.

  python3 -I midnight.py AllSites_HourlyBinaryData.csv                 the counts, = output.txt
  python3 -I midnight.py AllSites_HourlyBinaryData.csv --blank OUT     a copy of the table without its classes, to rerun other programs
  python3 -I midnight.py AllSites_HourlyBinaryData.csv --hours OUT     a copy with the nine misnamed hours named 2:00 (see below)

Table: Posdaljian and others 2024, https://doi.org/10.5061/dryad.4tmpg4fg2, CC0.
A pair is two hours of one recorder, one directly after the other, both in the table. It is named by the clock hour of the later one,
so the pair of hour 0 is the one across midnight. An hour has a class if at least one 5-minute piece in it was given that class.

On nine days the table has 1:00 twice and no 2:00. All are the Sunday in March on which clocks in the USA go forward and skip 2:00.
In autumn no hour is doubled or missing, so the table does not follow summer time: we read the second 1:00 as 2:00.
"""
import collections, csv, datetime as dt, hashlib, math, sys

SHA = '25d6772626ae6e3a8283007f25af4a09278c174c78335723b3a59870e8ec2fa9'
CLASSES = ('SocialGroup_Bin', 'MidSize_Bin', 'Male')
NAMES = ('group', 'middle', 'male')
H = dt.timedelta(hours=1)

raw = open(sys.argv[1], 'rb').read()
assert hashlib.sha256(raw).hexdigest() == SHA, 'another version of the table'
rows = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))

seen = set(); fixed = []; renamed = []
for r in rows:
    k = r['Site'], r['tbin']
    if k in seen:
        assert r['tbin'].endswith(' 1:00'); r = {**r, 'tbin': r['tbin'][:-4] + '2:00'}; renamed.append(r['Site'] + ' ' + r['tbin'].split()[0])
    seen.add((r['Site'], r['tbin'])); fixed.append(r)
assert len(seen) == len(rows)

if len(sys.argv) > 2:
    assert sys.argv[2] in ('--blank', '--hours')
    with open(sys.argv[3], 'w', newline='') as f:
        w = csv.DictWriter(f, rows[0].keys(), lineterminator='\n'); w.writeheader()
        for r in rows if sys.argv[2] == '--blank' else fixed:
            w.writerow({**r, **{c: '' for c in CLASSES + ('PreAbsF', 'PreAbsJ', 'PreAbsM')}} if sys.argv[2] == '--blank' else r)
    sys.exit()

num = lambda s: 0 if s in ('', 'NA') else int(float(s))
table = collections.defaultdict(dict); wrong = 0
for r in fixed:
    t = dt.datetime.strptime(r['tbin'], '%m/%d/%Y %H:%M')
    wrong += t.timetuple().tm_yday != int(r['Julian'])
    table[r['Site']][t] = (num(r['Count_Bin']), tuple(num(r[c]) for c in CLASSES), num(r['Count_Click']))
print(f'{len(rows)} hours, {len(table)} recorders. Dates read month first: {wrong} disagree with the day of the year in the table')
print(f'Second 1:00 of a day read as 2:00, {len(renamed)} times: ' + ', '.join(renamed))

SITES = ['CB', 'BD', 'PT', 'QN', 'KOA', 'KS', 'AB']; REST = SITES[1:]
def pairs(sites, year=None):
    for s in sites:
        for t, b in table[s].items():
            a = table[s].get(t - H)
            if a and (year is None or t.year == year): yield t.hour, a, b


def one(c):
    """the only class of the hour, else None"""
    k = [i for i in range(3) if c[i]]
    return k[0] if len(k) == 1 else None


def two(c):
    """as the first count did: exactly one of middle and male, groups not looked at"""
    return None if bool(c[1]) == bool(c[2]) else 1 if c[1] else 2


def tally(ps, pick=one):
    n = [0] * 24; d = [0] * 24
    for h, a, b in ps:
        x, y = pick(a[1]), pick(b[1])
        if x is not None and y is not None: n[h] += 1; d[h] += x != y
    return d, n


pc = lambda a, b: f'{a} of {b} ({100 * a / b:.1f}%)' if b else f'{a} of {b}'
def line(name, d, n, top=True):
    out = f'  {name:32s} midnight {pc(d[0], n[0]):20s} inside a day {pc(sum(d[1:]), sum(n[1:])):22s}'
    if top:
        i = max((h for h in range(1, 24) if n[h]), key=lambda h: d[h] / n[h]); out += f' highest other hour: {i:2d} h, {pc(d[i], n[i])}'
    print(out.rstrip())


print('\n1. Pairs in which both hours hold one class only: how often does the class differ?')
line('CB', *tally(pairs(['CB']))); line('other six', *tally(pairs(REST))); line('all seven', *tally(pairs(SITES)))
print('  The same, groups not looked at (exactly one of middle and male in each hour)')
line('CB', *tally(pairs(['CB']), two)); line('other six', *tally(pairs(REST), two))

print('\n2. Every hour of the day, all seven recorders, in %. Any other midnight, such as the local one, would show in its own column')
print('  hour of the table   ' + ' '.join(f'{h:4d}' for h in range(24)))
def show(name, d, n): print(f'  {name:19s} ' + ' '.join(f'{100 * a / b:4.1f}' if b else '   -' for a, b in zip(d, n)))
show('class differs, CB', *tally(pairs(['CB']))); show('class differs, rest', *tally(pairs(REST)))

print('\n3. Do the whales change at midnight too? The same pairs of hours, but without the classes')
def clicks(ps, f, ok=lambda a, b: True):
    n = [0] * 24; d = [0] * 24
    for h, a, b in ps:
        if ok(a, b): n[h] += 1; d[h] += f(a, b)
    return d, n
some = lambda a, b: a[0] or b[0]
start_stop = lambda a, b: bool(a[0]) != bool(b[0])
jump = lambda a, b: max(a[2], b[2]) > 3 * min(a[2], b[2])
both = lambda a, b: one(a[1]) is not None and one(b[1]) is not None
for nm, s in (('CB', ['CB']), ('other six', REST)):
    line(f'{nm}: clicks start or stop', *clicks(pairs(s), start_stop, some))
    line(f'{nm}: 3 times more or less', *clicks(pairs(s), jump, both))
show('start or stop, all', *clicks(pairs(SITES), start_stop, some)); show('3 times, all', *clicks(pairs(SITES), jump, both))
steady = lambda ps: ((h, a, b) for h, a, b in ps if a[0] == b[0] == 12)
print('  Class differs, only where clicks fill all twelve pieces of both hours')
line('CB', *tally(steady(pairs(['CB'])))); line('other six', *tally(steady(pairs(REST))))

print('\n4. Which way does the class change?')
for nm, ss, hs in (('CB, midnight', ['CB'], {0}), ('CB, inside a day', ['CB'], set(range(1, 24))), ('other six, midnight', REST, {0}), ('other six, inside', REST, set(range(1, 24)))):
    c = collections.Counter((one(a[1]), one(b[1])) for h, a, b in pairs(ss) if h in hs and both(a, b))
    n = c[1, 2] + c[2, 1]; p = min(1, 2 * sum(math.comb(n, i) for i in range(min(c[1, 2], c[2, 1]) + 1)) / 2 ** n)
    print(f'  {nm:20s}' + ', '.join(f'{NAMES[i]} to {NAMES[j]} {c[i, j]} and back {c[j, i]}' for i, j in ((1, 2), (0, 1), (0, 2))) + f'. Middle and male even? p {p:.2g}')

print('\n5. By recorder and year')
for s in SITES:
    for y in sorted({t.year for t in table[s]}): line(f'{s} {y}', *tally(pairs([s], y)), top=False)

print('\n6. How large is the share of 5-minute pieces with clicks at CB that were called a group of females and young?')
cb = table['CB'].values(); print('  ' + pc(sum(v[1][0] for v in cb), sum(v[0] for v in cb)))

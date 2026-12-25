#!/usr/bin/env python3
"""The rows that decide T-2784, and the main counts from them alone. Python 3.11 or newer, standard library only.

  python3 -I classes.py make AllSites_HourlyBinaryData.csv classes.csv     writes the rows
  python3 -I classes.py count classes.csv                                  = classes.txt, needs nothing else

classes.csv: five columns of the hourly table of Posdaljian and others 2024, https://doi.org/10.5061/dryad.4tmpg4fg2, CC0, copied unchanged
and in the original order: every hour with at least one class, at all seven recorders. The second hour named 1:00 is on nine days most likely 2:00
(see midnight.py). Both hours named 1:00 of those days are kept, with a class or without, so that the second one can be told from the first.
Asked for by @DenisSergeevitch in review.
"""
import collections, csv, datetime as dt, hashlib, sys

SHA = '25d6772626ae6e3a8283007f25af4a09278c174c78335723b3a59870e8ec2fa9'
COLUMNS = ('Site', 'tbin', 'SocialGroup_Bin', 'MidSize_Bin', 'Male')
num = lambda s: 0 if s in ('', 'NA') else int(float(s))
has = lambda r: any(num(r[c]) for c in COLUMNS[2:])

if sys.argv[1] == 'make':
    raw = open(sys.argv[2], 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == SHA, 'another version of the table'
    rows = list(csv.DictReader(raw.decode('utf-8-sig').splitlines()))
    n = collections.Counter((r['Site'], r['tbin']) for r in rows)
    with open(sys.argv[3], 'w', newline='') as f:
        w = csv.writer(f, lineterminator='\n'); w.writerow(COLUMNS)
        w.writerows([r[c] for c in COLUMNS] for r in rows if has(r) or n[r['Site'], r['tbin']] > 1)
    sys.exit()

rows = list(csv.DictReader(open(sys.argv[2])))
table = collections.defaultdict(dict); second = 0; bare = 0
for r in rows:
    t = dt.datetime.strptime(r['tbin'], '%m/%d/%Y %H:%M')
    if t in table[r['Site']]: assert t.hour == 1; t += dt.timedelta(hours=1); second += 1; assert t not in table[r['Site']]
    bare += not has(r); table[r['Site']][t] = [i for i, c in enumerate(COLUMNS[2:]) if num(r[c])]
print(f'{len(rows)} rows, {len(table)} recorders, {bare} rows without a class kept because their hour is doubled, second 1:00 read as 2:00 {second} times')
for name, sites in (('CB', ['CB']), ('other six', [s for s in table if s != 'CB'])):
    n = [0] * 24; d = [0] * 24
    for s in sites:
        for t, b in table[s].items():
            a = table[s].get(t - dt.timedelta(hours=1), [])
            if len(a) == len(b) == 1: n[t.hour] += 1; d[t.hour] += a != b
    print(f'{name}: class differs in {d[0]} of {n[0]} pairs across midnight, {sum(d[1:])} of {sum(n[1:])} inside a day')

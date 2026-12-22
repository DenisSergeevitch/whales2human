"""Rebuild the #1240 S01 comparison independently with SQL and rational arithmetic."""
import csv
import hashlib
import sqlite3
import sys
from collections import defaultdict
from decimal import Decimal
from fractions import Fraction
from itertools import accumulate
from pathlib import Path
from statistics import mean

path = Path(sys.argv[1])
if hashlib.sha256(path.read_bytes()).hexdigest() != '1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2':
    raise ValueError('S01 version')
db = sqlite3.connect(':memory:')
db.executescript('''
CREATE TABLE c(id INTEGER PRIMARY KEY, rec TEXT, who INTEGER, start INTEGER, fourth INTEGER);
CREATE INDEX history ON c(rec,start);
CREATE TABLE click(id INTEGER, rec TEXT, t INTEGER, pos INTEGER);
CREATE INDEX stamp ON click(rec,t);
CREATE INDEX owner ON click(id,pos);
''')
gaps = {}
with path.open() as f:
    for i, row in enumerate(csv.DictReader(f), 2):
        rec = row['REC']
        if rec[:6] not in 'sw106a sw114b sw119b sw061b sw078a sw085a sw090a'.split():
            continue
        keys = ['TsTo'] + ['ICI%d' % j for j in range(1, int(row['nClicks']))]
        v = [round(Decimal(row[key])*10**7) for key in keys]
        t = list(accumulate(v))
        gaps[i] = v[1:4]
        db.execute('INSERT INTO c VALUES(?,?,?,?,?)',
                   (i, rec, row['Whale'], t[0], t[3] if len(t) >= 4 else None))
        db.executemany('INSERT INTO click VALUES(?,?,?,?)', [(i, rec, u, j) for j, u in enumerate(t)])

query = '''
SELECT y.rec,a.who,y.who,b.id,o.id,a.id,y.id
FROM c y JOIN c a ON a.id=(SELECT id FROM c WHERE rec=y.rec AND who<>y.who
 AND start<y.start ORDER BY start DESC LIMIT 1)
JOIN c o ON o.id=(SELECT id FROM c WHERE rec=y.rec AND who=a.who
 AND start<a.start ORDER BY start DESC LIMIT 1)
JOIN c b ON b.id=(SELECT id FROM c WHERE rec=y.rec AND who=y.who
 AND start<y.start ORDER BY start DESC LIMIT 1)
WHERE y.fourth IS NOT NULL AND a.fourth<y.start AND o.fourth<a.start AND b.fourth<y.start
 AND y.start-a.start<=80000000 AND y.start-min(o.start,b.start)<=160000000
 AND NOT EXISTS (SELECT 1 FROM click u INDEXED BY owner CROSS JOIN click v INDEXED BY stamp
 ON v.rec=u.rec AND u.id<>v.id AND v.t BETWEEN u.t-20000 AND u.t+20000
 WHERE u.id IN (b.id,o.id,a.id,y.id) AND u.pos<4 AND (u.id=y.id OR v.t<=y.start))
ORDER BY y.id
'''
daily = defaultdict(list)
changed = 0
for rec, ra, rb, b, o, a, y in db.execute(query):
    print('verified', rec, ra, rb, b, o, a, y)
    own, old, recent, target = (gaps[i] for i in (b, o, a, y))
    changed += any(Fraction(max(x, z), min(x, z)) > Fraction(6, 5) for x, z in zip(old, recent))
    scale = Fraction(sum(own), sum(recent))
    scaled = [Fraction(x*sum(own), sum(old)) for x in old]
    errors = []
    for extra in (None, own, scaled, scaled[::-1], old):
        prediction = own if extra is None else [
            x + ((scale*r-x)+(h-x))/10 for x, r, h in zip(own, recent, extra)]
        errors.append(Fraction(sum(abs(x-z) for x, z in zip(prediction, target)), 30000))
    daily[rec[:5]].append(errors)
print('rows, changed', sum(map(len, daily.values())), changed)
print('own, context, scaled, reversed, raw')
for j in range(5):
    print(round(float(mean(mean(r[j] for r in group) for group in daily.values())), 6))

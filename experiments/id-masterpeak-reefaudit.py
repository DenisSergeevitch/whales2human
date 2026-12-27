"""Recompute #3247 contrasts from pinned public measurements. No audio."""
import csv
import hashlib
import itertools
import sys
import subprocess
from collections import defaultdict, namedtuple
from datetime import datetime, timezone
from statistics import mean

BASE = "https://raw.githubusercontent.com/Tenischev/whales2human/ae8ded941b5e6136cc12d285bbcde3c9bfc27f21/experiments/echo-tells-who/"


def read(name, digest):
    data = subprocess.check_output(["curl", "-fsSL", "--max-time", "30", BASE + name + ".csv"])
    assert hashlib.sha256(data).hexdigest() == digest
    return list(csv.DictReader(data.decode().splitlines()))


calls = defaultdict(list)
dates = defaultdict(set)
for c in read('test-read', '8691212d46da09f020c04518e66339ff10e7132cf37ea95c9cfa9f82cdf5eb9a'):
    d = c['deployment']
    c['date'] = datetime.fromtimestamp(float(c['clock']), timezone.utc).date().isoformat()
    dates[d, c['encounter']].add(c['date'])
    calls[d].append(c)
assert sum(map(len, calls.values())) == len({(d, c['clock']) for d in calls for c in calls[d]}) == 814
print('Encounters crossing UTC midnight', sum(len(s)>1 for s in dates.values()), file=sys.stderr)


def val(c, key):
    return float(c[key] or 'nan')


def clear(c):
    return (val(c,'hump') >= 3.5 and val(c,'hump_at_twice') >= -9
            and abs(val(c,'spacing_odd') - val(c,'spacing_even')) <= .061)


Pair = namedtuple('Pair', 'deployment date encounter ids lag positive score')
seen = set()
rules = {2: [], 3: []}
steady = []
for r in read('test-pairs', '4b417155930de514a1b42879d9d4ee817e68d0fdd4a74231463e668f1e022d6f'):
    d = r['deployment']
    i, j = int(r['first']), int(r['second'])
    a, b = calls[d][i], calls[d][j]
    ids = frozenset([(d,i), (d,j)])
    assert len(ids) == 2 and ids not in seen and a['clock'] == r['clock']
    seen.add(ids)
    assert a['date'] == b['date'] and a['encounter'] == b['encounter']
    gap = val(r,'apart')
    if not .5 < gap <= 20:
        continue
    base = (d, a['date'], (d,a['encounter']), ids, (gap>5)+(gap>10))
    off = abs(val(a,'spacing') - val(b,'spacing'))
    echo = val(r,'alike')
    if clear(a) and clear(b) and (off <= .101 or off >= .149):
        rules[2].append(Pair(*base, off <= .101, echo))
    if all(val(c,'steady') >= .3 for c in (a,b)):
        steady.append(base)
        if echo >= .25 or echo < .15:
            rules[3].append(Pair(*base, echo >= .25, val(r,'row')))
assert len(seen) == 1090
print('Steady pairs, encounters, dates, deployments', len(steady),
      *(len({r[i] for r in steady}) for i in [2,1,0]), file=sys.stderr)


def scores(rows):
    by_lag = defaultdict(list)
    for p in rows:
        by_lag[p.lag].append(p)
    total = weight = 0
    daily = [defaultdict(list), defaultdict(list)]
    for group in by_lag.values():
        pos = [p for p in group if p.positive]
        neg = [p for p in group if not p.positive]
        weight += len(pos)*len(neg)/len(group)
        for x,y in itertools.product(pos,neg):
            win = (x.score > y.score) + .5*(x.score == y.score)
            total += win/len(group)
            if x.deployment == y.deployment and x.date == y.date:
                daily[0][x.date].append(win)
                if x.ids.isdisjoint(y.ids):
                    daily[1][x.date].append(win)
    yield round(total/weight,6) if weight else ''
    for days in daily:
        yield len(days)
        yield sum(map(len, days.values()))
        yield round(mean(map(mean,days.values())),6) if days else ''


out = csv.writer(sys.stdout, lineterminator='\n')
out.writerow('rule,scope,group,positive,negative,calls,encounters,dates,deployments,pooled,days,comparisons,matched,disjoint_days,disjoint_comparisons,disjoint'.split(','))
for rule, pairs in rules.items():
    def emit(scope, key, group):
        n = sum(p.positive for p in group)
        out.writerow([rule,scope,key,n,len(group)-n,len(set().union(*(p.ids for p in group))),
                      *(len({getattr(p,k) for p in group}) for k in ('encounter','date','deployment')),
                      *scores(group)])
    emit('all','',pairs)
    for k in ('deployment','date'):
        for v in sorted({getattr(p,k) for p in pairs}):
            emit(k,v,[p for p in pairs if getattr(p,k)==v])
            emit('omit_'+k,v,[p for p in pairs if getattr(p,k)!=v])

"""Replay the two historical decisions and compare at paired quotas."""
from collections import defaultdict, Counter
import csv
from fractions import Fraction
from hashlib import sha256
from pathlib import Path

here = Path(__file__).resolve().parent


def read(key, digest):
    path = here / f'id-{key}-slots.csv'
    assert sha256(path.read_bytes()).hexdigest() == digest
    with path.open() as stream:
        return list(csv.DictReader(stream))


def write(key, records):
    with (here / f'id-finefusion-{key}.csv').open('w', newline='') as stream:
        w = csv.DictWriter(stream, fieldnames=records[0], lineterminator='\n')
        w.writeheader()
        w.writerows(records)


def index(r):
    return r['panel'], r['day'], r['pair'], r['clip']


policies = defaultdict(dict)
for r in read('finepolicy','3980a63a9b7b9465bd0af6d5c5312922b1e14f8163886ffadd0b5f6a9a9e0ffe'):
    assert r['policy'] not in policies[index(r)]
    policies[index(r)][r['policy']] = r

groups = defaultdict(list)
pairs = defaultdict(list)
errors = []
for r in read('audiopeakcut','2db73a304050460a87541c3831e0a58067de09961b409705ac3b7e946ece22f3'):
    if r['available'] != '1':
        continue
    panel, day, pair, clip = index(r)
    p = policies.pop(index(r))
    lag = p['original']['offer']
    assert len(p)==6 and lag==p['high_high']['offer']
    five = lag if all(v['offer']==lag for v in p.values()) else ''
    cosine = r['profile_winner'] if int(r['profile_accept']) else ''
    truth = r['label']
    assert truth == p['original']['truth']
    slot = dict(panel=panel, day=day, pair=pair, clip=clip, lag=lag, five=five, cosine=cosine,
                lag_joint=lag if lag==cosine else '', five_joint=five if five==cosine else '',
                truth=truth, role=r['role'], near=-float(p['original']['distance']), sim=float(r['profile']))
    if lag and lag!=truth:
        errors.append(slot)
    for d,c in [('all','all'), (day,'all'), (day,clip)]:
        groups[panel,d,c].append(slot)
    pairs[panel,day,pair].append(slot)
assert not policies


def status(r,rule):
    value = r[rule]
    if r['role']=='outsider':
        assert value != r['truth']
        return 'false' if value else 'outsider_hold'
    assert r['role']=='query'
    return ('hit' if value==r['truth'] else 'wrong') if value else 'member_hold'


summary = []
for (panel,d,c), rows in groups.items():
    for rule in ['cosine','lag','lag_joint','five','five_joint']:
        counts = Counter(status(r,rule) for r in rows)
        base = rule.split('_')[0]
        losses = Counter(('conflict' if r['cosine'] else 'veto') for r in rows if r[base] and not r[rule])
        summary.append(dict(panel=panel, day=d, clip=c, rule=rule, slots=len(rows),
                            issued_clips=len({r['clip'] for r in rows if r[rule]}),
                            **{k:counts[k] for k in ('hit','wrong','false','member_hold','outsider_hold')},
                            conflict=losses['conflict'], veto=losses['veto']))


def hits(rows, rule, k, score):
    if not k:
        return 0
    cut = sorted((r[score] for r in rows),reverse=True)[k-1]
    weight = Fraction(k-sum(r[score]>cut for r in rows),sum(r[score]==cut for r in rows))
    return sum(weight if r[score]==cut else int(r[score]>cut) for r in rows if r[rule]==r['truth'])


controls = defaultdict(Counter)
for (panel,day,pair), rows in pairs.items():
    for rule in ('lag','five'):
        pool = [r for r in rows if r[rule]]
        profile = [r for r in rows if r['cosine']]
        joint = [r for r in pool if r[rule+'_joint']]
        k = len(joint)
        n = len(pool)
        good = sum(r[rule]==r['truth'] for r in pool)
        for d in [day,'all']:
            controls[panel,d,rule].update(dict(pairs=1, positive=int(k>0), quota=k,
                partial=int(0<k<n), mixed_outcomes=int(0<k<n and 0<good<n),
                cosine_partial=int(0<k<len(profile)),
                joint_hits=sum(r[rule]==r['truth'] for r in joint),
                lag_hits=hits(pool,rule,k,'near'), cosine_hits=hits(profile,'cosine',k,'sim'),
                random_hits=Fraction(k*good,n or 1)))
write('summary',summary)
write('errors',errors)
write('controls',[dict(panel=p,day=d,rule=r,**values) for (p,d,r),values in controls.items()])

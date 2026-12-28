"""Average the residual limit over every three-by-three calibration subset."""
import csv
from collections import Counter
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
from math import comb
from pathlib import Path
import runpy
from statistics import median, mean
import sys
from tempfile import TemporaryDirectory

from scipy.stats import spearmanr

here = Path(__file__).resolve().parent
root, src = map(Path, sys.argv[1:])


def write(key,rows):
    with (here/f'id-bandcopy-size-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


# Isolate the original script's output and reproduce the frozen decisions.
with TemporaryDirectory() as work:
    tmp = Path(work)
    for filename,digest in [
        ('id_bandnull_transfer.py','74e8e44e54ed2e13cad0b5fc3b0c0bca81e2c088d92335b86a221973ff54c680'),
        ('stereo_caller_label.py','6a23ae40261df1416f4505115b59b20ef56d7f2b719966d8f25501ace8d8d95e'),
        ('stereo-caller-label.sha256','1511145cda657fe198c5b96239d6ff5cba6b3770441ed182686dc362dab8f383')]:
        data = (src/filename).read_bytes()
        assert sha256(data).hexdigest()==digest
        (tmp/filename).write_bytes(data)
    old = runpy.run_path(str(tmp/'id_bandnull_transfer.py'))
    for key,digest in [('pairs','acc2c4451ddc55c6514b733ddd040f4e68b248a554247ada5417b78dc70af166'),
                       ('selected','a12a393b7c7a08de2eb8f5a460fff1c709c793edd8e119d8f8b9f1ad0c116d39'),
                       ('summary','e82135df840fd9c6cdb7136681031b33c167caf9f309bb56113d09baaaff7f3b')]:
        assert sha256((tmp/f'id-bandnull-transfer-{key}.csv').read_bytes()).hexdigest()==digest


def calibration(left,right):
    ws,os = [[r['score'] for r in side] for side in (left,right)]
    assert min(len(ws),len(os))>=3
    total = comb(len(ws),3)*comb(len(os),3)
    def below(s):
        return comb(sum(v<s for v in ws),3)*comb(sum(v<s for v in os),3)
    # Independent check: enumerate triples in each row, then cross multiplicities.
    dist = Counter()
    a,b = [Counter(map(max,combinations(side,3))) for side in (ws,os)]
    for x,y in product(a,b):
        dist[max(x,y)] += a[x]*b[y]
    assert sum(dist.values())==total
    prior = 0
    expected = 0.
    for value in sorted(set(ws+os)):
        cumulative = comb(sum(v<=value for v in ws),3)*comb(sum(v<=value for v in os),3)
        assert cumulative-prior==dist[value]
        expected += value*(cumulative-prior)/total
        prior = cumulative

    def reject(s):
        n = below(s)
        assert n==sum(k for v,k in dist.items() if v<s)
        return Fraction(n,total)

    # Post-score: is the largest residual forced into every subset?
    forced = below(max(ws+os))==0
    return max(ws+os), expected, reject, forced


def outcomes(w,o,left,right):
    a,b = [median(r['delay'] for r in side) for side in (left,right)]
    if abs(a-b)<=4:
        return None
    limit,reduced,reject,forced = calibration(left,right)
    c = Counter(folds=1,forced=int(forced),limit=limit,limit6=reduced,gap=abs(a-b))
    def record(kind,score):
        c[kind] += 1
        c[kind+'_lost'] += int(score>limit)
        cost = reject(score)
        assert cost>=int(score>limit)
        c[kind+'_lost6'] += cost
    for role,donor in [('W',w),('O',o)]:
        p = old['strongest'](donor['band'],540)
        d = old['measure'](donor['raw'],donor['band'],p,donor['floor'])
        decision = old['classify'](d,a,b)[0] if d is not None else '-'
        if decision!='-':
            record('solo' if decision==role else 'wrong',old['residual'](donor['band'],p,d))
    for db,shift in product((-12,-6,0,6,12),(-120,-60,0,60,120)):
        decision,score = old['decide'](w,o,a,b,db,shift)
        if decision!='-':
            record('mix',score)
    return c


lookup = {(r['panel'],r['w'],r['o']):r for r in old['details']}
kinds = ('mix','solo','wrong')
terms = ('limit','limit6','gap')
rates = ('mix_loss','solo_loss','contrast','mix_loss6','solo_loss6','contrast6','gain')
details = []
for i,j in old['picked']:
    ws,os = old['donors'][i],old['donors'][j]
    tally = dict(all=Counter(),both=Counter())
    for w,o in product(ws,os):
        result = outcomes(w,o,[r for r in ws if r is not w],[r for r in os if r is not o])
        if result is None:
            continue
        tally['all'].update(result)
        if result['solo']==2:
            tally['both'].update(result)
    for panel,c in tally.items():
        ref = lookup[panel,i,j]
        assert c['folds']*25==ref['n']
        for field in ('old','new'):
            expected = (ref[field+'_W']+ref[field+'_O'],ref[field+'_solo_hit'],ref[field+'_solo_wrong'])
            assert tuple(c[k]-(c[k+'_lost'] if field=='new' else 0) for k in kinds)==expected
        row = dict(panel=panel,w=i,o=j,episode=ref['episode'],nw=len(ws)-1,no=len(os)-1,
                   count=len(ws)+len(os)-2,folds=c['folds'],forced=c['forced'])
        for k in terms:
            row[k] = c[k]/c['folds'] if c['folds'] else ''
        for k in kinds:
            row[k] = c[k]
            row[k+'_lost'] = c[k+'_lost']
            row[k+'_lost6'] = c[k+'_lost6']
        if c['mix'] and c['solo']:
            for suffix in ('','6'):
                for k in ('mix','solo'):
                    row[k+'_loss'+suffix] = float(c[k+'_lost'+suffix]/c[k])
                row['contrast'+suffix] = row['mix_loss'+suffix]-row['solo_loss'+suffix]
            row['gain'] = row['contrast6']-row['contrast']
        else:
            row.update(dict.fromkeys(rates,''))
        details.append(row)
assert sum(r['folds'] for r in details if r['panel']=='all')==1806
write('pairs',details)

summary,associations = [],[]
for panel in ('all','both'):
    active = [r for r in details if r['panel']==panel and r['gain']!='']
    for mode,key in [('all','')]+list(product(('episode','omit'),sorted({r['episode'] for r in active}))):
        g = [r for r in active if mode=='all' or (r['episode']==key)==(mode=='episode')]
        episodes = sorted({r['episode'] for r in g})
        base = dict(panel=panel,mode=mode,key=key,episodes=len(episodes),pairs=len(g))
        out = dict(base,improved=sum(r['gain']>1e-12 for r in g),worse=sum(r['gain']< -1e-12 for r in g))
        for k in terms+rates:
            out[k] = mean(mean(r[k] for r in g if r['episode']==e) for e in episodes)
        ref, = (r for r in old['summaries'] if (r['panel'],r['mode'],r['key'])==(panel,mode,key))
        assert all(abs(ref[k]-out[k])<1e-12 for k in ('mix_loss','solo_loss'))
        summary.append(out)
        if mode!='episode':
            for x,y in combinations(('count',)+terms+rates,2):
                rho = spearmanr([r[x] for r in g],[r[y] for r in g]).statistic
                associations.append(dict(base,x=x,y=y,rho=float(rho)))
write('summary',summary)
write('correlations',associations)

"""Verify the displayed comparisons from aggregate tables, without source data."""
from pathlib import Path
import csv
import sys
import statistics

root=Path(sys.argv[1])
def rows(name):
    with (root/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))

def close(x,y):
    assert abs(float(x)-float(y))<2e-8,(x,y)

flows=rows('flow')
for f in flows:
    for key,parts in [('issued','no_recent prior_tie already_started incomplete ready'),
                      ('issued','no_mark tie returns'),('returns','bad_opening no_history scored')]:
        assert int(f[key])==sum(int(f[k]) for k in parts.split())
assert [int(flows[0][k]) for k in 'issued ready returns bad_opening no_history scored distinct small'.split()]==[2283,907,149,1,12,136,134,23]
scores=rows('scores')
folds=rows('folds')
d=rows('deletions')
s=rows('shifts')
cal=rows('calendar')
for row in scores+folds+d+s+cal:
    if int(row['cases']):
        close(row['gain_ms'],float(row['baseline_mae'])-float(row['sign_mae']))
def audit(group,overall):
    assert len({r['held'] for r in group})==len(group)==int(overall['blocks'])
    assert sum(int(r['cases']) for r in group)==int(overall['cases'])
    for k in 'repeat_mae copy_mae baseline_mae sign_mae gain_ms'.split():
        close(overall[k],statistics.mean(float(r[k]) for r in group))
    return sum(float(r['repeat_mae'])<float(r['sign_mae']) for r in group)
for row in scores:
    if row['sample']=='all':
        wins=audit([r for r in folds if r['release']==row['release'] and int(r['cases'])],row)
        if row['release']=='S19A':
            assert wins==9
assert len(cal)==9 and audit(cal[:-1],cal[-1])==8 and int(cal[-1]['cases'])==127
assert len(d)==10 and [r['omitted'] for r in d if float(r['gain_ms'])<=0]==['20140429']
assert list(map(lambda r:int(r['shift']),s))==list(range(-1,101))
gain=float(scores[0]['gain_ms'])
close(gain,s[1]['gain_ms'])
assert float(s[0]['gain_ms'])>gain>float(s[2]['gain_ms'])
assert sum(float(r['gain_ms'])>=gain for r in s[3:])==12
assert all(float(r['repeat_mae'])<float(r['sign_mae']) for r in scores)
print('Aggregate checks passed. The sign model fails the historical screen.')

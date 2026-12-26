"""Role decomposition on the unmodified T-2225 and T-2227 rules."""
from contextlib import redirect_stdout
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


def replay(study,rev):
    def original(name):
        return subprocess.check_output(['git','show',rev+':experiments/'+name])
    with TemporaryDirectory() as folder:
        main = Path(folder)/f'id_{study}.py'
        check = Path(folder)/f'id_{study}_check.py'
        for script in (main,check):
            script.write_bytes(original(script.name))
        with redirect_stdout(io.StringIO()) as log:
            mod = runpy.run_path(str(main),run_name='__main__')
        assert log.getvalue().encode()==original(f'id-{study}-results.txt')
        for key in ('decisions','summary'):
            path = Path(folder)/f'id-{study}-{key}.csv'
            assert path.read_bytes()==original(path.name)
        verify = subprocess.check_output([sys.executable,'-IB',str(check),sys.argv[1]])
        if study=='ipilink':
            assert verify==original('id-ipilink-check.txt')
        print(study,'original replay and checks passed', flush=True)
        return mod


link = replay('ipilink','9fd607ff2ad10f5f8075b4fc73062c882787d3f4')
prospect = replay('ipiprospect','1ae506a006f3afb83bb4cf0dd59c9ee6c02830f1')
here = Path(__file__).parent
raw = (here/'id-bandnull-lagrival-coverage.csv').read_bytes()
assert sha256(raw).hexdigest()=='f2b0bf0b2e280bfdd453de3a4caf7004b9e99e4c7f245b2c83f06ddbc518e66f'
screens = {r['day']:r for r in csv.DictReader(raw.decode().splitlines())}
assert set(screens)=={r['station_day'] for r in link['rows']}
totals,changes = [],[]


def outcomes(r,paired):
    if paired:
        part = dict(chance=r['chance'],present=1)
        for method in ('single','near'):
            for suffix in ('hit','wrong'):
                part[method+'_'+suffix] = r['full_'+method+'_'+suffix]
            part[method+'_missing'] = r['mask_'+method+'_wrong']
    else:
        part = dict(chance=F(r['present'],r['n']) if r['n'] else 0,present=r['present'])
        for method in ('single','near'):
            part[method+'_hit'] = int(r[method]==r['day'])
            part[method+'_wrong'] = int(bool(r[method]) and r['present'] and r[method]!=r['day'])
            part[method+'_missing'] = int(bool(r[method]) and not r['present'])
    if not paired:
        part['ref_hit'] = int(r['ref_single']==r['day'])
        part['ref_wrong'] = int(bool(r['ref_single']) and r['present'] and r['ref_single']!=r['day'])
        part['ref_missing'] = int(bool(r['ref_single']) and not r['present'])
        part['ref_changed'] = int(r['single']!=r['ref_single'])
    return dict(credit=r['credit'],**part)


def bridge(panel,mask,before,after,paired,minimum,stats):
    old = {r['day']:r for r in before if r['n']>=minimum}
    new = {r['day']:r for r in after if r['n']>=minimum}
    assert set(new)<=set(old)-drop
    fixed = dict(study=2225 if paired else 2227,panel=panel,mask=mask,minimum=minimum)
    stages = {'baseline':old,'queries':{d:r for d,r in old.items() if d not in drop},
              'support':{d:old[d] for d in new},'rebuilt':new}
    for stage,index in stages.items():
        data = [outcomes(r,paired) for r in index.values()]
        values = {k:sum(r[k] for r in data) for k in data[0]}
        totals.append(dict(**fixed,stage=stage,n=len(index),**values,
                           **(stats if paired and stage=='rebuilt' else dict(p='',min_omit_excess=''))))
    for day,r in old.items():
        q = new.get(day)
        if q:
            assert q['n']<=r['n']
            if q['n']==r['n']:
                assert outcomes(r,paired)==outcomes(q,paired)
                continue
        row = dict(**fixed,day=day,role='query' if day in drop else 'support' if not q else 'pool',
                   n=r['n'],new_n=q['n'] if q else '')
        for k,v in outcomes(r,paired).items():
            row[k] = v
            row['new_'+k] = outcomes(q,paired)[k] if q else ''
        for k in ('single','near'):
            row[k] = r.get(k,'')
            row['new_'+k] = q.get(k,'') if q else ''
        changes.append(row)


cache = {}
for mask,keys in [('days',['other']),('directions',['wrong']),('both',['other','wrong'])]:
    drop = {d for d,r in screens.items() if any(r[k]=='1' for k in keys)}
    link['run'].__globals__['rows'] = [r for r in link['rows'] if r['station_day'] not in drop]
    prospect['panel'].__globals__['rows'] = [r for r in prospect['rows'] if r['station_day'] not in drop]
    for panel in ('nondev','untouched'):
        token = (panel,tuple(r['station_day'] for r in link['run'].__globals__['rows']
                             if r['pair_both_qual']=='1' and r['split']!='DEV'))
        if token not in cache:
            with redirect_stdout(io.StringIO()):
                data,perms = link['run'](panel)
                stats = list(link['summarize'](data,perms))
            cache[token] = data,dict(p=stats[0]['p'],min_omit_excess=min(
                r['credit']-r['chance'] for r in stats if r['split'].startswith('drop=')))
        paired,scores = cache[token]
        bridge(panel,mask,[r for r in link['details'] if r['panel']==panel],paired,True,3,scores)
        future = list(prospect['panel'](panel))
        for minimum in (0,3):
            bridge(panel,mask,[r for r in prospect['data'] if r['panel']==panel],future,False,minimum,{})
for suffix,rows in [('summary',totals),('changes',changes)]:
    with (here/f'id-bandnull-retrieval-{suffix}.csv').open('w',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

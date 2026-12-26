"""Recompute both eligibility rules on the seven archived T-2686 test encounters."""
import csv
from decimal import Decimal
from pathlib import Path
import runpy
from hashlib import sha256
from tempfile import TemporaryDirectory

# Files from 134c8a46e5189ab56f957459d065f6b47d9ef5fd.
pinned = {
    'hawaii-codas.csv': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'hawaii-codas-encounters.csv': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'hawaii-codas-minutes.csv': 'f99bafc2a8d71b2bba0a93c9436eb7cd1e423d7e06c8159ae1d3ecbb8f7532e8',
    'who-clicks/codas.py': 'e7448d79aca00673a32b0e8acca91686761b6657043de4835b8c8e6643def948',
    'who-clicks/codas_after.py': '2dd418b3ee19679fb79910ac2e32a3312db81d1f39fb9043a6fd5f4750d444df',
    'who-clicks/codas-voices.csv': '879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc',
}


def write(key,rows):
    with Path(__file__).with_name(f'id-bandcopy-centre-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


with TemporaryDirectory() as work:
    base = Path(work)
    for name, digest in pinned.items():
        data = (Path(__file__).parent / name).read_bytes()
        if sha256(data).hexdigest() != digest:
            raise ValueError(f'Input differs from 134c8a46e: {name}')
        path = base/name
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
    folder = base/'who-clicks'
    after = runpy.run_path(str(folder/'codas_after.py'))
    c = after['codas']
    some = c.runs(base,c.TEST)
    use = c.needed(some)
    expected = after['cases_of'](after['clear_runs'](base,folder,c.TEST))
    with (folder/'codas-voices.csv').open() as f:
        voices = {int(r['row']):r for r in csv.DictReader(f)}

queries = [m for m in use if m['coda'] and all(c.before(use,m))]
assert (len(use),len(queries))==(411,142)
rules = {'direct':{},'centre':{}}
for r in use:
    v = voices.get(r['row'])
    if not v or float(v['quality'])<c.CLEAR:
        continue
    a,b = [int(Decimal(v[k])*1000) for k in ['front_ms','rear_ms']]
    for key,keep in [('direct',abs(a-b)<=100),('centre',max(a,b)-100<=min(a,b)+100)]:
        if key=='centre':
            assert keep==(abs(a-b)<=200)
        if keep:
            rules[key][r['row']] = dict(r,v=float(v['spacing_ms']))


def decide(m,read):
    out = dict(status='query',own='',other='',answer='',recent='',flag='')
    if m['row'] not in read:
        return out
    m = read[m['row']]
    a,b = c.before(read.values(),m)
    if not a or not b:
        return dict(out,status='history')
    i,j = a[-1],b[-1]
    out.update(own=i['row'],other=j['row'])
    if round(abs(i['v']-j['v']),3)<c.LEAST:
        return dict(out,status='alike')
    sign = int(after['sign'](i,j,m))
    flag = j['row']==after['ECHO'] or after['on_path'](some,j,m)
    return dict(out,status='choice',answer=sign,recent=1 if i['t']>j['t'] else -1,flag=int(flag))


rows = []
for m in queries:
    row = dict(field=m['field'],query=m['row'],last=after['last_caller'](use,m))
    for k,read in rules.items():
        row.update({k+'_'+key:v for key,v in decide(m,read).items()})
    rows.append(row)
assert [(r['direct_own'],r['direct_other'],r['query']) for r in rows if r['direct_status']=='choice']==[
    (a['row'],b['row'],m['row']) for a,b,m in expected]
assert sum(r['direct_answer']==1 for r in rows)==41 and len(expected)==46


def summarize(x,mode,field):
    result = dict(mode=mode,field=field,queries=len(x))
    cohorts = {}
    for k in rules:
        for reason in ('query','history','alike'):
            result[k+'_'+reason] = sum(r[k+'_status']==reason for r in x)
        cohorts[k] = [r for r in x if r[k+'_status']=='choice']
    both = [r for r in x if r['direct_status']==r['centre_status']=='choice']
    clean = [r for r in both if r['direct_flag']==r['centre_flag']==0]
    for k in rules:
        for label,group in [('all',cohorts[k]),('only',[r for r in cohorts[k] if r not in both]),
                            ('shared',both),('clean',[r for r in cohorts[k] if not r[k+'_flag']]),
                            ('shared_clean',clean)]:
            p = k+'_'+label+'_'
            result[p+'n'] = len(group)
            for noun,val in [('hit',1),('tie',0),('miss',-1)]:
                result[p+noun] = sum(r[k+'_answer']==val for r in group)
            result[p+'recent'] = sum(r[k+'_recent']==1 for r in group)
            result[p+'last'] = sum(r['last']==1 for r in group)
    for label,group in [('shared',both),('shared_clean',clean)]:
        changed = [r for r in group if any(r['direct_'+s]!=r['centre_'+s] for s in ('own','other'))]
        flips = [r for r in group if r['direct_answer']!=r['centre_answer']]
        assert all(r in changed for r in flips)
        result[label+'_references_changed'] = len(changed)
        result[label+'_answer_changed'] = len(flips)
        result[label+'_winner_row_changed'] = sum(
            r['direct_'+('own' if r['direct_answer']==1 else 'other')]!=
            r['centre_'+('own' if r['centre_answer']==1 else 'other')]
            for r in group if r['direct_answer'] and r['centre_answer'])
    return result


out = [summarize(rows,'all','')]
for field in c.TEST:
    for mode in ('field','omit'):
        out.append(summarize([r for r in rows if (r['field']==field)==(mode=='field')],mode,field))
print({k:len(v) for k,v in rules.items()})
print(out[0])
write('queries',rows)
write('results',out)

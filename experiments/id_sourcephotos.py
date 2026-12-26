"""Replay frozen #1441 IPI matching against strictly earlier sessions."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
base,distances = map(Path,sys.argv[1:3])
def write(tag,rows):
    with (here/f'id-sourcephotos-{tag}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def check(path,h):
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError(path)
book = base/'independentset/photo.xlsx'
check(book,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f')
sheet = openpyxl.load_workbook(book,read_only=True,data_only=True)['Pix']
it = sheet.values
header = next(it)
calendar = defaultdict(set)
for row in it:
    r = dict(zip(header,row))
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        calendar[date(r['Year'],r['Month'],r['Day']).isoformat()].add(str(int(r['IDN'])))
from decimal import Decimal
from itertools import permutations
import numpy as np

source = Path(sys.argv[3])
check(source,'fe711e12eefca3b232ce5afd952b56a7653aeffa2a69d11f668e6fa33fd93a4b')
check(distances,'3bb3931e3af8849d4e31767d6bd50b0d1089ae0e2456c74c2213318e5f2291e4')
with source.open() as f:
    rows = [r for r in csv.DictReader(f) if r['method']=='original']
with distances.open() as f:
    refs = defaultdict(dict)
    for r in csv.DictReader(f):
        if r['mode']=='full' and r['batch']=='original':
            refs[r['tag']][r['target']] = Decimal(r['distance'])
queries = [r for r in rows if r['mode']=='full']
dates = sorted({r['date'] for r in queries})
assert len(dates)==13 and len(queries)==19
previous = {d:max((v for v in calendar if v<d),default='') for d in dates}

def decide(r,roster):
    hist = refs[r['tag']]
    truth = r['label']
    gallery = hist.keys() if roster is None else hist.keys() & roster
    cue = {k for k in gallery if hist[k]<=Decimal('.10')}
    one = len(cue)==1
    right = truth in cue
    wrong = one and not right
    return dict(visible=int(roster is None or truth in roster),
                retained=int(truth in gallery),gallery=len(gallery),
                empty=int(not cue),multi=int(len(cue)>1),hit=int(one and right),
                wrong=int(wrong),first_wrong=int(wrong and r['status']=='first'),
                lost_wrong=int(wrong and r['status']=='lost'),
                retained_in_list=int(right),false_entries=len(cue-{truth}),
                first_false=len(cue) if r['status']=='first' else 0)

keys = list(decide(queries[0],None))
decisions = []
for r in queries:
    d = r['date']
    for mode,stamp in [('full',None),('photo',d),('previous',previous[d])]:
        v = decide(r,None if stamp is None else calendar[stamp])
        if mode!='previous':
            old = next(x for x in rows if x['tag']==r['tag'] and x['mode']==mode)
            assert v['gallery']==int(old['gallery']) and v['false_entries']==int(old['false'])
            assert v['retained_in_list']==int(old['hit'])
        decisions.append(dict(day=d,tag=r['tag'],valid=r['valid'],status=r['status'],
                              mode=mode,photo=stamp,**v))
write('decisions',decisions)

def sums(items):
    return np.array([sum(r[k] for r in items) for k in keys],dtype=int)
summary,deleted,frequencies = [],[],[]
for cut in (128,16):
    panel = [r for r in queries if int(r['valid'])>=cut]
    n = sum(r['status']=='return' for r in panel)
    def log(mode,values):
        summary.append(dict(cut=cut,mode=mode,**dict(zip(keys,values))))
    for mode in ('full','photo','previous'):
        total = sums([r for r in decisions if r['mode']==mode and int(r['valid'])>=cut])
        log(mode,total)
        if mode=='photo':
            obs = total
    def cell(d,p,omit=None):
        return sums([decide(r,calendar[p]-{omit}) for r in panel if r['date']==d])
    dist = np.zeros((1,len(keys)),dtype=int)
    for year in sorted({d[:4] for d in dates}):
        days = [d for d in dates if d.startswith(year)]
        cells = {(d,p):cell(d,p) for d in days for p in days}
        values = np.array([sum(cells[d,p] for d,p in zip(days,perm)) for perm in permutations(days)])
        dist = (dist[:,None,:]+values[None,:,:]).reshape(-1,len(keys))
    assert np.array_equal(dist[0],obs)
    a = {k:dist[:,i] for i,k in enumerate(keys)}
    for group,take in [('all',np.ones(len(dist),bool)),('all_returns',a['retained']==n)]:
        v = dist[take]
        log(group+'_mean',np.round(v.mean(axis=0),5))
        good = (a['hit']>=obs[keys.index('hit')]) & (a['wrong']<=obs[keys.index('wrong')])
        print(cut,group,len(v),sum(take & good))
        for (h,w),cnt in sorted(Counter(zip(a['hit'][take],a['wrong'][take])).items()):
            frequencies.append(dict(cut=cut,group=group,hit=h,wrong=w,count=cnt))
    for d in sorted({r['date'] for r in panel}):
        for k in sorted(calendar[d]):
            deleted.append(dict(cut=cut,day=d,omit=k,**dict(zip(keys,obs-cell(d,d)+cell(d,d,k)))))
write('summary',summary)
write('censor',deleted)
write('permutations',frequencies)
for r in summary:
    cut = r['cut']
    assert abs(sum(r[k] for k in ('empty','multi','hit','wrong')) -
               sum(int(s['valid'])>=cut for s in queries))<.0001
    if r['mode']=='photo':
        eligible = [v for v in frequencies if v['cut']==cut and v['group']=='all']
        assert sum(v['count'] for v in eligible)==181440
        assert sum(v['count'] for v in eligible if v['hit']>=r['hit'] and
                   v['wrong']<=r['wrong'])=={128:6912,16:3168}[cut]

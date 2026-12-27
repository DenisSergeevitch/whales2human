"""Translation control for frozen full-file detector outputs."""
import csv
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import subprocess
import sys
import numpy as np

here = Path(__file__).resolve().parent
name = 'id-bandnull-warddetect.py'
ref = '9781fad3d362390e6bda7c7fa15b61ca9ad76ff3:experiments/'+name
external = Path(sys.argv[2]) if len(sys.argv)>2 else here/name
source = (external.read_bytes() if external.exists()
          else subprocess.check_output(['git','show',ref]))
if sha256(source).hexdigest()!='6856cf2549ee6409a3838a3d7526d76ea42eaf48c91d4c07d4bd3763fa948231':
    raise ValueError('Unexpected #3292 evaluator')
# Reviewed #3292 functions only. Omit the output driver.
code = source.decode().split('\nresults = {}')[0]
d = {}
exec(compile(code,name,'exec'),d)
# The stronger detector from id_detector_settings uses the same filtered waveform.
strong = code[code.index('def detect'):code.index('def partition')]
strong = strong.replace('detect(y)','strict(y)').replace('8*max','24*max')
exec(strong.replace('576','960').replace('577','961'),d)
groups = d['groups']
ms = [0]+[k for k in range(-500,501,10) if k]
results = defaultdict(Counter)

def matching(t,marks):
    # Suppression >4 ms guarantees at most one candidate detection per mark.
    lo = t.searchsorted(marks-192)
    hi = t.searchsorted(marks+193)
    assert np.all(hi-lo<=1)
    links = sorted((abs(t[lo[i]]-marks[i]),lo[i],i) for i in np.flatnonzero(hi>lo))
    wins = {}
    for _,k,j in links:
        wins.setdefault(k,j)
    return {j:k for k,j in wins.items()}

def score(n,y,setting,t):
    assert np.all(np.diff(t)>(576 if setting=='8x6' else 960))
    sets = {method:{frozenset(ix) for ix in parts}
            for method,parts in d['proposals'](y,t).items()}
    raw,rows,_ = d['references'](d['folder']/(n+'.xls'))
    marks = np.rint(raw*96000).astype(int)
    ok = set(np.flatnonzero((marks>=48192)&(marks<len(y)-48192)))
    interior = [r for r in rows if r<=ok]
    views = ['all','block_'+'+'.join(k.split('-')[1] for k in groups if groups[k]==groups[n])]
    if groups[n] not in {groups[k] for k in groups if d['number'](k) in (205,221,225)}:
        views.append('omit_March13_blocks')
    for delta in ms:
        moved = marks+96*delta
        links = matching(t,moved)
        if delta in (0,-500,500):
            assert links==d['align'](t,moved)
        complete = {r:frozenset(links[i] for i in r) for r in set(rows) if r<=links.keys()}
        if not delta:
            original = complete
            selections = {'full':rows,'interior':interior}
        else:
            clear = set(np.flatnonzero(marks.searchsorted(moved-384)==marks.searchsorted(moved+385)))
            selections = {'interior':interior,'clear':[r for r in interior if r<=clear]}
        for subset,sel in selections.items():
            for method,parts in sets.items():
                c = Counter(files=1,detections=len(t),rows=len(sel),unique=len(set(sel)))
                for prefix,matched in (('aligned',original),('shifted',complete)):
                    hits = [r for r in sel if r in matched and matched[r] in parts]
                    c[prefix+'_complete'] = sum(r in matched for r in sel)
                    c[prefix+'_exact'] = len(hits)
                    c[prefix+'_distinct'] = len(set(hits))
                for view in views:
                    results[view,setting,method,subset,delta].update(c)

for n in groups:
    for suffix in ('.WAV','.xls'):
        assert sha256((d['folder']/(n+suffix)).read_bytes()).hexdigest()==d['checks'][n+suffix]
    x,fs = d['sf'].read(d['folder']/(n+'.WAV'),always_2d=True)
    assert fs==96000
    y = d['sosfiltfilt'](d['sos'],np.ascontiguousarray(x[:,0]))
    del x
    for setting,det in [('8x6','detect'),('24x10','strict')]:
        score(n,y,setting,d[det](y))
    del y
    print(n,flush=True)

for method,count in zip(('gap','spectrum','level'),(2,5,51)):
    a = results['all','8x6',method,'full',0]
    assert (a['rows'],a['detections'],a['aligned_complete'],a['aligned_exact'])==(925,36120,767,count)
columns = list(next(iter(results.values())))
fields = ['panel','setting','method','subset']
summary = defaultdict(list)
with (here/'id-bandcopy-strictnull-shifts.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(fields+['ms']+columns)
    for k,c in sorted(results.items()):
        assert c['aligned_exact']<=c['aligned_complete']<=c['rows']
        assert c['shifted_exact']<=c['shifted_complete']<=c['rows']
        if k[0]=='all':
            w.writerow([*k,*[c[col] for col in columns]])
        if k[-1] or k[-2]=='full':
            summary[k[:-1]].append(c)
out = []
for k,series in summary.items():
    assert len(series)==(1 if k[-1]=='full' else 100)
    r = dict(zip(fields,k))
    for col in columns+['excess']:
        vals = [c[col] if col!='excess' else c['aligned_exact']-c['shifted_exact'] for c in series]
        if k[-1]=='interior' and col.startswith('aligned'):
            assert min(vals)==max(vals)
        r[col+'_mean'] = sum(vals)/len(vals)
        r[col+'_min'] = min(vals)
        r[col+'_max'] = max(vals)
    out.append(r)
with (here/'id-bandcopy-strictnull-summary.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)

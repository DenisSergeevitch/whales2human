"""Paired S04 crop placements under the frozen strict detector."""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
from itertools import product
import sys
import csv
import numpy as np

source = Path(sys.argv[2]).read_bytes()
assert sha256(source).hexdigest()=='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb'
m = {}
exec(compile(source.split(b'\nexpected = ')[0],sys.argv[2],'exec'),m)
methods = ('whole','screened')
positions = ('early','center','late')
stats = defaultdict(Counter)
patterns = defaultdict(Counter)


def sheet(path):
    s = m['xlrd'].open_workbook(str(path)).sheet_by_index(0)
    rows = [sorted(v for v in s.row_values(i)[4:] if isinstance(v,float)) for i in range(1,s.nrows)]
    rows = [np.array(v) for v in rows if len(v)>=2]
    pooled,ix = [],{}
    for t in sorted(set(np.concatenate(rows))):
        if not pooled or t-pooled[-1]>=.0005:
            pooled.append(t)
        ix[t]=len(pooled)-1
    keys = [frozenset(ix[t] for t in v) for v in rows]
    marks,ref = m['references'](path,True)
    assert np.array_equal(marks,np.rint(np.array(pooled)*96000)) and keys==ref
    return np.array(pooled),rows,keys


def evaluate(x,start,end,pooled,rows,keys,indices):
    y = m['sosfiltfilt'](m['sos'],m['resample_poly'](x[start:end],8,5,padtype='line'))
    peaks = m['detect'](y,24,960)
    parts = m['proposals'](y,peaks,None)[0]['inclusive','level']
    proposals = {'whole':set(),'screened':set()}
    for part in parts:
        if len(part)<2:
            continue
        v = peaks[part]
        proposals['whole'].add(frozenset(part))
        if 4<=len(v)<=7 and v[-1]-v[0]<=192000 and all(5760<=g<=43200 for g in np.diff(v)):
            proposals['screened'].add(frozenset(part))
    ids = np.flatnonzero((pooled>=start/60000)&(pooled<end/60000))
    target = np.rint((pooled[ids]-start/60000)*96000).astype(int)
    aligned = {ids[i]:k for i,k in m['align'](peaks,target).items()}
    output = {}
    for j in indices:
        ok = keys[j]<=aligned.keys()
        mapped = frozenset(aligned[i] for i in keys[j]) if ok else None
        raw = np.rint((rows[j]-start/60000)*96000).astype(int)
        for method,p in proposals.items():
            direct = any(len(a)==len(raw) and max(abs(peaks[sorted(a)]-raw))<=192 for a in p)
            output[j,method] = (int(mapped in p),int(direct),int(ok))
    return output


for date,files in m['inventory']('S04'):
    x,rate = m['sf'].read(files['.flac'])
    assert rate==60000 and x.ndim==1
    pooled,rows,keys = sheet(files['.xls'])
    full = evaluate(x,0,len(x),pooled,rows,keys,range(len(rows)))
    right = -1
    for j,row in sorted(enumerate(rows),key=lambda p:(p[1][0],p[0])):
        a,b = round(row[0]*60000)-30000,round(row[-1]*60000)+30000
        lo,hi = a-15000,b+15000
        eligible = lo>=0 and hi<=len(x)
        first = eligible and lo>=right
        if eligible:
            right = max(right,hi)
        hits = {'file':full}
        if eligible:
            for label,shift in zip(positions,(-15000,0,15000)):
                hits[label] = evaluate(x,a+shift,b+shift,pooled,rows,keys,[j])
        for method in methods:
            for panel in (date,'all'):
                for unit in ['file_all']+(['common'] if eligible else [])+(['first'] if first else []):
                    if unit!='file_all':
                        bits = ''.join(str(hits[label][j,method][0]) for label in positions)
                        patterns[panel,unit,method][bits]+=1
                    for label in (['file'] if unit=='file_all' else hits):
                        hit,direct,covered = hits[label][j,method]
                        center = hit if unit=='file_all' else hits['center'][j,method][0]
                        stats[panel,unit,method,label].update(
                            n=1,covered=covered,hit=hit,direct=direct,different=int(hit!=direct),
                            both=center*hit,center_only=center*(1-hit),other_only=hit*(1-center),
                            neither=(1-center)*(1-hit))
    print(date,len(rows),flush=True)

for date,expected in [('May20',(586,83,58)),('May23',(172,55,31))]:
    assert (stats[date,'file_all','whole','file']['n'],*[
        stats[date,'file_all',method,'file']['hit'] for method in methods])==expected
records = []
for k,c in sorted(stats.items()):
    panel,unit,method,label = k
    paired = unit!='file_all'
    if paired:
        v = patterns[panel,unit,method]
        assert sum(v.values())==c['n']
        assert sum(n for b,n in v.items() if b[1]=='1')==c['center_only']+c['both']
        if label!='file':
            assert sum(n for b,n in v.items() if b[positions.index(label)]=='1')==c['hit']
    records.append(dict(panel=panel,unit=unit,method=method,position=label,
                        **{field:value if paired or field in ('n','covered','hit','direct','different') else ''
                           for field,value in c.items()},rate=round(c['hit']/c['n'],6)))
combos = [dict(panel=p,unit=u,method=meth,**{'hit_'+''.join(b):c[''.join(b)] for b in product('01',repeat=3)})
          for (p,u,meth),c in sorted(patterns.items())]
for suffix,data in [('',records),('-patterns',combos)]:
    with Path(__file__).with_name('id-bandcopy-cropshift'+suffix+'.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)

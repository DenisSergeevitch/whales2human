"""Reconstruct primary case sets with decimal times and test duration transport."""
import csv
import sys
from decimal import Decimal as D
from collections import defaultdict,Counter
from pathlib import Path
from statistics import median, fmean
from runpy import run_path

root,out = map(Path,sys.argv[1:])
cat = run_path(str(Path(__file__).resolve().parents[1]/'caller-by-type/run.py'))
_,old,_ = cat['read'](root/'DominicaCodas.csv')
kinds = ['5R1','5R2']
shared = set.intersection(*[{(c.name,c.day) for c in old[k,5]} for k in kinds])
for k in kinds:
    series = old[k,5]
    for key in ['all','shared',*sorted(shared)]:
        sample = [c for c in series if key=='all' or (c.name,c.day)==key or
                  (key=='shared' and (c.name,c.day) in shared)]
        span = [sum(map(lambda x:D(str(x)),c.gaps)) for c in sample]
        print('old',k,key,len(span),min(span),median(span),max(span),
              sum((x>=D('.425'))==(k=='5R2') for x in span),
              sum(c.gaps[-1]>c.gaps[-2] for c in sample))

blocks = defaultdict(dict)
with (root/'roles.csv').open(encoding='utf-8-sig') as f:
    for i,r in enumerate(csv.DictReader(f),2):
        rec = r['REC']
        if rec[2:6] not in '106a 114b 119b 061b 078a 085a 090a'.split() or rec in (
                'sw061b002_14375','sw085a001_1109','sw085a002_9376'):
            continue
        gaps = [D(r[f'ICI{j}']).quantize(D('0.0000001')) for j in range(1,min(int(r['nClicks']),41))]
        gaps = [x for x in gaps if x]
        s = D(r['TsTo']).quantize(D('0.0000001'))
        k = r['guy_coda_type'] if len(gaps)==4 else '-'
        if k in kinds and min(gaps)<D('.01'):
            print('tiny',i)
        blocks[rec][i] = (s,s+sum(gaps),int(r['Whale'])==1,k,r['decision_tree_coda_type'])
tests = ('out2','in2','edge5','pair8','any8')
expected = {k:{} for k in tests}
for row in out.read_text().splitlines():
    f = row.split()
    if f[0]=='row' and f[1] in tests:
        expected[f[1]][int(f[6])] = (f[3],*map(int,f[4:6]),int(f[7]))
actual = {k:{} for k in tests}
match = Counter()
for rec,block in blocks.items():
    order = sorted(block,key=lambda i:block[i][0])
    wear = [i for i in order if block[i][2]]
    if set(kinds)<=set(block[i][3] for i in wear):
        print('mixed',rec,[(i,block[i][3]) for i in wear if block[i][3] in kinds])
    times = [block[i][0] for i in order]
    for pos,i in enumerate(order):
        s,e,w,k,tree = block[i]
        if k not in kinds:
            continue
        match[w,k,tree]+=1
        opp = [j for j in order if block[j][2]!=w]
        if times[-1]>e+2 and all(block[j][0]>e or block[j][1]<e for j in opp):
            j = next((j for j in opp if 0<block[j][0]-e<=2),0)
            active = any(0<s-block[j][0]<=5 for j in opp)
            actual['out2' if w else 'in2'][i] = (str(int(active)),kinds.index(k),int(bool(j)),j)
        if not w:
            continue
        lo = hi = pos
        while lo and times[lo]-times[lo-1]<=5:
            lo-=1
        while hi+1<len(order) and times[hi+1]-times[hi]<=5:
            hi+=1
        if pos in (lo,hi) and times.count(s)==1 and any(j in opp for j in order[lo:hi+1]):
            actual['edge5'][i] = (str(int(lo>0 and hi<len(order)-1)),kinds.index(k),int(pos==hi),0)
        j = next((j for j in order[pos+1:] if block[j][2]),None)
        if j and 0<block[j][0]-e<=8:
            other = any(e<block[m][0]<block[j][0] for m in opp)
            nextkind = block[j][3]
            result = (k,int(other),int(nextkind in kinds and nextkind!=k),j)
            actual['any8'][i] = result
            if nextkind in kinds:
                actual['pair8'][i] = result
print('tree',match)
for key in tests:
    assert expected[key]==actual[key],key
    print('verified',key,len(actual[key]),sum(v[2] for v in actual[key].values()))
for key in ['all',*sorted(shared)]:
    for k in kinds:
        sample = [c.gaps for c in old[k,5] if key=='all' or (c.name,c.day)==key]
        print('shape',key,k,[round(100*fmean(x[j]/sum(x) for x in sample),2) for j in range(4)],
              round(median(x[-1]/x[-2] for x in sample),4))
for task in ['out2','in2']:
    pool = Counter()
    for rec,block in blocks.items():
        for i,(_,_,w,k,t) in block.items():
            if i in actual[task] and i!=1237:
                pool[k,t,actual[task][i][2]]+=1
    print('alternate',task,pool)

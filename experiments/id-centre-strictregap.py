"""One fixed pause pass on strict RMS outputs and an exact conditional control."""
import csv
from collections import Counter
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import sys
import numpy as np

source = Path(__file__).with_name('id-centre-strictagree.py').read_bytes()
if sha256(source).hexdigest()!='4db0549fe2c6046b6d36512122398828ec721da251b170c6453508216248f9cb':
    raise ValueError('Expected the #3306 strict agreement evaluator at f03e2433d')
# Only load checked definitions through inventory. Do not execute its scoring loop.
base = {}
exec(compile(source.split(b'def audit(')[0], 'id-centre-strictagree.py', 'exec'),base)


def probability(n,k,left,right):
    b = int(left>0)+int(right<n-1)
    free = n-(right-left+1)-b
    return comb(free,k-b)/comb(n-1,k) if 0<=k-b<=free else 0.


def check():
    for n in range(1,10):
        for k in range(n):
            seen = Counter()
            for cuts in combinations(range(1,n),k):
                for a,b in zip((0,)+cuts,cuts+(n,)):
                    seen[a,b-1]+=1
            for i in range(n):
                for j in range(i,n):
                    assert probability(n,k,i,j)==seen[i,j]/comb(n-1,k)


def audit(peaks,calls,parents,truth):
    original = set(map(frozenset,calls))
    c = Counter(files=1,parts=len(calls),changed=0,cuts=0)
    owner,pos,output = {},{},[]
    for h,v in enumerate(calls):
        delta = np.diff(peaks[v])
        assert (delta>0).all()
        cuts = np.flatnonzero(delta>52800)+1
        if len(cuts):
            assert frozenset(v) not in parents
            c['changed']+=1
            c['cuts']+=len(cuts)
        for i,j in enumerate(v):
            owner[j]=(h,len(v),len(cuts))
            pos[j]=i
        output.extend(np.split(v,cuts))
    final = set(map(frozenset,output))
    assert len(final)==len(original)+c['cuts']
    assert sorted(i for v in output for i in v)==list(range(len(peaks)))
    after = {i:j for j,v in enumerate(output) for i in v}
    c.update(expected=0.,expected_hits=0.)
    for r,w in truth.items():
        labels = {after[i] for i in r}
        assert (r in final)==(len(labels)==1 and len(output[next(iter(labels))])==len(r))
        src = {owner[i] for i in r}
        if len(src)==1:
            _,n,k = next(iter(src))
            ix = [pos[i] for i in r]
            if max(ix)-min(ix)+1==len(r):
                p = probability(n,k,min(ix),max(ix))
                c['expected']+=w*p
                if len(r)>=2:
                    c['expected_hits']+=p
    for name,pool in [('before',original),('after',final)]:
        multi = {v for v in pool if len(v)>1}
        c[name]=sum(truth[v] for v in pool)
        c[name+'_hits']=len(multi & truth.keys())
        c[name+'_multi']=len(multi)
        c[name+'_unlisted']=len(multi-truth.keys())
        c[name+'_single']=len(pool)-len(multi)
    c.update(gain=sum(truth[v] for v in final-original),lost=sum(truth[v] for v in original-final),
             gain_hits=sum(len(v)>1 and v in truth for v in final-original),
             lost_hits=sum(len(v)>1 and v in truth for v in original-final))
    assert c['after']==c['before']+c['gain']-c['lost']
    assert c['after_hits']==c['before_hits']+c['gain_hits']-c['lost_hits']
    return c


def process(files,may):
    if may:
        x,rate = base['sf'].read(files['.flac'])
        assert rate==60000 and x.ndim==1
        raw = base['resample_poly'](x,8,5)
    else:
        audio,rate = base['sf'].read(files['.WAV'],always_2d=True)
        assert rate==96000
        raw = np.ascontiguousarray(audio[:,0])
        x=None
        del audio
    y = base['sosfiltfilt'](base['sos'],raw)
    del raw
    peaks = base['detect'](y,24,960)
    grouped,_ = base['proposals'](y,peaks,x)
    marks,rows = base['references'](files['.xls'],may)
    match = base['align'](peaks,marks)
    truth = Counter(frozenset(match[j] for j in v) for v in rows if v<=match.keys())
    out = {}
    for mode in (('inclusive','veto') if may else ('inclusive',)):
        c = audit(peaks,grouped[mode,'level'],set(map(frozenset,grouped[mode,'gap'])),truth)
        c.update(rows=len(rows))
        out[mode]=c
    return out


check()
out=[]
for dataset in ('Remote','S04'):
    records = [(label,process(files,dataset=='S04')) for label,files in base['inventory'](dataset)]
    panels = {'all':records}
    for label in sorted(set(k for k,_ in records)):
        panels[label]=[(k,c) for k,c in records if k==label]
        if dataset=='Remote':
            panels['omit_'+label]=[(k,c) for k,c in records if k!=label]
    if dataset=='Remote':
        panels['omit_March13']=[(k,c) for k,c in records if not {'205','221','225'} & set(k.split('+'))]
    for label,subset in panels.items():
        for mode in records[0][1]:
            c=Counter()
            for _,r in subset:
                c.update(r[mode])
            if label=='all':
                target = (925,132,118,866) if dataset=='Remote' else (
                    (758,137,137,1224) if mode=='inclusive' else (758,79,79,1030))
                assert (c['rows'],c['before'],c['before_hits'],c['before_multi'])==target
            for phase in ('before','after'):
                c[phase+'_precision']=c[phase+'_hits']/c[phase+'_multi'] if c[phase+'_multi'] else ''
                c[phase+'_recall']=c[phase]/c['rows']
            out.append(dict(dataset=dataset,panel=label,mode=mode,
                            **{k:round(v,6) if isinstance(v,float) else v for k,v in c.items()}))
with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
    writer=csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)

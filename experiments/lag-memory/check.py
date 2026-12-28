"""Separate check: reconstruct masks with fractions and sum all 64 switch strings."""
import csv
import itertools
from fractions import Fraction as F
from collections import Counter,defaultdict
import numpy as np


def recalc(y):
    bits=np.array(list(itertools.product([0,1],repeat=6)))
    state=np.c_[np.zeros(64,int),bits.cumsum(axis=1)%2]
    prior=np.mean([p**bits.sum(axis=1)*(1-p)**(6-bits.sum(axis=1))
                   for p in (.25,.5,.75,.9)],axis=0)
    prev=np.zeros_like(bits)
    wide=np.zeros_like(bits)
    for k in range(1,7):
        for a in range(64):
            same=np.where(state[a,:k]==state[a,k])[0]
            prev[a,k-1]=same[-1] if len(same) else k-1
            wide[a,k-1]=not len(same)
    def joint(indices,broad):
        widths=(8.**broad)[None,:,:]*(2.**np.arange(-2,5))[:,None,None]
        v=(y[:,None,None,1:]-y[:,indices][:,None,:,:])/widths
        den=1/(widths*(1+v*v/3)**2)
        return den.cumprod(axis=3)[:,:,:,4:].mean(axis=1)
    paths=joint(prev,wide)
    reset=joint(np.tile(np.arange(6),(64,1)),bits)
    def mix(p):
        return (p*prior[None,:,None]).sum(axis=1)
    a,b=paths[:,0],paths[:,-1]
    h=mix(reset)
    models=np.stack([a,b,h,a+b,a+b+h],axis=1)
    return np.diff(np.log(mix(paths))[:,None,:]-np.log(models),axis=2)[:,:,0]


def extract(rev,mode):
    with open('s.csv') as f:
        rows={i:r for i,r in enumerate(csv.DictReader(f),2)}
    with open('pairs.csv') as f:
        pairs=[(int(r['line']),int(r['other_line']))[::1-2*rev]
               for r in csv.DictReader(f) if r['table']=='S19A']
    def tag(i):return rows[i]['Tag']
    def time(i):return F(rows[i]['TsTo'])
    def finish(i):
        g=[F(rows[i]['ICI'+str(j)] or '0') for j in range(1,int(rows[i]['nClicks']))]
        return time(i)+sum(g) if len(g)>=2 and min(g)>0 else None
    freq=Counter((i,tag(j)) for a,b in pairs for i,j in [(a,b),(b,a)])
    good=[(i,j) for i,j in pairs if freq[i,tag(j)]==freq[j,tag(i)]==1 and finish(i)]
    def key(pair):return tuple(rows[i][k] for i in pair for k in ['Tag','REC','Bout'])
    groups=defaultdict(list)
    for e in good: groups[key(e)].append(e)
    out=[]
    block=-1
    for group in sorted(groups):
        use=[]
        seq=sorted(groups[group],key=lambda e:(time(e[0]),e[0]))
        for pos,(i,j) in enumerate(seq):
            h=[]
            for u,v in reversed(seq[:pos]):
                if time(i)-30<=time(u)<time(i) and (mode=='starts' or finish(u)<time(i)):
                    h.append((u,v))
                    if len(h)==6:break
            if len(set(time(u) for u,v in h))!=6:continue
            if mode=='both' and not all(finish(v) and finish(v)<time(j) for u,v in h):continue
            lag=[float((time(b)-time(a))*1000) for a,b in h[::-1]+[(i,j)]]
            use.append((tag(i)[:5],pos,i,j,lag))
        if use:
            block+=1
            out.extend((day,block,pos,i,j,lag) for day,pos,i,j,lag in use)
    return out


def describe(rev,mode):
    out=extract(rev,mode)
    table=np.loadtxt(f'g{rev}{mode}',dtype=str)
    assert [tuple(r[:3]) for r in table]==[tuple(map(str,r[:3])) for r in out]
    scores=recalc(np.array([r[-1] for r in out]))
    assert np.max(abs(scores-table[:,3:].astype(float)))<1e-8
    days,blocks=table[:,0],table[:,1].astype(int)
    def fmt(v):return ' '.join('%+.6f'%x for x in v)
    def avg(mask):
        return np.mean([scores[mask&(days==d)].mean(0) for d in sorted(set(days[mask]))],0)
    print('direction',rev,mode,len(out),'blocks',len(set(blocks)))
    for d in sorted(set(days)):
        print(d,sum(days==d),fmt(scores[days==d].mean(0)),'omit',fmt(avg(days!=d)))
    print('all',fmt(avg(days!='')))
    biggest=Counter(blocks).most_common(1)[0][0]
    print('omit largest',biggest,sum(blocks==biggest),fmt(avg(blocks!=biggest)))
    for k in range(5):
        a=scores[:,k].argmin()
        print('worst',k,*out[a][3:5],'%+.6f'%scores[a,k])
    return scores


if __name__=='__main__':
    for rev in range(2):
        for mode in ('main','both','starts'):describe(rev,mode)

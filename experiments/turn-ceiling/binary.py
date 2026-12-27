"""Maximize the guaranteed gain of a binary policy exactly at small budgets."""
from fractions import Fraction as F
from itertools import product
from pathlib import Path
import json
import runpy
import sys

import numpy as np

api=runpy.run_path(str(Path(__file__).with_name('game.py')))
field,weights,separate=(api[x] for x in ('field','weights','separate'))
E=4
H=200000
PEAK=0


def keep(vals,codes):
    """Remove duplicate and dominated rows. Each coordinate is maximized."""
    global PEAK
    matrix=vals.reshape(len(vals),-1)
    unique,idx=np.unique(matrix,axis=0,return_index=True)
    if len(unique)>1:
        # For each coordinate make one bitset per distinct threshold.
        # The intersection is the set dominating a candidate.
        size=len(unique)
        active=[]
        for axis in unique.T:
            if axis.max()==axis.min():
                continue
            if size<30000:
                order=axis.argsort()[::-1]
                masks={}
                top=0
                for i in order:
                    top|=1<<int(i)
                    masks[int(axis[i])]=top
                active.append(masks)
            else:
                active=None
                break
        if active is None:
            # Lexicographically larger rows are the only possible dominators.
            found=[]
            for i in range(size-1,-1,-1):
                if not found or not (unique[found]>=unique[i]).all(axis=1).any():
                    found.append(i)
                    if len(found)>H:
                        raise RuntimeError('profile cap')
        else:
            axes=[j for j,t in enumerate(unique.T) if t.max()!=t.min()]
            found=[]
            for i,row in enumerate(unique):
                mask=(1<<size)-1
                for j,t in zip(axes,active):
                    mask&=t[int(row[j])]
                    if mask==(1<<i):
                        break
                if mask==(1<<i):
                    found.append(i)
        idx=idx[found]
    PEAK=max(PEAK,len(idx))
    if len(idx)>H:
        raise RuntimeError('profile cap')
    return vals[idx],[codes[i] for i in idx]


def combine(first,second):
    """Min-plus convolution over all cost splits for a fixed pair of policies."""
    a,x=first
    b,y=second
    if len(a)*len(b)>24000:
        step=max(1,22000//len(b))
        if step==1 and len(b)>22000:
            return combine(second,first) if len(a)<len(b) else subdivide(first,second)
        return subdivide(first,second,step)
    val=np.empty((len(a),len(b),*a.shape[1:]),dtype=np.int32)
    for e in range(E+1):
        val[...,e]=np.min(a[:,None,...,:e+1]+b[None,:,...,e::-1],axis=-1)
    return keep(val.reshape(-1,*a.shape[1:]),[u|v for u in x for v in y])


def subdivide(first,second,step=1000):
    a,x=first
    b,y=second
    acc=None
    for i in range(0,len(a),step):
        for j in range(0,len(b),max(1,22000//step)):
            h=max(1,22000//step)
            block=combine((a[i:i+step],x[i:i+step]),(b[j:j+h],y[j:j+h]))
            if acc is None:
                acc=block
            else:
                acc=keep(np.concatenate((acc[0],block[0])),acc[1]+block[1])
    return acc


def run_profile(parts,idx,offset,fix):
    lo,hi,_,_=parts[0][1][idx]
    choices=list(product(*[((fix[j],) if j in fix else (0,1))
                           for j in range(offset+lo,offset+hi)]))
    codes=[sum(int(u)<<(offset+lo+k) for k,u in enumerate(p)) for p in choices]
    p=np.array(choices,dtype=np.int16)
    profiles=np.zeros((len(p),len(parts),2,E+1),dtype=np.int32)
    for m,(extra,all_runs) in enumerate(parts):
        a,b,table,start=all_runs[idx]
        assert (lo,hi)==(a,b)
        dst=profiles[:,m]
        dst[:,:,:E-extra+1]=1000
        for c,signatures in table.items():
            j=c-start
            if j+extra>E:
                continue
            for begin in range(0,len(signatures),1024):
                d=signatures[begin:begin+1024].astype(np.int16)
                v=p@d.T
                for t,score in enumerate([v,v-d.sum(axis=1,dtype=np.int16)]):
                    dst[:,t,j]=np.minimum(dst[:,t,j],score.min(axis=1))
        dst[:,:,:E-extra+1]=np.minimum.accumulate(dst[:,:,:E-extra+1],axis=2)
    return keep(profiles,codes)


def local(entry,fix):
    start,stop,minimum,alternatives=entry
    parts=[(p-minimum,r) for p,r in alternatives if p<=minimum+E]
    # Coordinates beyond a map's spendable budget are never used.
    # Set them equal before pruning the combined local profiles.
    first=None
    for i in range(len(parts[0][1])):
        profile=run_profile(parts,i,start,fix)
        first=profile if first is None else combine(first,profile)
    val,codes=first
    final=np.full((len(val),2,E+1),1000,dtype=np.int32)
    for j,(cost,_) in enumerate(parts):
        final[:,:,cost:]=np.minimum(final[:,:,cost:],val[:,j,:,:E-cost+1])
    return keep(final,codes)


def combine_all(game,w,fix,reverse=False,cache=None):
    """Each block lives on one date, so the weights in it are constant."""
    if cache is None:
        cache={}
    profiles=[]
    for entry in game.parts:
        lo,hi=entry[:2]
        assert all(t==w[lo] for t in w[lo:hi])
        relevant=tuple((k,v) for k,v in fix.items() if lo<=k<hi)
        key=lo,hi,relevant
        if key not in cache:
            cache[key]=local(entry,fix)
        val,codes=cache[key]
        profiles.append((val*w[lo],codes))
    assert sum(w)<2**30
    if reverse:
        profiles.reverse()
    profile=profiles[0]
    for other in profiles[1:]:
        profile=combine(profile,other)
    values,codes=profile
    worst=values.min(axis=1)
    ans=[]
    for e in range(E+1):
        j=worst[:,e].argmax()
        policy=[(codes[j]>>i)&1 for i in range(len(w))]
        assert all(policy[i]==v for i,v in fix.items())
        val=F(int(worst[j,e]),sum(w))
        assert min(u for u,c,d in separate(game,w,[1]+policy,e))==val
        assert not ans or ans[-1][0]>=val
        ans.append((val,''.join(map(str,policy))))
    return ans


def main(folder,reader,filename):
    root=field(folder,reader)
    cert=json.loads(Path(filename).read_text())
    print('panel constraint E gain witness (U=1)')
    for name,game,equal,_ in api['conditions'](root):
        if name.startswith('drop_'):
            continue
        w,total=weights(game.pop,equal)
        dates=[date for date,_,_,s in game.pop for i in s]
        cases=[('free',{})]
        if name=='equal':
            for date in ['sw078','sw133']:
                assert dates.count(date)==1
                cases.extend((date+'='+str(x),{dates.index(date):x}) for x in (0,1))
        memo={}
        best={}
        for label,fix in cases:
            answers=combine_all(game,w,fix,False,memo)
            back=combine_all(game,w,fix,True,memo)
            assert [p for p,_ in answers]==[p for p,_ in back]
            best[label]=[v for v,_ in answers]
            for e,(val,policy) in enumerate(answers):
                row=cert[f'{name}-{e}']
                if not fix:
                    q,*vec=row['policy']
                    rounded=[int(2*x>=q) for x in vec]
                    lo=min(v for v,c,d in separate(game,w,[1]+rounded,e))
                    assert lo<=val<=F(row['upper'])
                print(name,label,e,val,policy,flush=True)
        if name=='equal':
            for date in ['sw078','sw133']:
                assert list(map(max,zip(best[date+'=0'],best[date+'=1'])))==best['free']
    print('peak retained',PEAK)


if __name__=='__main__':
    main(*sys.argv[1:])

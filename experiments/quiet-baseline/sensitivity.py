"""The four checks specified after seeing the comparison at control times."""
from collections import defaultdict, Counter
from pathlib import Path
import sys
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parent))
from windows import anchors, clock, data, disjoint, rows, tick, WIDTH
from run import bounds, display, fit, moments, state, weights


def test_data():
    cases=data()
    test=[c for year in [2022,2024] for c in cases[year] if c.state()=='keep']
    train=[c for c in cases[2023] if c.state()=='keep']
    assert {c.wk for c in test}.isdisjoint(c.wk for c in train)
    return test,weights(fit(sum(moments(c) for c in train)))


def original():
    lengths, counts, calls = {}, {}, defaultdict(list)
    for y in (2022,2024):
        for x in rows(y,'recordings'):
            lengths[x['recording']]=int(x['seconds'])*100
        for x in rows(y,'listeners'):
            if x['who']=='listener':
                n=[int(k,36) for k in x['clicks_in_5s']]
                counts[x['recording'],x['bearing']]=np.convolve(n,np.ones(4,dtype=int),'valid')
        for x in rows(y,'bouts'):
            calls[x['recording']].append(tuple(tick(x[k]) for k in ['begin','end','gap']))
    return lengths, counts, calls


def fitted_counts(targets, totals, sizes, v):
    # Form differences before division. For the three fixed rules the
    # numerators are integers, including exact zero.
    n=sizes[:,None]
    return (n*targets[:,2:3]-(n*targets-totals)@v.T)/n


def pack(target, reference, v, floor=False):
    fitted=fitted_counts(target[None,:],reference.sum(0)[None,:],np.array([len(reference)]),v)[0]
    if floor:
        fitted=np.maximum(0.,fitted)
    return np.r_[target[2],fitted]


def changes(name, records):
    if not records:
        print(name,'unsupported')
        return
    weeks=defaultdict(list)
    for wk,values in records:
        weeks[wk].append(values)
    blocks=np.array([np.sum(weeks[k],0) for k in sorted(weeks)])
    idx=np.random.default_rng(394627).integers(len(blocks),size=(9999,len(blocks)))
    total=blocks.sum(0)
    draws=blocks[idx].sum(1)
    def ratio(z):
        if not np.all(z[...,1:]>0):
            raise ValueError('Non-positive denominator')
        return (z[...,:1]/z[...,1:]-1)*100
    print(name,'cases',len(records),'weeks',len(blocks))
    for j,label in enumerate(name.split(' / ')):
        sample=ratio(draws[:,j,:])
        lo,hi=bounds(sample)
        print(label,'change %',display(ratio(total[j])),'learned interval',display([lo[0],hi[0]]))
    if total.shape[0]==2:
        delta=ratio(draws[:,1,:])-ratio(draws[:,0,:])
        print('difference in learned percentage points, second minus first',
              display([ratio(total[1])[0]-ratio(total[0])[0],*bounds(delta[:,0])]))


def supported(c):
    u,x=c.controls[:,:2],c.cue[:2]
    return (np.all(u.min(0)<=x) and np.all(x<=u.max(0))
            and any(state(c.cue)==state(r) for r in c.controls))


def placebo(c,js,j,a,tracks,bouts,v):
    # End the earlier pseudo outcome at j. Reject both direct and later overlap.
    back=a+4-j
    if c.start-back*WIDTH<6000:
        return 'guard',None
    left=(j-back-8)*WIDTH
    if c.mix or any(not disjoint(left,j*WIDTH,b,e+3000) for b,e,_ in bouts):
        return 'other bout',None
    span=a-j+12
    # A window at index s spans [s-8,s+back), so its end must precede j-back-8.
    use=(js+back<=j-back-8) | (js-8>=j)
    keep=use & ((abs(js[:,None]-js[None,:])>=span) & use[None,:]).any(1)
    if not keep.any():
        return 'no pair',None
    pseudo=tracks[[j-back-4,j-back-8,j-4]]
    ref=c.controls[keep]
    return 'kept',[pack(pseudo,ref,v),pack(c.cue,ref,v)]


def main():
    cases,v=test_data()
    lengths,counts,calls=original()
    clipped,prior,subset,place=[],[],[],[]
    control_neg,control_count=np.zeros(4,int),0
    floor_loss,early_loss=[],[]
    excluded=Counter()
    for c in cases:
        w=counts[c.name,c.listener]
        bouts=calls[c.name]
        gap,={g for t,_,g in bouts if t==c.start}
        j,a=clock(c.start,gap)
        js,apart,_=anchors(c.start,gap,lengths[c.name],bouts,len(w)+3)
        assert np.array_equal(c.controls,np.column_stack((w[js-4],w[js-8],w[js+a-j])))
        base=pack(c.cue,c.controls,v)
        clipped.append((c.wk,[base,pack(c.cue,c.controls,v,True)]))
        raw=fitted_counts(c.controls,apart@c.controls,apart.sum(1),v)
        control_count+=len(raw)
        control_neg+=(raw<0).sum(0)
        floor_loss.append(((c.controls[:,2:3]-np.maximum(raw,0))**2).mean(0))
        if supported(c):
            subset.append((c.wk,[base]))
        earlier=js+(a-j+12)<=j
        if earlier.any():
            prior.append((c.wk,[base,pack(c.cue,c.controls[earlier],v)]))
        before=apart & (js[None,:]<js[:,None])
        valid=before.any(1)
        if valid.any():
            ref=(before[valid]@c.controls)/before[valid].sum(1)[:,None]
            early_loss.append((((c.controls[valid]-ref)@v.T)**2).mean(0))
        why,values=placebo(c,js,j,a,w,bouts,v)
        excluded[why]+=1
        if values is not None:
            place.append((c.wk,values))
    print('fixed 2023 weights, order learned last earlier neither')
    print('negative expectations at control times',*control_neg,'of',control_count)
    print('control MSE with floor',display(np.mean(floor_loss,axis=0)))
    print('earlier controls only',len(early_loss),'cases, control MSE',display(np.mean(early_loss,axis=0)))
    changes('original / floor at zero',clipped)
    changes('same state and within ranges',subset)
    changes('same subset / earlier references only',prior)
    print('placebo eligibility',sorted(excluded.items()))
    changes('before / after',place)


if __name__=='__main__':
    main()

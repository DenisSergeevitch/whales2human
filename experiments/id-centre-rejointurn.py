"""Fixed-size synthetic turnover. RMS and selection follow #3398 id-bandcopy-rejoin."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import csv
import runpy
import sys
import numpy as np

rates = (None,10000,2000,1000)
rules = ('nearest','mutual','threshold','both')


def load(path):
    if sha256(Path(path).read_bytes()).hexdigest()!='99447f6ed4212a7689e4e2bc37df53593ae52c9a5eff0a402bee2bf0fba44752':
        raise ValueError('Expected #3398 id-centre-rejoin.py')
    return runpy.run_path(str(path))


def scenes(g,rate):
    assert rate in rates
    for run,index,arrivals in g['scenes']():
        arrivals[5] = g['source'](run,index,5)
        pre,post = g['fragments'](arrivals)
        pre.pop(5,None)
        assert set(pre)==set(range(5)) and set(post)==set(range(6))
        if rate is not None:
            for fragments in (pre,post):
                for i,x in fragments.items():
                    fragments[i] = np.rint(x*rate)/rate
        yield run,index,pre,post


def residual(pre,post):
    t,z = pre[:,0],pre[:,1:]-pre[:,0,None]
    u,w = post[:,0],post[:,1:]-post[:,0,None]
    x = t-t.mean()
    slope = x@(z-z.mean(axis=0))/(x@x)
    predicted = z.mean(axis=0)+(u-t.mean())[:,None]*slope
    return np.sqrt(np.mean((predicted-w)**2))


def matrix(pre,post):
    return np.array([[residual(pre[i],post[j]) for j in range(6)] for i in range(5)])


def variants(c):
    for departed in (None,0,1,2,3,4):
        ids = np.array([i for i in range(5) if i!=departed]+([] if departed is None else [5]))
        yield departed,ids,c[:,ids]


def threshold(g,rate):
    values = []
    for run,index,pre,post in scenes(g,rate):
        if run:
            break
        values.extend(residual(pre[i],post[i]) for i in range(5))
    assert len(values)==155
    return sorted(values)[(95*len(values)+99)//100-1]


def choose(cost,threshold):
    row = cost==cost.min(axis=1,keepdims=True)
    col = cost==cost.min(axis=0,keepdims=True)
    row &= row.sum(axis=1,keepdims=True)==1
    col &= col.sum(axis=0,keepdims=True)==1
    good = cost<=threshold
    return {rule:np.where(mask.any(axis=1),mask.argmax(axis=1),-1)
            for rule,mask in zip(rules,(row,row&col,row&good,row&col&good))}


def evaluate(c,cut):
    stats = defaultdict(Counter)
    for departed,ids,cost in variants(c):
        decisions = choose(cost,cut)
        reverse = choose(cost[::-1,::-1],cut)
        for rule,v in decisions.items():
            w = reverse[rule][::-1]
            assert np.array_equal(v,np.where(w<0,-1,len(ids)-1-w))
            selected = np.where(v<0,-1,ids[v])
            s = stats[rule]
            if departed is None:
                s.update(scenes=1,intact=5,intact_correct=int(sum(selected==np.arange(5))),
                         intact_wrong=int(sum((v>=0)&(selected!=np.arange(5)))),intact_held=int(sum(v<0)))
            else:
                absent = selected[departed]
                known = np.arange(5)[np.arange(5)!=departed]
                remaining = selected[known]
                s.update(variants=1,departed_issued=int(absent>=0),departed_held=int(absent<0),
                         departed_to_entrant=int(absent==5),entrant_links=int(sum(selected==5)),
                         entrant_variants=int(any(selected==5)),survivors=len(known),
                         correct=int(sum(remaining==known)),wrong=int(sum((remaining>=0)&(remaining!=known))),
                         held=int(sum(remaining<0)),survivor_to_entrant=int(sum(remaining==5)))
    for s in stats.values():
        assert s['intact_correct']+s['intact_wrong']+s['intact_held']==s['intact']==5
        assert s['correct']+s['wrong']+s['held']==s['survivors']==20
        assert s['departed_issued']+s['departed_held']==s['variants']==5
        assert s['entrant_links']==s['departed_to_entrant']+s['survivor_to_entrant']
        s.update(departed_error_scenes=int(s['departed_issued']>0),
                 entrant_scenes=int(s['entrant_variants']>0))
    return stats


def main(g):
    output = []
    for rate in rates:
        cut = threshold(g,rate)
        totals = defaultdict(Counter)
        for run,index,pre,post in scenes(g,rate):
            if run==0:
                continue
            for rule,s in evaluate(matrix(pre,post),cut).items():
                totals[run,rule].update(s)
                totals['all',rule].update(s)
        for (run,rule),s in totals.items():
            assert s['scenes']==(93 if run=='all' else 31)
            output.append(dict(rate=rate or 'clean',run=run,rule=rule,threshold_seconds=format(cut,'.9g'),**s))
    with Path(__file__).with_suffix('.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=output[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__=='__main__':
    main(load(sys.argv[1] if len(sys.argv)>1 else Path(__file__).with_name('id-centre-rejoin.py')))

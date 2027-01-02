"""Post-primary coverage counts and known-marginal synthetic planning benchmark."""
import argparse, itertools, json, math
from pathlib import Path
import numpy as np
import loader, score

def coverage(T):
    out={};nearest={}
    for g,(_,prefix,tags) in enumerate(loader.GROUPS):
        for a,b in itertools.combinations(sorted(tags),2):
            x=T[prefix+a]['t'];y=T[prefix+b]['t'];z=np.searchsorted(y,x);v=np.minimum(abs(x-y[np.minimum(z,len(y)-1)]),abs(x-y[np.maximum(z-1,0)]));v=v[v<=30000]/1000
            nearest[prefix+a+'|'+b]={'date':loader.GROUPS[g][0],'within30':len(v),'median_abs_s':float(np.median(v)) if len(v) else None,'min_abs_s':float(min(v)) if len(v) else None,'max_abs_s':float(max(v)) if len(v) else None}
    for lim in (0,5,10,15,20,25,30):
        d,exc,pc=score.extract(T,limit=lim);r={'exclusions':exc,'n':0,'dates':0,'pairs':0,'dates_ge100':0,'by_pair':{}}
        if d is not None:
            r.update(n=len(d['g']),dates=len(np.unique(d['g'])),pairs=len(np.unique(d['pair'])),dates_ge100=int(sum(np.unique(d['g'],return_counts=True)[1]>=100)))
            for k in np.unique(d['pair']):
                x=d['pair']==k;v=abs(d['s'][x]-d['t'][x])/1000;r['by_pair'][k]={'n':int(sum(x)),'median_abs_s':float(np.median(v)),'min_abs_s':float(min(v)),'max_abs_s':float(max(v)),'min_overlap_s':float(60-max(v))}
        out[str(lim)]=r
    return {'nearest_grid_offset':nearest,'eligible_coverage_only':out}

def wilson(k,n):
    z=1.959963984540054;p=k/n; den=1+z*z/n;c=(p+z*z/(2*n))/den;rad=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/den;return [max(0,c-rad),min(1,c+rad)]

def simulation(d):
    m,_,_,_,_=score.nested(d,.1);p=m['J'];w=score.weights(d,np.arange(len(p)));grid=np.arange(-16,17)/20;truths=(0,.05,.1,.2,.3,.4);sizes=(5,8,12,16,24,32)
    bank=np.stack([score.probs(p,t) for t in grid],axis=1);logloss=-np.log(bank);order=np.array(sorted(range(len(grid)),key=lambda i:(abs(grid[i]),grid[i])));rng=np.random.default_rng(20261230);result=[];expected={}
    for theta in truths:
        q=score.probs(p,theta);j=score.probs(p,0);base=float(w@np.sum(-q*np.log(j),axis=1));oracle=float(w@np.sum(-q*np.log(q),axis=1));expected[str(theta)]={'J':base,'oracle':oracle,'gain':base-oracle,'relative_gain':(base-oracle)/base}
    for n in sizes:
      for theta in truths:
        trueprob=score.probs(p,theta);cdf=np.cumsum(trueprob,axis=1)[:,:3]
        for block in (1,5):
            gates=np.zeros(6,int);gains=[];relative=[];posit=[]
            for rep in range(200):
                ix=rng.choice(len(p),size=(n,100),p=w);u=np.repeat(rng.random((n,100//block)),block,axis=1);y=np.sum(u[:,:,None]>cdf[ix],axis=2)
                # Loss bank indexed by risk pair, state; mean all windows in each synthetic date.
                a=logloss[ix[:,:,None],np.arange(len(grid))[None,None,:],y[:,:,None]].mean(axis=1)
                train=(a.sum(axis=0)[None,:]-a)/(n-1);mins=train.min(axis=1);choose=order[np.argmax(train[:,order]<=mins[:,None]+1e-12,axis=1)];base=a[:,16];candidate=a[np.arange(n),choose];gain=base-candidate;g=float(gain.mean());rel=g/float(base.mean());gains.append(g);relative.append(rel);posit.append(int(np.sum(gain>0)))
                counts=np.stack([(y==i).sum(axis=1) for i in range(4)],axis=1);support=np.sum(np.min(counts,axis=1)>=5)>=5
                bs=gain[rng.integers(n,size=(999,n))].mean(axis=1); gate=np.array([support,rel>=.01,np.sum(gain>0)>=math.ceil(.75*n),np.sum(grid[choose]>0)>=math.ceil(.75*n),np.quantile(bs,.025)>0]);gates[:5]+=gate;gates[5]+=np.all(gate)
            result.append({'n_dates':n,'true_theta':theta,'block':block,'passes':int(gates[-1]),'pass_rate':float(gates[-1]/200),'pass_wilson95':wilson(gates[-1],200),'individual_gates':dict(zip(['support','relative_gain','positive_dates','positive_theta','bootstrap'],gates[:5].tolist())),'gain_quantiles':np.quantile(gains,[.025,.5,.975]).tolist(),'relative_gain_quantiles':np.quantile(relative,[.025,.5,.975]).tolist(),'median_positive_dates':float(np.median(posit))})
        print(n,theta,[(r['block'],r['passes']) for r in result[-2:]],flush=True)
    minimum={str(t):{str(b):next((r['n_dates'] for r in result if r['true_theta']==t and r['block']==b and r['pass_rate']>=.8),None) for b in (1,5)} for t in truths}
    return {'expected_oracle':expected,'simulations':result,'min_tested_dates_80pct':minimum,'total_replicates':len(result)*200,'limitations':'Known marginals, synthetic cases, no actual decoy or learned marginal refit, no date heterogeneity; planning only.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output',required=True);a=p.parse_args();T=loader.load(a.input);c=coverage(T);d,*_=score.extract(T);r=simulation(d);Path(a.output).write_text(json.dumps({'coverage':c,'simulation':r},sort_keys=True,indent=2)+'\n')

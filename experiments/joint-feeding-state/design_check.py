"""Independent coverage recount and scalar KL, plus design output consistency checks."""
import argparse,itertools,json,math
from pathlib import Path
import numpy as np
import loader,score

def count(T,lim):
    groups={};pairs={}
    for g,(_,prefix,tags) in enumerate(loader.GROUPS):
        for a,b in itertools.combinations(sorted(tags),2):
            X=T[prefix+a];Y=T[prefix+b];n=0
            for ti in X['t']:
                x0=np.flatnonzero(X['t']==ti);y0=np.flatnonzero(abs(Y['t']-ti)<=lim*1000)
                if len(x0)!=1 or len(y0)!=1:continue
                valid=True
                for B,i in [(X,x0[0]),(Y,y0[0])]:
                    for h in range(-5,1):
                        ix=np.flatnonzero(abs(B['t']-B['t'][i]-h*60000)<=500)
                        if len(ix)!=1:valid=False;break
                        k=ix[0]
                        if not B['base'][k] or not math.isfinite(B['d'][k]) or B['d'][k]<0 or (h==-1 and B['d'][k]<100) or (h!=-1 and not math.isfinite(B['flag'][k])):valid=False;break
                    if not valid:break
                n+=valid
            if n:groups[g]=groups.get(g,0)+n;pairs[prefix+a+'|'+b]=n
    return sum(groups.values()),len(groups),len(pairs),sum(n>=100 for n in groups.values()),pairs

def check(root,out):
    T=loader.load(root);r=json.loads(Path(out).read_text());audit={}
    for lim in [0,5,10,15,20,25,30]:
        n,days,pairs,support,pc=count(T,lim);v=r['coverage']['eligible_coverage_only'][str(lim)];assert (n,days,pairs,support)==(v['n'],v['dates'],v['pairs'],v['dates_ge100']);assert pc=={k:x['n'] for k,x in v['by_pair'].items()};audit[str(lim)]=n
    d,*_=score.extract(T);m,*_=score.nested(d,.1);weights=score.weights(d,np.arange(len(d['g'])));delta=0
    for k,v in r['simulation']['expected_oracle'].items():
        th=float(k);nll=[];ent=[]
        for (p,q),w in zip(m['J'],weights):
            h=p*q;z=h+th*(min(p,q)-h);j=[(1-p)*(1-q),p*(1-q),(1-p)*q,h];t=[1-p-q+z,p-z,q-z,z];nll.append(-w*sum(y*math.log(x) for x,y in zip(j,t)));ent.append(-w*sum(y*math.log(y) for y in t));assert min(t)>0
        delta=max(delta,abs(math.fsum(nll)-v['J']),abs(math.fsum(ent)-v['oracle']))
    assert delta<1e-12
    sim=r['simulation']['simulations'];assert len(sim)==72 and sum(200 for _ in sim)==r['simulation']['total_replicates'];assert len(set((x['n_dates'],x['true_theta'],x['block']) for x in sim))==72
    for x in sim:
        k=x['passes'];assert x['pass_rate']==k/200 and 0<=k<=min(x['individual_gates'].values())<=200
    return {'coverage_independent_counts':audit,'oracle_scalar_max_abs_nll_error':delta,'simulation_cells':len(sim),'simulation_replicates':14400,'passes_bounded_by_each_gate':True,'note':'Independent coverage recount and analytic expected-score arithmetic; simulated draws verified by deterministic replay separately.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('design');p.add_argument('--output',required=True);a=p.parse_args();Path(a.output).write_text(json.dumps(check(a.input,a.design),sort_keys=True,indent=2)+'\n')

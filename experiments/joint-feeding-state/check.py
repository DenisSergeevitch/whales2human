"""Independent dictionary enumeration, explicit scalar joint loss, target mutation."""
import argparse, itertools, json, math, sys
from pathlib import Path
from collections import defaultdict, Counter
import numpy as np
import loader, score

def alternate(tables):
    result={}
    for g,(_,prefix,tags) in enumerate(loader.GROUPS):
      for a,b in itertools.combinations(sorted(tags),2):
        A=tables[prefix+a];B=tables[prefix+b];pair=prefix+a+'|'+b
        dictionaries=[]
        for T in (A,B):
            dd=defaultdict(list)
            for i,t in enumerate(T['t']):dd[int(t)].append(i)
            dictionaries.append(dd)
        adict,bdict=dictionaries
        # Independent bracketing via integer timestamp range (not searchsorted).
        for t,indices in adict.items():
            if len(indices)!=1:continue
            # nearest matching interval via direct boolean count rather than searchsorted
            matches=[int(v) for v in B['t'][np.abs(B['t']-t)<=15000]]
            if len(matches)!=1:continue
            s=matches[0]; paths=[]
            for T,t0 in ((A,t),(B,s)):
                rows=[]
                for j in (-5,-4,-3,-2,-1,0):
                    ix=np.flatnonzero(np.abs(T['t']-(t0+60000*j))<=500)
                    if len(ix)!=1:break
                    i=int(ix[0]);rows.append(i)
                if len(rows)!=6:break
                if not all(bool(T['base'][i]) and math.isfinite(T['d'][i]) and T['d'][i]>=0 for i in rows):break
                dep=[float(T['d'][i]) for i in rows[:5]];ff=[float(T['flag'][rows[i]]) for i in (0,1,2,3,5)]
                if dep[-1]<100 or any(not math.isfinite(f) for f in ff):break
                h=ff[:-1]; v=[math.log1p(dep[-1]),(dep[-1]-dep[-2])/100,(dep[-1]-dep[0])/100,sum(abs(j-i) for i,j in zip(dep[:-1],dep[1:]))/400,h[-1],sum(h)/4,float(sum(h)==0),float(sum(h)==4)]
                paths.append((dep,v,ff[-1]))
            if len(paths)!=2:continue
            da,va,ya=paths[0];db,vb,yb=paths[1];dd=(da[-1]-db[-1])/100
            shared=[abs(dd),(da[-1]+db[-1])/200,abs(va[1]-vb[1])]
            xa=va+vb+[dd]+shared+[va[5]-vb[5],va[4]*vb[4],(s-t)/60000]
            xb=vb+va+[-dd]+shared+[vb[5]-va[5],vb[4]*va[4],(t-s)/60000]
            result[(g,pair,t,s)]=(np.array([xa,xb]),[int(ya),int(yb)])
    return result

def scalar_loss(p,q,y,z,theta):
    u=p*q
    u=u+theta*(min(p,q)-u) if theta>=0 else u+theta*(u-max(0,p+q-1))
    a=[(1-p)-(q-u),p-u,q-u,u];assert min(a)>0 and abs(sum(a)-1)<1e-12
    assert abs(a[1]+a[3]-p)<1e-12 and abs(a[2]+a[3]-q)<1e-12
    return -math.log(a[y+2*z])

def check(root,result):
    tables=loader.load(root);d,_,_=score.extract(tables);alt=alternate(tables);keys=[(int(g),str(p),int(t),int(s)) for g,p,t,s in zip(d['g'],d['pair'],d['t'],d['s'])];assert len(alt)==len(set(keys))==len(keys)
    discrepancy=0
    for k,i in zip(keys,range(len(keys))):
        x,y=alt[k];assert y==d['Y'][i].tolist();discrepancy=max(discrepancy,float(np.max(np.abs(x-d['X'][i]))))
    assert discrepancy<1e-12
    m,t,kt,outer,diag=score.nested(d,.1); report=json.loads(Path(result).read_text())['primary']; by=defaultdict(lambda:defaultdict(lambda:defaultdict(list)))
    for i,(g,pair,_,_) in enumerate(keys):
        y,z=map(int,d['Y'][i]);
        for name,model,th in [('R','R',0),('J','J',0),('D','J',t[i]),('K','K',0),('KD','K',kt[i])]:
            p,q=map(float,m[model][i]);by[g][pair][name].append(scalar_loss(p,q,y,z,th))
    mean=lambda x:math.fsum(x)/len(x)
    maxloss=0
    for g,cases in by.items():
        got={k:mean([mean(v[k]) for v in cases.values()]) for k in ['R','J','D','K','KD']};rr=next(x for x in report['by_date'] if x['group']==loader.GROUPS[g][0]);maxloss=max(maxloss,max(abs(v-rr['nll'][k]) for k,v in got.items()));assert len(cases)==len(rr['pairs'])
        assert g not in outer[str(g)]['train_dates']
    assert maxloss<1e-12
    # Flip target and all later flags for one sample, then rebuild and check that particular issue.
    g,pair,ta,tb=keys[0];a,b=pair.split('|'); b=a.split('_')[0]+'_'+b; before=d['X'][0].copy()
    for key,cut in [(a,ta),(b,tb)]:
        T=tables[key];sel=(T['t']>=cut)&np.isfinite(T['flag']);T['flag'][sel]=1-T['flag'][sel]
    changed,_,_=score.extract(tables);ix=np.flatnonzero((changed['g']==g)&(changed['pair']==pair)&(changed['t']==ta)&(changed['s']==tb));assert len(ix)==1 and np.array_equal(changed['X'][ix[0]],before) and np.array_equal(changed['Y'][ix[0]],1-d['Y'][0]);
    return {'alternate_case_keys':len(keys),'max_feature_delta':discrepancy,'scalar_joint_loss_cases':len(keys)*5,'max_date_loss_delta':maxloss,'marginal_probability_invariance':True,'outer_group_disjointness':True,'target_and_later_flag_mutation':True,'note':'Independent timestamp/feature enumeration and scalar scoring; model fitting and source loader shared, not independent biological replication.'}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('result');p.add_argument('--output',required=True);a=p.parse_args();Path(a.output).write_text(json.dumps(check(a.input,a.result),sort_keys=True,indent=2)+'\n')

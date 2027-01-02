"""Independent census, augmented least-squares replay and post-score simple-model diagnostic."""
import csv, json, math, sys
from collections import defaultdict, Counter
import numpy as np

def go(path,pairpath,result):
    with open(path) as f: rows={i:r for i,r in enumerate(csv.DictReader(f),2)}
    with open(pairpath) as f: pairs=[p for p in csv.DictReader(f) if p['table']=='S19A']
    # Union by set merging, independently of scorer's graph traversal.
    clusters=[]
    for p in pairs:
        s={int(p['line']),int(p['other_line'])}
        hits=[q for q in clusters if q&s]
        clusters=[q for q in clusters if q not in hits]+[set.union(s,*hits)]
    bad=set()
    for c in clusters:
        es=[p for p in pairs if {int(p['line']),int(p['other_line'])}<=c]
        if sum(rows[i]['Focal']=='1.0' for i in c)>1 or any(p['part']!='0' or p['click_twice'] for p in es):bad.update(c)
    def parse(i):
        try:
            n=int(float(rows[i]['nClicks']))
            x=np.array([float(rows[i]['ICI'+str(k)]) for k in range(1,n)])
            return x if 2<=n<=41 and np.isfinite(x).all() and (x>0).all() else None
        except (ValueError,KeyError):return None
    gaps={i:parse(i) for i in rows}; t={i:float(r['TsTo']) for i,r in rows.items()}
    keys={i:tuple(rows[i][k] for k in ('Tag','REC','Bout')) for i in rows}
    seq=defaultdict(list)
    for i in rows:
        if np.isfinite(t[i]):seq[keys[i]].append(i)
    for k in seq:seq[k].sort(key=lambda i:(t[i],i))
    def good(i):
        x=gaps[i];return x is not None and x.size>=3 and x.min()>=.015 and x.sum()<=10 and np.isfinite(t[i])
    def isolated(i):
        for j in seq[keys[i]]:
            if i==j: continue
            if gaps[j] is None:
                if t[i]-10<=t[j]<=t[i]+gaps[i].sum():return False
            elif max(t[i],t[j])<min(t[i]+gaps[i].sum(),t[j]+gaps[j].sum()):return False
        return True
    def F(i):
        x=gaps[i]
        return np.array([np.log(np.median(x)),np.log(x[-1]/np.median(x[:-1])),np.std(np.log(x))])
    dates={'sw119':'2014-04-29','sw078':'2015-03-19','sw090':'2015-03-31/04-01','sw091':'2015-03-31/04-01','sw133':'2016-05-12'}
    issues={}; counts=Counter()
    for p in pairs:
        a,b=int(p['line']),int(p['other_line']); c=next(c for c in clusters if a in c)
        if len(c)!=2 or sum({int(e['line']),int(e['other_line'])}==c for e in pairs)!=1:continue
        if p['part']!='0' or p['click_twice']:continue
        if rows[a]['Focal']=='0.0' and rows[b]['Focal']=='1.0':a,b=b,a
        if rows[a]['Focal']!='1.0' or rows[b]['Focal']!='0.0':continue
        if keys[a][0]==keys[b][0]:continue
        h=dates.get(keys[b][0][:-1])
        if h is None or h!=dates.get(keys[a][0][:-1]):continue
        counts['directed']+=1
        if not (good(a) and good(b) and isolated(b)):continue
        order=seq[keys[b]]; ix=order.index(b)
        prev=[i for i in order[:ix] if rows[i]['Focal']=='1.0']
        if not prev:continue
        q=prev[-1]
        if not (good(q) and q not in bad and isolated(q)):continue
        elapsed=t[b]-t[q]-gaps[q].sum()
        if not 0<=elapsed<=30:continue
        span=max(gaps[a].sum(),gaps[b].sum()); deadline=t[b]+span+.020
        nexts=[i for i in order[ix+1:] if rows[i]['Focal']=='1.0']; z=nexts[0] if nexts else None
        if z is not None and t[z]<=deadline:continue
        candidate=(deadline,b,a,q,z,h,elapsed,span)
        if q not in issues or candidate[:2]<issues[q][:2]:issues[q]=candidate
    counts['issued']=len(issues); cases=[]
    for deadline,b,a,q,z,h,elapsed,span in sorted(issues.values()):
        if z is None or not 0<t[z]-deadline<=30 or z in bad or not (good(z) and isolated(z)):continue
        pr=F(q); nxt=F(z); src=F(a); rec=F(b)
        recent=[i for i in seq[keys[b]] if t[b]-30<=t[i]<t[b]]
        x=np.r_[pr,np.log(len(gaps[q])+1),np.log1p(elapsed),np.log1p(span),np.log(len(gaps[b])+1),np.log1p(sum(rows[i]['Focal']=='1.0' for i in recent)),np.log1p(sum(rows[i]['Focal']!='1.0' for i in recent))]
        cases.append(([a,b,q,z],h,x,[np.log1p(t[z]-deadline),nxt[0]-pr[0],nxt[2]-pr[2]],pr,src,rec))
    counts['scored']=len(cases)
    groups=np.array([c[1] for c in cases]);print('independent directed, issued, scored:',dict(counts))
    print('independent encounters:',dict(Counter(map(str,groups))))
    orig=json.load(open(result)); assert counts['issued']==orig['counts']['issued'];assert counts['scored']==orig['counts']['scored']; assert counts['directed']==sum(x['directed_pairs'] for x in orig['encounters'].values())
    X=np.stack([c[2] for c in cases]); gs=sorted(set(groups))
    def solve(X,y,tr,te):
        # Direct least squares with augmented ridge rows; free intercept.
        mu=X[tr].mean(0); sd=X[tr].std(0); sd[sd==0]=1
        trX=np.c_[np.ones(tr.sum()),(X[tr]-mu)/sd];teX=np.c_[np.ones(te.sum()),(X[te]-mu)/sd]
        penalty=np.c_[np.zeros(X.shape[1]),np.eye(X.shape[1])]
        coef=np.linalg.lstsq(np.r_[trX,penalty],np.r_[y[tr],np.zeros(X.shape[1])],rcond=None)[0]
        return teX@coef
    for arm,k in enumerate([1,0,2]):
        H='H'+str(arm+1); o=orig['results'][H]
        assert [c[0] for c in cases]==[p['rows'] for p in o['predictions']]
        y=np.array([c[3][arm] for c in cases]); assert np.allclose(y,[p['y'] for p in o['predictions']],atol=1e-12)
        fs=np.array([[c[5][k],c[6][k]] for c in cases])
        if arm:fs-=np.array([c[4][k] for c in cases])[:,None]
        pred={s:np.zeros(len(y)) for s in ('base','source','receiver','simple','simple_source','simple_receiver')}
        for g in gs:
            te=groups==g;tr=~te
            pred['base'][te]=solve(X,y,tr,te)
            pred['simple'][te]=0 if arm else y[tr].mean()
            for j,s in enumerate(('source','receiver')):
                pred[s][te]=solve(np.c_[X,fs[:,j]],y,tr,te)
                # Post-score overfitting diagnostic: one feature, no intercept change
                # for differences (zero persistence); training-standardized, ridge=1.
                v=fs[:,j];sd=v[tr].std() or 1
                u=(v-v[tr].mean())/sd
                residual=y[tr]-pred['simple'][te][0]
                coef=(u[tr]@residual)/(u[tr]@u[tr]+1)
                pred['simple_'+s][te]=pred['simple'][te]+coef*u[te]
        for s in ('base','source','receiver','simple'):
            assert np.allclose(pred[s],[p[s] for p in o['predictions']],rtol=1e-8,atol=1e-10)
        def eq(v):return np.mean([np.mean((v[groups==g]-y[groups==g])**2) for g in gs])
        print(H,'all row locators, targets and four forecasts agree; equal encounter MSE:',{s:round(float(eq(v)),9) for s,v in pred.items()})
    print('RECOUNT PASS')
if __name__=='__main__':go(*sys.argv[1:4])

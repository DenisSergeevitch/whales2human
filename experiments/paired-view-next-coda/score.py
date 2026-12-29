"""Frozen paired-view forecasts. Only derived summaries/locators are emitted."""
import csv, hashlib, itertools, json, math, random, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np

def load(a,b):
    raw=Path(a).read_bytes(); pairs=Path(b).read_bytes()
    assert hashlib.sha256(raw).hexdigest()=="17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856"
    assert hashlib.sha1(b"blob "+str(len(pairs)).encode()+b"\0"+pairs).hexdigest()=="e53c56648399f475e24362a5442157bb6596e90f"
    return dict(enumerate(csv.DictReader(raw.decode("utf-8-sig").splitlines()),2)), [r for r in csv.DictReader(pairs.decode().splitlines()) if r['table']=='S19A']
def num(x):
    try:
        z=float(x)
        return z if math.isfinite(z) else None
    except (ValueError,TypeError): return None
def marked(r):
    n=num(r['nClicks'])
    if n is None or n!=int(n) or not 2<=n<=41: return None
    g=[num(r['ICI'+str(i)]) for i in range(1,int(n))]
    if any(x is None or x<=0 for x in g): return None
    return g
def valid(r):
    g=marked(r)
    if g is None or len(g)<3 or min(g)<.015 or sum(g)>10 or num(r['TsTo']) is None: return None
    return g
def feat(g):
    lg=[math.log(x) for x in g]
    return np.array([math.log(statistics.median(g)),math.log(g[-1]/statistics.median(g[:-1])),statistics.pstdev(lg)])
def focal(r): return {'1.0':'true','0.0':'false'}.get(r['Focal'].strip(),r['Focal'].strip().lower())
def key(r): return (r['Tag'],r['REC'],r['Bout'])
def group(tag):
    return {'sw119':'2014-04-29','sw078':'2015-03-19','sw090':'2015-03-31/04-01','sw091':'2015-03-31/04-01','sw133':'2016-05-12'}.get(tag[:-1])
def select(rows,pairs):
    links=defaultdict(set); edges=defaultdict(list)
    for r in pairs:
        i,j=int(r['line']),int(r['other_line'])
        assert rows[i]['Tag']==r['tag'] and rows[j]['Tag']==r['other_tag']
        assert num(rows[i]['nClicks'])==int(r['clicks']) and num(rows[j]['nClicks'])==int(r['other_clicks'])
        links[i].add(j);links[j].add(i);edges[frozenset((i,j))].append(r)
    component={}; chunks=[]; bad=set()
    for i in links:
        if i in component: continue
        st=[i]; c=set()
        while st:
            j=st.pop()
            if j in c: continue
            c.add(j);st.extend(links[j]-c)
        for j in c: component[j]=c
        chunks.append(c)
        es=[e for ij,rr in edges.items() if ij<=c for e in rr]
        if any(e['part']!='0' or e['click_twice'].strip() for e in es): bad|=c
        if sum(focal(rows[j])=='true' for j in c)>1: bad|=c
    buckets=defaultdict(list); starts={i:num(r['TsTo']) for i,r in rows.items()}
    for i,r in rows.items():
        if starts[i] is not None: buckets[key(r)].append(i)
    for k in buckets: buckets[k].sort(key=lambda i:(starts[i],i))
    def overlap(i):
        t=starts[i]; end=t+sum(valid(rows[i]))
        for j in buckets[key(rows[i])]:
            if j==i: continue
            tj=starts[j]; g=marked(rows[j])
            if g is None:
                if t-10<=tj<=end: return True
            elif tj<end and tj+sum(g)>t: return True
        return False
    count=Counter(); per=defaultdict(Counter); candidates=[]; cases=[]
    count['pair_rows']=len(pairs);count['components']=len(chunks)
    for c in chunks:
        count['component_screened']+=1
        if len(c)!=2 or len(edges.get(frozenset(c),[]))!=1:
            count['not_unique_pair']+=1; continue
        i,j=sorted(c); e=edges[frozenset(c)][0]
        if e['part']!='0' or e['click_twice'].strip() or rows[i]['Tag']==rows[j]['Tag']:
            count['part_twice_same_tag']+=1;continue
        if {focal(rows[i]),focal(rows[j])}!={'true','false'}:
            count['focal_conflict_unknown_neither']+=1;continue
        a,b=(i,j) if focal(rows[i])=='true' else (j,i)
        A,B=rows[a],rows[b]
        h=group(B['Tag'])
        if h is None or group(A['Tag'])!=h:
            count['group_unknown']+=1;continue
        per[h]['directed_pairs']+=1
        ag,bg=valid(A),valid(B)
        if ag is None or bg is None: count['cue_invalid']+=1;per[h]['cue_invalid']+=1;continue
        if overlap(b): count['cue_overlap']+=1;per[h]['cue_overlap']+=1;continue
        t=starts[b]; seq=buckets[key(B)]; pos=seq.index(b)
        prev=[i for i in seq[:pos] if focal(rows[i])=='true']
        if not prev: count['no_prior']+=1;per[h]['no_prior']+=1;continue
        p=prev[-1]; pg=valid(rows[p])
        if pg is None or p in bad or overlap(p):
            count['prior_invalid_conflict_overlap']+=1;per[h]['prior_invalid_conflict_overlap']+=1;continue
        dt=t-starts[p]-sum(pg)
        if not 0<=dt<=30: count['prior_gap']+=1;per[h]['prior_gap']+=1;continue
        span=max(sum(ag),sum(bg)); deadline=t+span+.020
        after=[i for i in seq[pos+1:] if focal(rows[i])=='true']
        if after and starts[after[0]]<=deadline:
            count['already_started']+=1;per[h]['already_started']+=1;continue
        candidates.append((deadline,b,a,p,after[0] if after else None,h,dt,span))
    used=set()
    for deadline,b,a,p,z,h,dt,span in sorted(candidates):
        if p in used: count['later_cue_same_prior']+=1;per[h]['later_cue_same_prior']+=1;continue
        used.add(p);count['issued']+=1;per[h]['issued']+=1
        if z is None: count['no_followup_mark']+=1;per[h]['no_followup_mark']+=1;continue
        lag=starts[z]-deadline
        if not 0<lag<=30: count['followup_outside']+=1;per[h]['followup_outside']+=1;continue
        zg=valid(rows[z])
        if zg is None or z in bad or overlap(z):
            count['target_invalid_conflict_overlap']+=1;per[h]['target_invalid_conflict_overlap']+=1;continue
        t=starts[b]; earlier=[i for i in buckets[key(rows[b])] if t-30<=starts[i]<t]
        prior=feat(valid(rows[p])); future=feat(zg); src=feat(valid(rows[a])); rec=feat(valid(rows[b]))
        x=list(prior)+[math.log(len(valid(rows[p]))+1),math.log1p(dt),math.log1p(span),math.log(len(valid(rows[b]))+1),math.log1p(sum(focal(rows[i])=='true' for i in earlier)),math.log1p(sum(focal(rows[i])!='true' for i in earlier))]
        cases.append(dict(group=h,direction=rows[a]['Tag']+'->'+rows[b]['Tag'],rows=[a,b,p,z],t=t,x=x,prior=prior.tolist(),source=src.tolist(),receiver=rec.tolist(),y=[math.log1p(lag),future[0]-prior[0],future[2]-prior[2]]))
        per[h]['scored']+=1;count['scored']+=1
    assert len({c['rows'][3] for c in cases})==len(cases)
    return cases,dict(count),{k:dict(v) for k,v in sorted(per.items())}

def fit(x,y,train,test):
    mu=x[train].mean(axis=0);sd=x[train].std(axis=0);sd[sd==0]=1
    u=(x[train]-mu)/sd; v=(x[test]-mu)/sd
    center=y[train].mean()
    coef=np.linalg.solve(u.T@u+np.eye(x.shape[1]),u.T@(y[train]-center))
    return center+v@coef,coef
def matrix(cases,arm,raw=None):
    k=[1,0,2][arm]
    x=np.array([c['x'] for c in cases]);y=np.array([c['y'][arm] for c in cases])
    if raw is None: raw=np.array([[c[v][k] for v in ['source','receiver']] for c in cases])
    if arm: raw=raw-np.array([c['prior'][k] for c in cases])[:,None]
    return x,y,raw
def evaluate(cases,arm,raw=None,detail=False):
    x,y,f=matrix(cases,arm,raw); groups=np.array([c['group'] for c in cases]); gs=sorted(set(groups))
    if len(gs)<2: return None
    pred={k:np.zeros(len(y)) for k in ['base','source','receiver','simple']}; slopes={}; folds={}
    for g in gs:
        tr=groups!=g;te=~tr;slopes[g]={}
        pred['base'][te],_=fit(x,y,tr,te)
        pred['simple'][te]=0 if arm else y[tr].mean()
        for h,j in [('source',0),('receiver',1)]:
            pred[h][te],coef=fit(np.column_stack([x,f[:,j]]),y,tr,te);slopes[g][h]=float(coef[-1])
        folds[g]={'n':int(te.sum()),**{k:float(np.mean((v[te]-y[te])**2)) for k,v in pred.items()}}
    eq={k:statistics.mean(v[k] for v in folds.values()) for k in pred}
    gains={k:(eq['base']-eq[k])/eq['base'] if eq['base'] else 0 for k in ['source','receiver']}
    out=dict(folds=folds,equal=eq,gains=gains,pooled={k:float(np.mean((v-y)**2)) for k,v in pred.items()},slopes=slopes)
    if detail:
        out['signflip']={}
        for k in gains:
            ds=[v['base']-v[k] for v in folds.values()]; obs=abs(sum(ds))
            out['signflip'][k]=sum(abs(sum(s*d for s,d in zip(signs,ds)))>=obs-1e-14 for signs in itertools.product([-1,1],repeat=len(ds)))/2**len(ds)
        out['worst']={k:[{'rows':cases[i]['rows'],'excess_loss':float((pred[k][i]-y[i])**2-(pred['base'][i]-y[i])**2)} for i in np.argsort((pred[k]-y)**2-(pred['base']-y)**2)[-3:][::-1]] for k in gains}
        out['view_discrepancy']={'median_abs_feature':float(np.median(abs(f[:,0]-f[:,1]))),'max_abs_feature':float(np.max(abs(f[:,0]-f[:,1]))),'median_abs_prediction':float(np.median(abs(pred['source']-pred['receiver']))),'max_abs_prediction':float(np.max(abs(pred['source']-pred['receiver'])))}
        out['predictions']=[dict(rows=c['rows'],group=c['group'],y=float(y[j]),**{k:float(v[j]) for k,v in pred.items()}) for j,c in enumerate(cases)]
    return out
def run(cases):
    groups=Counter(c['group'] for c in cases); strata=defaultdict(list)
    for i,c in enumerate(cases): strata[(c['group'],c['direction'])].append(i)
    for k in strata:strata[k].sort(key=lambda i:(cases[i]['t'],cases[i]['rows'][1]))
    rng=random.Random(2719); rotations=[]
    for j in range(199):
        ix=np.arange(len(cases))
        for k,idx in sorted(strata.items()):
            if len(idx)>1:
                s=rng.randrange(1,len(idx));ix[idx]=idx[s:]+idx[:s]
        rotations.append(ix)
    out={}
    if len(groups)<2:return out
    largest=sorted(groups,key=lambda g:(-groups[g],g))[0]
    for arm in range(3):
        k=[1,0,2][arm]; raw=np.array([[c[v][k] for v in ['source','receiver']] for c in cases])
        r=evaluate(cases,arm,detail=True)
        shuffled=[evaluate(cases,arm,raw[ix])['gains'] for ix in rotations]
        r['rotation_fraction']={k:sum(s[k]>=v-1e-14 for s in shuffled)/199 for k,v in r['gains'].items()}
        r['without_largest']=evaluate([c for c in cases if c['group']!=largest],arm)
        r['support_gate']=len(cases)>=60 and sum(n>=10 for n in groups.values())>=3
        r['gate']=(r['support_gate'] and all(v>=.05 for v in r['gains'].values()) and all(sum(f[k]<f['base'] for f in r['folds'].values())>len(groups)/2 for k in r['gains']) and all(r['equal'][k]<r['equal']['simple'] for k in r['gains']) and all((v<0 if arm==0 else v>0) for ss in r['slopes'].values() for v in ss.values()) and all(v<=.1 for v in r['rotation_fraction'].values()) and r['without_largest'] is not None and all(v>0 for v in r['without_largest']['gains'].values()))
        out['H'+str(arm+1)]=r
    return out
if __name__=='__main__':
    rows,pairs=load(*sys.argv[1:3])
    cases,counts,per=select(rows,pairs)
    out=dict(counts=counts,encounters=per,results=run(cases))
    print(json.dumps(out,indent=2,sort_keys=True))

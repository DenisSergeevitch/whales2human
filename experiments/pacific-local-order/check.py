"""Independent extraction, Counter-based local null, loop-derived forecast fit.
No source script executed. Compare with frozen aggregate results.
"""
import argparse,json,math,csv,hashlib
from pathlib import Path
from collections import Counter,defaultdict
from itertools import groupby
import numpy as np
import score
def read(root):
    root=Path(root)
    for n,h in score.EXPECTED.items(): assert hashlib.sha256((root/n).read_bytes()).hexdigest()==h
    a=list(csv.DictReader((root/'pacific_coda_data.csv').open(encoding='utf-8-sig')))
    t=list(csv.DictReader((root/'times.csv').open()))
    keys=sorted(set(r['coda_type'] for r in a)-{'#N/A'});idx={k:i for i,k in enumerate(keys)}
    bad=set(x['time'][:10] for x in t if x['gaps']=='doubled'); by=defaultdict(list)
    for x in t:
        row=a[int(x['row'])-1];d,h=x['time'].split(' ')
        assert x['coda_number']==row['coda_number']
        if d in bad or d[:4]>='2013' or x['note']=='year differs':continue
        assert d==row['date']
        H,M,S=map(int,h.split(':'));sec=H*3600+M*60+S
        by[d].append((sec,idx.get(row['coda_type'],-1),int(row['nclicks']),tuple(float(row['ICI'+str(i)]) for i in range(1,31))))
    sessions=[]
    for d,rows in sorted(by.items()):
        accepted=[]
        for r in sorted(rows,key=lambda x:x[0]):
            if r[2]>=4 and any(r[0]-k[0]<=2 and r[2]==k[2] and max(abs(x-y) for x,y in zip(r[3],k[3]))<=.001 for k in accepted[-30:]):continue
            accepted.append(r)
        g=[(stamp,[x[1] for x in v]) for stamp,v in groupby(accepted,key=lambda x:x[0])]
        starts=[0]+[i for i in range(1,len(g)) if g[i][0]-g[i-1][0]>300]+[len(g)]
        for l,r in zip(starts,starts[1:]):sessions.append((d,g[l:r]))
    return sessions
def expmatch(x,y,same):
    n=sum(x.values());m=sum(y.values())
    if same:return sum(c*(c-1) for c in x.values())/(n*(n-1))
    return sum(c*y.get(k,0) for k,c in x.items())/(n*m)
def audit_a(s):
    out=defaultdict(list)
    for d,g in s:
        if len(g)<2:continue
        pool=Counter(x for _,l in g for x in l if x>=0)
        blocks={}
        for o in (0,10,20):
            for t,l in g:
                v=(t-g[0][0]+o)//30;blocks.setdefault((o,v),Counter()).update(i for i in l if i>=0)
        for (t,a),(u,b) in zip(g,g[1:]):
            if not 1<=u-t<=10:continue
            aa=[x for x in a if x>=0];bb=[x for x in b if x>=0]
            if not aa or not bb:continue
            p=sum(x==y for x in aa for y in bb)/(len(aa)*len(bb))
            v=[]
            for o in (0,10,20):
                i=(t-g[0][0]+o)//30;j=(u-g[0][0]+o)//30
                v.append(expmatch(blocks[o,i],blocks[o,j],i==j))
            out[d].append((p,expmatch(pool,pool,True),sum(v)/3))
    return {d:(len(v),np.mean(v,axis=0)) for d,v in out.items() if len(v)>=20}
def independent_cases(s):
    by=defaultdict(list)
    for d,g in s:
        for i in range(len(g)-1):
            t,a=g[i];u,b=g[i+1]
            if not(1<=u-t<=10 and len(a)==len(b)==1 and min(a+b)>=0):continue
            h=Counter(k for v,l in g[:i] if t-60<=v<t for k in l if k>=0)
            by[d].append((a[0],b[0],np.array([h.get(j,0) for j in range(100)],dtype=int)))
    z=[(d,*v) for d,l in sorted(by.items()) if len(l)>=20 for v in l]
    return z
def renorm(x):return x/sum(x)
def prediction_check(rows):
    by=Counter(r[0] for r in rows);years=sorted({r[0][:4] for r in rows});out=defaultdict(list);alphas={}
    for y in years:
        train=[r for r in rows if r[0][:4]!=y];test=[r for r in rows if r[0][:4]==y]
        tn=Counter(r[0] for r in train);w=[len(train)/(len(tn)*tn[r[0]]) for r in train]
        cnt=np.ones(100)
        for k,r in zip(w,train):cnt[r[2]]+=k
        p=renorm(cnt);q=[renorm(r[3]+4*p) for r in train]
        # Independent direct probability loop: grid not algebraic log-odds shortcut.
        loss=[]
        for i in range(-10,51):
            m=math.exp(i/10);v=0.
            for k,r,z in zip(w,train,q):
                a,b=r[1:3];v-=k*math.log(z[b]*(m if a==b else 1)/(1+z[a]*(m-1)))
            loss.append(v)
        alpha=(min(range(len(loss)),key=lambda i:loss[i])-10)/10;alphas[y]=alpha
        C=np.zeros((100,100));E=C.copy()
        for k,r,z in zip(w,train,q):
            a,b=r[1:3];v=z.copy();v[a]*=math.exp(alpha);v=renorm(v);C[a,b]+=k;E[a]+=k*v
        D=np.ones((100,100));S=D.copy()
        for a in range(100):
            for b in range(100):
                if a!=b:
                    D[a,b]=min(4,max(.25,(C[a,b]+5)/(E[a,b]+5)))
                    S[a,b]=min(4,max(.25,(C[a,b]+C[b,a]+5)/(E[a,b]+E[b,a]+5)))
        for d,a,b,h in test:
            z=renorm(h+4*p);r=z.copy();r[a]*=math.exp(alpha);r=renorm(r)
            probs=[z,r,renorm(r*S[a]),renorm(r*D[a]),renorm(r*D[:,a])]
            out[d].append([-math.log(v[b]) for v in probs])
    return {d:np.mean(v,axis=0) for d,v in out.items()},alphas
def mutation(s):
    # Mutate a future singleton target to a different known type; the earlier cutoff history cannot change.
    for j,(d,g) in enumerate(s):
        for i in range(len(g)-1):
            t,a=g[i];u,b=g[i+1]
            if not (1<=u-t<=10 and len(a)==len(b)==1 and min(a+b)>=0):continue
            old=score.cases(s)
            # Choose only a date actually supported by the primary floor.
            if d not in set(old[0]):break
            newg=list(g);newg[i+1]=(u,[(b[0]+1)%100]);ss=list(s);ss[j]=(d,newg)
            new=score.cases(ss)
            assert np.array_equal(old[0],new[0])
            first=np.flatnonzero(old[2]!=new[2]);assert len(first)>=1
            q=int(first[0]);assert old[1][q]==new[1][q] and np.array_equal(old[3][q],new[3][q])
            assert np.array_equal(old[3][:q+1],new[3][:q+1]);return True
    raise AssertionError('no mutable supported case')
def main(root,result):
    s=read(root);raw=score.load(root);primary,_=score.sessions(raw)
    assert s==primary
    A=audit_a(s);B=independent_cases(s);d,a,b,h,_=score.cases(primary)
    assert len(B)==len(d) and all(x[0]==d[i] and x[1]==a[i] and x[2]==b[i] and np.array_equal(x[3],h[i]) for i,x in enumerate(B))
    expected=json.loads(Path(result).read_text());av=expected['A']['byday'];bv=expected['B']['byday']
    assert set(A)==set(av) and all(n==av[k]['n'] for k,(n,v) in A.items())
    errA=max(float(np.max(abs(v-[av[k][x] for x in ('observed','session','local30')]))) for k,(n,v) in A.items())
    pred,alpha=prediction_check(B);assert set(pred)==set(bv) and alpha==expected['B']['alpha']
    errB=max(float(np.max(abs(v-[bv[k][x] for x in ('P','R','J','F','V')]))) for k,v in pred.items())
    assert max(errA,errB)<1e-10
    return {'session_lists_equal':True,'sessions':len(s),'A_days':len(A),'A_steps':sum(n for n,v in A.values()),'A_max_daily_error':errA,'B_cases':len(B),'B_days':len(pred),'B_max_daily_log_loss_error':errB,'B_alpha_agreement':True,'target_mutation_test':mutation(s)}
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('input_dir');p.add_argument('result');p.add_argument('--output',required=True);a=p.parse_args()
    Path(a.output).write_text(json.dumps(main(a.input_dir,a.result),sort_keys=True,indent=2)+'\n')

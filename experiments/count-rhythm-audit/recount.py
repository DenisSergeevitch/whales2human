"""Recount of T-1650 from the words of its page, written before its programs were opened.

  python -s -E experiments/count-rhythm-audit/recount.py pacific_coda_data.csv
"""
import csv,sys,math,re,collections as C,datetime as D
import numpy as np
def load(p,copies='full'):
    seen=set();out=[]
    for r in csv.DictReader(open(p,encoding='utf-8-sig')):
        if r['clan_name']=='#N/A':continue
        n=int(r['nclicks']);g=tuple(float(r['ICI%d'%i]) for i in range(1,31))
        k={'full':tuple(v for a,v in r.items() if a!='coda_number'),'date+gaps':(r['clan_name'],r['date'],g),'gaps':g,'none':len(out)}[copies]
        if k in seen:continue
        seen.add(k)
        try:d=D.date.fromisoformat(r['date']).toordinal()
        except ValueError:d=None
        out.append(dict(clan=r['clan_name'],loc=r['loc'],date=r['date'],d=d,n=n,g=np.array(g[:n-1]),grp=r['grpvar'],num=r['coda_number'],type=r['coda_type'],dur=float(r['duration'])))
    return out
def encounters(R,gap=2):
    by=C.defaultdict(set)
    for r in R:
        if r['d']:by[r['clan']].add(r['d'])
    m={}
    for c,ds in by.items():
        prev=None
        for d in sorted(ds):
            if prev is None or d-prev>gap:e=(c,d)
            m[c,d]=e;prev=d
    for r in R:r['e']=m[r['clan'],r['d']] if r['d'] else (r['clan'],r['date'])
def last(g):return math.log(g[-1]/np.mean(g[:-1]))
def means(R,f=last,a=5,b=6,lo=10):
    v=C.defaultdict(lambda:C.defaultdict(list));loc=C.defaultdict(C.Counter)
    for r in R:
        if r['n'] in (a,b) and min(r['g'])>0:v[r['e']][r['n']].append(f(r['g']))
        loc[r['e']][r['loc']]+=1
    E=sorted(e for e in v if len(v[e][a])>=lo and len(v[e][b])>=lo)
    return E,np.array([np.mean(v[e][a]) for e in E]),np.array([np.mean(v[e][b]) for e in E]),[loc[e].most_common(1)[0][0] for e in E],sum(len(v[e][a]) for e in E),sum(len(v[e][b]) for e in E)
def centre(x,lab):
    x=x.astype(float).copy()
    for l in sorted(set(lab)):
        i=[j for j,q in enumerate(lab) if q==l];x[i]-=x[i].mean()
    return x
def r_(x,y):return float(np.corrcoef(x,y)[0,1])
def perm(x,y,lab,n=10000,seed=1):
    """one-sided p; labels with a single member are dropped"""
    cn=C.Counter(lab);k=[i for i,l in enumerate(lab) if cn[l]>1];lab=[lab[i] for i in k];x=centre(x[k],lab);y=centre(y[k],lab)
    ob=r_(x,y);rng=np.random.default_rng(seed);S=np.zeros(n);u=sorted(set(lab));la=np.array([u.index(l) for l in lab]) # ints: an array of tuples would be 2-D and mix groups
    for l in range(len(u)):
        i=np.where(la==l)[0];o=rng.random((n,len(i))).argsort(1);S+=(x[i][None,:]*y[i][o]).sum(1)
    S/=math.sqrt((x**2).sum()*(y**2).sum())
    return ob,len(k),float((1+(S>=ob-1e-12).sum())/(n+1)),float((1+(abs(S)>=abs(ob)-1e-12).sum())/(n+1))
if __name__=='__main__':
    p=sys.argv[1]
    for cp in('none','full','date+gaps','gaps'):
        R=load(p,cp);encounters(R);E,x,y,loc,n5,n6=means(R);cl=[e[0] for e in E]
        o=perm(x,y,cl);q=perm(x,y,list(zip(cl,loc)))
        print(f"copies={cp:9} rows {len(R)} enc {len(E)} clans {len(set(cl))} fives {n5} sixes {n6} | clan r {o[0]:+.3f} n {o[1]} p1 {o[2]:.4f} p2 {o[3]:.4f} | clan+place r {q[0]:+.3f} n {q[1]} p1 {q[2]:.4f} p2 {q[3]:.4f}")
    R=load(p,'date+gaps');encounters(R);E,x,y,loc,*_=means(R);cl=[e[0] for e in E];cx,cy=centre(x,cl),centre(y,cl)
    for c in sorted(set(cl)):
        i=[j for j,k in enumerate(cl) if k==c];print(c,len(i),round(r_(cx[i],cy[i]),3) if len(i)>2 else '')
    loo=[perm(np.delete(x,i),np.delete(y,i),cl[:i]+cl[i+1:],2000)[0] for i in range(len(E))];print('leave one encounter out: lowest',round(min(loo),3))

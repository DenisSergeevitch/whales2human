"""AFTER THE FIRST SCORE. Two readings that open pages already have for the published tables, on both sets of positions: every day alike (#2713) and the three heaviest days left out (#2710)."""
import sys,numpy as np,score,widen,final,published
A,B,C=score.HOW
def days(o,key='less'):
    g=np.isfinite(o['met']); d=o['day'][g]; x=(o['x']-o['met'])[g] if key=='less' else o['x'][g]; u,k=np.unique(d,return_inverse=True); return {a:(b,n) for a,b,n in zip(u,np.bincount(k,x)/np.bincount(k),np.bincount(k))}
def row(t,v):
    v=np.array(v); rng=np.random.default_rng(0); b=v[rng.integers(len(v),size=(40000,len(v)))].mean(1); print(f'{t:78s} {v.mean():+.3f} ({np.percentile(b,2.5):+.3f}, {np.percentile(b,97.5):+.3f}) | {len(v)} days, {(v>0).sum()} above 0')
def main(stem='tables/base'):
    D=final.load(stem); T,Z=published.load(); k=[i for i,d in enumerate(T) if d['station']=='ble']; T,Z=[T[i] for i in k],[Z[i] for i in k]; U=[{**d,'day':d['date']} for d in D]
    print('Depth beyond strangers at the same ranges, every day alike'); mine=score.shared(U); pub=score.shared(T,mins=Z)
    for key in ('real','less'):
        m,p=days(mine,key),days(pub,key); row(f'  {key}: published tables, Blake Escarpment, dates',[v for v,n in p.values()]); row(f'  {key}: ours, dates',[v for v,n in m.values()]); both=sorted(set(m)&set(p)); row(f'  {key}: published, the dates both have',[p[d][0] for d in both]); row(f'  {key}: ours, the dates both have',[m[d][0] for d in both]); row(f'  {key}: ours less published, those dates',[m[d][0]-p[d][0] for d in both])
        row(f'  {key}: ours, the dates only we have',[v for d,(v,n) in m.items() if d not in p]) if len(set(m)-set(p))>1 else None
        for q in (5,10): row(f'  {key}: published, {q} pair-minutes or more',[v for v,n in p.values() if n>=q]); row(f'  {key}: ours, {q} pair-minutes or more',[v for v,n in m.values() if n>=q])
    print('  day by day, less: '+' '.join(f'{d[3:]}:{p[d][0]:+.2f}({p[d][1]})/{m[d][0]:+.2f}({m[d][1]})' for d in sorted(set(m)&set(p))))
    print('\nThe rank without the three heaviest days')
    for t,E in (('published, ',T),('ours, ',D)):
        R=score.rows(E)
        for h in (A,C):
            o=score.rank(E,h,R); u,k=np.unique(o['day'],return_inverse=True); top=u[np.argsort(-np.bincount(k,o['w']))[:3]]; m=np.array([E[r[0]]['day'] not in top for r in R]); x=score.rank(E,h,R,mask=m)
            for key in ('real','less'): final.say(f'{t}{h}: {key}, without {", ".join(a[3:] for a in top)}',x[key],x['day'],x['w'])
if __name__=='__main__': main(*sys.argv[1:])

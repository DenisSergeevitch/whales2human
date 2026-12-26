"""after the first score: same pair-minutes, my places or theirs. usage: swap.py stem"""
import sys; import numpy as np,score,match,published,widen,final
f=lambda o,day,w:'%+.3f (%+.3f, %+.3f; widened %+.3f, %+.3f)'%(o['value'],o['lo'],o['hi'],*widen.wide(o,day,w)[:2])
def diff(day,a,wa,b,wb,B=4000):
    """two weighted means on the same rows: a less b, nights drawn together"""
    u,k=np.unique(day,return_inverse=True); q=np.random.default_rng(0).integers(len(u),size=(B,len(u))); c=lambda v:np.bincount(k,v)[q].sum(1); v=c(wa*a)/c(wa)-c(wb*b)/c(wb); lo,hi=np.percentile(v,[2.5,97.5]); o=dict(value=(wa*a).sum()/wa.sum()-(wb*b).sum()/wb.sum(),lo=lo,hi=hi); return f(o,day,(wa/wa.sum()+wb/wb.sum()))
def main(stem):
    D,P,A,B=match.both(stem); n,s,a,_=match.turn(A,B); L=match.link(A,B,s,a); RM,RP=score.rows(D),score.rows(P); mine={(D[r[0]]['name'],r[1],r[2],r[3]):r for r in RM}; to={}; both=lambda x,y:(x,y) if x>y else (y,x)
    mine.update({(k[0],k[2],k[1],k[3]):(v[0],v[2],v[1],v[3],v[5],v[4]) for k,v in list(mine.items())})
    for d,p,M in zip(A,B,L):
        for i,j in M.items(): to[p['name'],j]=(d['name'],i)
    com=[]
    for r in RP:
        q=(P[r[0]]['name'],r[1]),(P[r[0]]['name'],r[2])
        if q[0] in to and q[1] in to:
            (na,i),(_,j)=to[q[0]],to[q[1]]
            if (na,i,j,r[3]) in mine: com.append((r,mine[na,i,j,r[3]]))
    print(f'pair-minutes: mine {len(RM)}, theirs {len(RP)}, the same {len(com)}')
    for h in (score.HOW[0],score.HOW[2]):
        up,um=score.courses(P,[c[0] for c in com],h),score.courses(D,[c[1] for c in com],h); g=np.isfinite(up[:,0])&np.isfinite(um[:,0]); cp,cm=(u[g]@np.array([1,1j]) for u in (up,um)); zp,zm=(np.array([c[k][4]-c[k][5] for c in com])[g] for k in (0,1)); day=np.array([P[c[0][0]]['day'] for c in com])[g]; wp,wm=np.abs(cp)**2,np.abs(cm)**2; sp,sm=(score.c2(z*np.conj(c)/np.abs(c)) for z,c in ((zp,cp),(zm,cm))); th,me=score.boot(day,wp*sp,wp),score.boot(day,wm*sm,wm)
        print(f'{h}: {g.sum()} pair-minutes both have, {len(set(day))} nights\n   theirs {f(th,day,wp)}\n   mine   {f(me,day,wm)}\n   mine less theirs {diff(day,sm,wm,sp,wp)}; r of the single scores {np.corrcoef(sp,sm)[0,1]:.3f}')
        ang=np.degrees(np.abs(np.angle(np.exp(1j*(np.angle(cm)-s*np.angle(cp)-a))))); print(f'   course: median difference {np.median(ang):.0f} deg, weighted {np.sum(ang*wp)/wp.sum():.0f}; only one part swapped: my places on their course {score.boot(day,wp*score.c2(zm*np.exp(-1j*(s*np.angle(cp)+a))),wp)["value"]:+.3f}, their places on my course {score.boot(day,wm*score.c2((zp if s==1 else np.conj(zp))*np.exp(1j*(a-np.angle(cm)))),wm)["value"]:+.3f}')
    MD,MP=score.minutes(D),[p['mins'] for p in P]; st=lambda M:(lambda x:(x.mean(),x.std()))(np.concatenate([w[np.isfinite(w)] for m in M for w in m])); (ma,sa),(mb,sb)=st(MD),st(MP); di={d['name']:k for k,d in enumerate(D)}; X=[]; seen=0
    for n,(p,m) in enumerate(zip(P,MP)):
        for i,j in np.argwhere(np.triu(p['apart'],1)):
            x,y=(m[i]-mb)/sb,(m[j]-mb)/sb; seen+=int(np.isfinite(x*y).sum())
            if (p['name'],i) in to and (p['name'],j) in to:
                (na,a_),(_,b_)=to[p['name'],i],to[p['name'],j]; q=di[na]
                if not D[q]['apart'][a_,b_]: continue
                u,v=(MD[q][a_]-ma)/sa,(MD[q][b_]-ma)/sa; k=min(len(x),len(u)); g=np.isfinite(x[:k]*y[:k]*u[:k]*v[:k]); X+=[(p['day'],a1,b1) for a1,b1 in zip((u[:k]*v[:k])[g],(x[:k]*y[:k])[g])]
    day=np.array([x[0] for x in X]); m,t=np.array([x[1:] for x in X],float).T; one=np.ones(len(X)); print(f'shared depth, same minute, theirs {seen} pair-minutes: {len(X)} both have, {len(set(day))} nights\n   theirs {f(score.boot(day,t,one),day,one)}\n   mine   {f(score.boot(day,m,one),day,one)}\n   mine less theirs {diff(day,m,one,t,one)}; r of the single products {np.corrcoef(m,t)[0,1]:.3f}')
if __name__=='__main__': main(sys.argv[1])

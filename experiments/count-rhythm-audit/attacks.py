"""Attacks on T-1650, all thought of after its score: recording, duplicates, wrong counts, place null, few encounters.

  python -s -E experiments/count-rhythm-audit/attacks.py pacific_coda_data.csv
"""
import itertools
from common import *
from common import O

opening()
print('\n(a) RECORDING')
byn=C.defaultdict(lambda:C.defaultdict(list))
for r in R:byn[r['e']][r['n']].append(last(r['g']))
for lo in(5,10):
  for q in((4,),(7,),(4,7),(3,),(8,)):
    k=[i for i,e in enumerate(E) if all(len(byn[e][c])>=lo for c in q)];l=[cl[i] for i in k];k=[k[j] for j in size_ok(l,3)];l=[cl[i] for i in k]
    if len(k)<12:continue
    Z=[np.array([np.mean(byn[E[i]][c]) for i in k]) for c in q]
    raw=P(x[k],y[k],l);pr=P(resid(x[k],Z,l),resid(y[k],Z,l),l)
    d=P(x[k]-Z[0],y[k]-Z[0],l)
    print(f"min {lo}, given {q}: n {raw[1]}; raw {raw[0]:+.3f} p {raw[2]:.4f}; partial {pr[0]:+.3f} p {pr[2]:.4f}; "+(f"minus it {d[0]:+.3f} p {d[2]:.4f} (shared subtrahend adds a false link); " if len(q)==1 else '')+' '.join(f"{c}~5 {r_(centre(z,l),centre(x[k],l)):+.2f} {c}~6 {r_(centre(z,l),centre(y[k],l)):+.2f}" for c,z in zip(q,Z)))
# same place and year, other clan: a recording habit must show there
cx,cy=centre(x,cl),centre(y,cl)
pr=[(i,j) for i in range(len(E)) for j in range(len(E)) if cl[i]!=cl[j] and ven[i]==ven[j]]
def cross(cx,cy):return np.mean([cx[i]*cy[j] for i,j in pr])/math.sqrt(np.mean(cx**2)*np.mean(cy**2))
rng=np.random.default_rng(2);ob=cross(cx,cy);nul=[]
for _ in range(10000):
    o=np.arange(len(E))
    for c in sorted(set(cl)):
        i=np.array([j for j,q in enumerate(cl) if q==c]);o[i]=rng.permutation(i)
    nul.append(cross(cx[o],cy[o]))
print(f"other clan, same place and year: {len(pr)} ordered pairs from {len({i for p in pr for i in p})} encounters in {len({ven[i] for i,_ in pr})} place-years, standardised product {ob:+.3f}, p1 {(1+sum(v>=ob for v in nul))/10001:.4f}")
for v in sorted({ven[i] for i,_ in pr}):print('   ',v,[(cl[i],round(cx[i],2),round(cy[i],2)) for i in range(len(E)) if ven[i]==v])
# fives and sixes from different dates of the same encounter
dd=C.defaultdict(lambda:C.defaultdict(lambda:C.defaultdict(list)))
for r in R:
    if r['n'] in(5,6):dd[r['e']][r['d']][r['n']].append(last(r['g']))
def split(lo,reps,seed):
    """each encounter cut by date at random; link across the cut and inside it, same encounters, same sizes"""
    g=np.random.default_rng(seed);A=C.defaultdict(list)
    for e in E:
        ds=sorted(dd[e])
        if len(ds)<2:continue
        for _ in range(reps):
            h=set(g.permutation(ds)[:g.integers(1,len(ds))]);v={(s,n):[z for q in ds if (q in h)==s for z in dd[e][q][n]] for s in(True,False) for n in(5,6)}
            if all(len(z)>=lo for z in v.values()):A[e].append({q:np.mean(z) for q,z in v.items()})
    e=[q for q in E if q in A];l=[q[0] for q in e];k=size_ok(l,2);e=[e[i] for i in k];l=[l[i] for i in k]
    f=lambda n,w:np.array([np.mean([z[w,n] for z in A[q]]) for q in e])
    ac=[];wi=[]
    for t in range(500):
        z=[A[q][g.integers(len(A[q]))] for q in e];a5,b5,a6,b6=[np.array([w[s,n] for w in z]) for n in(5,6) for s in(True,False)]
        ac+=[r_(centre(a5,l),centre(b6,l)),r_(centre(b5,l),centre(a6,l))];wi+=[r_(centre(a5,l),centre(a6,l)),r_(centre(b5,l),centre(b6,l))]
    ps=[]
    for t in range(40):
        z=[A[q][g.integers(len(A[q]))] for q in e];ps.append(P(np.array([w[True,5] for w in z]),np.array([w[False,6] for w in z]),l,m=2,n=2000)[2])
    k=[E.index(q) for q in e];r=P(x[k],y[k],l,m=2)
    print(f"by date, {lo}+ of each count on both sides: {len(e)} encounters; all codas {r[0]:+.3f} p {r[2]:.4f}; same side of the cut {np.mean(wi):+.3f}, other side {np.mean(ac):+.3f}, median p across {np.median(ps):.3f}")
for lo in(3,5):split(lo,200,1)
# gap resolution
res=C.defaultdict(C.Counter)
for r in R:
    for v in r['g']:res[r['date'][:4]][1 if abs(v*100-round(v*100))<1e-6 else 0]+=1
print('share of gaps that are whole 10 ms by year:',{k:round(v[1]/sum(v.values()),2) for k,v in sorted(res.items())})
coarse=[i for i in range(len(E)) if res[str(yr[i])][1]/sum(res[str(yr[i])].values())>.3];k=[i for i in range(len(E)) if i not in coarse]
show('without years of coarse gaps',x[k],y[k],[cl[i] for i in k])

print('\n(b) DUPLICATES')
same=C.defaultdict(set)
for r in R:same[tuple(r['g'])].add(r['e'])
b=[g for g,v in same.items() if len(v)>1];print('exact gap rows in more than one encounter:',len(b),C.Counter(len(g)+1 for g in b))
def near(A,B,t):
    n=0
    for i in range(0,len(A),500):n+=int((np.abs(A[i:i+500,None]-B[None]).max(2)<=t).any(1).sum())
    return n
for t in(0,.001,.002):
    o=[0,0]
    for q,n in enumerate((5,6)):
        A=[(e,g) for e in E for g in G[e][n]];M=np.array([g for _,g in A]);ee=np.array([E.index(e) for e,_ in A]);c2=np.array([hash(e[0]) for e,_ in A])
        for i in range(0,len(M),400):
            h=np.abs(M[i:i+400,None]-M[None]).max(2)<=t+1e-9;h&=ee[i:i+400,None]!=ee[None];o[q]+=int(h.any(1).sum())
    print(f'codas with a twin within {t*1000:.0f} ms in every gap in another encounter: fives {o[0]}, sixes {o[1]}')
# one coda in both counts: a five equal to a six less one click, same encounter against other encounters of the clan
def less(g):
    out=[g[1:],g[:-1]]+[np.r_[g[:j],g[j]+g[j+1],g[j+2:]] for j in range(4)];return np.array(out)
def hits(sx,fv,t):
    F=np.array(fv);return np.array([(np.abs(less(g)[:,None]-F[None]).max(2)<=t).any() for g in sx])
for t in(.001,.003):
    own_=tot=0;oth=[]
    for e in E:
        own_+=hits(G[e][6],G[e][5],t).sum();tot+=len(G[e][6])
        for e2 in E:
            if e2[0]==e[0] and e2!=e:oth.append((hits(G[e][6],G[e2][5],t).mean(),len(G[e2][5])))
    print(f'sixes that are a five of the same encounter plus one click, within {t*1000:.0f} ms: {own_} of {tot}; fives of another encounter of the clan: mean share {np.mean([a for a,_ in oth]):.4f} against {own_/tot:.4f}')
drop={}
for e in E:drop[e]=hits(G[e][6],G[e][5],.003)
yy=[np.mean([last(g) for g,d in zip(G[e][6],drop[e]) if not d]) if (~drop[e]).sum()>=5 else np.nan for e in E];k=[i for i in range(len(E)) if yy[i]==yy[i]]
show('without those sixes (3 ms)',x[k],np.array(yy)[k],[cl[i] for i in k])

print('\n(c) WRONG COUNTS')
m=[(len(G[e][5])/len(G[e][6]),e) for e in E];print('encounters where 5% of the fives is over a fifth of the sixes:',[(e[0],yr[E.index(e)],len(G[e][5]),len(G[e][6])) for q,e in m if q*.05>.2])
def clean(g,lo,hi):q=np.median(g[:-1]);return g[:-1].min()>=lo*q and g[:-1].max()<=hi*q
for lo,hi in((.7,1.5),(.8,1.25)):
    X=[[last(g) for g in G[e][5] if clean(g,lo,hi)] for e in E];Y=[[last(g) for g in G[e][6] if clean(g,lo,hi)] for e in E]
    k=[i for i in range(len(E)) if min(len(X[i]),len(Y[i]))>=10];print(f'kept {sum(map(len,X))} fives {sum(map(len,Y))} sixes;',end=' ')
    show(f'only codas whose earlier gaps lie within {lo}-{hi} of their median',[np.mean(X[i]) for i in k],[np.mean(Y[i]) for i in k],[cl[i] for i in k])

print('\n(d) PLACE NULL')
for m in(2,3,4,5):
    v=[P(x,y,place,seed=s,m=m) for s in range(100)];q=[a[2] for a in v];print(f'groups of at least {m}: n {v[0][1]}, link {v[0][0]:+.3f}, p2 over 100 seeds of 10,000: {min(q):.4f} to {max(q):.4f}, mean {np.mean(q):.4f}, at or under .05 in {sum(a<=.05 for a in q)}; p1 mean {np.mean([a[3] for a in v]):.4f}')
k=size_ok(place,3);l=[place[i] for i in k];a,b=centre(x[k],l),centre(y[k],l);g=np.random.default_rng(99);S=np.zeros(2000000)
for q in sorted(set(l)):
    i=np.array([j for j,w in enumerate(l) if w==q])
    if len(i)<=7:
        T=np.array([a[i]@b[list(o)] for o in itertools.permutations(i)]);S+=T[g.integers(len(T),size=len(S))]
    else:
        for s in range(0,len(S),200000):S[s:s+200000]+=(a[i]*b[i][g.random((200000,len(i))).argsort(1)]).sum(1)
ob2=a@b;print(f'groups of 3+, 2,000,000 draws, small groups drawn from a full list of orders: p2 {np.mean(abs(S)>=abs(ob2)-1e-12):.4f}, p1 {np.mean(S>=ob2-1e-12):.4f}; group sizes {sorted(C.Counter(l).items())}')
E2,x2,y2,loc2=base(R,2);pl2=[(e[0],l) for e,l in zip(E2,loc2)];show('groups of at least 2, the two PALI encounters let in',x2,y2,pl2,m=2)
c=C.Counter(place);k=size_ok(place,2);l=[place[i] for i in k];a,b=centre(x[k],l),centre(y[k],l);t=(a*b).sum()
print('share of the cross-product by group:',sorted([(round(sum(a[j]*b[j] for j in range(len(l)) if l[j]==g)/t,3),g,c[g]) for g in sorted(set(l))],reverse=True)[:8])
rk=lambda v,lab:np.array([sum(v[j]<v[i] for j in range(len(v)) if lab[j]==lab[i])+.5*sum(v[j]==v[i] for j in range(len(v)) if lab[j]==lab[i]) for i in range(len(v))])
show('ranks inside clan and place, 3+',rk(x,place),rk(y,place),place);show('ranks inside clan and place, 2+',rk(x,place),rk(y,place),place,m=2)
# one clan, place and year = one unit
u=sorted(set(season));X=np.array([np.mean([x[i] for i in range(len(E)) if season[i]==s]) for s in u]);Y=np.array([np.mean([y[i] for i in range(len(E)) if season[i]==s]) for s in u])
show('clan-place-year as the unit, inside clan',X,Y,[s[0] for s in u]);show('same, inside clan and place, 2+',X,Y,[s[:2] for s in u],m=2)
show('encounters inside clan, place and year, 2+',x,y,season,m=2)

print('\n(e) FEW ENCOUNTERS')
for name,key in(('year',yr),('place-year (stand-in for a vessel season)',ven),('place',loc)):
    v=[]
    for q in sorted(set(key)):
        k=[i for i in range(len(E)) if key[i]!=q];v.append((*P(x[k],y[k],[cl[i] for i in k])[:3],q,len(E)-len(k)))
    print(f'without one {name}: {len(v)} left out in turn, lowest link {min(v)[0]:+.3f} (without {min(v)[3]}, {min(v)[4]} enc), highest p {max(a[2] for a in v):.4f}; three lowest',[(a[3],round(a[0],3),round(a[2],4)) for a in sorted(v)[:3]])
    w=[]
    for q in sorted(set(key)):
        k=[i for i in range(len(E)) if key[i]!=q];r=P(x[k],y[k],[place[i] for i in k]);w.append((r[2],r[0],q))
    print('   inside clan and place: p over .05 in',sum(a[0]>.05 for a in w),'of',len(w),'; worst',max(w))
    gs=sorted(set(key));bb=[];g=np.random.default_rng(3)
    for _ in range(4000):
        k=np.array([i for q in g.integers(len(gs),size=len(gs)) for i in range(len(E)) if key[i]==gs[q]]);bb.append(r_(centre(x[k],[cl[i] for i in k]),centre(y[k],[cl[i] for i in k])))
    print('   95% when whole ones are redrawn',np.round(np.nanquantile(bb,(.025,.975)),2))
sh=cx*cy/(cx*cy).sum();o=np.argsort(-sh);print('share of the cross-product:',[(cl[i],loc[i],yr[i],round(sh[i],3)) for i in o[:8]],'top 5',round(sh[o[:5]].sum(),2),'top 10',round(sh[o[:10]].sum(),2))
left=list(range(len(E)))
for n in range(1,13):
    z=[(P(x[k],y[k],[cl[i] for i in k],n=1)[0],j) for j in left for k in [[i for i in left if i!=j]]];left.remove(min(z)[1]);q=P(x[left],y[left],[cl[i] for i in left])
    if n in(2,3,5,8,12):print(f'worst-case removal of {n}: link {q[0]:+.3f}, p {q[2]:.4f}')

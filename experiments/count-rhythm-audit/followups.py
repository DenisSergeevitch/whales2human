"""Follow-ups to attacks.py.

  python -s -E experiments/count-rhythm-audit/followups.py pacific_coda_data.csv
"""
from common import *
from common import O

opening()
clA=np.array(cl)
def rerun(name,f5,f6,lo=10):
    X=[[last(g) for g in G[e][5] if f5(g)] for e in E];Y=[[last(g) for g in G[e][6] if f6(g)] for e in E]
    k=[i for i in range(len(E)) if min(len(X[i]),len(Y[i]))>=lo];k=[k[j] for j in size_ok([cl[i] for i in k],3)];l=[cl[i] for i in k]
    a=P(np.array([np.mean(X[i]) for i in k]),np.array([np.mean(Y[i]) for i in k]),l);b=P(x[k],y[k],l)
    m5=P(np.array([np.mean(X[i]) for i in k]),y[k],l);m6=P(x[k],np.array([np.mean(Y[i]) for i in k]),l)
    print(f"{name}: kept {sum(map(len,X))}/{sum(len(G[e][5]) for e in E)} fives, {sum(map(len,Y))}/{sum(len(G[e][6]) for e in E)} sixes, {a[1]} enc {dict(C.Counter(l))}\n     kept codas {a[0]:+.3f} p {a[2]:.4f} | ALL codas in the same encounters {b[0]:+.3f} p {b[2]:.4f} | only fives filtered {m5[0]:+.3f} p {m5[2]:.4f} | only sixes filtered {m6[0]:+.3f} p {m6[2]:.4f}")
yes=lambda g:True
def even(lo,hi):return lambda g:g[:-1].min()>=lo*np.median(g[:-1]) and g[:-1].max()<=hi*np.median(g[:-1])
print('1. IRREGULAR EARLIER GAPS')
for lo,hi in((.5,2),(.6,1.7),(.7,1.5),(.75,1.35),(.8,1.25)):
    for q in(10,5):rerun(f'earlier gaps within {lo}-{hi} of median, {q}+ codas',even(lo,hi),even(lo,hi),q)
# signatures of one miscount only
def doubled(g):  # an earlier gap close to twice the median of the other earlier ones: a missed click
    a=g[:-1];return any(1.7<=a[j]/np.median(np.delete(a,j))<=2.3 for j in range(len(a)))
def split_(g):   # two neighbouring gaps whose sum looks like the others: an extra click
    return any(.8<=(g[j]+g[j+1])/np.median(np.delete(g,[j,j+1]))<=1.25 for j in range(len(g)-1))
rerun('without fives with a doubled earlier gap',lambda g:not doubled(g),yes)
rerun('without sixes with a split gap',yes,lambda g:not split_(g))
rerun('without either',lambda g:not doubled(g),lambda g:not split_(g))
def kind(g):
    q=g/np.median(np.sort(g)[:2]);return ''.join('L' if v>1.5 else 's' for v in q)
for n in(5,6):
    for c in sorted(set(cl)):
        t=C.Counter();u=C.Counter()
        for e in E:
            if e[0]==c:
                for g in G[e][n]:(t if even(.8,1.25)(g) else u)[kind(g)]+=1
        print(f'  {c} {n} kept',t.most_common(4),'dropped',u.most_common(5))

print('\n2. OTHER CLAN, SAME PLACE AND YEAR')
cx,cy=centre(x,cl),centre(y,cl);rng=np.random.default_rng(4)
def cross(keep,n=10000):
    pr=np.array([(i,j) for i in keep for j in keep if cl[i]!=cl[j] and ven[i]==ven[j]]);s=math.sqrt(np.mean(cx**2)*np.mean(cy**2));f=lambda o:np.mean(cx[o[pr[:,0]]]*cy[o[pr[:,1]]])/s
    o0=np.arange(len(E));ob=f(o0);h=0
    for _ in range(n):
        o=o0.copy()
        for c in sorted(set(cl)):i=np.where(clA==c)[0];o[i]=rng.permutation(i)
        h+=f(o)>=ob
    return len(pr),ob,(h+1)/(n+1)
al=range(len(E));print('all: pairs %d, %+.3f, p1 %.4f'%cross(al))
for v in sorted({v for v in ven if len({cl[i] for i in al if ven[i]==v})>1}):print('without',v,'pairs %d, %+.3f, p1 %.4f'%cross([i for i in al if ven[i]!=v],2000))
def both(drop,name):
    k=[i for i in al if i not in drop];a=P(x[k],y[k],[cl[i] for i in k]);b=P(x[k],y[k],[place[i] for i in k]);print(f'{name}: main n {a[1]} {a[0]:+.3f} p {a[2]:.4f}; place n {b[1]} {b[0]:+.3f} p {b[2]:.4f}')
two=[i for i in al if yr[i]==2014 and cx[i]<-.5];print('evenly spaced encounters of 2014:',[(cl[i],loc[i]) for i in two]);both(two,'without these two');both([two[0]],'without FP one');both([i for i in al if ven[i]==('JPN_Ku',2007)],'without RI Japan 2007');both(two+[i for i in al if ven[i]==('JPN_Ku',2007)],'without all five')

print('\n3. SAME DAY\'S FOURS OR SEVENS: date values, straight line inside clans taken off, then encounter means')
D=C.defaultdict(lambda:C.defaultdict(list))
for r in R:D[r['e'],r['d']][r['n']].append(last(r['g']))
for q in(4,7):
  for lo in(3,5):
    ds=[k for k in D if all(len(D[k][n])>=lo for n in(5,6,q))];l=[k[0][0] for k in ds];k=size_ok(l,4);ds=[ds[i] for i in k];l=[l[i] for i in k]
    v={n:np.array([np.mean(D[k][n]) for k in ds]) for n in(5,6,q)};rx,ry=resid(v[5],[v[q]],l),resid(v[6],[v[q]],l)
    es=sorted({k[0] for k in ds});m=lambda z:np.array([np.mean([z[i] for i in range(len(ds)) if ds[i][0]==e]) for e in es]);L=[e[0] for e in es]
    a=P(m(v[5]),m(v[6]),L);b=P(m(rx),m(ry),L);print(f'given same-day {q}s, {lo}+ of each: {len(ds)} dates, {a[1]} encounters; raw {a[0]:+.3f} p {a[2]:.4f}; relative {b[0]:+.3f} p {b[2]:.4f}')
# a stretch of all gaps of a date changes nothing
g=np.random.default_rng(1);st={k:g.uniform(.5,2) for k in D};bx=np.array([np.mean([last(r['g']*st[r['e'],r['d']]) for r in R if r['e']==e and r['n']==5]) for e in E]);print('largest change of an encounter mean when each date is stretched 0.5 to 2 times:',abs(bx-x).max())
# a mark error at the end: the last gap alone multiplied or lengthened by an encounter's habit
for sd in(.1,.2,.3):
    o=[]
    for _ in range(1000):
        i=np.arange(len(E))
        for c in sorted(set(cl)):j=np.where(clA==c)[0];i[j]=g.permutation(j)
        h=g.normal(0,sd,len(E));o.append(r_(centre(x+h,cl),centre(y[i]+h,cl)))
    print(f'no link, but every last gap of an encounter wrong by a common factor of about {np.exp(sd)-1:.0%}: mean link {np.mean(o):+.2f}, 97.5th {np.quantile(o,.975):+.2f}, at +.616 or more {np.mean(np.array(o)>=.6155):.3f}')

print('\n4. DUPLICATES ACROSS ENCOUNTERS')
same=C.defaultdict(set)
for r in R:same[tuple(r['g'])].add((r['e'],r['date']))
for k,v in same.items():
    if len(k)==4 and len({e for e,_ in v})>1:print('five in two encounters',k,v)
near=[]
for a in range(len(E)):
    for b in range(a):
        A=np.array(G[E[a]][5]);B=np.array(G[E[b]][5]);n=int((np.abs(A[:,None]-B[None]).max(2)<=.001+1e-9).any(1).sum());near.append((n/min(len(A),len(B)),n,E[a][0],yr[a],E[b][0],yr[b]))
print('pairs of encounters sharing most fives within 1 ms (share of the smaller, count):',sorted(near,reverse=True)[:5])

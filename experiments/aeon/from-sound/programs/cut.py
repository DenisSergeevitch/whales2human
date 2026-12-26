"""what lowers the first run's score? the table's whales and minutes with my directions; pairs with tracks the table lacks; every recorder and season apart; one track for one whale; the page's own same-day exchange.
After the critic; exploratory. Reads mine.csv, strict3.csv, the match files, sample.csv, pairs-table.csv and the project's inner-tracks.csv.gz"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,course
from scipy.optimize import linear_sum_assignment as lsa
T=pd.read_csv('../../repo/experiments/aeon/inner-tracks.csv.gz'); T=T[T.tilt==0]; F=pd.read_csv('sample.csv'); dep=F.set_index('recording').deployment; allw=T.groupby(['recording','whale']).ngroups,T.recording.nunique()
print('table: %d whales in %d recordings; sample %d whales in %d'%(*allw,T[T.recording.isin(F.recording)].groupby(['recording','whale']).ngroups,len(F))); TA=T; T=T[T.recording.isin(F.recording)].copy(); g1=set(pd.read_csv('pairs-table.csv').recording); wk=lambda P:P.assign(week=(pd.to_datetime(P.recording.str.extract(r'\.(\d{8})')[0])-pd.Timestamp('1970-01-01')).dt.days//7,dep=P.recording.map(dep))
def show(P,n):
    s=course.score(wk(P),unit='week'); print(f'{n}: {s[0]:+.3f} ({s[1]:+.3f} to {s[2]:+.3f}), {s[3]} pairs, {s[4]} weeks')
load=lambda f:(lambda M:M.assign(station_day=M.deployment+M.recording.str.extract(r'\.(\d{8})')[0]))(pd.read_csv(f)); M=load('mine.csv'); X=pd.read_csv('mine-match.csv')
# one to one: every table whale against every track of mine, turned as in the first run, median distance over shared steps
turn={}
import re
for l in open('first-run.txt'):
    a=re.match(r'(\S+) turn: mirror (-?1) ([+-][\d.]+)',l)
    if a: turn[a[1]]=int(a[2]),float(a[3])
M['b']=[ (turn[d][0]*b+turn[d][1]+180)%360-180 for d,b in zip(M.deployment,M.bearing)]; one=[]
for r,h in T.groupby('recording'):
    m=M[M.recording==r]; A=[g.set_index('second').bearing for _,g in h.groupby('whale')]; B=[g.set_index('second').b for _,g in m.groupby('whale')]; ka,kb=[k for k,_ in h.groupby('whale')],[k for k,_ in m.groupby('whale')]
    if not B: continue
    C=np.full((len(A),len(B)),99.)
    for i,a in enumerate(A):
        for j,b in enumerate(B):
            c=a.index.intersection(b.index)
            if len(c)>=3: C[i,j]=np.median(np.abs((a[c]-b[c]+180)%360-180))
    i,j=lsa(np.where(C<=6,C-.01,99.)); one+=[(r,ka[x],kb[y],C[x,y]) for x,y in zip(i,j) if C[x,y]<=6]
one=pd.DataFrame(one,columns='recording whale mine off'.split()); print('one track for one whale: found %d of %d'%(len(one),T.groupby(['recording','whale']).ngroups),'by place',one.groupby(one.recording.map(dep)).size().to_dict()); 
j=M.merge(one[['recording','whale','mine']].rename(columns={'whale':'tw','mine':'whale'}),on=['recording','whale']); s=j.merge(T[['recording','whale','second','bearing']].rename(columns={'whale':'tw','bearing':'tb'}),on=['recording','tw','second'])
pt=course.pairs(T); show(pt,'table'); pa=course.pairs(s.assign(whale=s.tw,bearing=s.tb)); pb=course.pairs(s.assign(whale=s.tw,bearing=s.b)); show(pa,"the table's whales and minutes, the table's directions"); show(pb,"the table's whales and minutes, MY directions")
k=lambda P:pd.MultiIndex.from_frame(P[['recording','a','b']]); c=k(pa).intersection(k(pb)); show(pa[k(pa).isin(c)],'  the same pairs, table directions'); show(pb[k(pb).isin(c)],'  the same pairs, my directions')
pm=course.pairs(M); pm=pm[pm.recording.isin(g1)]; kn=set(zip(one.recording,one.mine)); n=np.array([((r,a) in kn)+((r,b) in kn) for r,a,b in zip(pm.recording,pm.a,pm.b)]); show(pm,'first run, all'); show(pm[n==2],'  both whales in the table'); show(pm[n<2],'  with a track that the table lacks'); allk=set(zip(M.recording,M.whale)); print('tracks the table lacks',len(allk-kn),'of',len(allk))
print('\nby recorder and season (pairs)')
for lab,Q in (('table',pt),('first run',pm)): 
    for d,g in wk(Q).groupby('dep'): 
        if len(g)>9: show(g,f'  {lab} {d}')
        else: print(f'  {lab} {d}: {g.v.sum()/g.v.abs().sum():+.2f}, {len(g)} pairs')
for f in ('strict3','strict6','loose3','strict3-faint','first-loud'):
    Q=course.pairs(load(f+'.csv')); Q=wk(Q[Q.recording.isin(g1)]); print(' ',f,{d:'%+.2f (%d)'%(g.v.sum()/g.v.abs().sum(),len(g)) for d,g in Q.groupby('dep')})
print("\nsame day, other recording, the page's way: the partner is a whale within 20 degrees of the one it replaces; the pair is scored on its common part")
def same(D,n):
    S=[]
    for (d,r,w),h in D.groupby(['station_day','recording','whale']): h=h.sort_values('second'); q,e,m=course.drift(h.second.values,h.bearing.values); S.append((d,r,w,np.clip(q/max(e,1e-6),-3,3),m%360))
    S=pd.DataFrame(S,columns='day rec w c m'.split()); ix={(a,b):i for i,(a,b) in enumerate(zip(S.rec,S.w))}; P=course.pairs(D); P=P[P.recording.isin(g1)]; z=lambda s,e:np.clip(s/np.maximum(e,1e-6),-3,3); za,zb=z(P.sa,P.ea).values,z(P.sb,P.eb).values; C=[]
    for r,a,b,x,y,g in zip(P.recording,P.a,P.b,za,zb,P.apart):
        i,jj=ix[(r,a)],ix[(r,b)]; o=[]
        for keep,go in ((x,jj),(y,i)):
            q=np.where((S.day.values==S.day.values[go])&(S.rec.values!=r)&(np.abs((S.m.values-S.m.values[go]+180)%360-180)<20))[0]
            if len(q): o.append(np.cos(np.radians(g))*keep*S.c.values[q])
        C.append(o)
    ok=np.array([len(o)>0 for o in C]); v=P.v.values[ok]; C=[o for o in C if o]; r=np.random.default_rng(5); R=[]
    for _ in range(2000): x=np.array([r.choice(o[r.integers(len(o))]) for o in C]); R.append(x.sum()/np.abs(x).sum())
    ob=v.sum()/np.abs(v).sum(); print(f'  {n}: heard together {ob:+.3f} ({ok.sum()} of {len(ok)} pairs); exchanged: mean {np.mean(R):+.3f}, 95% below {np.percentile(R,95):+.3f}, as high {np.mean(np.array(R)>=ob):.1%}')
same(TA,'table'); same(M,'first run'); same(load('strict3.csv'),'strict3')
idx={(r,w):m for r,w,m in zip(one.recording,one.whale,one.mine)}; same_=set((r,frozenset((idx[(r,a)],idx[(r,b)]))) for r,a,b in zip(pb.recording,pb.a,pb.b)); sel=np.array([(r,frozenset((a,b))) in same_ for r,a,b in zip(pm.recording,pm.a,pm.b)]); print('\nare the longer tracks the reason?'); show(pm[sel],'my full tracks, only the pairs that are also scored in shared minutes'); show(pm[(n==2)&~sel],'my full tracks, further pairs of two table whales')

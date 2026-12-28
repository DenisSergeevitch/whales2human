"""after the split, exploratory: where the clear pairs lie. usage: after.py mine.csv lists.csv"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from split import *
M=pd.read_csv(sys.argv[1]); M['day']=M.deployment+M.recording.str.extract(r'\.(\d{8})')[0]; L=pd.read_csv(sys.argv[2])
P=pairs(M[M.recording.isin(set(L.recording))]).merge(L,on=['recording','a','b']); P['dep']=P.recording.map(M.drop_duplicates('recording').set_index('recording').deployment)
f=lambda k:'%d pairs, %d weeks, %+.3f'%(len(k),k.mon.nunique(),(k.wsign*k.s).sum()/k.wsign.sum()) if len(k) else 'none'
S=P[P.low>=2]
for n,k in (('matched',S[S.matched]),('others',S[~S.matched]),('others, a track without partner',S[~S.matched&~S.group2])):
    print(n,f(k)); [print('   ',d,f(g)) for d,g in k.groupby('dep')]; w=k.groupby('mon').wsign.sum(); print('    largest weeks share',(w.sort_values(ascending=False)/w.sum()).round(2).head(3).tolist()); v=[(k[k.mon!=m].wsign*k[k.mon!=m].s).sum()/k[k.mon!=m].wsign.sum() for m in k.mon.unique()]; print('    one week left out: %+.3f to %+.3f'%(min(v),max(v)))
for n,k in (('matched',P[P.matched]),('others',P[~P.matched])): print('all',n); [print('   ',d,f(g),'below 1: %.0f%%'%(100*(g.low<1).mean())) for d,g in k.groupby('dep')]
print('one week left out of both sets: matched less others')
def con(q,w):
    X,Y=q[q.matched],q[~q.matched]; g=lambda k:(k[w]*k.s).sum()/k[w].sum(); return g(X)-g(Y)
def D(q,w): X,Y=q[q.matched],q[~q.matched]; g=lambda k,c:(k[w]*k[c]).sum()/k[w].sum(); return g(Y,'s')-g(X,'s')/g(X,'clear')*g(Y,'clear')
for n,q,w,h in (('both 2 or more, gap',S,'wsign',con),('all pairs, author\'s weight, D',P,'wsign',D),('all pairs, posted weight, D',P,'wscore',D)):
    r={m:h(q[q.mon!=m],w) for m in P.mon.unique()}; a,b=min(r,key=r.get),max(r,key=r.get); print(f'  {n}: all {h(q,w):+.3f}, left out {r[a]:+.3f} (week {a}) to {r[b]:+.3f} (week {b})')
def rng(q,w,h,seed,B=20000):
    u=q.mon.unique(); u.sort(); r=np.random.default_rng(seed); i=np.searchsorted(u,q.mon); f=lambda m,c:np.bincount(i[m],(q[w]*(q[c] if c else 1))[m],len(u)); m=q.matched.values
    t=[f(m,'s'),f(m,None),f(m,'clear'),f(~m,'s'),f(~m,None),f(~m,'clear')]; k=r.integers(len(u),size=(B,len(u))); a,b,c,d,e,g=[x[k].sum(1) for x in t]
    with np.errstate(all='ignore'): return np.nanpercentile(a/b-d/e if h is con else d/e-a/c*g/e,[2.5,97.5]).round(3)
print('  heaviest week of the clear others:',S[~S.matched].groupby('mon').wsign.sum().idxmax(),S[~S.matched].groupby('mon').size().max(),'pairs')
W=S[~S.matched].groupby('mon').wsign.sum().idxmax()
for n,q,w,h in (('clear gap',S,'wsign',con),("author's weight D",P,'wsign',D),('posted weight D',P,'wscore',D)): print('  without that week',n,'%+.3f'%h(q[q.mon!=W],w),rng(q[q.mon!=W],w,h,0,100000),rng(q[q.mon!=W],w,h,1,100000),'| with it',rng(q,w,h,0,100000))
k=S[(S.mon!=W)]; [print('  clear, without that week,',n,len(g),'%+.3f'%((g.wsign*g.s).sum()/g.wsign.sum())) for n,g in (('matched',k[k.matched]),('others',k[~k.matched]))]
print('that week, clear:'); [print('   matched' if m else '   others',len(g),g.recording.nunique(),'recordings','%+.3f'%((g.wsign*g.s).sum()/g.wsign.sum()),g.recording.min()) for m,g in S[S.mon==W].groupby('matched')]
W2=2793
for n,q,w,h in (('clear gap',S,'wsign',con),("author's weight D",P,'wsign',D),('posted weight D',P,'wscore',D)): print('  without week 2793',n,'%+.3f'%h(q[q.mon!=W2],w),rng(q[q.mon!=W2],w,h,0,100000))
print('groups, pairs with a track without a partner:',[(n,int(((P.low>=lo)&(P.low<hi)&~P.matched&~P.group2).sum())) for n,lo,hi in GR])

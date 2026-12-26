"""The locked rule (RULE.md). python -P read.py HALF"""
import sys,pickle,collections; from pathlib import Path; H=Path(__file__).resolve().parent; R=H.parents[1]; sys.path[:0]=[str(H)]
import numpy as np; import score as S; B=S.BAR; NOT=('pilot','other','heard dolphin','quiet')
def line_ok(q):
    p=[e['head']['ms'] for e in q if e['head']['both']>B and e['gap']>=.2]; return max((sum(abs(a-b)<=.2 for b in p) for a in p),default=0)>=2
def main(half):
    O=pickle.load(open(R/f'cache/array/{half}.pkl','rb')); E=S.rows(O); pickle.dump(E,open(R/f'cache/array/{half}_rows.pkl','wb')); S.show(E); G=collections.defaultdict(list); [G[e['key'],e['line']].append(e) for e in E if not e['mixed']]; C=collections.defaultdict(lambda:[0,0,0,set(),set(),0,0])
    for k,q in G.items():
        c=C[q[0]['kind']+(' (seen)' if q[0]['seen'] else '')]; ok=line_ok(q); n=next(len(t['c']) for r in O if r['key']==k[0] for j,t in enumerate(r['T']) if j==k[1]); c[0]+=1; c[1]+=len(q)>1; c[2]+=ok; c[3].add(q[0]['day']); c[5]+=n; c[6]+=n*ok
        if ok: c[4].add(q[0]['day'])
        if ok: p=[e['head']['ms'] for e in q if e['head']['both']>B and e['gap']>=.2]; print('  line passes',q[0]['kind'],k[0],k[1],'groups',len(q),'ms %.2f'%np.median(p),'length %.1f m'%(4.833+1.453*np.median(p)-.001*np.median(p)**2),'clicks',n)
    for k,c in sorted(C.items()): print(f"{k:22s} lines {c[0]:4d}, with 2+ groups {c[1]:3d}, pass {c[2]:3d} | days with lines {len(c[3])}, with a passing line {len(c[4])} | clicks {c[5]}, in passing lines {c[6]}")
    g=lambda K,f,m:np.mean([f(e) for e in E if e['mixed']==m and e['kind'] in K]); W=('whale','whale, mixed'); f=lambda e:e['head']['both']>B; h=lambda e:e['ctrl']['both']>B; wd=[c for k,c in C.items() if k.startswith('whale')]; days=set().union(*[c[3] for c in wd]); got=set().union(*[c[4] for c in wd]); wrong=sum(c[2] for k,c in C.items() if k in NOT)
    T=dict(whale_days=len(got)>=len(days)/2,no_other_animal=wrong==0,direction_helps=g(W,f,False)>=1.3*g(W,f,True),window=g(W,h,False)<=g(W,f,False)/3); print('groups: one direction %.3f, mixed %.3f, other window %.3f'%(g(W,f,False),g(W,f,True),g(W,h,False)),'| whale days',len(got),'of',len(days)); print('VERDICT','PASSES' if all(T.values()) else 'FAILS',T)
if __name__=='__main__': main(sys.argv[1])

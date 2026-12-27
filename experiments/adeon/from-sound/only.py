"""after the first score, not in the plan: how many whales and pairs each program has, and the score of the pair-minutes only mine has. usage: only.py stem"""
import sys; import numpy as np,score,match,final,widen
D,P,A,B=match.both(sys.argv[1]); n,s,a,_=match.turn(A,B); L=match.link(A,B,s,a); placed=lambda w:sum(np.isfinite(w[:,3]))>=2
nm=sum(len(d['W']) for d in D); print('whales: mine',nm,'| theirs',sum(len(p['W']) for p in P),'of them placed in two windows or more of their table',sum(placed(w) for p in P for w in p['W']),'| in recordings both have: mine',sum(len(d['W']) for d in A),'theirs placed',sum(placed(w) for p in B for w in p['W']),'linked',sum(len(x) for x in L))
print('pairs: mine',sum(int(np.triu(d['apart']).sum()) for d in D),'theirs',sum(int(np.triu(p['apart']).sum()) for p in P)); g=set()
for d,p,M in zip(A,B,L):
    back={j:i for i,j in M.items()}
    for x,y in np.argwhere(np.triu(p['apart'],1)):
        if x in back and y in back: g.add((d['name'],*sorted((back[x],back[y]))))
R=score.rows(D); m=np.array([(D[r[0]]['name'],*sorted(r[1:3])) in g for r in R]); print('pair-minutes of mine: pairs both have',m.sum(),', only mine',(~m).sum())
for t,k in (('pairs both programs have, ',m),('pairs only mine has, ',~m)): final.rank(D,t,(score.HOW[0],score.HOW[2]),k,R,('real','beyond','less'))
W=score.minutes(D); z=np.concatenate([w[np.isfinite(w)] for q in W for w in q]); X=[]
for d,q in zip(D,W):
    for i,j in np.argwhere(np.triu(d['apart'],1)): x=(q[i]-z.mean())*(q[j]-z.mean())/z.var(); X+=[(d['day'],(d['name'],*sorted((i,j))) in g,v) for v in x[np.isfinite(x)]]
day=np.array([x[0] for x in X]); k=np.array([x[1] for x in X]); v=np.array([x[2] for x in X])
o=score.shared(D); assert len(o['x'])==len(v) and np.allclose(o['x'],v)      # the same pair-minutes in the same order
for t,q in (('pairs both programs have, ',k),('pairs only mine has, ',~k)):
    g=q&np.isfinite(o['met']); one=np.ones(len(v)); final.say(t+'depth, same minute',score.boot(day[q],v[q],one[q]),day[q],one[q])
    for m,y in (('strangers',o['met']),('less',v-o['met'])): final.say(t+'depth, '+m,score.boot(day[g],y[g],one[g]),day[g],one[g])

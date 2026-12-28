"""back.py : do the tracks of no whale come back in the same host more often than by chance? Null: the same tracks dealt out anew over the hosts of the same recorder and group (each host keeps its number), 200 times.
Also: is the interval of such a track that of a whale the host has already (within 3%), or half or twice it?"""
import pickle,numpy as np
from collections import defaultdict
B='../../crowd/box/'; N=[]; rng=np.random.default_rng(1); K=defaultdict(int)
for r in ('384','705'):
    U=pickle.load(open(B+r+'-all.pkl','rb'))['rec']
    for m in pickle.load(open(B+f'mixes2-{r}.pkl','rb')):
        K[r+m['host']]+=1
        for t in m['tracks']:
            if t['which']=='none': N.append((r+m['group'],r+m['host'],m['lone'],np.log(t['interval']),t['planted'],t['host'],[np.log(w['interval']) for w in U[m['host']]['whales']],np.log(U[m['lone']]['whales'][0]['interval']),t['steady'],t['snr'],t['uneven']<.1))
G=np.array([n[0] for n in N]); H=np.array([n[1] for n in N]); L=np.array([n[2] for n in N]); Y=np.array([n[3] for n in N])
def back(H,L,Y,e=.03,need=2):
    by=defaultdict(list); [by[h].append(i) for i,h in enumerate(H)]; b=np.zeros(len(H),bool)
    for v in by.values():
        v=np.array(v); y=Y[v]; l=L[v]
        for a,i in enumerate(v): k=(abs(y-y[a])<e)&(l!=l[a]); b[i]=len(set(l[k]))>=need
    return b
for e in (.03,.01):
    b=back(H,L,Y,e); z=[]
    for _ in range(200):
        p=np.arange(len(N))
        for g in set(G): k=np.flatnonzero(G==g); p[k]=k[rng.permutation(len(k))]
        z.append(back(H,L[p],Y[p],e).sum())
    print(f'comes back within {e:.0%} with at least two other planted whales: {b.sum()} of {len(N)}; by chance {np.mean(z):.0f} (largest of 200: {max(z)})')
b=back(H,L,Y)
near=lambda y,w,e=.03:any(abs(y-x)<e for x in w)
own=np.array([near(n[3],n[6]) for n in N]); half=np.array([near(n[3]+np.log(2),n[6])|near(n[3]-np.log(2),n[6]) for n in N]); pl=np.array([near(n[3],[n[7]]) for n in N])
print('interval within 3% of a counted whale of the host',own.sum(),'(of those that come back',own[b].sum(),'); half or twice',half.sum(),'; of the planted whale',pl.sum())
z=[]
for _ in range(200):
    p=np.arange(len(N));
    for g in set(G): k=np.flatnonzero(G==g); p[k]=k[rng.permutation(len(k))]
    z.append([sum(near(Y[p[i]],N[i][6]) for i in range(len(N))),sum(near(Y[p[i]],[N[i][7]]) for i in range(len(N)))])
print('   by chance, host and planted',np.mean(z,0).round())
q=lambda k:(int(k.sum()),'geometric mean %.3f'%np.exp(Y[k].mean()),'steady median %d'%np.median([N[i][8] for i in np.flatnonzero(k)]),'snr %.1f'%np.median([N[i][9] for i in np.flatnonzero(k)]),'even %.2f'%np.mean([N[i][10] for i in np.flatnonzero(k)]),'share planted over 5%%: %.2f, host over 5%%: %.2f'%(np.mean([N[i][4]>.05 for i in np.flatnonzero(k)]),np.mean([N[i][5]>.05 for i in np.flatnonzero(k)])))
print('come back',q(b)); print('others',q(~b));
c=defaultdict(int); [c.__setitem__(h,c[h]+1) for h in H]; r=sorted(((c[h]/K[h],c[h],K[h],h) for h in c),reverse=True); print('hosts with such a track',len(c),'of',len(K),'; in over half of their mixes',sum(x[0]>.5 for x in r),'hosts with',sum(x[1] for x in r if x[0]>.5),'tracks')
g=np.array([h[3:] for h in G]); [print(k,int((g==k).sum()),'come back',int(b[g==k].sum()),'by group') for k in ('0','1','2-3','4-8')]

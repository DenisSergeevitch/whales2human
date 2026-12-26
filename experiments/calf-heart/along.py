"""not part of the vote: does the beat drift smoothly, and how does it go along a stay under water? One line a tag; writes along_TAG.json"""
import sys,json; from heart import *
t=sys.argv[1]; r=json.load(open('results/%s.json'%t)); C={}; B=[]
for n in sorted({w[0] for w in r['W']}):
    a,p,_=load('sens/'+n+'.npz'); e=envelope(a); d=depth(p,len(e)); up=np.flatnonzero(d<=DEEP)/E
    for w in r['W']:
        if w[0]==n and w[3] and is_heart(w[2],w[3]): b=up[up<w[1]]; B.append((n,w[1],w[3],w[1]-b[-1] if len(b) else None,int(len(b))))
json.dump(B,open('along_%s.json'%t,'w')); near=[abs(np.log(x[2]/y[2])) for x,y in zip(B,B[1:]) if x[0]==y[0] and y[1]-x[1]<=90]; far=[abs(np.log(x[2]/y[2])) for i,x in enumerate(B) for y in B[i+1:] if x[0]!=y[0] or y[1]-x[1]>600]
rng=np.random.default_rng(1); L=np.log([b[2] for b in B]); pr=[(i,i+1) for i in range(len(B)-1) if B[i][0]==B[i+1][0] and B[i+1][1]-B[i][1]<=90]; o=np.mean([abs(L[i]-L[j]) for i,j in pr]) if pr else np.nan; sh=[]
for _ in range(2000): q=rng.permutation(L); sh.append(np.mean([abs(q[i]-q[j]) for i,j in pr])) if pr else None
T=np.array([[b[3],60/b[2]] for b in B if b[3] is not None]); from scipy.stats import spearmanr
print(t,'neighbours',len(near),'differ by %.1f%%, far ones %.1f%%, shuffled p %.4f'%(100*np.mean(near) if near else -1,100*np.mean(far) if far else -1,np.mean(np.array(sh)<=o) if pr else 1),'| rate against seconds since the surface: rho %.2f p %.3f n %d'%(*spearmanr(T[:,0],T[:,1]),len(T)),'| first minute %.1f, later %.1f'%(np.median(T[T[:,0]<60,1]) if (T[:,0]<60).any() else np.nan,np.median(T[T[:,0]>=60,1]) if (T[:,0]>=60).any() else np.nan))

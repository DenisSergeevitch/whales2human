"""After the review: is the later or the earlier diver the nearer one, against chance, and the score in metres. python lead.py DIR"""
import sys
from same_depth_again import *
D=pick(load(sys.argv[1])); c=cases(D); z={w:np.log(v[:,2]) for w,v in D.items()}; rng=np.random.default_rng(8)
lead=[(x,i,y,j) if D[x][i,0]<D[y][j,0] else (y,j,x,i) for x,i,y,j in c]
def f(z):
    v=[(abs(z[a][i-1]-z[b][j])-abs(z[a][i]-z[b][j]),abs(z[b][j-1]-z[a][i])-abs(z[a][i]-z[b][j])) for a,i,b,j in lead if i>0 and j>0]; v=np.array(v).mean(0); return v[0]-v[1]
r=f(z); n=np.array([f(turn(z,rng)) for _ in range(4999)]); print("lead: difference %+.3f, chance %+.3f to %+.3f, two-sided p %.2f"%(r,*np.percentile(n,[2.5,97.5]),(1+(abs(n-n.mean())>=abs(r-n.mean())).sum())/5000))
m=np.array([(abs(D[x][i,2]-D[y][j,2]),np.mean([abs(D[x][i,2]-D[y][k,2]) for k in (j-1,j+1) if 0<=k<len(D[y])]+[abs(D[x][k,2]-D[y][j,2]) for k in (i-1,i+1) if 0<=k<len(D[x])])) for x,i,y,j in c]); print("metres: same dive %.0f, beside %.0f"%tuple(m.mean(0)))

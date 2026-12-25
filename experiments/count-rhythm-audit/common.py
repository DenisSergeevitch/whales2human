"""Table, encounters and shuffles shared by the attacks on T-1650. The page rules: 3 to 10 clicks, full dates, 3 encounters a clan."""
import sys,math,datetime,collections as C,warnings
import numpy as np
import recount as O
from recount import centre,r_,last
warnings.filterwarnings('ignore')
np.set_printoptions(legacy='1.25')  # plain numbers in tuples; NumPy 2
def size_ok(lab,m):
    c=C.Counter(lab);return [i for i,l in enumerate(lab) if c[l]>=m]
def P(x,y,lab,n=10000,seed=1,m=3):
    k=size_ok(lab,m);l=[lab[i] for i in k];r,nn,p1,p2=O.perm(x[k],y[k],l,n,seed);return r,nn,p2,p1
def show(t,x,y,lab,**k):
    r=P(np.asarray(x),np.asarray(y),lab,**k);print(f"{t}: n {r[1]}, link {r[0]:+.3f}, p2 {r[2]:.4f}, p1 {r[3]:.4f}");return r
def base(R,m=3,f=last,a=5,b=6):
    E,x,y,loc,*_=O.means(R,f,a,b);k=size_ok([e[0] for e in E],m);return [E[i] for i in k],x[k],y[k],[loc[i] for i in k]
def resid(v,Z,lab):
    v=centre(v,lab);Z=np.column_stack([centre(z,lab) for z in Z]);return v-Z@np.linalg.lstsq(Z,v,rcond=None)[0]
R=[r for r in O.load(sys.argv[1],'date+gaps') if 3<=r['n']<=10 and r['d'] and min(r['g'])>0]
O.encounters(R)
E,x,y,loc=base(R);cl=[e[0] for e in E];yr=[datetime.date.fromordinal(e[1]).year for e in E]
place=list(zip(cl,loc));season=list(zip(cl,loc,yr));ven=list(zip(loc,yr))
G=C.defaultdict(lambda:C.defaultdict(list))
for r in R:G[r['e']][r['n']].append(r['g'])
def opening():
    print('rows',len(R));show('as on the page',x,y,cl);show('inside clan and place',x,y,place)

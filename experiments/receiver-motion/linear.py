"""Candidate generation only. SI metres used inside numerical optimization."""
from dataclasses import dataclass
from math import sqrt
from time import perf_counter
import numpy as np
from scipy.optimize import Bounds,LinearConstraint,milp
from scipy.sparse import coo_matrix
from inputs import envelope,extend


class Model:
    def __init__(self):
        self.lo=[]; self.hi=[]; self.integral=[]; self.c=[]
        self.a=[]; self.b=[]; self.i=[]; self.j=[]; self.v=[]

    def var(self,low,high,cost=0,binary=0):
        self.lo.append(low); self.hi.append(high)
        self.c.append(cost); self.integral.append(binary)
        return len(self.c)-1

    def row(self,terms,low=-np.inf,high=np.inf):
        row = len(self.a)
        self.a.append(low); self.b.append(high)
        for j,v in terms:
            if v:
                self.i.append(row); self.j.append(j); self.v.append(float(v))

    def solve(self,timeout):
        A = coo_matrix((self.v,(self.i,self.j)),shape=(len(self.a),len(self.c))).tocsc()
        return milp(np.array(self.c),integrality=self.integral,bounds=Bounds(self.lo,self.hi),
                    constraints=LinearConstraint(A,self.a,self.b),
                    options={'time_limit':timeout,'mip_rel_gap':.02})


@dataclass
class Initial:
    k:float
    radius_shift:list
    depth:list
    ray:list
    residual:float


def initial(p,vz=2,timeout=12,fit=.99,quiet=False,klo=.005,khi=.975,prefer='fit',candidate=None,max_shift=350):
    """MILP over the joint angle, pressure correction, ray and scaled radius."""
    before = perf_counter()
    n = len(p.tracks[0].t)
    target = float(2*(p.C-p.V)*p.mu/1000)
    model = Model()
    k = model.var(klo,khi)
    h = model.var(.01,1)
    # Inscribed polygon in the first quadrant of k^2+h^2<=1.
    for i in range(64):
        x = i/64
        y = (i+1)/64
        a,b = sqrt(1-x*x),sqrt(1-y*y)
        slope = (b-a)*64
        model.row([(h,1),(k,-slope)],high=a-slope*x)
    worst = model.var(0,target*fit,1 if prefer=='fit' else 0)
    rad = model.var(0,max_shift,.0001 if prefer=='fit' else 0)
    X,Z,Y,R = [],[],[],[]
    step = round(100000*vz)
    vh = sqrt(p.V**2-vz**2)*.99999
    for side,tr in enumerate(p.tracks):
        lo,hi = envelope(tr,step)
        used = tr.used
        # u=h*x is the horizontal contribution to the range.
        x = [model.var(-350,350) for _ in tr.t]
        for u in x:
            model.row([(u,1),(rad,-1)],high=0)
            model.row([(u,-1),(rad,-1)],high=0)
        ids = tr.order
        for i,j in zip(ids,ids[1:]):
            dx = vh*float((tr.t[j]-tr.t[i])/1000)
            model.row([(x[j],1),(x[i],-1),(h,-dx)],high=0)
            model.row([(x[j],-1),(x[i],1),(h,-dx)],high=0)
        # v=k*z are scaled depths at pressure knots adjoining any mark.
        z = {j:model.var(0,hi[j]/1e6) for j in used}
        for j,u in z.items():
            model.row([(u,1),(k,-lo[j]/1e6)],low=0)
            model.row([(u,1),(k,-hi[j]/1e6)],high=0)
        for i,j in zip(used,used[1:]):
            dist = vz*(j-i)*.1
            model.row([(z[j],1),(z[i],-1),(k,-dist)],high=0)
            model.row([(z[j],-1),(z[i],1),(k,-dist)],high=0)
        # y=(2*r-1)*v is exact because r is binary.
        Yside,Rside = [],[]
        for i,t in enumerate(tr.t):
            interp = tr.indices(t)
            M = sum(hi[j]*float(a) for j,a in interp)/1e6
            y = model.var(-M,M)
            if candidate is None:
                r = model.var(0,1,.000001 if prefer=='fit' else 0,1)
            else:
                r = model.var(candidate[side][i],candidate[side][i])
            plus = [(z[j],float(a)) for j,a in interp]
            minus = [(z[j],-float(a)) for j,a in interp]
            model.row([(y,1)]+plus,low=0)
            model.row([(y,1)]+minus,high=0)
            model.row([(y,1),(r,-2*M)]+plus,high=0)
            model.row([(y,1),(r,-2*M)]+minus,low=-2*M)
            Yside.append(y); Rside.append(r)
        X.append(x); Z.append(z); Y.append(Yside); R.append(Rside)
    for i in range(n):
        terms = [(X[1][i],1),(X[0][i],-1),(Y[1][i],1),(Y[0][i],-1)]
        lag = float(p.lag(i)/1000)
        model.row(terms+[(worst,-1)],high=lag)
        model.row(terms+[(worst,1)],low=lag)
    result = model.solve(timeout)
    if not quiet:
        print('MILP',p.start,p.stress,p.fixed,'vz',vz,'solver',result.status,
              'time',round(perf_counter()-before,3),'obj',result.fun,flush=True)
    if result.x is None:
        return None
    w = result.x
    kk = w[k]
    shift = [np.array([w[u]/sqrt(1-kk**2) for u in x]) for x in X]
    depth = [extend(tr,step,{i:w[u]/kk for i,u in z.items()}) for tr,z in zip(p.tracks,Z)]
    ray = [[round(w[u]) for u in r] for r in R]
    if not quiet:
        print('   k',kk,'error',w[worst],'counts',[sum(r) for r in ray],flush=True)
    return Initial(kk,shift,depth,ray,w[worst])

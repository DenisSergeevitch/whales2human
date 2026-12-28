"""Distance to a family of common nonexpanding maps, in degrees."""
from collections import defaultdict
from itertools import combinations
from math import pi
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import panels as p
import numpy as np

CUTOFF=.19
NAMES=('original','two-pair','pre-error','two-degree')


def cells(rows):
    out=defaultdict(list)
    for i,r in enumerate(rows):
        out[r.day,r.j].append(i)
    return list(out.values())


def supports(rows):
    arrays=cells(rows)
    sizes=[len(v) for v in arrays]
    return len(rows),len(sizes),sizes.count(1),sum(n*(n-1)//2 for n in sizes)


def report_support(rows):
    for d,g in p.LABEL.items():
        print('date, group, windows, cells, singletons, pairs',
              d,g+1,*supports([r for r in rows if r.day==d]))
    print('total',*supports(rows))


def two_pairs(values, masks):
    """Scan weights from largest down until two disjoint edges exist."""
    previous=[]
    for i in np.argsort(-values):
        if values[i]<=0:
            break
        edge=masks[i]
        if any((edge & other)==0 for other in previous):
            return values[i]
        previous.append(edge)
    return 0.


class Design:
    def __init__(self,rows):
        self.rows=rows
        self.edges=[ij for v in cells(rows) for ij in combinations(v,2)]
        if not self.edges:
            return
        self.mask=[(1<<a)|(1<<b) for a,b in self.edges]
        self.i,self.j=np.array(self.edges).T
        self.z=np.array([r.z for r in rows])
        self.phase=np.angle(self.z)
        assert np.all(abs(self.z)<90)
        rate=np.array([r.j for r in rows])
        self.cost=p.ALLOWANCE[rate[self.i]-12]
        assert np.array_equal(rate[self.i],rate[self.j])
        self.wave=np.exp(2j*np.pi*rate[:,None]*p.POST/100)
        self.obs=np.array([r.observed for r in rows])

    def empirical(self):
        if not self.edges:
            return np.zeros(0)
        x=(self.z[:,None]*self.wave).real
        def distance(y):
            r=abs(y[self.i]-y[self.j])-abs(x[self.i]-x[self.j])
            return .5*np.maximum(0,r.max(axis=1))
        assert max(distance(x))==0. and max(distance(90-abs(x)))<=1e-8
        return distance(self.obs)

    def curve(self,angles,two_deg=False,prior_bound=None):
        ans=np.zeros((len(angles),3+int(prior_bound is not None)))
        if not self.edges:
            return ans
        z=self.z if not two_deg else 2*self.z/abs(self.z)
        cand=self.wave[self.i]
        coord=((z[self.i]-z[self.j])[:,None]*cand).real
        for lo in range(0,len(angles),64):
            cut=slice(lo,lo+64)
            # Time-specific differences computed with one phasor per pair.
            h=.5*np.sin(angles[cut,None]-self.phase[None,:])
            w=z[None,:]*(np.sqrt(1-h*h)+1j*h)/1.5
            u=(w[:,self.i]-w[:,self.j])[:,:,None]
            gaps=abs(u.real*cand.real-u.imag*cand.imag)
            gaps-=abs(coord)
            gaps*=.5
            score=np.maximum(0,gaps.max(axis=2))
            ans[cut,0]=score.max(axis=1)
            if not two_deg:
                ans[cut,1]=[two_pairs(row,self.mask) for row in score]
                # The two inputs in a pair have identical projection weights.
                gaps-=self.cost
                ans[cut,2]=np.maximum(0,gaps.max(axis=(1,2)))
                if prior_bound is not None:
                    cost=np.array([prior_bound[r.j-12] for r in self.rows])
                    gaps-=cost[self.i,None]
                    ans[cut,3]=np.maximum(0,gaps.max(axis=(1,2)))
        return ans


def split(rows):
    return [Design([r for r in rows if r.group==g]) for g in range(len(p.GROUPS))]


def fourth(v):
    return np.sort(v,axis=0)[-4]


def bounds(v,rad):
    idx=v.argmin()
    a=max(0.,v[idx]-rad-1e-8)
    b=v[idx]+1e-8
    status='above' if a>CUTOFF else 'below' if b<=CUTOFF else 'unresolved'
    return int(idx),float(a),float(b),status


def ideal(rows):
    tests=split(rows)
    if sum(bool(d.edges) for d in tests)<4:
        raise ValueError('Insufficient group support')
    amplitude=max(abs(r.z) for r in rows)
    print('largest amplitude',f'{amplitude:.8f}')
    for n in (4096,8192,16384,32768,65536):
        angles=2*pi*np.arange(n)/n
        raw=np.array([trial.curve(angles) for trial in tests])
        fixed=np.array([trial.curve(angles,True)[:,0] for trial in tests])
        original=raw[:,:,0]
        merge=original[[0,1,2,3,5]].copy()
        merge[2]=np.maximum(merge[2],original[4])  # common midnight check
        reports={k: fourth(v) for k,v in zip(NAMES,[*raw.transpose(2,0,1),fixed])}
        reports['adjacent dates']=fourth(merge)
        for i in range(len(tests)):
            reports['omit '+str(i+1)]=fourth(np.delete(original,i,axis=0))
        out={name:bounds(v,(2 if name=='two-degree' else amplitude)*pi/(3*n))
             for name,v in reports.items()}
        if all(r[-1]!='unresolved' for r in out.values()) or n==65536:
            break
    print('phase grid',n,'fourth group, grid index starting at zero, lower, upper')
    for name,(i,lo,hi,status) in out.items():
        print(name,i,f'{lo:.9f}',f'{hi:.9f}',status)
    print('individual grid ranges and values at the original witness')
    w=out['original'][0]
    for g,v in enumerate(original):
        print(g+1,f'{v.min():.7f}',f'{v.max():.7f}',f'{v[w]:.7f}')
    print('groups above on grid, min/max',np.min((original>CUTOFF).sum(0)),
          np.max((original>CUTOFF).sum(0)))
    return angles, original


def empirical(rows,lag,label):
    trials=split(rows)
    vals=[t.empirical() for t in trials]
    rad=np.array([v.max(initial=0.) for v in vals])
    print(label,'lag',lag,'windows cells singles pairs',*supports(rows))
    print('group windows cells singles pairs above fraction max')
    freq=[]
    for g,(t,v,r) in enumerate(zip(trials,vals,rad)):
        if len(v):
            freq.append(float((v>CUTOFF).mean()))
        print(g+1,*supports(t.rows),int((v>CUTOFF).sum()),
              f'{freq[-1]:.5f}' if len(v) else '-',f'{r:.6f}')
    print('pooled above, equal group fraction among supported groups',
          sum(int((v>CUTOFF).sum()) for v in vals),f'{np.mean(freq):.5f}' if freq else '-')
    print('fourth, then omitting each group in order',f'{fourth(rad):.6f}',
          *[f'{fourth(np.delete(rad,g)):.6f}' for g in range(len(rad))])


def main(args):
    data=p.panels(args,True)
    for lag,rows in data.items():
        print('disjoint lag',lag)
        report_support(rows)
    ideal(data[0])
    common=set.intersection(*[{(r.day,r.anchor) for r in v} for v in data.values()])
    for lag,rows in data.items():
        empirical(rows,lag,'all')
        empirical([r for r in rows if (r.day,r.anchor) in common],lag,'common')


if __name__=='__main__':
    main(p.parse())

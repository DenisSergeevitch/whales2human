"""Outer cover of simultaneous receiver separation, without fitting trajectories."""
from pathlib import Path
import runpy
import sys
import csv
import numpy as np
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
axis = runpy.run_path(str(HERE/'axis.py'))
M = axis['M']
PAD = 1e-5
R = np.sqrt(3)/4


def data(root):
    _,target,h,p,labels = axis['load'](root)
    sample,positive = M['selected'](root)
    t,g,keep = np.array([(float(a[0]/1000),float((M['B']+M['Q']*b[0]-a[0])/1000),
                         a[1] in positive) for a,b in sample.marks]).T
    keep = keep.astype(bool)
    assert np.allclose(target,5+1500*g[keep],rtol=0,atol=1e-7)
    assert 1.5+50/1495+5*(abs(g[keep]).max()+.001)<1.65
    u = t[keep]
    lower = (1500*abs(g)-1.5-5*(abs(g)+.001)-10*abs(u[:,None]-t)).max(axis=1)
    bounds = []
    for (k,z),(b,q) in zip(sample.pressure,M['CLOCK']):
        times = np.array([float((b+q*100*(k+i))/1000) for i in range(len(z))])
        pressure = np.array(z,float)/1000
        margin = 1+5*abs(u[:,None]-times)
        bounds.append(((pressure-margin).max(axis=1),(pressure+margin).min(axis=1)))
    (al,ah),(bl,bh) = bounds
    return u,target,h,p,lower,bl-ah,bh-al


def run(inputs,minimum,sign):
    u,target,h,p,lower,lo,hi = inputs
    d = 5*np.column_stack((np.cos(h)*np.cos(p),np.sin(h)*np.cos(p),sign*np.sin(p)))
    if not sign:
        d[:] = [5,0,0]
    xy = np.arange(-41,42)*.5
    prev = None
    local = jumps = 0
    for i in np.argsort(u):
        z = xy[(xy>=lo[i]-.25-PAD)&(xy<=hi[i]+.25+PAD)]
        grid = np.stack(np.meshgrid(xy,xy,z),-1).reshape(-1,3)
        r = np.linalg.norm(grid,axis=1)
        err = abs(np.linalg.norm(grid-d[i],axis=1)-target[i])
        grid = grid[(r>=max(minimum,lower[i])-R-PAD)&(r<=20+R+PAD)&(err<=1.65+R+PAD)]
        if not len(grid):
            local += 1
        elif prev is not None and len(prev):
            reach = 10*(u[i]-last)+2*R+PAD
            if reach<42:
                grid = grid[cKDTree(prev).query(grid)[0]<=reach]
                jumps += int(not len(grid))
        prev,last = grid,u[i]
    if not sign:
        assert local==jumps==0
    return minimum,sign,local,jumps


if __name__ == '__main__':
    inputs = data(Path(sys.argv[1]))
    rows = [run(inputs,m,s) for m in (4,8.28) for s in (0,-1,1)]
    with (HERE/'free.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('minimum_m sign_zero_fixed local_empty transition_empty'.split())
        out.writerows(rows)

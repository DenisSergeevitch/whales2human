"""Necessary pressure strips for a single direction in the sampled tag frame."""
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
R = 8.28


def strips(lo, hi, radius):
    assert np.all((lo<=hi) & (lo>=-R) & (hi<=R) & (radius>=R-5))
    wide = np.maximum(abs(lo),abs(hi))**2 > R**2-25
    low = np.where(wide,np.minimum(lo/R,lo/20),lo/R)
    high = np.where(wide,np.maximum(hi/R,hi/20),hi/R)
    angle = np.arccos(np.clip((R**2+25-radius**2)/(10*R),-1,1))
    return (np.sin(np.maximum(-np.pi/2,np.arcsin(low)-angle)),
            np.sin(np.minimum(np.pi/2,np.arcsin(high)+angle)),wide.sum())


def search(n,lower,upper,step):
    lon = np.deg2rad(np.arange(round(360/step))*step)
    x,y,z = np.cos(lon),np.sin(lon),np.ones_like(lon)
    best = np.inf
    for lat in np.deg2rad(np.linspace(-90,90,round(180/step)+1)):
        directions = np.column_stack((x*np.cos(lat),y*np.cos(lat),z*np.sin(lat)))
        dot = directions @ n.T
        excess = np.maximum(lower-dot,dot-upper).max(axis=1)
        k = excess.argmin()
        if excess[k] < best:
            best,u = excess[k],directions[k]
    return best,u


def main(root):
    free = runpy.run_path(str(HERE/'free.py'))
    depth = runpy.run_path(str(HERE/'depth.py'))
    _,target,_,_,_,lo,hi = free['data'](root)
    sample,positive = free['M']['selected'](root)
    times = [a[0] for a,b in sample.marks if a[1] in positive]
    near = np.array([depth['strip'](t,sample.pressure) for t in times]).T
    aw = loadmat(root/'sw15_090aprh10.mat',variable_names=['Aw'])['Aw']
    n = aw[[round(t/100) for t in times]]
    n = n/np.linalg.norm(n,axis=1)[:,None]
    assert n.shape==(70,3) and np.isfinite(n).all()
    radius = target+1.605
    for name,(bottom,top) in [('nearest',near),('all',(lo,hi))]:
        lower,upper,wide = strips(bottom,top,radius)
        for step in (0.5,0.05):
            best,u = search(n,lower,upper,step)
            print(name,'wide',wide,'step',step,'minimax excess',best)
            if best>np.deg2rad(step)+1e-7:
                print('excluded, excess at least',best-np.deg2rad(step)-1e-7)
                break
            if best < -1e-7:
                print('witness',u)
                z = 5*(n@u)
                x = np.sqrt(np.maximum(0,25-z*z))
                h = np.clip(z*(1+radius/5),bottom,top)
                radicand = radius**2-(h-z)**2
                if np.all(radicand>=0):
                    print('smallest cap',np.hypot(x+np.sqrt(radicand),h).min())
                else:
                    print('empty cap')
                break


if __name__ == '__main__':
    main(Path(sys.argv[1]))

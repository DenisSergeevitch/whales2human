"""Use the actual coordinatewise bounds on the retained spectral screen."""
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parent))
import panels as p
import robust as r
import numpy as np


def directions(theta):
    return np.column_stack((np.cos(theta),np.sin(theta)))


def bound(M):
    # Each edge of the image polygon has a normal perpendicular to a column.
    angles=np.arctan2(M[1],M[0])+np.pi/2
    change=np.sort(np.r_[angles,angles+np.pi]%(2*np.pi))
    mid=(change+np.r_[change[1:],change[0]+2*np.pi])/2
    candidates=r.ERR*np.sign(directions(mid)@M)
    exact=np.linalg.norm(candidates@M.T,axis=1).max()
    # Independently enclose the greatest radial extent by support functions.
    grid=directions(2*np.pi*np.arange(4096)/4096)
    lo=r.ERR*np.abs(grid@M).sum(axis=1).max()
    hi=lo/np.cos(np.pi/4096)+1e-8
    assert lo-1e-8<=exact<=hi
    return exact,hi


if __name__=='__main__':
    rows=p.panels(p.parse(),True)[0]
    limits,ball=r.screen(rows)
    kept=[row for row,good in zip(rows,(limits>r.TOL).all(axis=1)) if good]
    assert len(kept)==183
    exact,upper=np.array([bound(m[2:]) for m in p.PSEUDO]).T
    assert np.all(upper<ball)
    print('unchanged windows',len(kept))
    for label,b in [('exact',exact),('conservative upper',upper)]:
        print(label,'min/max displacement',f'{b.min():.9f}',f'{b.max():.9f}')
    print('largest enclosure excess',f'{max(upper-exact):.10f}')
    r.trial(kept,upper)

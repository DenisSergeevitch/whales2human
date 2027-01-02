"""Outer range bound with missing horizontal bearing."""
from pathlib import Path
import runpy
import sys
import numpy as np

HERE = Path(__file__).resolve().parent
free = runpy.run_path(str(HERE/'free.py'))
depth = runpy.run_path(str(HERE/'depth.py'))


def run(root):
    _,target,_,p,_,lo,hi = free['data'](root)
    sample,positive = free['M']['selected'](root)
    marks = [a for a,b in sample.marks if a[1] in positive]
    labels = np.array([a[1] for a in marks])
    near = np.array([depth['strip'](a[0],sample.pressure) for a in marks]).T
    assert (near[0]<=lo+1e-6).all() and (near[1]>=hi-1e-6).all()
    radius = target+1.605
    print('pressure sign below4 below8.28 cap_m most_after_omission_m')
    for name,(bottom,top) in [('nearest',near),('all',(lo,hi))]:
        for sign in (0,-1,1):
            z = 5*np.sin(sign*p)
            x = 5*np.cos(sign*p)
            low = np.maximum(bottom,z-radius)
            high = np.minimum(top,z+radius)
            assert (low<=high).all() and (x>=0).all()
            h = np.clip(z*(1+radius/5),low,high)
            upper = np.hypot(x+np.sqrt(np.maximum(0,radius**2-(h-z)**2)),h)
            best = max(upper[labels!=i].min() for i in set(labels))
            print(name,sign,sum(upper<4-1e-6),sum(upper<8.28-1e-6),
                  f'{min(upper):.6f}',f'{best:.6f}')


if __name__ == '__main__':
    run(Path(sys.argv[1]))

"""Verified observations and proxy vectors. Times from the parent are in ms."""
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE=Path(__file__).resolve().parent
parent=HERE.parent/'attached-source'
file=parent/'sample.py'
assert sha256(file.read_bytes()).hexdigest()=='057628b6cb74bec979dd2ea1502aefc3b7a6ac8cb202ad96fe4cd23a3cebdc89'
sample=runpy.run_path(str(file))
CLOCK=sample['CLOCK']


def read(root,shift=0):
    root=Path(root)
    p,positive=sample['selected'](root)
    mat=loadmat(root/'sw15_090aprh10.mat',variable_names=['head','pitch','fs'],squeeze_me=True)
    assert mat['fs']==10
    sel=sorted((a[0],i,a[1]) for i,(a,b) in enumerate(p.marks) if a[1] in positive)
    indices=[round(t/100)+shift for t,i,n in sel]
    h,z=[np.asarray(mat[k][indices],float) for k in ('head','pitch')]
    assert np.isfinite(h+z).all() and min(indices)>=0
    axis=5*np.stack((np.cos(h)*np.cos(z),np.sin(h)*np.cos(z),np.sin(z)),axis=1)
    return p,sel,axis


def bounds(p,step):
    times=[(u+v*100*i)//step for (k,z),(u,v) in zip(p.pressure,CLOCK)
           for i in (k,k+len(z)-1)]
    return min(times),max(times)+3

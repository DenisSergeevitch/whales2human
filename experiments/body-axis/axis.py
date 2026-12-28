"""One fixed trajectory pair, direct arrival paths and posture substitutions."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
PARENT = HERE.parent/'attached-source'
M = runpy.run_path(str(PARENT/'sample.py'))


def spline(controls,u):
    n = np.floor(u).astype(int)
    x = u-n
    w = np.stack([(1-x)**3, 4-6*x*x+3*x**3, 1+3*x+3*x*x-3*x**3, x**3], axis=1)/6
    assert n.min()>=0 and n.max()+3<len(controls)
    return (w[:,:,None]*controls[n[:,None]+np.arange(4)]).sum(axis=1)


def load(root,shift=0):
    root = Path(root)
    sample,positive = M['selected'](root)
    raw = (PARENT/'direct.json').read_bytes()
    assert sha256(raw).hexdigest()=='891cb893c7cff4f60558b423c878905ee9be42e07a773dddc499324bd28020ed'
    data = json.loads(raw)
    assert data['offset_um']==5000000 and not data['echo']
    h = data['step']
    start = min((b+q*k*100)//h for (k,_),(b,q) in zip(sample.pressure,M['CLOCK']))
    x,za,zb = np.array(data['controls_um'],float).T/1e6
    marks = [(a,b) for a,b in sample.marks if a[1] in positive]
    a = np.array([float(i[0]) for i,j in marks])
    b = np.array([float(M['B']+M['Q']*j[0]) for i,j in marks])
    labels = np.array([i[1] for i,j in marks])
    assert len(a)==70 and len(set(labels))==16
    A = spline(np.column_stack((-x,0*x,za)),a/h-start)
    B = spline(np.column_stack((x,0*x,zb)),b/h-start)
    mat = loadmat(root/'sw15_090aprh10.mat',variable_names=['fs','head','pitch'],squeeze_me=True)
    idx = np.array([round(i[0]/100) for i,j in marks])+shift
    assert mat['fs']==10 and idx.min()>=0
    head,pitch = (mat[k][idx] for k in ('head','pitch'))
    assert np.isfinite([head,pitch]).all()
    return B-A,5+1.5*(b-a),head,pitch,labels


def errors(r,target,head,pitch,sign):
    phase = head[None,:]+np.deg2rad(np.arange(3600)[:,None]/10)
    horizontal = (r[:,0]*np.cos(phase)+r[:,1]*np.sin(phase))*np.cos(pitch)
    dot = horizontal+sign*r[:,2]*np.sin(pitch)
    return abs(np.sqrt((r*r).sum(axis=1)+25-10*dot)-target)


def main(root):
    r,target,head,pitch,labels = load(root)
    fixed = abs(np.linalg.norm(r-[5,0,0],axis=1)-target)
    assert fixed.max()<=1.60
    print('Fixed worst m',round(fixed.max(),6))
    with (HERE/'axis.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('sign omitted marks best_max_m max_inside min_outside'.split())
        for sign in (-1,1):
            e = errors(r,target,head,pitch,sign)
            for i,label in enumerate([None]+sorted(set(labels))):
                z = e if label is None else e[:,labels!=label]
                hits = (z<=1.605).sum(axis=1).max()
                out.writerow([sign,i or 'none',z.shape[1],f'{z.max(axis=1).min():.6f}',
                              hits,z.shape[1]-hits])


if __name__ == '__main__':
    main(sys.argv[1])

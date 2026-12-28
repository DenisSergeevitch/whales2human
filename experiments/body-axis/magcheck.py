"""Find a magnetic projection witness and recheck rounded coordinates."""
import csv
from decimal import Decimal as D, localcontext
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.io import loadmat
from scipy.spatial import HalfspaceIntersection

HERE = Path(__file__).resolve().parent


def search(raw, gaps):
    directions = raw/np.linalg.norm(raw, axis=1)[:,None]
    speeds = 5*np.diff(directions, axis=0)/gaps[:,None]
    acceleration = 2*np.diff(speeds, axis=0)/(gaps[1:]+gaps[:-1])[:,None]
    rows = np.vstack((speeds/10, acceleration/4))
    both = np.vstack((rows, -rows))
    poly = HalfspaceIntersection(np.column_stack((both, -np.ones(len(both)))), np.zeros(3))
    vertices = poly.intersections
    u = vertices[np.argmax(np.linalg.norm(vertices,axis=1))]
    u = u*np.sign(u[np.argmax(abs(u))])/np.linalg.norm(u)
    return [f'{v:.8f}' for v in u]


def unit(x):
    norm = sum(v*v for v in x).sqrt()
    return [v/norm for v in x]


def verify(raw, gaps, vector):
    with localcontext() as ctx:
        ctx.prec = 50
        u = unit(list(map(D,vector)))
        projection = []
        for row in raw:
            r = unit([D.from_float(float(v)) for v in row])
            projection.append(5*sum(a*b for a,b in zip(u,r)))
        dt = [D(t.numerator)/D(t.denominator) for t in gaps]
        speed = [10-abs(y-x)/p for x,y,p in zip(projection,projection[1:],dt)]
        chord, accel = [], []
        for i,(p,q) in enumerate(zip(dt,dt[1:])):
            x,y,z = projection[i:i+3]
            error = abs(y-(q*x+p*z)/(p+q))
            chord.append(2*p*q-error)
            accel.append(4-2*error/(p*q))
        assert len(speed)==69 and len(chord)==68
        return [sum(v<0 for v in seq) for seq in (speed,chord)] + [
            f'{min(seq):.10f}' for seq in (speed,chord,accel)]


def main(root):
    sample,positive = runpy.run_path(str(HERE.parent/'attached-source/sample.py'))['selected'](root)
    t = sorted(a[0] for a,_ in sample.marks if a[1] in positive)
    gaps = [(y-x)/1000 for x,y in zip(t,t[1:])]
    assert len(t)==70 and min(gaps)>0
    idx = [round(x/100) for x in t]
    mat = loadmat(root/'sw15_090aprh10.mat',squeeze_me=True,variable_names=['M','Mw','fs'])
    assert mat['fs']==10 and min(idx)>=0
    rows = []
    for field in ('M','Mw'):
        raw = np.asarray(mat[field][idx],dtype=float)
        assert np.isfinite(raw).all() and min(np.linalg.norm(raw,axis=1))>0
        u = search(raw,np.array(gaps,dtype=float))
        for mode,vector in [('witness',u),('x',['1','0','0'])]:
            rows.append([field,mode,*vector,*verify(raw,gaps,vector)])
    with (HERE/'magcheck.csv').open('w',newline='') as h:
        out = csv.writer(h,lineterminator='\n')
        out.writerow('field mode x y z speed_fail chord_fail speed_margin_m_s chord_margin_m accel_margin_m_s2'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

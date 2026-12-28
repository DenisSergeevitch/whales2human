"""Outer polytope for a fixed tag vector observed through one magnetic projection."""
from fractions import Fraction as F
from pathlib import Path
import csv
import runpy
import sys
import numpy as np
from scipy.io import loadmat
from scipy.spatial import HalfspaceIntersection

HERE = Path(__file__).resolve().parent
sample = runpy.run_path(str(HERE.parent/'attached-source/sample.py'))
W = .001+5/1495-5/1505


def unit(x):
    assert np.isfinite(x).all()
    n = np.linalg.norm(x,axis=1,keepdims=True)
    assert np.all(n>0)
    return x/n


def variants(root):
    data,positive = sample['selected'](root)
    marks = sorted((a[0]/100,a[1]) for a,b in data.marks if a[1] in positive)
    times = [t for t,k in marks]
    labels = np.array([k for t,k in marks])
    gaps = np.array([float((b-a)/10) for a,b in zip(times,times[1:])])
    assert len(times)==70 and min(gaps)>W
    mat = loadmat(root/'sw15_090aprh10.mat',variable_names=['M','Mw','fs'],squeeze_me=True)
    assert mat['fs']==10 and min(times)>1
    for name in ('M','Mw'):
        v = mat[name]
        yield name,'nearest',unit(v[[round(t) for t in times]]),gaps,labels
        for mode,offset in [('arrival',0),('emission',F(1,30))]:
            k = np.array([int(t-offset) for t in times])
            f = np.array([float(t-offset-i) for t,i in zip(times,k)])[:,None]
            a,b = unit(v[k]),unit(v[k+1])
            angle = np.arccos(np.clip((a*b).sum(axis=1,keepdims=True),-1,1))
            assert angle.max()<np.pi-1e-6
            out = (1-f)*np.sinc((1-f)*angle/np.pi)*a+f*np.sinc(f*angle/np.pi)*b
            yield name,mode,unit(out),gaps,labels


def strips(v,gaps,cap):
    p,q = gaps[:-1],gaps[1:]
    d = 5*(v[2:]-v[:-2])
    a = 5*(v[1:-1]-v[:-2])-(p/(p+q))[:,None]*d
    limit = cap*(p+W)*(q+W)/2+W*np.linalg.norm(d,axis=1)/(p+q)+1e-6
    return a,limit


def radius(a,limit):
    h = np.vstack([a/limit[:,None],np.eye(3)/2])
    h = np.vstack([h,-h])
    planes = np.column_stack([h,-np.ones(len(h))])
    vertices = HalfspaceIntersection(planes,np.zeros(3)).intersections
    assert (vertices@h.T).max()<=1+1e-7
    norms = np.linalg.norm(vertices,axis=1)
    u = vertices[norms.argmax()]
    r = norms.max()
    if r>=1-1e-5:
        assert (abs(a@(u/r))-limit).max()<=1e-5
    return r


def rows(root):
    for name,mode,v,gaps,labels in variants(root):
        for cap in (4,12):
            a,limit = strips(v,gaps,cap)
            omitted = []
            for group in sorted(set(labels)):
                keep = labels!=group
                k = keep[:-2]&keep[1:-1]&keep[2:]
                omitted.append(radius(a[k],limit[k]))
            yield [name,mode,cap,*(f'{x:.7f}' for x in
                   (radius(a,limit),min(omitted),max(omitted))),sum(x<1-1e-5 for x in omitted)]


if __name__ == '__main__':
    data = list(rows(Path(sys.argv[1])))
    with (HERE/'magnetic.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('frame sample cap radius omit_min omit_max omit_excluded'.split())
        out.writerows(data)

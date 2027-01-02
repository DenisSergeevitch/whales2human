"""Simultaneous motion obstruction for any fixed direction in the sampled frame."""
from pathlib import Path
import csv
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
axis = runpy.run_path(str(HERE/'axis.py'))
W = .001+5/1495-5/1505


def unit(x):
    return x/np.linalg.norm(x,axis=1,keepdims=True)


def frames(root):
    _,_,h,p,labels = axis['load'](root)
    sample,positive = axis['M']['selected'](root)
    marks = [a for a,_ in sample.marks if a[1] in positive]
    k = [round(a[0]/100) for a in marks]
    mat = loadmat(root/'sw15_090aprh10.mat',variable_names=['Aw','Mw'])
    z = unit(mat['Aw'][k])
    m = mat['Mw'][k]
    x = unit(m-(m*z).sum(axis=1,keepdims=True)*z)
    R = np.stack((x,np.cross(z,x),z),axis=1)
    f = np.column_stack((np.cos(h)*np.cos(p),np.sin(h)*np.cos(p),np.sin(p)))
    assert np.max(abs(R[:,:,0]-f))<1e-10
    assert np.max(abs(R@R.transpose(0,2,1)-np.eye(3)))<1e-10
    t = np.array([float(a[0]/1000) for a in marks])
    i = np.argsort(t)
    return t[i],R[i],labels[i]


def matrices(t,R):
    p,q = np.diff(t)[:-1],np.diff(t)[1:]
    assert min(np.diff(t))>W
    delta = 5*(R[2:]-R[:-2])
    M = 5*(R[1:-1]-R[:-2])-(p/(p+q))[:,None,None]*delta
    slack = W*np.linalg.norm(delta,2,axis=(1,2))/(p+q)+1e-6
    half = (p+W)*(q+W)/2
    return M/half[:,None,None],slack/half


def cover(n):
    a = (2*np.arange(n)+1)/n-1
    x,y = np.meshgrid(a,a)
    face = unit(np.column_stack((np.ones(n*n),x.ravel(),y.ravel())))
    return np.concatenate([np.roll(face,i,axis=1) for i in range(3)])


def rows(root):
    t,R,labels = frames(root)
    M,e = matrices(t,R)
    lips = np.linalg.norm(M,2,axis=(1,2))
    forward = np.linalg.norm(M[:,:,0],axis=1)-e
    print('forward',forward.max(),sum(forward>4),sum(forward>12))
    for n in (64,128):
        points = cover(n)
        scores = np.array([np.linalg.norm(points@m.T,axis=1)-s for m,s in zip(M,e)])
        lower = scores-lips[:,None]*np.sqrt(2)/n
        for i,k in enumerate([None]+sorted(set(labels))):
            mask = labels!=k
            keep = mask[2:] & mask[1:-1] & mask[:-2]
            yield n,i,sum(keep),f'{lower[keep].max(axis=0).min():.6f}',f'{scores[keep].max(axis=0).min():.6f}'


if __name__ == '__main__':
    data = list(rows(Path(sys.argv[1])))
    with (HERE/'rigid.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('divisions omitted_zero_none triples lower_m_s2 best_center_m_s2'.split())
        out.writerows(data)

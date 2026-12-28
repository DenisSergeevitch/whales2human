"""Combine sphere patches, full frame interpolation and angular uncertainty."""
from fractions import Fraction as F
from pathlib import Path
import csv
import runpy
import sys
import numpy as np
from scipy.io import loadmat
from scipy.spatial.transform import Rotation, Slerp

HERE = Path(__file__).resolve().parent
r = runpy.run_path(str(HERE/'rigid.py'))
W = r['W']


def variants(root):
    t,R,labels = r['frames'](root)
    sample,positive = r['axis']['M']['selected'](root)
    ticks = sorted(a[0]/100 for a,b in sample.marks if a[1] in positive)
    mat = loadmat(root/'sw15_090aprh10.mat',variable_names=['Aw','Mw'])
    start = int(ticks[0])-1
    stop = int(ticks[-1])+2
    assert start>=0 and stop<=len(mat['Aw'])
    z = r['unit'](mat['Aw'][start:stop])
    y = r['unit'](np.cross(z,mat['Mw'][start:stop]))
    frames = np.stack((np.cross(y,z),y,z),axis=1)
    interp = Slerp(np.arange(stop-start),Rotation.from_matrix(frames))
    for label,offset in [('arrival',0),('emission',F(1,30))]:
        near = frames[[round(a-offset)-start for a in ticks]]
        if not offset:
            assert np.max(abs(near-R))<1e-10
        yield label,'nearest',t,near,labels
        yield label,'slerp',t,interp([float(a-offset-start) for a in ticks]).as_matrix(),labels


def rows(root):
    points = r['cover'](128)
    for label,method,t,R,labels in variants(root):
        M,e = r['matrices'](t,R)
        e += np.linalg.norm(M,2,axis=(1,2))*np.sqrt(2)/128
        low = np.array([np.linalg.norm(points@m.T,axis=1)-s for m,s in zip(M,e)])
        gaps = np.diff(t)+W
        half = gaps[:-1]*gaps[1:]/2
        for cap in (4,12):
            excess = (low-cap)*half[:,None]
            values = []
            for key in [None]+sorted(set(labels)):
                keep = labels!=key
                mask = keep[:-2]&keep[1:-1]&keep[2:]
                bound = max(0,excess[mask].max(axis=0).min())
                values.append(np.degrees(2*np.arcsin(bound/20)))
            yield label,method,cap,*(f'{x:.6f}' for x in (values[0],min(values[1:]),max(values[1:])))


if __name__ == '__main__':
    data = list(rows(Path(sys.argv[1])))
    with (HERE/'robust.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('time method cap necessary_deg omit_min_deg omit_max_deg'.split())
        out.writerows(data)

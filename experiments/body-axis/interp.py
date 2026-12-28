"""Sensitivity of the fixed acceleration inequality to posture sampling."""
from fractions import Fraction as F
from math import floor, ceil, cos, sin, atan2
from pathlib import Path
import csv
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
accel = runpy.run_path(str(HERE/'accel.py'))


def direction(mat, t, mode):
    def sample(k):
        assert 0 <= k < len(mat['head'])
        h, p = mat['head'][k], mat['pitch'][k]
        assert np.isfinite([h,p]).all()
        return np.array([cos(p)*cos(h), cos(p)*sin(h), sin(p)])

    u = t*10
    if mode != 'slerp':
        return sample({'nearest': round, 'previous': floor, 'next': ceil}[mode](u))
    a, b = sample(floor(u)), sample(ceil(u))
    f = float(u-floor(u))
    theta = atan2(np.linalg.norm(np.cross(a,b)), a @ b)
    if f == 0 or theta == 0:
        return a
    assert theta < np.pi
    v = (sin((1-f)*theta)*a + sin(f*theta)*b)/sin(theta)
    assert abs(np.linalg.norm(v)-1) < 1e-10
    return v


def main(root):
    sample, positive = accel['axis']['M']['selected'](root)
    mat = loadmat(root/'sw15_090aprh10.mat', variable_names=['head','pitch','fs'],
                  squeeze_me=True)
    assert mat['fs'] == 10
    marks = sorted((a[0]/1000, a[1]) for a,_ in sample.marks if a[1] in positive)
    times = [t for t,_ in marks]
    labels = [{l for _,l in marks[i:i+3]} for i in range(len(marks)-2)]
    gaps = [b-a for a,b in zip(times,times[1:])]
    assert len(labels) == 68 and min(gaps) > accel['WIDTH']
    rows = []
    for cap in (4,12):
        results = {}
        for clock, shift in [('arrival',F(0)), ('emission',F(5,1500))]:
            for mode in ('nearest','previous','next','slerp'):
                vectors = [tuple(F(round(v*5*10**9),10**9)
                                 for v in direction(mat,t-shift,mode)) for t in times]
                results[clock,mode] = {i for i,(u,v) in enumerate(zip(gaps,gaps[1:]))
                                       if accel['fails'](u,v,vectors[i:i+3],cap)}
        ref = results['arrival','nearest']
        assert len(ref) == {4:8,12:2}[cap]
        results['both','intersection'] = set.intersection(*results.values())
        for (clock, mode), hits in results.items():
            omitted = [sum(k not in labels[i] for i in hits) for k in positive]
            rows.append([cap,clock,mode,len(labels),len(hits),
                         len(set().union(*(labels[i] for i in hits))),
                         len(ref-hits),len(hits-ref),min(omitted),max(omitted)])
    with (HERE/'interp.csv').open('w', newline='') as h:
        out = csv.writer(h, lineterminator='\n')
        out.writerow('cap clock mode triples violations series lost gained omit_min omit_max'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

"""Dip variation at nearest mark samples. No field or channel calibration."""
import csv
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
axis = runpy.run_path(str(HERE/'axis.py'))


def dip(a,m):
    def unit(v):
        norm = np.linalg.norm(v,axis=1,keepdims=True)
        assert np.isfinite(v).all() and (norm > 0).all()
        return v/norm
    u,v = unit(a),unit(m)
    dot = (u*v).sum(axis=1)
    angle = np.arcsin(np.clip(dot,-1,1))
    check = np.arctan2(dot,np.linalg.norm(np.cross(u,v),axis=1))
    assert np.max(abs(check-angle)) < 1e-12
    return np.degrees(angle)


def summarize(frame, scope, ordinal, x, groups, keep):
    selected = x[keep]
    span = np.ptp(selected)
    triples = [i for i in range(len(x)-2) if keep[i:i+3].all()]
    out = dict(frame=frame, scope=scope, ordinal=ordinal, marks=len(selected),
               span_deg=f'{span:.9f}', shared_bound=f'{span/4:.9f}',
               one_exact_bound=f'{span/2:.9f}')
    for label in ('all','within','crossing'):
        ranges = [np.ptp(x[i:i+3]) for i in triples
                  if label=='all' or (label=='within')==(len(set(groups[i:i+3]))==1)]
        out[label+'_n'] = len(ranges)
        out[label+'_max_span'] = f'{max(ranges):.9f}' if ranges else ''
        out[label+'_shared_above'] = sum(r>4*.709 for r in ranges)
        out[label+'_one_exact_above'] = sum(r>2*.709 for r in ranges)
    return out


def rows(root):
    sample,positive = axis['M']['selected'](root)
    marks = sorted(a for a,b in sample.marks if a[1] in positive)
    k = [round(a[0]/100) for a in marks]
    labels = np.array([a[1] for a in marks])
    assert len(k)==70 and len(set(labels))==16
    mat = loadmat(root/'sw15_090aprh10.mat',variable_names=['A','M','Aw','Mw','fs'],squeeze_me=True)
    assert mat['fs']==10 and min(k)>=0
    values = [dip(mat['A'+s][k],mat['M'+s][k]) for s in ('','w')]
    print('Maximum frame difference (deg)',np.max(abs(values[0]-values[1])))
    for frame,x in zip(('raw','turned'),values):
        yield summarize(frame,'whole','',x,labels,np.ones(len(x),bool))
        for n,g in enumerate(dict.fromkeys(labels),1):
            yield summarize(frame,'series',n,x,labels,labels==g)
            yield summarize(frame,'omit',n,x,labels,labels!=g)


if __name__ == '__main__':
    data = list(rows(Path(sys.argv[1])))
    with (HERE/'dip.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    for scope in ('series','omit'):
        spans = [float(r['span_deg']) for r in data if r['frame']=='raw' and r['scope']==scope]
        print(scope, min(spans),max(spans),sum(s>4*.709 for s in spans),sum(s>2*.709 for s in spans))

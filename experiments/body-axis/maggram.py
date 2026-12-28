"""Gram obstruction on a single magnetic projection without Euler angles."""
import csv
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.io import loadmat

HERE = Path(__file__).resolve().parent
bound = runpy.run_path(str(HERE/'gram.py'))['bound']


def main(root):
    sample, positive = runpy.run_path(str(HERE.parent/'attached-source/sample.py'))['selected'](root)
    marks = sorted((a[0], a[1]) for a,_ in sample.marks if a[1] in positive)
    assert len(marks) == 70 and len(positive) == 16
    idx = [round(t/100) for t,_ in marks]
    mat = loadmat(root/'sw15_090aprh10.mat', squeeze_me=True, variable_names=['M','Mw','fs'])
    assert mat['fs'] == 10 and min(idx) >= 0
    labels = [{v for _,v in marks[i:i+3]} for i in range(68)]
    gaps = np.array([float((y-x)/1000) for (x,_),(y,_) in zip(marks,marks[1:])])
    p,q = gaps[:-1], gaps[1:]
    w = .001+5/1495-5/1505
    assert min(gaps) > w
    half = (p+w)*(q+w)/2
    rows = []
    for field in ('M','Mw'):
        magnetic = mat[field][idx]
        lengths = np.linalg.norm(magnetic,axis=1)
        assert np.isfinite(lengths).all() and min(lengths) > 0
        r = magnetic/lengths[:,None]
        chord = r[2:]-r[:-2]
        residual = 5*(r[1:-1]-r[:-2]-(p/(p+q))[:,None]*chord)
        slack = 5*w*np.linalg.norm(chord,axis=1)/(p+q)+1e-6
        g = residual[:,:,None]*residual[:,None,:]
        for cap in (4,12):
            forms = g-(slack+cap*half)[:,None,None]**2*np.eye(3)
            assert np.array_equal(forms,forms.transpose(0,2,1))
            deletions = [forms[[k not in s for s in labels]] for k in sorted(positive)]
            for scope, tests in [('all',[forms]), ('omit',deletions)]:
                values, steps, errors = zip(*(bound(x) for x in tests))
                rows.append([field,cap,scope,len(values),sum(v>0 for v in values),
                             f'{min(values):.10f}', f'{max(values):.10f}',max(steps),
                             f'{max(errors):.3g}'])
    with (HERE/'maggram.csv').open('w',newline='') as h:
        out = csv.writer(h,lineterminator='\n')
        out.writerow('field cap scope tests positive lower_min_m2 lower_max_m2 max_iterations max_lp_gap_m2'.split())
        out.writerows(rows)


if __name__ == '__main__':
    main(Path(sys.argv[1]))

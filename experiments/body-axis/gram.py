"""Convex certificate for the relaxed chord tests, with no sphere mesh."""
from fractions import Fraction as F
import csv
from pathlib import Path
import runpy
import sys
import numpy as np
from scipy.io import loadmat
from scipy.optimize import linprog
from scipy.spatial.transform import Rotation

HERE = Path(__file__).resolve().parent


def matrices(root):
    sample, positive = runpy.run_path(str(HERE.parent/'attached-source/sample.py'))['selected'](root)
    marks = sorted((a[0], a[1]) for a,_ in sample.marks if a[1] in positive)
    assert len(marks) == 70 and len(positive) == 16
    idx = [round(t/100) for t,_ in marks]
    mat = loadmat(root/'sw15_090aprh10.mat', squeeze_me=True,
                  variable_names=['head','pitch','roll','Aw','fs'])
    assert mat['fs'] == 10 and min(idx) >= 0
    angles = np.column_stack([mat['head'][idx], -mat['pitch'][idx], mat['roll'][idx]])
    r = Rotation.from_euler('ZYX', angles).as_matrix()
    aw = mat['Aw'][idx]
    aw = aw/np.linalg.norm(aw,axis=1)[:,None]
    error = np.max(abs(r[:,2]-aw))
    assert error < 1e-5 and np.max(abs(r @ r.transpose(0,2,1)-np.eye(3))) < 1e-12
    print('maximum vertical discrepancy', error)
    gaps = np.array([float((y-x)/1000) for (x,_),(y,_) in zip(marks,marks[1:])])
    p,q = gaps[:-1], gaps[1:]
    w = .001+5/1495-5/1505
    assert min(gaps) > w
    chord = r[2:]-r[:-2]
    m = 5*(r[1:-1]-r[:-2]-(p/(p+q))[:,None,None]*chord)
    slack = 5*w*np.linalg.norm(chord,ord=2,axis=(1,2))/(p+q)+1e-6
    half = (p+w)*(q+w)/2
    tags = [{label for _,label in marks[i:i+3]} for i in range(68)]
    return m.transpose(0,2,1) @ m, slack, half, tags, positive


def verify(q, weights, lower):
    # Normalize again in exact arithmetic on the rounded input matrices.
    pairs = [(F(float(v)), a) for v,a in zip(weights,q) if v > 0]
    mass = sum(v for v,_ in pairs)
    def entry(i,j):
        return sum(v*F(float(a[i,j])) for v,a in pairs)/mass - (F(lower) if i==j else 0)
    a,b,c = (entry(0,k) for k in range(3))
    d,e,f = entry(1,1),entry(1,2),entry(2,2)
    assert a>0 and a*d>b*b and a*d*f+2*b*c*e > a*e*e+d*c*c+f*b*b


def bound(q):
    n = len(q)
    cuts = list(np.diagonal(q,axis1=1,axis2=2).T)
    for step in range(1,201):
        sol = linprog(np.r_[np.zeros(n),-1], A_ub=np.c_[-np.array(cuts),np.ones(len(cuts))],
                      b_ub=np.zeros(len(cuts)), A_eq=[np.r_[np.ones(n),0]], b_eq=[1],
                      bounds=[(0,None)]*n+[(None,None)],
                      options={'primal_feasibility_tolerance':1e-10,
                               'dual_feasibility_tolerance':1e-10})
        assert sol.success
        weights = np.maximum(sol.x[:-1],0)
        weights /= weights.sum()
        v,r = np.linalg.eigh(np.einsum('i,ijk->jk',weights,q))
        gap = sol.x[-1]-v[0]
        if gap < 1e-9:
            break
        cuts.append((r[:,0] @ q) @ r[:,0])
    lower = float(v[0])-1e-8
    verify(q,weights,lower)
    return lower, step, gap


def main(root):
    g,s,h,labels,series = matrices(root)
    assert np.array_equal(g,g.transpose(0,2,1))
    with (HERE/'gram.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('cap scope tests positive lower_min_m2 lower_max_m2 max_iterations max_lp_gap_m2'.split())
        for cap in (4,12):
            q = g-(s+cap*h)[:,None,None]**2*np.eye(3)
            for scope, tests in [('all',[q]),('omit',[q[[k not in x for x in labels]] for k in series])]:
                values, steps, gaps = zip(*(bound(x) for x in tests))
                out.writerow([cap,scope,len(values),sum(v>0 for v in values),
                              f'{min(values):.10f}',f'{max(values):.10f}',max(steps),f'{max(gaps):.3g}'])


if __name__ == '__main__':
    main(Path(sys.argv[1]))

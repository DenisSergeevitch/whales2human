"""Construct and recheck a bounded scalar projection on the full excerpt."""
from pathlib import Path
from itertools import product
import runpy
import sys
import numpy as np
from scipy.interpolate import CubicSpline
from scipy.optimize import linprog

HERE = Path(__file__).resolve().parent
magnetic = runpy.run_path(str(HERE/'magnetic.py'))


def witness(v,gaps):
    t = np.r_[0,np.cumsum(gaps)]
    f = CubicSpline(t,5*v,bc_type='natural')
    h = np.diff(t)[:,None]
    y = f(t)
    vel = f(t,1)
    b = np.stack([y[:-1],y[:-1]+h*vel[:-1]/3,y[1:]-h*vel[1:]/3,y[1:]])
    d = 3*np.diff(b,axis=0)/h
    a = 2*np.diff(d,axis=0)/h
    limits = (5,10,4)
    constraints = np.vstack([x.reshape(-1,3)/(bound-1e-5)
                             for x,bound in zip((b,d,a),limits)])
    A = np.vstack([constraints,-constraints])
    answers = []
    for c in product((-1,0,1),repeat=3):
        if not any(c):
            continue
        fit = linprog(-np.array(c)/np.linalg.norm(c),A,np.ones(len(A)),bounds=(-2,2))
        assert fit.success
        answers.append(fit.x)
    u = max(answers,key=np.linalg.norm)
    if np.linalg.norm(u)<=1:
        return 'inconclusive'
    u /= np.linalg.norm(u)
    assert np.max(A@u)<=1 and abs(np.linalg.norm(u)-1)<1e-10
    scalar = CubicSpline(t,5*v@u,bc_type='natural')
    peaks = []
    for order,bound in enumerate(limits):
        g = scalar.derivative(order)
        roots = g.derivative().roots(extrapolate=False)
        peak = np.max(abs(g(np.r_[t,roots[np.isfinite(roots)]])))
        assert peak<bound
        peaks.append(peak)
    return ' '.join(f'{x:.8f}' for x in [*u,*peaks])


if __name__ == '__main__':
    print('frame sampling x y z peak_m peak_m_s peak_m_s2')
    for name,mode,v,gaps,_ in magnetic['variants'](Path(sys.argv[1])):
        print(name,mode,witness(v,gaps))

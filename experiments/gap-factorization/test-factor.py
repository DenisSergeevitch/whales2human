"""Exhaustive and numerical controls for the distinct-phase estimator."""
from itertools import permutations, product
from pathlib import Path
from runpy import run_path

import numpy as np

core = run_path(str(Path(__file__).with_name("factor.py")))
evaluate = core["evaluate"]
B = core["PROJECTION"]
f = core["FREQ"]


def explicit(x):
    q = np.exp(1j*(x@B.T) @ f.transpose(0,2,1))
    ix = np.array(list(permutations(range(8))))
    a,b = q[:,ix,np.arange(8)].prod(-1).mean(1)
    return a-b


def difference(points,p):
    phases = np.exp(1j*(points@B.T) @ f.transpose(0,2,1))
    even,odd = (p@phases).prod(-1)
    assert abs((even-odd).imag)<1e-11
    return (even-odd).real


def examples():
    rng = np.random.default_rng(352331)
    x = rng.uniform(-.2,.3,(8,4))
    fit = evaluate(x,1)
    np.testing.assert_allclose(fit[0],explicit(x),atol=1e-12)
    line = x[:,[0]]+x[:,[2]]*np.arange(4)
    np.testing.assert_allclose(evaluate((x+line)[rng.permutation(8)],1),fit,atol=1e-12)
    points = np.array(list(product(range(3),repeat=4)))
    p = np.array([.15,.6,.25])[points].prod(1)
    a = difference(np.array([-.3,0,.5])[points],p)
    assert abs(a)<1e-13
    C = np.array([[1.,.5],[.5,1.]])
    assert np.allclose(f[0].T@f[0],f[1].T@f[1])
    d = -.5*((f@C)*f).sum((1,2))
    np.testing.assert_allclose(d[0],d[1])
    delta = np.pi/12
    shift = np.array([[0.,1.,-1.,0.],[0.,-1.,1.,0.]])
    actual = difference(shift*delta,np.ones(2)/2)
    pick = difference(np.log(1+shift*np.tanh(delta)),np.ones(2)/2)
    np.testing.assert_allclose([actual,pick],[-1/16]*2,atol=1e-12)
    print("Independent deviations",a,"Gaussian log difference",d[0]-d[1])
    print("Opposite shifts",actual,"third-click error",pick)


def simulation():
    rng = np.random.default_rng(352332)
    v = rng.choice([-.3,0.,.5],size=(10000,10,4),p=[.15,.6,.25])
    out = np.concatenate([evaluate(chunk,1) for chunk in np.array_split(v,40)])
    print("Distinct and plug-in means",out.mean(0))
    print("Monte Carlo standard errors",out.std(0,ddof=1)/np.sqrt(len(out)))


if __name__=="__main__":
    examples()
    simulation()

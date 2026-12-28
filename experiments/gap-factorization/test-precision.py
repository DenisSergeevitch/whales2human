"""Exhaustive two-point check and simulation for the overlap recursion."""
import math
from pathlib import Path
from runpy import run_path

import numpy as np

p = run_path(str(Path(__file__).with_name("precision.py")))
evaluate = p["core"]["evaluate"]
Law = p["Law"]
axis = np.array([0.,1.,-1.,0.])


def counts():
    law = Law(0,.2)
    for n in [8,10,18]:
        probs = np.array([math.comb(n,k)/2**n for k in range(n+1)])
        signs = np.where(np.arange(n)[None,:]<np.arange(n+1)[:,None],1.,-1.)
        vals = evaluate(signs[:,:,None]*np.arctanh(.2)*axis,1)[:,0]
        diff = probs@vals-float(law.mean)
        delta = probs@(vals**2)-(probs@vals)**2-law.variance(n)
        print(n,"two-point errors",diff,delta)
        assert max(abs(diff),abs(delta))<1e-12


def simulation(move):
    rng = np.random.default_rng(352334)
    law = Law(.10,move)
    x = .10*rng.standard_normal((10000,10,4))
    x += np.arctanh(move)*(2*rng.integers(2,size=(10000,10,1))-1)*axis
    vals = np.concatenate([evaluate(a,1)[:,0] for a in np.array_split(x,40)])
    variance = law.variance(10)
    mean = float(law.mean)
    # Use squared deviations from the known population mean.
    for raw,expected in [(vals,mean),((vals-mean)**2,variance)]:
        se = raw.std(ddof=1)/math.sqrt(len(raw))
        print(move,"observed",raw.mean(),"theory",expected,"SE",se,flush=True)
        assert abs(raw.mean()-expected)<5*se


if __name__=="__main__":
    counts()
    for move in [0.,.02,.2]:
        simulation(move)

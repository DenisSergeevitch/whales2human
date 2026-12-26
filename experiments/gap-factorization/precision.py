"""Exact design precision under the synthetic models in precision.md."""
import math
import sys
from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path

import numpy as np

core = run_path(str(Path(__file__).with_name("factor.py")))
F = core["FREQ"].astype(np.longdouble)
B = core["PROJECTION"].astype(np.longdouble)
SHIFT = np.array([0,1,-1,0])
LD = np.longdouble


class Law:
    def __init__(self,scale,move):
        self.scale = LD(scale)
        self.amplitude = np.arctanh(LD(move))
        self.mean = self.phi(F[0]).prod()-self.phi(F[1]).prod()
        self.total = self.coupling(0,0)+self.coupling(1,1)-2*self.coupling(0,1)

    def phi(self,f):
        v = f@B
        return np.exp(-.5*self.scale**2*(v*v).sum(-1))*np.cos(self.amplitude*(v@SHIFT))

    def coupling(self,a,b):
        # A row in left slot i can appear in at most one right slot.
        u,v = F[a],F[b]
        joint = self.phi(u[:,None]+v)
        w = np.zeros(256,dtype=LD)
        w[0] = 1
        for i,first in enumerate(self.phi(u)):
            new = w*first
            for j,masks in enumerate(core["SHIFT"]):
                new[masks+(1<<j)] += w[masks]*joint[i,j]
            w = new
        for j,masks in enumerate(core["SHIFT"]):
            w[masks] *= self.phi(v[j])
        return np.array([sum(w[i] for i in range(256) if i.bit_count()==k) for k in range(9)])

    def variance(self,n):
        # Each particular matching with k shared slots has this probability.
        weight = np.array([math.perm(n-8,8-k) for k in range(9)],dtype=LD)/LD(math.perm(n,8))
        count = [math.comb(8,k)**2*math.factorial(k) for k in range(9)]
        assert abs(weight@count-1)<1e-14
        result = self.total@weight-self.mean**2
        assert result>=-1e-14
        return float(max(result,0))


def weights(path,archive):
    cells = core["groups"](path,archive)
    dates = defaultdict(list)
    for (d,_,label),data in cells.items():
        if label is not None:
            dates[d].append(len(data))
    units = {d:("2015-03-31" if archive=="S01" and d=="2015-04-01" else d) for d in dates}
    size = Counter(units.values())
    out = [(n,1/len(size)/size[units[d]]/len(values)) for d,values in dates.items() for n in values]
    assert abs(math.fsum(w for n,w in out)-1)<1e-12
    return out


def report(roster):
    baseline = None
    for move in (0.,.02,.20):
        model = Law(.10,move)
        mean = float(model.mean)
        var = math.fsum(w*w*model.variance(n) for n,w in roster)
        print("move",move,"mean",mean,"sd",math.sqrt(var))
        if move==0.:
            baseline = var
            assert abs(mean)<1e-14
        else:
            print("separation",abs(mean)/math.sqrt(max(baseline,var)),
                  "Cantelli limits",*(v/(v+mean**2/4) for v in (baseline,var)))


if __name__=="__main__":
    for key,path in zip(("S02","S01"),sys.argv[1:],strict=True):
        print(key)
        report(weights(path,key))

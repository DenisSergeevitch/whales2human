"""Independent integer programs, using printed rows directly. See plan.md."""
import csv
from pathlib import Path
import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp

root = Path(__file__).resolve().parent
with (root.parent / "w04-transfer-cases.csv").open() as f:
    rows = [r for r in csv.DictReader(f) if r["peer_codas"]]
days = sorted(set((r["date"],r["location"]) for r in rows))
d = len(days)


def program(binary, arm, grouped=False):
    original, amounts, effects = {}, {}, {}
    for r in rows:
        day = days.index((r["date"],r["location"]))
        ref = list(zip(r["peer_codas"].split(),map(int,r["peer_clicks"].split())))
        for label,k,v in [("S",r["coda"],int(r["clicks"]))]+[("M",u,v) for u,v in ref]:
            kind = int(label=="M")
            original.setdefault(k, [day,kind,v])
            amounts[k] = amounts.get(k,0)+(6//len(ref) if kind else 6)
    base = np.zeros((2,d))
    for k,(i,b,v) in original.items():
        base[b,i] += amounts[k]*(v>=7)
        harmful = (v<7 if b else v>=7) and (binary or v==7-b)
        if "SM"[b] in arm and harmful:
            group = "/".join(days[i]) if grouped else k
            effects.setdefault(group,np.zeros((2,d)))[b,i] += amounts[k]*(1 if b else -1)
    names = sorted(effects)
    n = len(names)
    # The last column is a fixed one. Other variables mark edited labels
    # followed by positive and negative date signs.
    data = np.zeros((2,d,n+2*d+1))
    data[:,:,:n] = np.stack([effects[k] for k in names], axis=-1)
    data[:,:,-1] = base
    O,E = data
    excess = O-E
    P,N = np.eye(n+2*d+1)[n:-1].reshape(2,d,-1)
    unit = np.eye(n+2*d+1)[-1]
    c = np.r_[np.ones(n),np.zeros(2*d+1)]
    constraints = [LinearConstraint(excess-200*P,-199,0), LinearConstraint(-excess-200*N,-199,0)]
    # Integer inequalities are all of form quantity >= 0.
    tests = [[O.sum(0)-2*E.sum(0)], [excess.sum(0)-18*unit],
             [excess.sum(0)-v-unit for v in excess],[(P-N).sum(0)-unit]]

    def solve(A,verify=False):
        r = milp(-c if verify else c, integrality=np.ones_like(c), bounds=Bounds(unit,1),
                 constraints=constraints+[LinearConstraint(np.stack(A),0,np.inf)],
                 options={"mip_rel_gap":0.})
        if r.status==2:
            return "unreachable"
        assert r.success
        return n+round(r.fun) if verify else round(r.fun)

    thresholds = [min((solve([-v-unit]) for v in conditions),
                      key=lambda v:999 if v=="unreachable" else v) for conditions in tests]
    print(arm,"day" if grouped else "label",*thresholds)
    if arm=="SM" and not grouped:
        required=solve(sum(tests,[]),True)
        print("required",required)
        cert = (root/"result.txt").read_text().split("minimum clean checks ")[1+int(binary)].split(" ->")[0].split()
        ids = set(cert[1:])
        assert int(cert[0])==len(ids)==required and ids<=set(names)
        simulated = base+sum(effects[k] for k in names if k not in ids)
        a,b = simulated
        g = a-b
        assert a.sum()>=2*b.sum() and g.sum()>=18 and g.sum()>max(g) and np.sign(g).sum()>0


for binary in (False,True):
    print("binary" if binary else "one click")
    for arm in ["SM","S","M"]:
        program(binary,arm)
    program(binary,"SM",True)

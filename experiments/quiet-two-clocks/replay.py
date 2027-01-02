#!/usr/bin/env python3
"""Replay the frozen two-clock audit. Stdlib for exact population; NumPy for studies."""
import argparse
import csv
import hashlib
import io
import math
import sys
from itertools import product
from pathlib import Path
from statistics import NormalDist

HOME = Path(__file__).resolve().parent
HORIZON = 30.0
LAM = (.008, .060)
LAW = {"off": ((0., 0.), (0., 0.)),
       "flat": ((.050, .050), (.010, .010)),
       "high": ((.012, .090), (.010, .010)),
       "low": ((.090, .012), (.010, .010))}
STUDIES = 2000
TOL = 1e-10


def exposure(rate):
    return -math.expm1(-HORIZON * rate) / rate if rate else HORIZON


def population(law, k, b):
    # Arm order: cue, control. Race cause probability = its rate * E[first time].
    tr = aux = horizon = 0.
    own_r, own_x, net, win = ([0., 0.] for _ in range(4))
    state_time = [[0., 0.] for _ in range(2)]
    state_count = [[0., 0.] for _ in range(2)]
    for z in product(range(2), repeat=2):
        mass = (k if z[0] == z[1] else 1.-k)/2
        if not mass:
            continue
        r = (b*LAM[z[0]], LAM[z[1]])
        x = tuple(LAW[law][a][z[a]] for a in range(2))
        joint_t = exposure(sum(r) + sum(x))
        h = math.exp(-HORIZON*(sum(r)+sum(x)))
        assert abs(h + joint_t*(sum(r)+sum(x))-1) < TOL
        tr += mass*joint_t
        horizon += mass*h
        ea = [exposure(r[a] + x[a]) for a in range(2)]
        aux += mass * (sum(ea) - 2*joint_t)
        for a in range(2):
            assert abs((r[a]+x[a])*ea[a]+math.exp(-HORIZON*(r[a]+x[a]))-1)<TOL
            win[a] += mass*r[a]*joint_t
            state_time[a][z[a]] += mass*joint_t
            state_count[a][z[a]] += mass*r[a]*joint_t
            own_r[a] += mass*r[a]*ea[a]
            own_x[a] += mass*x[a]*ea[a]
            net[a] += mass * -math.expm1(-HORIZON*r[a])
    d = (win[0]-win[1])/tr
    hazard = sum((state_count[0][i]/state_time[0][i] -
                  state_count[1][i]/state_time[1][i])/2 for i in range(2))
    F = own_r[0]-own_r[1]
    G = net[0]-net[1]
    C = (F-own_x[1], F+own_x[0])
    J = (win[0]-(1.-horizon), (1.-horizon)-win[1])
    out = dict(law=law,k=k,b=b,j_seconds=tr,j_stop_early=1-horizon,extra_seconds=aux,
               j_wins_1=win[0],j_wins_0=win[1],j_delta_rate=d,standard_delta_rate=hazard,
               f1=own_r[0],f0=own_r[1],f_delta=F,x1=own_x[0],x0=own_x[1],
               g1=net[0],g0=net[1],g_delta=G,j_lo=J[0],j_hi=J[1],
               c_lo=C[0],c_hi=C[1],width_gain=J[1]-J[0]-(C[1]-C[0]))
    assert abs(hazard-(b-1)*sum(LAM)/2) < TOL
    assert J[0]-TOL <= C[0] <= G+TOL and G-TOL <= C[1] <= J[1]+TOL
    assert abs((C[1]-C[0])-sum(own_x)) < TOL
    if law=="off":
        assert max(abs(v-G) for v in C) < TOL
    if b==1 and (law in ("flat","off") or k==1):
        assert abs(d) < TOL
    return out


def wilson(s, n):
    z = NormalDist().inv_cdf(.995)
    p=s/n
    scale=1+z*z/n
    center=(p+z*z/(2*n))/scale
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/scale
    return max(0.,center-half), min(1.,center+half)


def studies(law,b,n,fingerprints):
    import numpy as np
    target=population(law,.5,b)
    seed=2027010200 + 100*("high","low").index(law) + 10*(b-1) + (n==768)
    rng=np.random.Generator(np.random.PCG64(seed))
    pad=math.sqrt(2*math.log(2/.05)/n)
    totals={l:dict(cover_region=0,cover_truth=0,positive=0,negative=0) for l in ("j","c")}
    digest=hashlib.sha256()  # Post-score check requested by the independent reader.
    for _ in range(STUDIES):
        u=rng.random((n,6))
        z1,z0=(u[:,i]<.5 for i in range(2))
        rt1=np.where(z1,LAM[1],LAM[0])*b
        rt0=np.where(z0,LAM[1],LAM[0])
        mu1,mu0=LAW[law]
        rates=np.column_stack((rt1,rt0,np.where(z1,mu1[1],mu1[0]),np.where(z0,mu0[1],mu0[0])))
        clocks=-np.log1p(-u[:,2:])/rates
        r1,r0,x1,x0=clocks.T
        early=(clocks.min(axis=1)<HORIZON)
        winner=clocks.argmin(axis=1)
        # One contribution per PAIR, not two independent arms.
        jlo=(early & (winner==0)).astype(int)-early.astype(int)
        jhi=early.astype(int)-(early & (winner==1))
        f1=((r1<x1)&(r1<=HORIZON))
        f0=((r0<x0)&(r0<=HORIZON))
        c1=((x1<r1)&(x1<=HORIZON))
        c0=((x0<r0)&(x0<=HORIZON))
        clo=f1.astype(int)-(f0|c0).astype(int)
        chi=(f1|c1).astype(int)-f0.astype(int)
        assert np.all((jlo<=clo)&(clo<=chi)&(chi<=jhi))
        counts=(jlo.sum(),jhi.sum(),clo.sum(),chi.sum())
        digest.update(np.asarray(counts,dtype="<i4").tobytes())
        for l,lo,hi in (("j",jlo,jhi),("c",clo,chi)):
            left=max(-1.,lo.mean()-pad)
            right=min(1.,hi.mean()+pad)
            d=totals[l]
            d["cover_region"]+=int(left<=target[l+"_lo"] and right>=target[l+"_hi"])
            d["cover_truth"]+=int(left<=target["g_delta"]<=right)
            d["positive"]+=int(left>0)
            d["negative"]+=int(right<0)
    fingerprints.append(dict(seed=seed,study_count=STUDIES,counts_sha256=digest.hexdigest()))
    for l,d in totals.items():
        for metric,count in d.items():
            wlo,whi=wilson(count,STUDIES)
            yield dict(law=law,k=.5,b=b,n=n,seed=seed,ledger=l,metric=metric,
                       count=count,studies=STUDIES,fraction=count/STUDIES,
                       wilson99_lo=wlo,wilson99_hi=whi,hoeffding_pad=pad)


def csv_text(rows):
    buf=io.StringIO()
    w=csv.DictWriter(buf,fieldnames=list(rows[0]),lineterminator="\n")
    w.writeheader()
    for r in rows:
        w.writerow({c:(f"{v:.12f}" if isinstance(v,float) else v) for c,v in r.items()})
    return buf.getvalue()


def gates(rows):
    selected={(r["law"],r["b"]):r for r in rows if r["k"]==.5}
    hi,lo=(selected[(l,1)] for l in ("high","low"))
    out=["mechanics: PASS (16 exact laws)"]
    for name,decision in (
        ("joint directions and absolute margins, high + low nulls",
         hi["j_delta_rate"]<-.00025 and lo["j_delta_rate"]>.00025),
        ("own before-outside risk falls in both nulls, net unchanged",
         all(r["f_delta"]<0 and abs(r["g_delta"])<TOL for r in (hi,lo))),
        ("two null width gains >= .20", all(r["width_gain"]>=.20 for r in (hi,lo))),
        ("positive C lower bounds in BOTH rate-doubling informative laws",
         all(selected[(l,2)]["c_lo"]>0 for l in ("high","low")))):
        out.append(f"{name}: {'PASS' if decision else 'FAIL'}")
    return "\n".join(out)+"\n"


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check",action="store_true",help="compare to committed files; no writes")
    parser.add_argument("--population-only",action="store_true",help="no NumPy needed")
    opt=parser.parse_args()
    rows=[population(l,k,b) for l,k,b in product(LAW,(.5,1.),(1,2))]
    output={"population.csv":csv_text(rows),"gates.txt":gates(rows)}
    if not opt.population_only:
        fingerprints=[]
        sims=[s for l,b,n in product(("high","low"),(1,2),(192,768)) for s in studies(l,b,n,fingerprints)]
        output["fingerprints.csv"]=csv_text(fingerprints)
        output["studies.csv"]=csv_text(sims)
    for name,body in output.items():
        if opt.check:
            if (HOME/name).read_bytes()!=body.encode("utf-8"):
                sys.exit(f"Mismatch: {name}")
        else:
            (HOME/name).write_bytes(body.encode("utf-8"))
    print(output["gates.txt"],end="")
    print(("Verified " if opt.check else "Wrote ")+", ".join(output))


if __name__=="__main__":
    main()

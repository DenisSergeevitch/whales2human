"""Coherent donor timing decoys; exploratory reuse, not a permutation p-value."""
import argparse
import csv
from collections import Counter
import hashlib
from pathlib import Path
import numpy as np
from buzz_issue_gates import collect
from buzz_time_direction import get_sequence, PAIRS, fit, weights_mse
from buzz_rdx import read_table

PINS = {
    "buzz_issue_gates.py": "2f6a397e54ae050fc92becfeb8991797025fdbc784dcfbb3b4443b8052aaa1ba",
    "buzz_time_direction.py": "68d9d9d26dce7dafd4e06351b5fa9f8e4968f40bacfd968fd6e3f21719769fa1",
    "buzz_rdx.py": "eeef8d547b107c13b0052360e4b9e401fdaa4722a81a290ef91368ad9184664b",
}
DRAWS = 200
SEED = 20261222

def make_runs(seq):
    """Native valid deep minute runs; no bridging invalid intervals."""
    ids = np.flatnonzero(seq["valid"] & (seq["depth_first"] >= 100))
    groups = np.split(ids, np.flatnonzero(
        (np.diff(ids) != 1) | (np.abs(np.diff(seq["datetime"][ids]) - 60) > .001)
    )+1)
    return [g for g in groups if len(g)]

def prepare(table, scored):
    runs, locations, kept, indices, exclusions = [], {}, [], [], Counter()
    for tags in PAIRS.values():
        for tag in tags:
            seq = get_sequence(table, tag)
            for run in make_runs(seq):
                rid = len(runs)
                flags = seq["BUZZ_pres"][run].astype(int)
                runs.append((tag, flags))
                for pos, index in enumerate(run):
                    locations[tag, int(seq["row"][index])] = (rid, pos)
    for e in scored:
        loc = locations.get((e["donor"], e["Prow"]))
        why = "kept"
        if loc is None or loc[1] < 3:
            why = "not_same_deep_valid_run"
        elif len(runs[loc[0]][1]) < 20:
            why = "run_under_20"
        exclusions[e["pair"], e["recipient"], e["past"], why] += 1
        if why != "kept":
            continue
        kept.append(e)
        indices.append(loc)
    # Compact run IDs and deterministic tag/time order.
    used = sorted({rid for rid, pos in indices})
    remap = {rid: i for i, rid in enumerate(used)}
    return kept, [runs[r] for r in used], [(remap[r], p) for r,p in indices], exclusions

def arrays(rows):
    return (np.array([e["joint"] for e in rows]),
            np.array([e["own"] for e in rows]),
            np.array([e["past"] for e in rows]),
            np.array([e["y"] for e in rows]),
            np.array([e["pair"] for e in rows]),
            np.array([e["recipient"] for e in rows]))

def reconstruct(joint, indices, runs, shifts):
    shifted = []
    for (_, flags), lag in zip(runs, shifts):
        roll = np.roll(flags, lag)
        # Exact count and lag-one circular transition counts for each run.
        assert roll.sum() == flags.sum()
        assert np.array_equal(
            np.bincount(2*roll+np.roll(roll, 1), minlength=4),
            np.bincount(2*flags+np.roll(flags, 1), minlength=4))
        shifted.append(roll)
    x = joint.copy()
    cue = np.empty(len(indices), dtype=int)
    seams = 0
    for i, (rid, p) in enumerate(indices):
        v = shifted[rid]
        x[i,18] = v[p-1]
        x[i,19] = np.mean(v[p-3:p])
        cue[i] = v[p]
        start = (p-3-shifts[rid]) % len(v)
        seams += start+3 >= len(v)
    return x, cue, seams

def predict(x, y, pairs, alternative=False):
    pred = np.empty(len(y))
    slopes = []
    for pair in PAIRS:
        tr, te = pairs != pair, pairs == pair
        z = x[tr]
        mu, sd = z.mean(0), z.std(0)
        sd[sd == 0] = 1
        z = (z-mu)/sd
        yy = y[tr]-y[tr].mean()
        if alternative:
            beta = np.linalg.lstsq(np.vstack([z, np.eye(x.shape[1])]),
                                   np.r_[yy, np.zeros(x.shape[1])], rcond=None)[0]
        else:
            beta = np.linalg.solve(np.einsum("ni,nj->ij", z,z)+np.eye(x.shape[1]),
                                   np.einsum("ni,n->i", z,yy))
        pred[te] = y[tr].mean()+((x[te]-mu)/sd)@beta
        slopes.append(float(beta[-1]))
    return pred, slopes

def losses(pred, y, pairs, rec):
    return np.array([np.mean([np.mean((pred[(pairs==p)&(rec==b)]-
                  y[(pairs==p)&(rec==b)])**2) for b in np.unique(rec[pairs==p])])
                  for p in PAIRS])

def gain(base, plus):
    return 1-np.sqrt(np.mean(plus)/np.mean(base))

def models(joint,cue,y,pairs,rec,check=False):
    b,_ = predict(joint,y,pairs)
    x = np.column_stack([joint,cue])
    p,slopes = predict(x,y,pairs)
    if check:
        for xx, pred in ((joint,b),(x,p)):
            alt,_ = predict(xx,y,pairs,alternative=True)
            np.testing.assert_allclose(alt,pred,rtol=0,atol=1e-8)
    bm,pm=losses(b,y,pairs,rec),losses(p,y,pairs,rec)
    return b,p,bm,pm,slopes

def replay(rows, label, check=False):
    j,o,c,y,p,r=arrays(rows)
    b,z,bm,pm,slopes=models(j,c,y,p,r,check)
    own,_=predict(o,y,p)
    persistence=np.array([e["last"] for e in rows])
    rmse=[np.sqrt(np.mean(losses(a,y,p,r))) for a in (own,persistence,b,z)]
    if check:
        # Original implementation, independently fitted and weighted.
        for pair in PAIRS:
            train=[e for e in rows if e["pair"]!=pair]
            for key, target in (("joint",b),("past",z)):
                predictor,_=fit(train,key)
                for i in np.flatnonzero(p==pair):
                    np.testing.assert_allclose(predictor(rows[i]),target[i],rtol=0,atol=1e-8)
        cp=[dict(e,b=float(bb),z=float(zz)) for e,bb,zz in zip(rows,b,z)]
        np.testing.assert_allclose([weights_mse(cp,"b"),weights_mse(cp,"z")],
                                   [np.mean(bm),np.mean(pm)],rtol=0,atol=1e-8)
    print(label,len(rows),"own persistence joint plus RMSE",*[f"{v:.9f}" for v in rmse],
          "gain",f"{gain(bm,pm):.9f}")
    return b,z,bm,pm,slopes,rmse

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data",type=Path)
    parser.add_argument("--details",type=Path,required=True)
    parser.add_argument("--decoys",type=Path,required=True)
    a=parser.parse_args()
    for name,pin in PINS.items():
        assert hashlib.sha256(Path(__file__).with_name(name).read_bytes()).hexdigest()==pin
    table=read_table(a.data)
    issued,_=collect(table)
    scored=[e for e in issued if e["y"] is not None]
    assert len(issued)==1767 and len(scored)==1766
    rows,runs,indices,exclusions=prepare(table,scored)
    print("issued scored kept excluded",len(issued),len(scored),len(rows),len(scored)-len(rows))
    for k,n in sorted(exclusions.items()):
        print("eligibility",*k,n)
    print("used runs / lengths / flags",len(runs),min(len(f) for _,f in runs),
          max(len(f) for _,f in runs),sum(len(f) for _,f in runs),sum(f.sum() for _,f in runs))
    j,o,c,y,p,r=arrays(rows)
    checkj,checkc,seams=reconstruct(j,indices,runs,[0]*len(runs))
    np.testing.assert_array_equal(j,checkj)
    np.testing.assert_array_equal(c,checkc)
    assert seams==0
    replay(scored,"parent",True)
    base,plus,bm,pm,slopes,rmse=replay(rows,"restricted actual",True)
    real=gain(bm,pm)
    support=[]
    for i,pair in enumerate(PAIRS):
        sel=p==pair
        count=int(sel.sum()); pos=int(c[sel].sum())
        support.append(count>=30 and min(pos,count-pos)>=5)
        print("PAIR",pair,"rows flags",count,pos,"joint plus RMSE",
              np.sqrt(bm[i]),np.sqrt(pm[i]),"gain",gain(bm[i:i+1],pm[i:i+1]),
              "slope",slopes[i])
    omissions=[gain(np.delete(bm,i),np.delete(pm,i)) for i in range(len(PAIRS))]
    largest=int(np.argmax([np.sum(p==pair) for pair in PAIRS]))
    print("omit one gains",omissions,"largest",list(PAIRS)[largest])
    rng=np.random.default_rng(SEED)
    decoys=[]
    for d in range(DRAWS):
        shifts=[int(rng.integers(4,len(f)-3)) for _,f in runs]
        x,flag,seams=reconstruct(j,indices,runs,shifts)
        b,z,b0,p0,_=models(x,flag,y,p,r,check=d==0)
        if d==0:  # Independent parent implementation on first decoy as well.
            synthetic=[dict(e,joint=xx,past=int(v)) for e,xx,v in zip(rows,x,flag)]
            for pair in PAIRS:
                train=[e for e in synthetic if e["pair"]!=pair]
                for key,target in (("joint",b),("past",z)):
                    predictor,_=fit(train,key)
                    for i in np.flatnonzero(p==pair):
                        np.testing.assert_allclose(predictor(synthetic[i]),target[i],rtol=0,atol=1e-8)
        decoys.append((d,gain(b0,p0),float(np.sqrt(np.mean(b0))),
                       float(np.sqrt(np.mean(p0))),seams,int(flag.sum())))
    g=np.array([q[1] for q in decoys]); q95=float(np.quantile(g,.95,method="higher"))
    print("decoy min median q95 max >=actual",g.min(),np.median(g),q95,g.max(),int(np.sum(g>=real)))
    print("decoy seam windows",sum(q[4] for q in decoys),"of",len(rows)*DRAWS,
          "cue positives range",min(q[5] for q in decoys),max(q[5] for q in decoys))
    ok=(real>=.05 and real>q95 and sum(bm>pm)>2 and sum(s>0 for s in slopes)>2
        and omissions[largest]>0 and rmse[3]<min(rmse[:2]))
    print("VERDICT", "INCONCLUSIVE" if not all(support) else "CANDIDATE" if ok else "FAILED",
          "support",support,"positive pair gains",int(sum(bm>pm)))
    # Source-locator-only miss examples; full local details for verification.
    diff=(plus-y)**2-(base-y)**2
    for i in np.argsort(-diff)[:5]:
        e=rows[i]
        print("worst",e["pair"],e["recipient"],e["Brow"],e["Prow"],e["Bnext"],
              e["past"],y[i],base[i],plus[i],diff[i])
    with a.details.open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["pair","recipient","Brow","Prow","Bnext","flag","y","joint","plus","incremental_sq_error"])
        for i,e in enumerate(rows):
            w.writerow([e[k] for k in ("pair","recipient","Brow","Prow","Bnext","past")]+[y[i],base[i],plus[i],diff[i]])
    with a.decoys.open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["draw","gain","joint_rmse","plus_rmse","seams","cue_positives"]);w.writerows(decoys)
    print("CHECKS PASS: zero-shift, count and circular lag-one invariance, augmented ridge, parent replay, weights")

if __name__=="__main__":
    main()

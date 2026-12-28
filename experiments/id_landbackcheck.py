"""Reconstruct direction sets and check the reciprocal veto with quaternions."""
from collections import Counter
import csv
from fractions import Fraction
import json
from pathlib import Path
from runpy import run_path
import sys
import numpy as np

HERE = Path(__file__).resolve().parent


def read(name):
    with (HERE/name).open() as f:
        return list(csv.DictReader(f))


def choice(dist,ids,limit=180):
    order = sorted(ids,key=dist.__getitem__)
    if not order or dist[order[0]]>limit:
        return None
    if len(order)>1 and dist[order[1]]-dist[order[0]]<=1e-10:
        return None
    return order[0]


def decisions(r,q,limit,left,right):
    x = np.array([v for v,_ in left])
    y = np.array([v for v,_ in right])
    i,j = r["i"],r["j"]
    assert np.allclose(x[i],r["x"],atol=1e-9,rtol=0)
    assert np.allclose(y,r["ys"],atol=1e-9,rtol=0)
    s,v = q[0],q[1:]
    z = x+2*np.cross(v,s*x+np.cross(v,x))
    # Unit-vector chord distance gives the angle without a cosine inversion.
    angles = np.rad2deg(2*np.arcsin(np.clip(np.linalg.norm(z[:,None]-y,axis=2)/2,0,1)))
    out = Counter(n=1)
    for delete in (False,True):
        ids = [k for k in range(len(y)) if not delete or k!=j]
        k = choice(angles[i],ids,limit)
        key = "sub" if delete else "held" if k is None else "correct" if k==j else "wrong"
        if delete and k is None:
            continue
        out["one_"+key] += 1
        if k is not None and choice(angles[:,k],range(len(x)))==i:
            out["back_"+key] += 1
        elif not delete:
            out["back_held"] += 1
    return out


def evaluate(folder):
    m = run_path(str(HERE/"id_bandnull_approach.py"))
    verify = run_path(str(HERE/"id_landverify.py"))
    beam = run_path(str(HERE/"id_landbeam.py"))
    data = (folder/"roster.json").read_bytes()
    assert beam["check_roster"](data)==beam["DIGEST"]
    early = json.loads(data)
    late = json.loads((folder/"turn.json").read_bytes())
    assert all(r["day"]>="2019-11-05" for r in late)
    backup = sorted(b for *_,b in verify["replay"](early))
    assert len(backup)==102
    cutoff = max(d for d in backup if d<backup[10])
    print("Transfer limit",cutoff)
    reference = {r["day"]:r for r in read("id-landcal.csv") if r["day"].startswith("2019")}
    reference.update({r["date"]:r for r in read("id-landforward.csv")
                      if r["fit"]=="fixed" and r["date"].startswith("2019")})
    windows = {(a,b,t):(u,v) for t,a,u,b,v in m["windows"]()}
    for phase,pool in (("early",early),("later",late)):
        tests = {}
        for r in sorted(pool,key=lambda z:(z["t"],z["i"])):
            if len(r["ys"])>=2:
                tests.setdefault((r["a"],r["b"]),r)
        assert len(tests)==(102 if phase=="early" else 30)
        days = sorted({r["day"] for r in tests.values()})
        records = []
        for day in days:
            held = [r for r in pool if r["day"]==day]
            a,b = ({r[k] for r in held} for k in ("a","b"))
            train = [r for r in early if r["a"] not in a and r["b"] not in b]
            if phase=="later":
                assert len(train)==len(early)
            q = verify["rotation"](train)
            limit = cutoff if phase=="later" else float(reference[day]["cutoff_deg"])
            for (p,t),r in tests.items():
                if r["day"]!=day:
                    continue
                u,v = windows[p,t,r["t"]]
                left = m["groups"](*m["early"](m["A"],p,u))
                right = m["groups"](*m["early"](m["B"],t,v))
                records.append((day,len(left),decisions(r,q,limit,left,right)))
            total = sum((c for d,n,c in records if d==day),Counter())
            expected = reference[day]
            assert [total[k] for k in ("n","one_correct","one_wrong","one_held","one_sub")]==[
                int(expected[k]) for k in ("queries","correct","wrong","held","substitute")]
        subsets = {"all":records,"single":[r for r in records if r[1]==1],
                   "multiple":[r for r in records if r[1]>1]}
        for d in days:
            subsets[d] = [r for r in records if r[0]==d]
            subsets["omit-"+d] = [r for r in records if r[0]!=d]
        for label,subset in subsets.items():
            total = sum((c for d,n,c in subset),Counter())
            rand = Fraction()
            for day in days:
                part = sum((c for d,n,c in subset if d==day),Counter())
                kept = part["n"]-part["back_held"]
                issued = part["n"]-part["one_held"]
                if issued:
                    rand += Fraction(kept*part["one_correct"],issued)
            fields = "n one_correct one_wrong one_held one_sub back_correct back_wrong back_held back_sub"
            yield dict(phase=phase,subset=label,**{k:total[k] for k in fields.split()},
                       random_correct=f"{float(rand):.6f}")


if __name__=="__main__":
    rows = list(evaluate(Path(sys.argv[1])))
    with (HERE/"id-landbackcheck.csv").open("w",newline="") as out:
        writer = csv.DictWriter(out,rows[0].keys(),lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)

"""Independent recount using Decimal time, independent grouping and pairwise contrasts.

No analysis modules, case files or reported values are used to produce targets.
The results under test are opened in compare() after reconstruction.
"""
from collections import defaultdict, Counter
import csv
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations, product
import json
from math import log, prod
from pathlib import Path

import numpy as np

HERE = Path.cwd()
PAD = D("0.15")
DELAY = D("3.15")


def original(file, digest):
    b = (HERE / "input" / file).read_bytes()
    if sha256(b).hexdigest() != digest:
        raise ValueError("Unexpected data")
    return csv.DictReader(b.decode("utf-8-sig").splitlines())


def time(x):
    return D(x or 0).quantize(D("1e-9"))


def obtain():
    settings = original("deployments.csv","a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee")
    live = {"sw"+r["tag"][-4:]: (time(r["on_whale_s"]),time(r["off_whale_s"])) for r in settings}
    source = original("S19A.csv","17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856")
    tags, competitors = defaultdict(list), defaultdict(list)
    for line,r in enumerate(source,2):
        tag = r["Tag"]
        if r["Focal"] == "":
            assert tag=="sw133b"
            continue
        r["key"] = line
        r["day"] = "-".join(reversed(r["Date"].replace("מרץ","03").replace("מאי","05").split("-")))
        r["time"] = time(r["TsTo"])
        r["ic"] = [time(r["ICI"+str(j)]) for j in range(1,41)]
        r["until"] = r["time"] + max(sum(r["ic"]),time(r["Duration"]))
        tags[tag].append(r)
        if r["Focal"] == "1.0":
            competitors[r["day"],r["nClicks"]].append(r)
    clash = set()
    for calls in competitors.values():
        for r,q in combinations(calls,2):
            if r["Tag"]!=q["Tag"] and all(abs(x-y)<=D(".002") for x,y in zip(r["ic"],q["ic"])):
                clash.update((r["key"],q["key"]))

    def eligible(a):
        return (a["guy_coda_type"]=="1+1+3" and a["nClicks"]=="5" and
                all(x>0 for x in a["ic"][:4]) and set(a["ic"][4:])=={D(0)})

    def ratio(a):
        i,j,k,m = a["ic"][:4]
        return (i+j)/(k+m)

    pairs, risk, attrition = [],{},Counter()
    for tag in sorted(tags):
        seq = sorted(tags[tag],key=lambda q:(q["time"],q["key"]))
        intervals = {}
        # Build blocks of overlapping [start,end+60] intervals on the tag.
        for r in seq:
            if not intervals or r["time"] > reach:
                block = (tag,len(intervals)+1)
                intervals[block] = []
                reach = r["until"]+60
            reach = max(reach,r["until"]+60)
            intervals[block].append(r)
        first,last = live[tag]
        for block,seq in intervals.items():
            speakers = [r for r in seq if r["Focal"]=="1.0"]
            foreign = [r for r in seq if r["Focal"]=="0.0"]
            def overlap(c):
                return any(not (f["until"] < c["time"] or f["time"] > c["until"]) for f in foreign)
            for a,b in zip(speakers,speakers[1:]+[None]):
                if (a["key"] in clash or not eligible(a) or
                        not first<=a["time"]<=a["until"]<=last):
                    continue
                attrition["eligible_A"] += 1
                def before(xs):
                    return sum(x["time"]>=first and 0 < a["time"]-x["time"] <= 10 for x in xs)
                recent = before(foreign)
                active = before(speakers)
                obvious = overlap(a)
                gap = b["time"]-a["until"] if b else D("Infinity")
                x = int(all(f["time"]<=a["until"] or f["time"]>a["until"]+3 for f in foreign))
                if not recent:
                    attrition["no_recent_other"]+=1
                elif obvious:
                    attrition["overlap_A_after_recent"]+=1
                elif gap <= DELAY:
                    attrition["early_return"]+=1
                elif not [r for r in seq if DELAY < r["time"]-a["until"] and r["time"]<=last]:
                    attrition["no_followup_marker_or_off_tag"]+=1
                else:
                    attrition["risk_set"]+=1
                    if gap > 30:
                        choice="no_return_by_30"
                    elif b["until"]>last or b["key"] in clash:
                        choice="uncertain_B"
                    else:
                        choice="repeat" if eligible(b) else "other_type_or_count"
                    risk[a["key"]]=(x,choice)
                if (not 0<gap<=30 or b["key"] in clash or not eligible(b) or b["until"]>last):
                    continue
                unmarked = int(all(f["time"]<=a["time"]+PAD or f["time"]>=b["time"]-PAD for f in foreign))
                within = any(a["until"]+3 < f["time"] < b["time"]-PAD for f in foreign)
                initial = log(ratio(a))
                pause = log(gap+1)
                duration = log(sum(a["ic"]))
                z_old = [initial, initial**2, pause, pause**2, duration, log(a["time"]-seq[0]["time"]+1)]
                z_new = [initial, pause, duration, log(1+active), log(1+recent)]
                pairs.append(dict(key=(a["key"],b["key"]),y=log(ratio(b)/ratio(a)),block=block,
                                  z=z_new,old_z=z_old,date=a["day"],name=a["Name"],gap=gap,
                                  old=unmarked,x=x if gap>DELAY else None,activity=recent,own=active,
                                  ov_a=int(obvious),ov_b=int(overlap(b)),late=int(within),
                                  fragment=(a["REC"],a["Bout"])==(b["REC"],b["Bout"])))
    return pairs,risk,attrition


def grouped(cases):
    blocks = defaultdict(list)
    for c in cases:
        blocks[c["block"]].append(c)
    return blocks


def estimate(cases,flag="x",cov="z",short=False):
    # All n*(n-1)/2 differences per block, squared weights 1/n.
    matrix = []
    for group in grouped(cases).values():
        v = np.array([[c[flag],*c[cov],c["y"]] for c in group])
        if short:
            v = v[:,[0,1,2,-1]]
        a,b = np.triu_indices(len(group),1)
        if len(a):
            matrix.append((v[b]-v[a])/len(group)**.5)
    delta = np.vstack(matrix)
    return np.linalg.lstsq(delta[:,:-1],delta[:,-1],rcond=None)[0]


def verify_steps(base, subset):
    # Directly sum all cross-class contrasts with a factor 1/n per comparison.
    a = estimate(base,"old","old_z")
    b = estimate(subset,"old","old_z")
    full, clean = grouped(base),grouped(subset)
    def contrast(values,weights,theta):
        num,den = 0.,0.
        for k,g in weights.items():
            m = sum(r["old"] for r in g)
            w = m*(len(g)-m)/len(g)
            if w==0:
                continue
            def res(v):
                return v["y"] - np.dot(v["old_z"],theta[1:])
            d = [res(x)-res(y) for x in values[k] if x["old"] for y in values[k] if not y["old"]]
            num += w*np.mean(d)
            den += w
        return float(num/den)
    support = {k:full[k] for k,v in clean.items() if len({c["old"] for c in v})==2}
    return [float(a[0]),contrast(full,support,a),contrast(full,clean,a),
            contrast(clean,clean,a),float(b[0])]

def verify_rotations(main, b):
    # Explicit residual maker and direct rotations of each chronological label string.
    sets = sorted(grouped(main))
    m = np.array([[*(float(r["block"]==k) for k in sets),*r["z"]] for r in main])
    projector = np.eye(len(main))-m @ np.linalg.pinv(m)
    y = np.array([r["y"] for r in main])
    flags = np.array([r["x"] for r in main],float)
    moving = []
    for k in sets:
        ix = [i for i,r in enumerate(main) if r["block"]==k]
        if len(set(flags[ix]))==2:
            moving.append(ix)
    cycles = prod(len(iv) for iv in moving)
    rng = np.random.default_rng(1132026)
    if cycles<=50000:
        offsets = np.array(list(product(*(range(len(ids)) for ids in moving)))).T
    else:
        offsets = [rng.integers(len(ids),size=9999) for ids in moving]
    design = np.tile(flags,(len(offsets[0]),1))
    for ids,v in zip(moving,offsets):
        options = np.stack([np.roll(flags[ids],j) for j in range(len(ids))])
        design[:,ids] = options[v]
    res = design @ projector
    assert min(np.sum(res*design,axis=1)) > 1e-10
    scores = (res@y)/np.sum(res*design,axis=1)
    return int(sum(scores>=b-1e-12)),np.quantile(scores,[.025,.5,.975])


def verify_composition_sample(base, threshold):
    blocks = defaultdict(list)
    for i,c in enumerate(base):
        k = next(j for j,v in enumerate([1,2,4,8,30]) if c["gap"]<=v)
        blocks[c["block"],c["old"],k].append(i)
    rng = np.random.default_rng(1132027)
    sampled = defaultdict(list)
    n = 4999
    for (s,flag,bin_id),ids in sorted(blocks.items()):
        k = sum(base[i]["ov_a"]+base[i]["ov_b"]==0 for i in ids)
        if k and k<len(ids):
            pos = np.argsort(rng.random((n,len(ids))),axis=1)
            sampled[s].append(np.array(ids)[pos[:,:k]])
        elif k:
            sampled[s].append(np.tile(ids,(n,1)))
    # Aggregate within-block covariance matrices directly and solve for all coefficients.
    data = np.array([[c["old"],*c["old_z"],c["y"]] for c in base])
    gram = np.zeros((n,8,8))
    for s,parts in sampled.items():
        obs = data[np.hstack(parts)]
        sums = obs.sum(axis=1)
        gram += np.swapaxes(obs,1,2) @ obs - sums[:,:,None]*sums[:,None,:]/obs.shape[1]
    fits = np.linalg.solve(gram[:,:-1,:-1],gram[:,:-1,-1:])[:,0,0]
    return int(sum(fits>=threshold-1e-12)),np.quantile(fits,[.025,.5,.975])


def calculate():
    base,risk,flow=obtain()
    time_ok = [r for r in base if r["x"] is not None]
    recent = [r for r in time_ok if r["activity"]]
    main = [r for r in recent if not r["ov_a"]]
    disjoint = []
    for r in main:
        if not disjoint or disjoint[-1]["key"][1] != r["key"][0]:
            disjoint.append(r)
    samples = dict(main=main, time_only=time_ok, recent=recent, disjoint=disjoint,
                   no_overlap_B=[r for r in main if not r["ov_b"]],
                   no_later_starts=[r for r in main if not r["late"]],
                   same_rec_bout=[r for r in main if r["fragment"]], reduced=main, old_flag=main)
    estimates,omissions={},{}
    for name,q in samples.items():
        args = dict(flag="old" if name=="old_flag" else "x",short=name=="reduced")
        estimates[name] = float(estimate(q,**args)[0])
        for day in {r["date"] for r in q}:
            omissions[name,day] = float(estimate([r for r in q if r["date"]!=day],**args)[0])
    byname={name:estimate([r for r in main if r["name"]!=name])[0] for name in {r["name"] for r in main}}
    primary = estimates["main"]
    loo = [b for (label,day),b in omissions.items() if label=="main"]
    se = float(np.std(loo)*np.sqrt(len(loo)-1))
    clean = [r for r in base if r["ov_a"]+r["ov_b"]==0]
    path = verify_steps(base, clean)
    rot,qr = verify_rotations(main,primary)
    thin,qt = verify_composition_sample(base,path[-1])
    return dict(base=base,risk=risk,flow=flow,main=main,estimates=estimates,omissions=omissions,
                byname=byname,se=se,steps=path,rot=rot,thin=thin,qr=qr,qt=qt)


def compare(v):
    def read(name):
        with (HERE/name).open(encoding="utf-8") as f:
            return list(csv.DictReader(f))
    result=json.loads((HERE/"result.json").read_text(encoding="utf-8"))
    pairs = {(int(r["a"]),int(r["b"])):r for r in read("pairs.csv")}
    assert len(pairs)==len(v["base"]) and set(pairs)=={r["key"] for r in v["base"]}
    assert {k for k,r in pairs.items() if int(r["main"])}=={r["key"] for r in v["main"]}
    assert result["preselection"]==v["flow"]
    assert {int(r["a"]):(int(r["x"]),r["status"]) for r in read("anchors.csv")}==v["risk"]
    for row in v["base"]:
        p=pairs[row["key"]]
        for field in ("ov_a","ov_b","old"):
            assert int(p[field])==row[field]
        assert int(p["pre_other"])==row["activity"] and int(p["pre_own"])==row["own"]
        assert row["x"]==(int(p["x"]) if p["x"]!="" else None)
        assert abs(float(p["y"])-row["y"])<1e-8
    errors = [abs(float(r["beta"])-v["estimates"][r["test"]]) for r in read("estimates.csv")]
    errors += [abs(float(r["without"])-v["omissions"][r["test"],r["group"]]) for r in read("by_date.csv")]
    errors += [abs(float(r["without"])-v["byname"][r["group"]]) for r in read("by_name.csv")]
    errors += [abs(a["beta"]-b) for a,b in zip(result["composition"]["steps"],v["steps"])]
    errors.append(abs(result["main"]["se"]-v["se"]))
    assert max(errors)<1e-8
    assert v["rot"]==result["shifts"]["ge"]
    assert v["thin"]==result["composition"]["thinning"]["ge"]
    assert np.allclose(v["qr"],result["shifts"]["q_beta"],rtol=0,atol=1e-8)
    assert np.allclose(v["qt"],result["composition"]["thinning"]["q_beta"],rtol=0,atol=1e-8)
    return dict(status="passed",base=len(v["base"]),risk=len(v["risk"]),pairs=len(v["main"]),
                no=sum(r["x"] for r in v["main"]),beta=v["estimates"]["main"],se=v["se"],
                tested_estimates=len(errors), max_error=float(max(errors)), shifts_ge=v["rot"],
                selection_ge=v["thin"],decomposition=v["steps"])

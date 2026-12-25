"""T-951. Five spectra and opening pairs, following T-946."""
from collections import Counter, defaultdict
import csv
from datetime import date
from hashlib import sha256
from math import log, sqrt
from pathlib import Path
import sys

import numpy as np

SEC = 10_000_000
PINS = {
    "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "S182C/clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"}


def read(root, name):
    path = root/name
    if sha256(path.read_bytes()).hexdigest() != PINS[name]:
        raise ValueError(name)
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def spectra(root):
    raw = defaultdict(list)
    for r in read(root, "S182C/clickspec.csv"):
        if not raw:
            keys = [k for k in list(r)[2:] if 2000 <= float(k) < 10000]
            f = np.array(keys, float)/1000
            assert len(f) == 34 and (np.diff(f) > 0).all()
        raw[r["codanum"]].append((int(r["clicknum"]), [float(r[k]) for k in keys]))
    valid = {}
    for key, items in raw.items():
        if sorted(i for i,v in items) != [1,2,3,4,5]:
            continue
        v = np.array([x for _,x in sorted(items)])
        if np.isfinite(v).all() and v.min() >= 0 and (v.sum(1) > 0).all():
            valid[key] = v
    return f, valid


def structure(f, v):
    total = v.sum(1)
    density = v/total[:,None]
    cdf = density.cumsum(1)
    width = f[(cdf >= .9).argmax(1)] - f[(cdf >= .1).argmax(1)]
    controls = [np.abs(np.diff(density, axis=0)).sum(1).mean()/2,
                (density@f).mean(), width.mean(), np.log(total).mean(), np.ptp(np.log(total))]
    return density, controls


def sessions(root):
    auto = {r["codanum"]:r for r in read(root, "S58B/codasp.csv")}
    hand = {r["codanum"]:r for r in read(root, "S58B/codamd.csv")}
    records, claims = defaultdict(list), defaultdict(list)
    for i, r in enumerate(read(root, "S19A/retag.csv"), 2):
        d,m,y = r["Date"].replace("מרץ","03").replace("מאי","05").split("-")
        day = date(int(y),int(m),int(d)).isoformat()
        r["id"], r["row"] = int(r["IDN"]), i
        r["start"] = round(float(r["TsTo"])*SEC)
        n = int(r["nClicks"])
        g = [round(float(r.get(f"ICI{j}") or 0)*SEC) for j in range(1,n)]
        r["g"] = g if 3 <= n <= 41 and min(g) > 0 else []
        r["end"] = r["start"] + sum(g)
        focal = r["Whale"] == "1" and r["Focal"] == "1.0" and r["id"] > 0
        r["own"] = focal and r["id"] != 9999
        r["role"] = (int(r["Whale"]) if int(r["Whale"])>=2 and r["Focal"]=="0.0"
                     and not r["id"] else 0)
        if focal and r["g"]:
            claims[day,len(g)].append(r)
        if "_" in r["REC"]:
            records[day,r["Tag"],r["REC"]].append(r)
        key = r["codaNUM2018"]
        r["code"] = None
        if key in auto and key in hand:
            s = auto[key]["autovpkcodastr"]
            if (len(s) == 5 and set(s) <= set("ai")
                    and all(t["focal"] == "True" and t["whale"].strip().casefold()
                            == r["Name"].strip().casefold() for t in (auto[key],hand[key]))
                    and abs(round(float(hand[key]["Duration"])*SEC)-sum(g)) <= 10000):
                r["code"] = s,hand[key]["handv"]
    for (day,tag,rec),seq in sorted(records.items()):
        counts = Counter(r["start"] for r in seq)
        for r in seq:
            r["usable"] = bool(r["g"]) and counts[r["start"]] == 1
            r["dist"] = min((max(abs(x-y) for x,y in zip(r["g"],q["g"]))
                             for q in claims[day,len(r["g"])] if q["Tag"] != tag), default=SEC)
        yield day,tag,sorted(seq, key=lambda r:(r["start"],r["row"]))



def triples(root):
    for day,tag,seq in sessions(root):
        for j,a in enumerate(seq[:-1]):
            b = seq[j+1]
            delay = b["start"]-a["end"]
            if not (j and a["usable"] and b["usable"] and delay >= SEC//20):
                continue
            seen = {r["role"] for r in seq[:j] if r["role"] and r["start"]<a["start"]}
            if (a["own"] and len(a["g"])==4 and a["code"] and a["dist"]>SEC//500
                    and b["role"] and delay <= 10*SEC):
                prior = [r for r in seq[:j] if r["role"]==b["role"] and r["usable"]
                         and SEC//20 <= a["start"]-r["end"] <= 60*SEC]
                if prior:
                    activity = sum(r["role"]==b["role"] and 0<a["start"]-r["start"]<=60*SEC
                                   for r in seq[:j])
                    yield day,tag,max(prior,key=lambda r:r["end"]),a,b,activity,b["role"],seen


def history(p,a,activity):
    s,manual = a["code"]
    z,g = [[u/SEC for u in c["g"]] for c in (p,a)]
    return [log(z[0]),log(z[1]),log(z[-1]),log(len(z)+1),log(sum(z)),
            abs(log(z[1]/z[0])),log((a["start"]-p["end"])/SEC),
            *map(log,g),log(sum(g)),s.count("a"),s.count("a") >= 3,
            manual == "a",manual == "i",log(max(z)/min(z)),z[0]/sum(z[:2]),
            len(z) == 2,log(1+activity),abs(log(sum(z)/sum(g)))]



def measurements(p,a,b,activity,role,seen,f,v):
    density,ctrl = structure(f,v)
    rough = abs(np.diff(density,axis=1)).sum(1)
    peak = density.max(1)
    def shift(j):
        u,w = np.roll(peak,j),np.roll(rough,j)
        return [u[-1]-u[:4].mean(),abs(w[0]-w[1])-abs(w[3]-w[4])]
    g = a["g"]
    S = sum(g)
    x,y,z = (g[i:i+2] for i in range(3))
    o = p["g"][:2]
    def sq(u,v):
        return sum((i-j)**2 for i,j in zip(u,v))
    def outcomes(u):
        d = sqrt(sq(u,o)*sq(x,o))
        diff = sum((i-k)*(j-k) for i,j,k in zip(u,x,o))
        return [-sqrt(min(sq(u,w) for w in (x,y,z)))/S,diff/d if d else 0.]
    dist = [sqrt(sq(u,w))/S for u,w in ((o,x),(o,y),(o,z),(x,y),(x,z),(y,z))]
    base = history(p,a,activity)+ctrl+dist
    stronger = [v*v for v in dist]+[int(role>2),log(role),log(1+len(seen-{role}))]
    for j,k in enumerate(("nearest","bearing")):
        yield k,base+[outcomes(o)[j]],stronger,[shift(i)[j] for i in range(5)],outcomes(b["g"][:2])[j]


def panels(root):
    f,tables = spectra(root)
    result = defaultdict(list)
    for day,tag,p,a,b,activity,role,seen in triples(root):
        code = a["codaNUM2018"]
        if code not in tables:
            print("missing spectra",day,a["row"])
            continue
        ids = p["row"],a["row"],b["row"]
        for k,x,u,c,t in measurements(p,a,b,activity,role,seen,f,tables[code]):
            result[k].append((day,tag,a["start"],ids,role,x,u,c,t))
    for k in result:
        result[k].sort(key=lambda r:(*r[:3],r[3][1]))
    return result


def restrict(rows,disjoint):
    kept, used = [],set()
    for row in rows:
        if disjoint and used.intersection(row[3]):
            continue
        kept.append(row)
        used.update(row[3])
    counts = Counter(r[0] for r in kept)
    return [r for r in kept if counts[r[0]] >= 2]


def ridge(X,y,tr,te):
    sd = X[tr].std(0)
    z = (X-X[tr].mean(0))/np.where(sd<1e-12,1.,sd)
    mu = y[tr].mean()
    beta = np.linalg.solve(z[tr].T@z[tr]+10*np.eye(z.shape[1]),z[tr].T@(y[tr]-mu))
    return mu+z[te]@beta, beta[-1], z[te,-1]



def score(k,rows,screen=False,quiet=False):
    X = np.asarray([r[5] if screen else r[5]+r[6] for r in rows],float)
    y = np.array([r[8] for r in rows])
    cues = np.array([r[7] for r in rows])
    days = np.array([r[0] for r in rows])
    dates = sorted(set(days))
    losses,slopes,misses = [],[],[]
    def err(pred,obs):
        if not screen:
            pred = np.minimum(0,pred) if k=="nearest" else pred.clip(-1,1)
        return abs(pred-obs)
    for day in dates:
        te = days==day
        tr = ~te
        base = ridge(X,y,tr,te)[0]
        aug,beta,z = ridge(np.c_[X,cues[:,0]],y,tr,te)
        mu = np.full_like(aug,np.median(y[tr]))
        donor = aug[:,None]+beta*(z[None,:]-z[:,None])
        wrong = err(donor,y[te,None])
        displaced = (wrong.sum(1)-np.diag(wrong))/(len(z)-1)
        shifted = [ridge(np.c_[X,cues[:,j]],y,tr,te)[0] for j in range(1,5)]
        aligned = np.mean([err(pred,y[te]) for pred in shifted],axis=0)
        if screen:
            displaced = err(aug+beta*(np.roll(z,len(z)//2)-z),y[te])
        L = np.column_stack([err(pred,y[te]) for pred in (base,aug,mu)]+[displaced,aligned])
        losses.append(L.mean(0))
        slopes.append(beta)
        if not quiet:
            print("day",k,day,len(z),*np.round(losses[-1],9))
        for i,j in enumerate(np.where(te)[0]):
            misses.append((L[i,1]-L[i,0],day,rows[j][3],y[j],*L[i]))
    costs = np.array(losses)
    gains = costs[:,[0,2,3,4]]-costs[:,[1]]
    omissions = (gains.sum(0)-gains)/(len(dates)-1)
    lo,hi = np.quantile(np.random.default_rng(43946).choice(gains,(9999,len(dates))).mean(1),
                        [.025,.975],axis=0)
    varying = sum(np.ptp(cues[days==d,0])>0 for d in dates)
    nonmodal = len(y)-max(Counter(cues[:,0]).values())
    enough = len(y)>=30 and varying>=5 and nonmodal>=8
    win = enough and gains.mean(0).min()>0 and np.mean(slopes)>0
    status = "open"
    if enough and not win:
        status = "retire"
    elif win and (gains.mean(0)>=.01*costs.mean(0)[[0,2,3,4]]).all() and min(lo)>0 and omissions.min()>0:
        status = "passes"
    if screen:
        status = "replay"
    print("summary",k,len(y),len(dates),len({r[1] for r in rows}),len({u for r in rows for u in r[3]}),
          varying,nonmodal,*np.round(costs.mean(0),9),round(np.mean(slopes),9),status)
    for i,ref in enumerate(("history","median","displaced","cyclic")):
        print("gain",ref,*np.round([gains.mean(0)[i],lo[i],hi[i],omissions[:,i].min(),
              omissions[:,i].max()],9),sum(gains[:,i]>0),dates[np.argmax(gains[:,i])])
    print("miss",k,*max(misses))
    return status,win,costs


def main(root):
    for k,rows in panels(root).items():
        original = [r for r in rows if r[4]==2]
        print("eligible",k,len(rows),Counter(r[4] for r in rows))
        print("screen")
        score(k,restrict(original,False),True,True)
        checks,disjoint = [],[]
        for label,seq in (("original",original),("combined",rows)):
            print("panel",label,k)
            checks.append(score(k,restrict(seq,False))[0])
            print("disjoint")
            disjoint.append(score(k,restrict(seq,True),quiet=True)[1])
        verdict = "open"
        if "retire" in checks:
            verdict = "retire"
        elif checks==["passes"]*2 and all(disjoint):
            verdict = "advance"
        print("decision",k,*checks,verdict)


if __name__=="__main__":
    main(Path(sys.argv[1]))

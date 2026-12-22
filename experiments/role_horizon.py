"""T-935. Horizon changes to T-922 and the timbre screen."""
from collections import Counter, defaultdict
import csv
from datetime import date
from fractions import Fraction
from hashlib import sha256
from math import log
from pathlib import Path
import sys

import numpy as np

SEC = 10_000_000
PINS = {
    "S19A/retag.csv": "17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856",
    "S58B/codasp.csv": "770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b",
    "S58B/codamd.csv": "e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899",
    "S182C/clickspec.csv": "f9a0c5589022eb77c8947ed0b7db4c271ab4d8caa739cacf15fd7b6517ab1c60"}
LABEL = ("majority-delay", "isolate-slow", "front-vs-tail", "minority-double")
PULSE = "pulse-crossing-rank"
SPECTRA = ("transport-narrow","redistribution-edge","entropy-palindrome")
BINARY = {LABEL[2], LABEL[3], PULSE}
ZERO = {LABEL[1], *SPECTRA}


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
        r["ipi"] = [Fraction(r[f"IPI{j}"] or 0) for j in range(1,4)]
        focal = r["Whale"] == "1" and r["Focal"] == "1.0" and r["id"] > 0
        r["own"] = focal and r["id"] != 9999
        r["other"] = r["Whale"] == "2" and r["Focal"] == "0.0" and r["id"] == 0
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


def triples(root,extended,windows=None):
    for day,tag,seq in sessions(root):
        for j,a in enumerate(seq[:-1]):
            b = seq[j+1]
            delay = b["start"] - a["end"]
            if not (j and a["usable"] and b["usable"] and delay >= SEC//20):
                continue
            if a["other"] and b["own"]:
                if extended:
                    prev = [r for r in seq[:j] if r["usable"] and r["own"] and r["id"]==b["id"]
                            and 0 < a["start"]-r["end"] <= 60*SEC]
                    if not prev or delay > 60*SEC:
                        continue
                    p = max(prev,key=lambda r:r["end"])
                else:
                    p = seq[j-1]
                    if not (p["own"] and p["usable"] and p["id"]==b["id"]
                            and p["end"] < a["start"]
                            and max(a["start"]-p["start"], b["start"]-a["start"]) <= 30*SEC):
                        continue
                if (min(p["dist"],b["dist"]) >= SEC//500
                        and min(p["g"][:2]+a["g"][:2]+b["g"][:2]) >= SEC//100
                        and all(1 <= v <= 10 for r in (p,a) for v in r["ipi"])):
                    if windows is not None:
                        flags = (p is not seq[j-1],a["start"]-p["start"]>30*SEC,
                                 b["start"]-a["start"]>30*SEC)
                        windows[flags] += 1
                    yield day,tag,p,a,b,None
            if (a["own"] and len(a["g"])==4 and a["code"] and a["dist"] > SEC//500
                    and b["other"] and delay <= (60 if extended else 10)*SEC):
                prev = [r for r in seq[:j] if r["other"] and r["usable"]
                        and SEC//20 <= a["start"]-r["end"] <= 60*SEC]
                if prev:
                    activity = sum(r["other"] and 0 < a["start"]-r["start"] <= 60*SEC
                                   for r in seq[:j])
                    yield day,tag,max(prev,key=lambda r:r["end"]),a,b,activity


def history(p,a,activity):
    s,manual = a["code"]
    z,g = [[u/SEC for u in c["g"]] for c in (p,a)]
    return [log(z[0]),log(z[1]),log(z[-1]),log(len(z)+1),log(sum(z)),
            abs(log(z[1]/z[0])),log((a["start"]-p["end"])/SEC),
            *map(log,g),log(sum(g)),s.count("a"),s.count("a") >= 3,
            manual == "a",manual == "i",log(max(z)/min(z)),z[0]/sum(z[:2]),
            len(z) == 2,log(1+activity),abs(log(sum(z)/sum(g)))]


def quarter(g):
    # Split each gap into four equal pieces, then regroup by index.
    n = len(g)
    shares = np.repeat(np.asarray(g,dtype=np.int64),4).reshape(4,n).sum(1)/(4*sum(g))
    cumulative = np.cumsum([0]+list(g))/sum(g)
    check = np.diff(np.interp(np.arange(5)/4,np.arange(n+1)/n,cumulative))
    np.testing.assert_allclose(check,shares,rtol=0,atol=1e-12)
    return shares


def tests(p,a,b,activity,f,powers):
    z,g,h = (c["g"] for c in (p,a,b))
    if activity is None:
        base = []
        for u in (z,g):
            base.extend(log(v/SEC) for v in (u[0],u[1],u[-1],sum(u[:2]),sum(u)))
            base.append(log(1+len(u)))
        m = sorted(p["ipi"])[1]
        u,v,w = a["ipi"]
        level = sorted(a["ipi"])[1]
        x,y = abs(u-v),abs(v-w)
        q = p["ipi"]
        base += [log((a["start"]-p["start"])/SEC),*q,level,abs(m-level),
                 abs(q[1]-q[0])+abs(q[2]-q[1]),x+y,abs(log(z[1]/z[0])),abs(log(g[1]/g[0]))]
        count = int((u-m)*(v-m)<0) + int((v-m)*(w-m)<0)
        yield PULSE,base,count,(h[-1]-h[0])*(z[-1]-z[0])<0
        return
    base = history(p,a,activity)
    s,manual = a["code"]
    rare = [j for j,l in enumerate(s) if s.count(l)<3]
    if manual in ("a","i"):
        yield LABEL[0],base,s.count(manual)<3,log((b["start"]-a["end"])/SEC)
    yield LABEL[1],base,s[1]==s[3]!=s[2],log(h[1]/h[0])-log(z[1]/z[0])
    switches = sum(1 if i>=2 else -1 for i in range(4) if s[i]!=s[i+1])
    yield LABEL[2],base,switches,len(h)==2
    if len(rare)==2:
        yield LABEL[3],base,rare[1]==rare[0]+1,h[0]>z[0] and h[1]>z[1]
    if a["codaNUM2018"] in powers:
        D,ctrl = structure(f,powers[a["codaNUM2018"]])
        p,a,b = (quarter(t) for t in (z,g,h))
        def entropy(q):
            return -q[q>0]@np.log(q[q>0])
        E = np.abs(np.diff([entropy(u) for u in D]))
        W = np.abs(np.diff(D.cumsum(1),axis=0)).sum(1)*np.diff(f)[0]
        R = np.maximum(0,W-np.abs(np.diff(D@f)))
        base = base + [*p,*a,*ctrl,W.sum(),R.sum(),E.sum()]
        w,r,e = (u/u.sum() if u.sum()>0 else np.full(4,.25) for u in (W,R,E))
        def edge(q):
            return q[3]-q[0]
        def asym(q):
            return abs(q[0]-q[3])+abs(q[1]-q[2])
        yield SPECTRA[0],base,entropy(a)-entropy(w),entropy(p)-entropy(b)
        yield SPECTRA[1],base,edge(r),edge(b)-edge(p)
        yield SPECTRA[2],base,-asym(e),asym(p)-asym(b)


def panels(root,extended,windows=None):
    f, powers = spectra(root)
    rows = defaultdict(list)
    for day,tag,p,a,b,activity in triples(root,extended,windows):
        rows3 = (p["row"],a["row"],b["row"])
        for name,base,cue,y in tests(p,a,b,activity,f,powers):
            rows[name].append((day,tag,a["start"],rows3,base,cue,y))
    for name,seq in rows.items():
        used = set()
        for row in sorted(seq,key=lambda r:(*r[:3],r[3][1])):
            if row[3][-1] in used:
                continue
            used.add(row[3][-1])
            yield name,row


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


def score(key,rows,quiet=False):
    binary = key in BINARY
    X = np.array([r[4]+[r[5]] for r in rows],float)
    y = np.array([r[6] for r in rows],float)
    days = np.array([r[0] for r in rows])
    dates = sorted(set(days))
    losses, slopes, misses = [],[],[]
    for d in dates:
        te = days==d
        tr = ~te
        ref = ridge(X[:,:-1],y,tr,te)[0]
        aug,beta,z = ridge(X,y,tr,te)
        # Replace only the added scalar, keeping this row's history intact.
        alt = aug[:,None]+beta*(z[None,:]-z[:,None])
        const = y[tr].mean() if binary else np.median(y[tr])
        def loss(q):
            return (np.clip(q,0,1)-y[te])**2 if binary else abs(q-y[te])
        donor = loss(alt.T).T
        donor = (donor.sum(1)-np.diag(donor))/(len(z)-1)
        columns = [loss(ref),loss(aug),loss(const),donor]
        if key in ZERO:
            columns.append(loss(0))
        L = np.column_stack(columns)
        losses.append(L.mean(0))
        slopes.append(beta)
        if not quiet:
            print("day",key,d,int(te.sum()),int(y[te].sum()) if binary else "-",*np.round(losses[-1],9))
        for i,j in enumerate(np.where(te)[0]):
            misses.append((L[i,1]-L[i,2],d,rows[j][3],y[j],*L[i]))
    costs = np.array(losses)
    rivals = [0,2,3,4] if key in ZERO else [0,2,3]
    gains = costs[:,rivals]-costs[:,[1]]
    omit = (gains.sum(0)-gains)/(len(dates)-1)
    boots = np.random.default_rng(42922).choice(gains,(9999,len(dates))).mean(1)
    varying = sum(len({r[5] for r in rows if r[0]==d})>1 for d in dates)
    nonmode = len(y)-max(Counter(r[5] for r in rows).values())
    enough = len(y)>=30 and varying>=5 and nonmode>=8 and (not binary or 8<=y.sum()<=len(y)-8)
    mean = costs.mean(0)
    improve = gains.mean(0)
    lower,upper = np.quantile(boots,[.025,.975],axis=0)
    status = "open"
    if enough and (min(improve)<=0 or np.mean(slopes)<=0):
        status = "retire"
    elif enough and (improve>=.01*mean[rivals]).all() and min(lower)>0 and omit.min()>0:
        status = "check-disjoint"
    print("summary",key,len(y),len(dates),varying,nonmode,int(y.sum()) if binary else "-",
          *np.round(mean,9),round(np.mean(slopes),9),status)
    for j,ref in enumerate(("history","constant","donor","zero")[:len(rivals)]):
        print("gain",ref,*np.round([improve[j],lower[j],upper[j],omit[:,j].min(),omit[:,j].max()],9),
              "wins",int((gains[:,j]>0).sum()))
    print("miss",key,*max(misses))
    return status,enough and min(improve)>0 and np.mean(slopes)>0,costs


def main(root):
    full, nonreuse, ids = defaultdict(list),defaultdict(list),{}
    for extended in (False,True):
        data = defaultdict(list)
        windows = Counter()
        for key,r in panels(root,extended,windows):
            data[key].append(r)
        print("pulse windows",dict(windows))
        for key,seq in data.items():
            print("panel","extended" if extended else "original",key,len(seq),
                  len({j for r in seq for j in r[3]}),len(set(r[0] for r in seq)))
            kept = restrict(seq,False)
            sources = {r[3] for r in kept}
            if extended:
                print("shared scored triples",len(ids[key]&sources),"of",len(ids[key]))
            ids[key] = sources
            full[key].append(score(key,kept)[0])
            print("disjoint")
            nonreuse[key].append(score(key,restrict(seq,True),True)[1])
    for key,pair in full.items():
        result = "open"
        if "retire" in pair:
            result = "retire"
        elif pair==["check-disjoint"]*2 and all(nonreuse[key]):
            result = "candidate"
        print("decision",key,*pair,result)


if __name__ == "__main__":
    main(Path(sys.argv[1]))

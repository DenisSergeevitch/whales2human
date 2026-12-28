"""Predict held-out directions of paired five-click contrasts. See plan.md."""
import csv
import hashlib
import json
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import numpy as np
from scipy.optimize import minimize
from scipy.special import logsumexp

PINS = dict(S02="96bbf264286eadc94c3d2d68229b133fa135733f759c0bad915c66ccd7a84acf",
            S01="53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45",
            pairs="61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b")
NAMES = ["noise", "ramp", "distributed", "step", "matched"]
D = np.diff(np.eye(4),axis=0)


def read(path, key):
    if hashlib.sha256(Path(path).read_bytes()).hexdigest() != PINS[key]:
        raise ValueError(f"{key} digest mismatch")
    with open(path, encoding="utf-8-sig", newline="") as stream:
        for i,r in enumerate(csv.DictReader(stream),2):
            yield i, {k:v.strip() for k,v in r.items()}


def cells(path, key):
    omit = {int(p[k]) for _,p in read("tools/coda-pairs.csv","pairs")
            if p["table"] == "DominicaCodas" for k in ("line","other_line")}
    groups = defaultdict(list)
    for i, r in read(path, key):
        if key == "S01" and i in omit:
            continue
        if key == "S02":
            fmt = "%Y-%m-%d"
            date,group,kind,n = (r[k] for k in ("date","grpvar","coda_type","nclicks"))
        else:
            fmt = "%d-%m-%Y"
            date,group,kind,n = (r[k] for k in ("Date","Unit","CodaType","nClicks"))
        if any(x.upper() in {"", "NA", "#N/A", "NAN", "NONE"} for x in (group,kind)):
            continue
        try:
            stamp = datetime.strptime(date.replace("/","-"),fmt).date().isoformat()
            if float(n) != 5:
                continue
            g = np.array([float(r["ICI"+s]) for s in "1234"])
        except ValueError:
            continue
        if (g>0).all() and np.isfinite(g).all():
            groups[stamp,group,kind].append((i,np.log(g)))
    return groups


def sample(groups, archive, panel, writer):
    rng = np.random.default_rng(352325)
    by_day = defaultdict(list)
    counters = defaultdict(int)
    for (date, _, _), records in sorted(groups.items()):
        n = len(records)
        if n < 10:
            counters["small_rows"] += n
            continue
        unit = "2015-03-31" if archive=="S01" and date=="2015-04-01" else date
        ix = rng.permutation(n) if panel == "random" else np.arange(n)
        counters["cells"] += 1
        counters["odd"] += n % 2
        for a,b in zip(ix[::2],ix[1::2]):
            i,x = records[a]
            j,y = records[b]
            v = np.diff(x-y)/np.sqrt(2)
            if np.linalg.norm(v) <= 1e-12:
                counters["zero"] += 1
                continue
            by_day[unit].append(v/np.linalg.norm(v))
            writer.writerow([archive,panel,unit,i,j])
    print(archive,panel,len(by_day),"units",sum(map(len,by_day.values())),"pairs",dict(counters),flush=True)
    return {k:np.array(v) for k,v in sorted(by_day.items())}


def structure(mode):
    # Basis matrices (components, variances, 3, 3). Collapse 9 ordered choices to 6.
    noise = np.array([np.outer(v,v) for v in D.T])
    eye = np.eye(3)
    pieces = [([], 1)]
    if mode == 1:
        pieces = [([np.ones((3,3))],1)]
    if mode == 2:
        pieces = [([np.diag(v) for v in eye],1)]
    if mode == 3:
        pieces = [([np.diag(1.5*(eye[i]+eye[j])*v) for v in eye], (1 if i==j else 2)/9)
                  for i in range(3) for j in range(i,3)]
    basis = np.array([[*noise,*z] for z,_ in pieces])
    return basis, np.log([w for _,w in pieces])


DESIGNS = list(map(structure,range(4)))


def covariance(mode, theta):
    basis, _ = DESIGNS[mode]
    return np.einsum("p,cpij->cij", np.exp(np.r_[0.,theta]), basis)


def density(mode, theta, data, weights=None):
    basis, logw = DESIGNS[mode]
    cov = covariance(mode,theta)
    sign, logdet = np.linalg.slogdet(cov)
    assert (sign > 0).all()
    inv = np.linalg.inv(cov)
    v = inv @ data.T
    q = np.einsum("cin,ni->cn", v,data)
    ll = (logw-.5*logdet)[:,None] - 1.5*np.log(q)
    scores = logsumexp(ll,axis=0)
    if weights is None:
        return scores
    # Derivative for each component covariance, then each free log variance.
    post = np.exp(ll-scores)*weights
    grad = 1.5*((v*(post/q)[:,None,:]) @ v.transpose(0,2,1))
    grad -= .5*post.sum(axis=1)[:,None,None]*inv
    g = np.einsum("cij,cpij->p",grad,basis[:,1:])*np.exp(theta)
    return -scores@weights+1e-5*(theta@theta), -g+2e-5*theta


def check():
    u = np.array([[1.,-2.,3.],[-2.,1.,1.],[1.,0.,-.5]])
    u /= np.linalg.norm(u,axis=1)[:,None]
    for mode,(basis,_) in enumerate(DESIGNS):
        z = np.linspace(-1.8,1.2,len(basis[0])-1)
        f = lambda x: density(mode,x,u,np.array([.2,.3,.5]))
        g = f(z)[1]
        numeric = np.array([(f(z+d)[0]-f(z-d)[0])/2e-5 for d in np.eye(len(z))*1e-5])
        assert np.max(abs(g-numeric)) < 1e-7
    c = np.average(covariance(3,z),axis=0,weights=np.exp(DESIGNS[3][1]))
    np.testing.assert_allclose(c,covariance(2,z)[0])


def fit(mode, rows, w, objective=density):
    p = DESIGNS[mode][0].shape[1]-1
    starts = [np.zeros(p)]
    if mode:
        starts += [np.r_[np.zeros(3),np.full(p-3,v)] for v in (-3.,3.)]
    if mode in (3,4):
        starts += [np.r_[np.zeros(3),4*v-2] for v in np.eye(3)]
    attempts = []
    for x in starts:
        res = minimize(lambda v: objective(mode,v,rows,w),x,jac=True,method="L-BFGS-B",
                       bounds=[(-7,7)]*p,options=dict(ftol=1e-11,gtol=1e-7,maxiter=500))
        if res.success and np.isfinite(res.fun):
            attempts.append(res)
        else:
            print("failed start",mode,x,res.message,flush=True)
    best = min(attempts,key=lambda r:r.fun)
    assert np.linalg.eigvalsh(covariance(mode,best.x)).min()>0
    return best.x.tolist(),len(starts)-len(attempts)


def score(theta, u):
    return [float(np.mean(density(m,z,u))) for m,z in zip([0,1,2,3,2],theta+[theta[3]])]


def run(src, tgt, held, panel, tables):
    training = [v for date,v in tables[src,panel].items() if date != held]
    weights = np.concatenate([np.full(len(v),1/len(v)) for v in training])/len(training)
    rows = np.concatenate(training)
    theta,failed = zip(*(fit(m,rows,weights) for m in range(4)))
    pred = {d:score(list(theta),u) for d,u in tables[tgt,panel].items() if held in (None,d)}
    return dict(panel=panel,train=src,test=tgt,held=held,theta=theta,failed=failed,scores=pred)


def main(pac, dom, out):
    check()
    out.mkdir(exist_ok=True,parents=True)
    tables = {}
    with (out/"pairs.tsv").open("w") as stream:
        writer = csv.writer(stream,delimiter="\t",lineterminator="\n")
        for key,path in zip(("S02","S01"),(pac,dom)):
            data = cells(path,key)
            for panel in ("random","order"):
                tables[key,panel] = sample(data,key,panel,writer)
    jobs = [(a,b,None,panel) for a,b in (("S02","S01"),("S01","S02"))
            for panel in ("random","order")]
    jobs += [(a,a,d,"random") for a in ("S02","S01") for d in tables[a,"random"]]
    dest = out/"fits.jsonl"
    done = [json.loads(line) for line in dest.read_text().splitlines()] if dest.exists() else []
    for i,record in enumerate(done):
        assert tuple(record[k] for k in ("train","test","held","panel")) == jobs[i]
    with dest.open("a") as stream:
        for i,job in enumerate(jobs[len(done):],len(done)):
            result = run(*job,tables)
            stream.write(json.dumps(result,allow_nan=False)+"\n")
            stream.flush()
            print(i+1,len(jobs),job,flush=True)


if __name__=="__main__":
    main(sys.argv[1],sys.argv[2],Path(sys.argv[3]))

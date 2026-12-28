"""Recover a list on one device, never an emitter. See plan.md."""
import csv
import hashlib
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

DATES = [
    ("2014-04-29", "sw14_119a", "sw14_119b", 1870.17),
    ("2015-03-02", "sw15_061b", "sw15_061c", 3833.84),
    ("2015-03-19", "sw15_078a", "sw15_078b", 1224.22),
    ("2015-03-31", "sw15_090a", "sw15_090b", 1449.72),
    ("2015-04-01", "sw15_091a", "sw15_091b", 2011.47)]
CLICKS = "266067769bb2265945480ff9ab85028fa4ed2055f4a096410525f5f87a808eb2"
PINS = "81677e6153c6e27a910547470f4ef3c228019ffe962a2a65b9ff2c8b4681445f"
WEAR = "a0b497060102af95b64392ffe0b38e2e4267d6804df58b6800853fcb45f6a4ee"
DELAYS = np.array(sorted(range(-5,6), key=lambda k: (abs(k),k)))/10
METHODS = ("fast", "-17", "+17", "slow", "zero", "single")


def lines(path, sha):
    txt = path.read_text(encoding="utf8")
    if hashlib.sha256(txt.encode()).hexdigest() != sha:
        raise ValueError(path.name)
    return txt.splitlines()


def verify(path, sha):
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != sha:
            raise ValueError(path.name)


def times(path):
    verify(path, CLICKS)
    raw = {f'"{k}"'.encode(): [] for _,a,b,_ in DATES for k in (a,b)}
    with path.open("rb") as f:
        next(f)
        for line in f:
            _, t, k, _ = line.split()
            if k in raw and t != b"NA":
                raw[k].append(float(t))
    out = {}
    for k, rows in raw.items():
        x = np.unique(rows)
        y = x[np.isfinite(x)]
        if not len(y):
            raise ValueError(k)
        name = k.decode().strip('"')
        print(name,"finite input rows, unique", np.isfinite(rows).sum(), len(y))
        out[name] = y
    return out


def copies(a, b):
    x = np.lib.stride_tricks.sliding_window_view(a,5)
    y = np.lib.stride_tricks.sliding_window_view(b,5)
    close = abs(x[:,None,0]-y[None,:,0]) <= 3
    return np.any(close & np.all(abs(np.diff(x)[:,None]-np.diff(y)[None]) < .002,axis=-1))


def blocks(a, b, shift, wear, t):
    on = max(wear[a][0],wear[b][0] + shift)
    end = wear[a][1] + 11.23*(a == "sw15_091a")
    off = min(end,wear[b][1] + shift)
    mid = (on + off) / 2
    lists = t[a], t[b] + shift
    counts = np.zeros((2,4), int)
    groups = [[],[]]
    skipped = buffered = 0
    for s in range(0,int(off),30):
        if s < on+50 or s+30 > off-50:
            continue
        if a == "sw15_091a" and s-20 <= 6443.23 and s+50 >= 6432:
            skipped += 1
            continue
        if not (s+30 < mid-60 or s > mid+60):
            buffered += 1
            continue
        part = int(s > mid+60)
        x, y = [v[v.searchsorted(s):v.searchsorted(s+30)][:16] for v in lists]
        if min(len(x),len(y)) < 16:
            counts[part,0] += 1
            continue
        d = np.diff([x,y])
        if np.min(d) < .25 or np.max(d) > 1.5:
            counts[part,1] += 1
            continue
        copy = copies(x,y)
        counts[part,2 if copy else 3] += 1
        groups[part].append((copy,[x,y]))
    print(a,b,"skip/buffer", skipped,buffered,"early, late: short irregular copy retained",
          *[r.tolist() for r in counts])
    return groups


def sensors(path, sha):
    verify(path,sha)
    d = loadmat(path,variable_names=["fs","A"],squeeze_me=True)
    a = np.asarray(d["A"],float)
    if d["fs"] != 10 or a.shape[1] != 3:
        raise ValueError(path.name)
    fast = np.full_like(a,np.nan)
    x = np.diff(a,n=2,axis=0)
    norm = np.linalg.norm(x,axis=1,keepdims=True)
    fast[1:-1] = x / np.where(norm==0,1,norm)
    slow = np.full_like(a,np.nan)
    slow[10:] = np.lib.stride_tricks.sliding_window_view(a,11,axis=0).mean(-1)
    return fast,slow


def contrasts(signal, times):
    x = times*10
    lo = np.floor(x).astype(int)
    if np.any(lo < 0) or np.any(lo+1 >= len(signal)):
        raise ValueError("coverage")
    f = (x-lo)[...,None]
    vals = signal[lo]*(1-f)+signal[lo+1]*f
    if not np.isfinite(vals).all():
        raise ValueError("sensor")
    return (vals[:,0]-vals[:,1]).mean(axis=1)


def fit(sensor, train, delays):
    values = [contrasts(sensor,train+d) for d in delays]
    means = np.mean(values,axis=1)
    lengths = np.linalg.norm(means,axis=1)
    i = np.argmax(lengths)
    if lengths[i] <= 0:
        raise ValueError("no direction")
    unit = means[i] / lengths[i]
    scale = np.std(values[i]@unit)
    if scale <= 0:
        raise ValueError("no scale")
    return delays[i], unit/scale


def device(fast, slow, train, test):
    d,w = fit(fast,train,DELAYS)
    q,v = fit(slow,train,DELAYS)
    _,zero = fit(fast,train,[0])
    vals = [contrasts(fast,test+d+x) @ w for x in (0,-17,17)]
    vals.extend([contrasts(slow,test+q)@v, contrasts(fast,test)@zero,
                 contrasts(fast,test[:,:,:1]+d)@w])
    return d, q, np.array(vals)


def score(streams, groups, a, shift, retain):
    windows = [np.array([pair for cp,pair in part if retain or not cp]) for part in groups]
    if min(map(len,windows)) < 10:
        print("abstain",*[len(x) for x in windows])
        return None
    scores = []
    for side,(fast,slow) in enumerate(streams):
        if side:
            native = [w[:,::-1]-shift for w in windows]
        elif a == "sw15_091a":
            native = [w-11.23*(w>6443.23) for w in windows]
        else:
            native = windows
        d,q,values = device(fast,slow,*native)
        print("A" if not side else "B", "early/late",*map(len,native),
              "fast/slow lag",d,q,"correct",*(int((z>0).sum()) for z in values),
              "ties",*(int((z==0).sum()) for z in values))
        scores.append(values)
    return np.array(scores)


def describe(date, table, full):
    print(date,"accuracy",*(f"{x:.5f}" for x in accuracy(table)))
    if not full:
        return
    for i,method in enumerate(METHODS[:3]):
        for margin in (0,.5,1,2):
            v = table[:,i,:]
            ok = abs(v) >= margin
            n = ok.sum(axis=1)
            err = ((v<0)*ok).sum(axis=1)+.5*((v==0)*ok).sum(axis=1)
            risk = f"{np.mean(err/n):.5f}" if n.min() else "NA"
            print(method,margin,"errors",*err,"accepted",*n,
                  f"coverage {ok.mean():.5f} risk {risk}")


def accuracy(z):
    return ((z>0)+.5*(z==0)).mean(axis=(0,2))


def summarize(rows):
    if not rows:
        return
    matrix = np.array([accuracy(x) for x in rows.values()])
    print("dates",len(matrix),"mean",*(f"{v:.5f}" for v in matrix.mean(axis=0)))
    if len(matrix)>1:
        left = (matrix.sum(axis=0)-matrix)/(len(matrix)-1)
        forms = (left[:,0],left[:,0]-left[:,1:3].mean(axis=1),left[:,0]-left[:,3])
        print("omit one: fast, vs shifts, vs slow",
              *(f"{v.min():.5f}..{v.max():.5f}" for v in forms))
    if all(d in rows for d in ("2015-03-31","2015-04-01")):
        grouped = np.vstack((matrix[:-2],matrix[-2:].mean(axis=0)))
        print("adjacent dates bound",*(f"{v:.5f}" for v in grouped.mean(axis=0)))


def main(clicks, data, root):
    meta = root / "experiments/behaviour-labels"
    pins = {s.split()[-1]:s.split()[0] for s in lines(meta/"inputs.sha256",PINS)}
    wear = {r["tag"]:(float(r["on_whale_s"]),float(r["off_whale_s"]))
            for r in csv.DictReader(lines(meta/"deployments.csv",WEAR))}
    t = times(clicks)
    print("methods",*METHODS,"movement alone 0.5")
    results = [{},{}]
    for date,a,b,shift in DATES:
        groups = blocks(a,b,shift,wear,t)
        streams = [sensors(data/name,pins[name]) for name in (a+"prh10.mat",b+"prh10.mat")]
        for retain in (False,True):
            print(date,"including copies" if retain else "primary")
            z = score(streams,groups,a,shift,retain)
            if z is not None:
                results[int(retain)][date] = z
                describe(date,z,not retain)
    for name,rows in zip(("primary","including copies"),results):
        print(name)
        summarize(rows)


if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))

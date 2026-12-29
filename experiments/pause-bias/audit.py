"""How a concurrent pause count can bias a synthetic neighbor coefficient."""
from collections import defaultdict
import csv
from hashlib import sha256
import io
from pathlib import Path
import sys
import numpy as np

PINS = {
    2022: ("22ec33ad", "878f60ef", 3654, 439),
    2023: ("fdcc87b1", "173ab141", 3030, 332),
    2024: ("62cef8f0", "65db8ffb", 2695, 298),
}
METHODS = ("none", "all", "outside", "prior")


def scale():
    lengths, bouts = [], 0
    for year, (rec, event, nr, nb) in PINS.items():
        def read(suffix, pin, n):
            path = Path("experiments/slow-listeners")/f"{year}-{suffix}.csv"
            data = path.read_bytes().replace(b"\r\n", b"\n")
            if not sha256(data).hexdigest().startswith(pin):
                raise ValueError(path)
            rows = list(csv.DictReader(io.StringIO(data.decode())))
            assert len(rows) == n
            return rows
        lengths.extend(int(r["seconds"]) for r in read("recordings", rec, nr))
        bouts += len(read("bouts", event, nb))
    p = 60*bouts/sum(lengths)
    assert 0 < p*1.4*1.5 < 1
    print("files seconds bouts scale_per_minute", len(lengths), sum(lengths), bouts, f"{p:.9f}")
    return np.array(lengths)//60, p


def check_windows():
    def pauses(t):
        return sum(3 <= y-x <= 30 for x,y in zip(t,t[1:]))
    for b in (0,1):
        for e in (0,1):
            for a in (0,1):
                early = [2,8]*a
                outside = [2,8]*b
                event = [20,26,32,38,44]*e
                actual = pauses(outside)+pauses(event)
                assert (actual, pauses(outside), pauses(early)) == (b+4*e,b,a)
    print("direct window checks", 8)


def fit(n, z, y, t, check=False, halve=False):
    # Empty segments have y=t=0 and contribute nothing to either sum.
    total = y.sum(axis=1, keepdims=True)
    active = total[:,0] > 0
    if active.sum() < 2:
        return (np.nan,np.nan)
    X = [n] if z is None else [n, z/np.maximum(1,t)]
    beta = np.zeros(len(X))

    def llstep(b):
        v = sum(c*x for c,x in zip(b,X))
        vmax = v.max(axis=1,keepdims=True)
        norm = np.maximum((t*np.exp(v-vmax)).sum(axis=1,keepdims=True),1e-300)
        return (y*(v-vmax-np.log(norm))).sum()

    def scores(b):
        v = sum(c*x for c,x in zip(b,X))
        unscaled = t*np.exp(v-v.max(axis=1, keepdims=True))
        weights = unscaled/np.maximum(unscaled.sum(axis=1, keepdims=True), 1e-300)
        mu = weights*total
        u = np.stack([((y-mu)*x).sum(axis=1) for x in X],axis=1)
        D = [x-(x*weights).sum(axis=1,keepdims=True) for x in X]
        H = np.array([[(mu*x*a).sum() for a in D] for x in D])
        return u,H

    try:
        for i in range(50):
            u, H = scores(beta)
            step = np.linalg.solve(H,u.sum(axis=0))
            if not np.all(np.isfinite(step)):
                return (np.nan,np.nan)
            if halve and abs(step).max() > 1e-6:
                original = llstep(beta)
                for _ in range(31):
                    if llstep(beta+step) >= original + .0001*u.sum(axis=0) @ step:
                        break
                    step /= 2
                else:
                    return (np.nan,np.nan)
                beta += step
                continue
            beta += step
            if abs(step).max() < 1e-9:
                break
        else:
            return (np.nan,np.nan)
        u, H = scores(beta)
        w = np.linalg.inv(H)[0]
        se = np.linalg.norm(u @ w)
    except np.linalg.LinAlgError:
        return (np.nan,np.nan)
    if not np.isfinite(se) or se <= 0:
        return (np.nan,np.nan)
    if check:
        # Direct conditional likelihood after dropping every empty subject.
        def ll(b):
            v = np.stack(X,axis=-1)[active] @ b
            prob = np.exp(v)*t[active]
            prob /= prob.sum(axis=1,keepdims=True)
            used = y[active]>0
            return (y[active][used]*np.log(prob[used])).sum()
        center = ll(beta)
        for delta in np.eye(len(beta))*.0001:
            above, below = ll(beta+delta),ll(beta-delta)
            assert max(above,below) < center and abs(above-below)/.0002 < 1e-4
    return beta[0],se


def panel(rng, lengths, p):
    shape = (60,40)
    size = lengths[rng.integers(0, len(lengths), size=shape)]
    n = (rng.random(shape)<.5).astype(float)
    mult = np.tile([.6,1.4],30)[:,None,None]
    missing, event, bg, prev = rng.random((4,*shape,lengths.max()))
    keep = np.arange(lengths.max()) < size[:,:,None]
    neighbor = n[:,:,None]
    for coverage in ("full","deleted"):
        mask = keep if coverage=="full" else keep & (missing>=.2+.2*neighbor)
        t = mask.sum(axis=2)
        for R in (1.,1.5):
            y = (mask & (event < p*mult*R**neighbor)).sum(axis=2)
            for g in (0.,.15):
                b = (mask & (bg < .2+g*neighbor)).sum(axis=2)
                a = (mask & (prev < .2+g*neighbor)).sum(axis=2)
                yield (coverage,R,g),n,t,y,(None,b+4*y,b,a)


def summarize(key, design, values):
    coverage, R, g = key
    label = f"{coverage}/{R:.1f}/{g:.2f}"
    print(label, "mean segments minutes events active_subjects",
          *(f"{a:.2f}" for a in np.mean(design,axis=0)))
    ref = values[:,0,0]
    summary = []
    for name, estimates in zip(METHODS,values.transpose(1,0,2)):
        ok = np.isfinite(estimates).all(axis=1)
        b,se = estimates[ok].T
        paired = ok & np.isfinite(ref)
        if len(b) < 2:
            print(label, name, len(b), "insufficient")
            summary.append((len(b), np.nan, np.nan))
            continue
        sd = b.std(ddof=1)
        exclude = (abs(b)>1.96*se).mean()
        reversal = (ref[paired]*estimates[paired,0]<0).sum()
        stats = [b.mean(),sd/np.sqrt(len(b)),sd,*np.quantile(b,[.025,.975]),
                 (b<0).mean(),exclude,(abs(b-np.log(R))>1.96*se).mean()]
        print(label, name, len(b), *(f"{v:.6f}" for v in stats), f"{reversal}/{paired.sum()}")
        summary.append((len(b),b.mean(),exclude))
    return np.array(summary)


def run(halve):
    check_windows()
    lengths,p = scale()
    rng = np.random.default_rng(13200)
    designs,values = defaultdict(list),defaultdict(list)
    checked = agreed = 0
    for k in range(512):
        for key,n,t,y,covariates in panel(rng,lengths,p):
            designs[key].append([np.count_nonzero(t),t.sum(),y.sum(),np.count_nonzero(y.sum(1))])
            fits = [fit(n,z,y,t,k==0,halve) for z in covariates]
            values[key].append(fits)
            if k==0:
                checked += sum(np.isfinite(x[0]) for x in fits)
            if halve:
                for z,soln in zip(covariates,fits):
                    full = fit(n,z,y,t)
                    if np.isfinite(full[0]) and np.isfinite(soln[0]):
                        assert max(abs(a-b) for a,b in zip(full,soln)) < 1e-6
                        agreed += 1
    print("first panel numerical likelihood checks", checked)
    if halve:
        print("step halving vs full step, paired fits verified", agreed)
    print("coverage/R/g model fits mean_logRR MCSE SD p025 p975 negative exclude0 miss_truth reversed/paired")
    results = {key:summarize(key,designs[key],np.array(v)) for key,v in values.items()}
    if min(x[:,0].min() for x in results.values()) < 500:
        print("insufficient fits")
        return
    for coverage in ("full","deleted"):
        for g in (0.,.15):
            rates = results[coverage,1.,g][:,2]
            gap = rates[1]-max(rates[0],*rates[2:])
            low = max(rates[0],*rates[2:]) < .1
            effect = results[coverage,1.5,g][:,1]
            reversal = effect[1]<0<min(effect[0],*effect[2:])
            print(coverage,g,"null excess",f"{gap:.6f}","excess>=.10",gap>=.10,
                  "other rates<.10", low, "mean reversal",reversal)


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("assertions required")
    if sys.argv[1:] not in ([],["--halve"]):
        raise SystemExit("optional --halve for the follow-up")
    run("--halve" in sys.argv)

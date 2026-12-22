from collections import Counter, defaultdict
from pathlib import Path
from runpy import run_path
import sys
import numpy as np


def fmt(a):
    return np.array2string(np.asarray(a),precision=7,max_line_width=200)


rng = np.random.default_rng
lags = np.arange(-6,7)
t = np.arange(48)
h = np.cos(2*np.pi*.19*t)*np.exp(-t/12)

def read(x,raw):
    power = (abs(np.fft.rfft(x.T.reshape(32,256)))**2).mean(axis=0)
    weight = 1/np.maximum(power,np.median(power)*.1)
    if len(raw)<16422:
        return weight,None,"short for spike"
    y = raw[8192:16384,0].astype(float)
    idx = int(abs(y).argmax()+8192)
    if abs(raw[idx-38:idx+39].astype(float)).max()>=32735:
        return weight,None,"rail for spike"
    if max(abs(y))<4*np.sqrt((y*y).mean()):
        return weight,None,"crest for spike"
    a = raw[idx-32:idx+33,0].astype(float)
    b = raw[idx+lags[:,None]+np.arange(-32,33),1].astype(float)
    centered = a-a.mean()
    b -= b.mean(axis=1,keepdims=True)
    norm = np.linalg.norm(centered)*np.linalg.norm(b,axis=1)
    if not np.any((norm>0)&(abs(b@centered)>=.6*norm)):
        return weight,None,"correlation"
    return weight,a*(8/abs(a[32])),"spike"


def scores(i,bg,d,template,w,foreign):
    out = {}
    pulse = np.zeros((2,256))
    pulse[0,100:148] = pulse[1,100+d:148+d] = h
    for sign,key in ((1,"mono"),(-1,"mono-reversed")):
        prior = pulse*np.array([1,sign])[:,None]
        cc = np.array([prior[0]@np.roll(prior[1],-k) for k in lags])
        k = np.argmax(abs(cc))
        assert lags[k]==d and np.sign(cc[k])==sign
        def peaks(x):
            a,b = x[:,88:160]
            aligned = x[1,88+lags[k]:160+lags[k]]*np.sign(cc[k])
            return [abs(a).max(),abs(b).max(),abs(a+b).max(),np.hypot(a,b).max(),abs(a+aligned).max()]
        out[key] = np.array([peaks(bg),peaks(bg+5*prior)])
    generator = rng(10000+i)
    noise = generator.random((64,48))-generator.random((64,48))
    for level,key in ((.6,"precision"),(1.2,"high")):
        z = level*h+.1*bg[0,100:148]
        raw = abs(np.rint(z)@h/(h@h)-level)
        error = np.rint(z+noise)@h/(h@h)-level
        out[key] = np.array([raw,abs(error.mean()),abs(error).mean()])
    if template is not None:
        good = bg.copy()
        good[:,68:133] += template
        defect = bg.copy()
        defect[0,100] += template[32]
        def peak(x):
            return [abs(x[0,100]), abs(x[0,100]-.5*(x[0,99]+x[0,101]))]
        out["spike"] = np.array([peak(good),peak(defect)])
    if foreign is not None:
        a,b = np.fft.rfft(bg+2*pulse)
        def estimate(weights):
            cc = np.fft.irfft(np.conj(a)*b*weights)[lags]
            return abs(lags[np.argmax(cc)]-d)
        out["lag"] = np.array([estimate(x) for x in (1,w,foreign)])
    perm = rng(20000+i).permutation(128)
    for size,key in ((1.5,"bits1.5"),(3,"bits3"),(6,"bits6")):
        for damage in (True,False):
            def features(x):
                a,b = x[0,64:192].copy(), x[1,64+d:192+d].copy()
                if damage:
                    a[16]+=50
                    b[81]+=50
                return [a@b/(np.linalg.norm(a)*np.linalg.norm(b)),
                        np.sign(a)@np.sign(b)/128,np.sign(a)@np.sign(b[perm])/128]
            out[key+("" if damage else "-clean")] = np.array([features(bg),features(bg+size*pulse)])
    return out

def assess(a, b, ids):
    n = len(ids)
    assert n >= 20
    i = np.lexsort((ids, -a))[n//20-1]
    def pass_at(v):
        return (v>a[i]) | ((v==a[i]) & (ids<=ids[i]))
    assert pass_at(a).sum() == n//20
    return pass_at(b)


def cuts(records):
    ids = np.array([r[0] for r in records])
    a, b = np.stack([r[2] for r in records]).transpose(1,2,0)
    return np.array([assess(u,v,ids) for u,v in zip(a,b)]).T


def run(reader, scores):
    root = Path(sys.argv[1])
    here = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    archive = run_path(str(here/"recipient/clips.py"))
    archive["check"](root)
    groups = archive["components"](root)
    assert len(groups)==1029
    counts = Counter()
    pool = defaultdict(list)
    for i in sorted(groups):
        fs, raw = archive["pcm"](root, i)
        if raw.shape[1]!=2:
            counts["channels",raw.shape[1]]+=1
            continue
        if len(raw)<4352:
            counts["short"]+=1
            continue
        if np.max(abs(raw[:4352].astype(float)))>=32735:
            counts["rail"]+=1
            continue
        x = raw[:4352].astype(float)
        bg = x[4096:].T
        if min(bg.std(axis=1))==0 or min(np.ptp(x[:4096],axis=0))==0:
            counts["constant"]+=1
            continue
        bg = (bg-bg.mean(axis=1,keepdims=True))/bg.std(axis=1,keepdims=True)
        weight, template, reason = reader(x[:4096],raw)
        counts[reason]+=1
        d = int(np.random.default_rng(i).integers(-6,7))
        pool[i%2,fs].append((i,bg,weight,template,d))
    print("allocation",dict(counts))
    print("strata",{k:len(v) for k,v in pool.items()})
    for parity in (0,1):
        records = defaultdict(list)
        for (p,fs), group in sorted(pool.items()):
            if p!=parity:
                continue
            for j,(i,bg,w,template,d) in enumerate(group):
                foreign = group[(j+1)%len(group)][2] if len(group)>=3 else None
                for key,res in scores(i,bg,d,template,w,foreign).items():
                    records[key].append((i,fs,res))
        for key, items in sorted(records.items()):
            rates = np.array([r[1] for r in items])
            ids = np.array([r[0] for r in items])
            if key in ("precision","high","lag"):
                values = np.stack([r[2] for r in items])
            else:
                values = cuts(items)
                if key.startswith("mono"):
                    eligible = values[:,0]&values[:,1]
                    print("dual",parity,key,len(items),values[:,:2].sum(axis=0),eligible.sum())
                    values = values[eligible,2:]
                    rates,ids = rates[eligible],ids[eligible]
                if key in ("mono","spike","bits3"):
                    for flag in (0,1):
                        idx = np.flatnonzero((values[:,0]==flag)&(values[:,1]!=flag))
                        if len(idx):
                            print("disagree",key,ids[idx[0]],values[idx[0]])
            subset = [values[rates!=f].mean(axis=0) for f in sorted(set(rates)) if np.any(rates!=f)]
            print("result",parity,key,len(values),fmt(values.sum(axis=0)),fmt(values.mean(axis=0)),
                  "omission",fmt(np.min(subset,axis=0)),fmt(np.max(subset,axis=0)))
            if key in ("mono","spike","lag","bits3","precision"):
                print("rates",parity,key,sorted(set(int(f) for f in rates)),fmt(subset))


if __name__ == "__main__":
    run(read,scores)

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
    psd = sum(abs(np.fft.fft(x[j:j+256,k]))**2 for k in range(2) for j in range(0,4096,256))/32
    floor = np.median(psd[:129])/10
    w = np.reciprocal(psd.clip(min=floor))
    if len(raw)<16422:
        return w,None,"short for spike"
    scan = raw[8192:16384,0].astype(float)
    j = 8192+int(np.argmax(scan*scan))
    area = raw[j-38:j+39].astype(float)
    if max(area.max(),-area.min())>=32735:
        return w,None,"rail for spike"
    if area[38,0]**2 < 16*np.mean(scan*scan):
        return w,None,"crest for spike"
    left = area[6:71,0]
    for a in range(13):
        right = area[a:a+65,1]
        if np.ptp(right)>0 and abs(np.corrcoef(left,right)[0,1])>=.6:
            return w,8*left/abs(left[32]),"spike"
    return w,None,"correlation"


def scores(i,bg,d,template,w,foreign):
    out = {}
    def added(k):
        return np.pad(h,(100+k,108-k))
    a,b = added(0),added(d)
    for label,m in (("mono",1),("mono-reversed",-1)):
        curve = np.correlate(m*b,a,"full")[249:262]
        estimate = int(np.argmax(abs(curve)))-6
        pol = np.sign(curve[estimate+6])
        assert estimate==d and pol==m
        out[label] = []
        for gain in (0,5):
            left = bg[0]+gain*a
            right = bg[1]+gain*m*b
            power = np.stack([left**2,right**2,(left+right)**2,left**2+right**2,
                              (left+pol*np.roll(right,-estimate))**2])
            out[label].append(np.sqrt(np.max(power[:,88:160],axis=1)))
    u,v = rng(10000+i).random((2,64,48))
    for level, label in ((.6,"precision"),(1.2,"high")):
        wave = bg[0,100:148]/10+level*h
        differences = np.round(np.vstack([wave,wave+(u-v)]))@h/sum(h*h)-level
        out[label] = [abs(differences[0]),abs(np.mean(differences[1:])),np.mean(abs(differences[1:]))]
    if template is not None:
        center = bg[0,100]+template[32]
        prediction = np.mean(bg[0,[99,101]])
        out["spike"] = [[abs(center),abs(center-prediction-np.mean(template[[31,33]]))],
                        [abs(center),abs(center-prediction)]]
    if foreign is not None:
        left = bg[0]+2*a
        right = bg[1]+2*b
        choices = [right,np.fft.ifft(np.fft.fft(right)*w).real,np.fft.ifft(np.fft.fft(right)*foreign).real]
        out["lag"] = []
        for other in choices:
            index = np.argmax(np.correlate(np.r_[other[-6:],other,other[:6]],left,"valid"))
            out["lag"].append(abs(index-6-d))
    perm = rng(20000+i).permutation(np.arange(128))
    for strength,label in ((1.5,"bits1.5"),(3,"bits3"),(6,"bits6")):
        for suffix,spike in (("",50),("-clean",0)):
            out[label+suffix] = []
            for amp in (0,strength):
                x = (bg[0]+amp*a)[64:192]
                y = (bg[1]+amp*b)[64+d:192+d]
                x[16] += spike
                y[81] += spike
                norm = np.sqrt((x*x).sum()*(y*y).sum())
                out[label+suffix].append([(x*y).sum()/norm,np.mean(np.sign(x*y)),np.mean(np.sign(x*y[perm]))])
    return out


def assess(a,b,ids):
    limit = sorted(zip(a,-ids))[-(len(ids)//20)]
    return np.array([pair>=limit for pair in zip(b,-ids)])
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

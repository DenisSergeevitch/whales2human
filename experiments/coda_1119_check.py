from pathlib import Path
import sys
from runpy import run_path
from collections import defaultdict

import numpy as np

module = "coda_1119.py" if Path(__file__).name != "check.py" else "main.py"
core = run_path(str(Path(__file__).with_name(module)))


def run():
    root = Path(sys.argv[1])
    here = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    data = defaultdict(list)
    for day, name, x, marks in core["files"](root, here):
        data[day].append(measure(name, x, marks))
    core["summarize"](data)

from collections import Counter
from scipy.interpolate import interp1d
fmt = core["fmt"]
samples = np.arange(256)
table = 2*np.pi*np.outer(np.arange(9,77),samples)/256
project = (np.cos(table).T@np.cos(table)+np.sin(table).T@np.sin(table))/128


def restore(x):
    clipped, base, groups = [], [], []
    for a in x:
        border = .6*max(abs(a))
        keep = abs(a)<border
        k = 256-sum(keep)
        groups.append([1,2,3,3,5][min(k,5)-1])
        clipped.append(np.sign(a)*np.minimum(abs(a),border))
        vals = a[keep]
        base.append(interp1d(samples[keep],vals,bounds_error=False,
                             fill_value=(vals[0],vals[-1]))(samples))
    y = np.asarray(clipped)
    z = y.copy()
    limits = abs(y).max(axis=1,keepdims=True)
    for _ in range(20):
        proposed = z@project
        z = np.where(y==limits,np.maximum(proposed,y),
                     np.where(y==-limits,np.minimum(proposed,y),y))
    return np.column_stack([groups,*[np.linalg.norm(v,axis=1)**2 for v in (x,y,base,z)]])


def hann():
    return np.sin(samples*np.pi/255)**2


def locate(x):
    v = x*hann()
    mag = abs(np.fft.fft(v))[:,9:78]
    k = np.argmax(mag[:,1:-1],axis=1)
    estimates = []
    for i,j in enumerate(k):
        l,m,r = mag[i,j:j+3]
        quadratic = (l+r)/2-m
        linear = (r-l)/2
        estimates.append(j+10+min(.5,max(-.5,-linear/(2*quadratic))) if quadratic else j+10)
    best = abs(np.fft.fft(v,n=8192))[:,320:2433].argmax(axis=1)
    return k+10,np.array(estimates),(best+320)/32


def singles(bg):
    t = samples
    main = 8*np.exp(-t/180)*np.cos(np.pi*t*(40.4/128))
    extra = 2*np.exp(-t/180)*np.cos(np.pi*t*(47.6/128))
    transform = np.exp(-2j*np.pi*np.outer(samples,np.arange(38,51))/256)
    flags = []
    for w in (1,hann()):
        def ratios(z):
            m = abs((z*w)@transform)
            return np.max(m[:,8:],axis=1)/np.max(m[:,:5],axis=1)
        level = sorted((r,-i) for i,r in enumerate(ratios(bg+main+extra)))[-(4*len(bg)//5)]
        flags.append([(r,-i)>=level for i,r in enumerate(ratios(bg+main))])
    return np.column_stack(flags)
def measure(name, x, marks):
    counts = Counter(total=len(marks))
    times = np.array([t for _, t, _ in marks])
    traces, origins = [], []
    for row, t, shared in marks:
        if shared:
            counts["shared"] += 1
            continue
        if np.sum(abs(times-t)<=360)>1:
            counts["close"] += 1
            continue
        if t<188 or t+188>=len(x):
            counts["edge"] += 1
            continue
        cut = x[t-60:t+61]
        peak = t-60+int(np.argmax(abs(cut-cut.mean())))
        src = x[peak-128:peak+129]
        if abs(src).max()>=.999*32768:
            counts["rail"] += 1
            continue
        wave = np.stack((src[:-1],src[1:]))
        wave -= wave.mean(axis=1,keepdims=True)
        rms = np.sqrt(np.mean(wave[0]**2))
        if not rms or max(abs(wave[0]))<4*rms:
            counts["crest"] += 1
            continue
        traces.append(wave)
        origins.append((row,t))
    v = np.asarray(traces)
    energy = restore(v[:,0])
    metrics = grid(v)
    changes = np.where(metrics[:,4] != metrics[:,5])[0]
    if len(changes):
        i = changes[0]
        print("change",name,origins[i],fmt(metrics[i]))
    backgrounds = []
    for t in range(0,len(x)-255,256):
        z = x[t:t+256]
        if np.any((times>=t-1200)&(times<t+1456)) or abs(z).max()>=.999*32768 or not np.ptp(z):
            continue
        backgrounds.append((z-z.mean())/z.std())
        if len(backgrounds)==100:
            break
    errors = singles(np.asarray(backgrounds))
    print("input",name,dict(counts),len(v),len(errors))
    return name, energy, metrics, errors, origins


def grid(v):
    a, b, gold = locate(v[:,0])
    c, d, _ = locate(v[:,1])
    return np.column_stack((abs(a-gold),abs(b-gold),abs(a-gold)>=.25,
                            abs(b-gold)>=.25,abs(a-c)>=.5,abs(b-d)>=.5))


def summarize(data):
    truth = np.array([k+d for k in (16,40,64) for d in (.15,.35,.50) for _ in range(2)])
    x = np.cos(np.outer(truth,2*np.pi*np.arange(256)/256)+np.arange(len(truth))[:,None]%2*np.pi/2)
    a, b, _ = locate(x)
    print("known tones",fmt([np.mean(abs(a-truth)),np.mean(abs(b-truth))]))
    training = np.concatenate([u for _,u,_,_,_ in data[20]])
    ratios = training[:,1]/training[:,2]
    med = {}
    for k in (1,2,3,5):
        group = ratios[training[:,0]==k]
        med[k] = np.median(group) if len(group) else np.median(ratios)
        print("training",k,len(group),round(float(med[k]),8))
    for day, rows in data.items():
        reports = []
        for name,u,metrics,errors,origins in rows:
            typical = u[:,2]*np.array([med[int(m)] for m in u[:,0]])
            losses = abs(np.column_stack([u[:,2:],typical])/u[:,1,None]-1)
            i = (losses[:,2]-losses[:,3]).argmax()
            print("repair",name,origins[i],fmt(losses[i]))
            reports.append(np.r_[losses.mean(axis=0), metrics.mean(axis=0), errors.mean(axis=0)])
        reports = np.vstack(reports)
        means = reports.mean(axis=0)
        omit = (reports.sum(axis=0)-reports)/(len(rows)-1)
        print("day", day,len(rows),sum(len(r[1]) for r in rows),sum(len(r[3]) for r in rows),
              "pooled counts",fmt(np.concatenate([r[2] for r in rows])[:,2:].sum(axis=0)),
              fmt(np.concatenate([r[3] for r in rows]).sum(axis=0)))
        print("mean",fmt(means))
        for label,vals in (("full",means[None,:]),("omissions",omit)):
            gains = np.column_stack([vals[:,1]-vals[:,2],vals[:,3]-vals[:,2],
                                     1-vals[:,5]/vals[:,4],vals[:,8]-vals[:,9],vals[:,10]-vals[:,11]])
            print(label,fmt(gains.min(axis=0)),fmt(gains.max(axis=0)))


if __name__ == "__main__":
    run()

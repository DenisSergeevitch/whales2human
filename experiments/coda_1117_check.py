from pathlib import Path
import sys
from runpy import run_path
from collections import defaultdict

import numpy as np

module = "coda_1117.py" if Path(__file__).name != "check.py" else "main.py"
core = run_path(str(Path(__file__).with_name(module)))


def run():
    root = Path(sys.argv[1])
    here = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    data = defaultdict(list)
    for day, name, x, marks in core["files"](root, here):
        data[day].append(measure(name, x, marks))
    core["summarize"](data)

from collections import Counter
from scipy.ndimage import minimum_filter1d
fmt = core["fmt"]


def seam(z):
    idx = np.arange(964,1085)
    candidates = idx[:, None]+np.arange(-15, 16)
    matrix = z[candidates]**2
    center = matrix.sum(axis=1)
    anchor = idx[center.argmax()]
    flanks = np.r_[64:785,1264:1985]
    level = np.median((z[flanks[:,None]+np.arange(-15,16)]**2).sum(axis=1))
    values = []
    for shift, context in ((0,0),(256,0),(0,16)):
        scores = []
        for a in range(-12,13,6):
            split = anchor+a+shift
            same = np.where(idx[:,None] < split, candidates < split+context, candidates >= split-context)
            scores.append((matrix*same).sum(axis=1).max())
        values.append(scores)
    return center.max(), level, np.asarray(values)


def windows(x, times):
    chosen = []
    for i in range(0,len(x)-4095,4096):
        if np.any((times>i-1201) & (times<=i+5295)):
            continue
        v = x[i:i+4096]
        if v.min()==v.max() or max(v.max(), -v.min())>=.999*32768:
            continue
        if np.diff(np.r_[-1, np.flatnonzero(v),4096]).max()>64:
            continue
        c = v-v.mean()
        chosen.append(c[2043:2210]/np.sqrt(np.mean(c*c)))
    y = np.asarray(chosen)
    q = np.arange(60)
    h = np.cos(2*np.pi*10000*q/60000)*np.exp(-q/8)
    y[:,5:65] += 18*h
    score = np.zeros((len(y),5,3,2))
    for j, delay in enumerate(range(30,151,30)):
        for k, amplitude in enumerate([3,7,0]):
            sample = np.pad(y,((0,0),(0,60)))
            sample[:,delay+5:delay+65] += amplitude*h
            energy = sum(sample[:,a:a+157]**2 for a in range(11))/11
            low = energy < 2.5**2
            low[:,0] = False
            eligible = minimum_filter1d(low,5,axis=1,mode="constant",origin=2)
            rearm = np.logical_or.accumulate(eligible,axis=1)
            for t in range(delay-6, delay+7):
                for method, possible in enumerate([t>=90,rearm[:,t-1]]):
                    score[:,j,k,method] = np.maximum(score[:,j,k,method], possible*energy[:,t])
    output = np.zeros_like(score,dtype=bool)
    for method in range(2):
        v = score[:,:,:,method].reshape(-1,3)
        cut = sorted((a,-i) for i,a in enumerate(v[:,0]))[-(len(v)//20)]
        ranked = [[(a,-i)>=cut for a in row] for i,row in enumerate(v)]
        output[:,:,:,method] = np.reshape(ranked,(-1,5,3))
    return output
def measure(name, x, marks):
    stats = Counter(total=len(marks))
    z = x-x.mean()
    times = np.array([t for _, t, _ in marks])
    edges = []
    shown = False
    for row, t, repeated in marks:
        if repeated:
            stats["shared"] += 1
        elif t < 1024 or len(x)-1-t < 1024:
            stats["edge"] += 1
        elif np.sum(abs(times-t) <= 240) > 1:
            stats["close"] += 1
        else:
            middle, flank, rating = seam(z[t-1024:t+1025])
            if flank <= 0:
                stats["flat"] += 1
                continue
            a = np.full((2, 3), np.nan)
            for j, multiplier in enumerate((16, 9)):
                if middle >= multiplier*flank:
                    a[j] = (rating < multiplier*flank).mean(axis=1)
                    assert a[j, 2] == 0
                    if j == 0 and a[j, 0] and not shown:
                        print("split", name, row, t, round(middle/flank, 4), a[j])
                        shown = True
            edges.append(a)
    print("exclusions", name, dict(stats))
    aligned = np.array(edges)
    result = []
    for j in range(2):
        eligible = aligned[np.isfinite(aligned[:, j, 0]), j]
        result.append((len(eligible), eligible.sum(axis=0)))
    delayed = windows(x, times)
    print("file", name, [(n, fmt(s)) for n, s in result], len(delayed))
    return result, delayed


def summarize(data):
    for day, rows in data.items():
        for j, cutoff in enumerate((16, 9)):
            pairs = [r[j] for r, _ in rows if r[j][0]]
            means = np.array([s/n for n, s in pairs])
            dropped = (means.sum(axis=0)-means)/(len(pairs)-1)
            print("seams", day, cutoff, len(pairs), sum(n for n, s in pairs),
                  fmt(np.rint(sum(s for n, s in pairs)*5)), fmt(means.mean(axis=0)),
                  fmt(dropped.min(axis=0)), fmt(dropped.max(axis=0)))
        backgrounds = [r for _, r in rows]
        totals = sum(len(r) for r in backgrounds)
        means = np.array([r.mean(axis=0) for r in backgrounds])
        gain = means[:, :, 1, 1].mean(axis=1)-means[:, :, 1, 0].mean(axis=1)
        omitted = (gain.sum()-gain)/(len(gain)-1)
        print("rearm", day, len(backgrounds), totals, fmt(np.concatenate(backgrounds).sum(axis=0)),
              "means", fmt(means.mean(axis=0)), "pooled file", fmt(means.mean(axis=(0, 1))),
              "gain", gain.mean(), omitted.min(), omitted.max())


if __name__ == "__main__":
    run()

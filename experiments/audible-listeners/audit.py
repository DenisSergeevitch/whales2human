"""Two directions of hydrophone prediction, with a disjoint noise control."""
from collections import Counter
from hashlib import file_digest
from itertools import product
from pathlib import Path
import sys

import numpy as np
from scipy import signal
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from scipy.special import ndtr

FS = 96000
MINUTES = [1, 5, 9, 13, 17]
RING = list(zip(MINUTES, MINUTES[1:]+MINUTES[:1]))


def read(path):
    rate,data = wavfile.read(path,mmap=True)
    assert rate == 3*FS and data.shape == (rate*60,5) and data.dtype == np.int16
    return data


def filter_band(x,lo,hi):
    sos = signal.butter(4,(lo,hi),fs=FS,btype="bandpass",output="sos")
    return signal.sosfiltfilt(sos,x)


def ordinary(t):
    rem = t%FS
    return np.minimum(rem,FS-rem) >= 288


def db(x):
    power = np.mean(x*x)
    if power > 0:
        return 172+10*np.log10(power)
    return np.nan


def peaks(x):
    power = uniform_filter1d(filter_band(x,15000,35000)**2,24)
    baseline = np.median(power.reshape(-1,FS//2),axis=1)
    assert np.min(baseline) > 0
    centers = (np.arange(len(baseline))+.5)*(FS//2)
    rel = power/np.interp(np.arange(len(power)),centers,baseline)
    t = signal.find_peaks(rel,height=20,distance=960)[0]
    return t[(t >= 4800) & (len(x)-t >= 4800) & ordinary(t)]


def channel(raw):
    stream = signal.resample_poly(raw.astype(float)/32768,1,3)
    t = peaks(stream)
    pulse = filter_band(stream,500,20000)
    level = {}
    for u in t:
        a,b = u-48,u+384
        cut = raw[3*a:3*b]
        v = db(pulse[a:b])
        level[u] = (v,bool(np.any((cut==-32768)|(cut==32767))))
    return t,level


def noise(y,first):
    start,stop = first-57600,first-9600
    assert start >= 0 and stop <= len(y)
    level = db(y[start:stop][ordinary(np.arange(start,stop))])
    assert np.isfinite(level)
    return level


def offsets(t,events,radius):
    return [tuple(int(tick-u) for tick in events[abs(events-u)<=radius*96]) for u in t]


def possible(lags):
    # 57.6 samples in 0.6 ms. Positive spacing follows from 50 ms > 2 x 17 ms.
    return [delay for delay in product(*lags) if max(delay)-min(delay) <= 57]


def queries(m,target,reference,witness):
    t,ref = reference
    w,other = witness
    later = [np.flatnonzero((t-u>=4800)&(t-u<=33600)) for u in t]
    delays = offsets(t,w,17)
    select = []
    counts = Counter()
    for i,seconds in enumerate(later):
        if t[i] < 59520:
            continue
        for j in seconds:
            for k in later[j]:
                counts["eligible"] += 1
                choices = possible([delays[i],delays[j],delays[k]])
                if len(choices)==1:
                    select.append((t[k],t[i],t[j],choices[0]))
                else:
                    counts["multi" if choices else "none"] += 1
    disjoint = []
    for end,first,second,lag in sorted(select):
        if disjoint and first <= disjoint[-1][0][-1]+4800:
            continue
        disjoint.append((np.array([first,second,end]),np.array(lag)))
    good = []
    for tick,lag in disjoint:
        marks = [ref[a] for a in tick]+[other[b] for b in tick+lag]
        counts["clipped_marks"] += sum(c for v,c in marks)
        counts["zero_marks"] += sum(not np.isfinite(v) for v,c in marks)
        if all(np.isfinite(v) and not c for v,c in marks):
            level = np.array([v for v,c in marks]).reshape(2,3).mean(0)
            good.append((tick,lag,level))
    print("select",m,target,counts["eligible"],counts["none"],counts["multi"],
          len(select),len(disjoint),counts["zero_marks"],counts["clipped_marks"],len(good))
    return good


def recover(t,channel,radius):
    target,level = channel
    choices = offsets(t,target,radius)
    candidates = possible(choices)
    y = np.array([bool(opts) for opts in choices],dtype=float)
    # Validate the delay-span screen by directly enumerating target triplets.
    ticks = [target[np.searchsorted(target,p-96*radius):
                    np.searchsorted(target,p+96*radius,side="right")] for p in t]
    exact = [u for u in product(*ticks) if 10*np.ptp(np.array(u)-t) <= 6*96]
    assert len(exact)==len(candidates) and np.array_equal(y,[len(vals)>0 for vals in ticks])
    matched = [level[u] for u in exact[0]] if len(exact)==1 else []
    return y,len(candidates),matched


def format_values(values):
    return " ".join(f"{v:.5f}" for v in values)


def evidence(queries,channel,control,levels,alternate,radius):
    outcomes = []
    errors = []
    count = Counter()
    for t,lag,pulse in queries:
        if np.max(abs(lag)) > radius*96:
            continue
        y,n,matched = recover(t,channel,radius)
        yt,nt,_ = recover(t,control,radius)
        count["unique"] += int(n==1)
        count["multi"] += int(n>1)
        count["control_multi"] += int(nt>1)
        for v,(actual,clipped) in zip(pulse,matched):
            count["target_clip"] += clipped
            count["target_zero"] += int(not np.isfinite(actual))
            if not clipped and np.isfinite(actual):
                errors.append(v-actual)
        nl,alt = levels[t[0]],alternate[t[0]]
        p = ndtr((pulse-nl-4)/6)
        q = ndtr((pulse-alt-4)/6)
        outcomes.append([y,yt,float(n==1),float(nt==1),p,q,nl,alt])
    return outcomes,errors,count


def group(rows,metric):
    y,yt,h,ht,p,q,nl,alt = map(np.array,zip(*rows))
    if metric=="marks":
        return tuple(arr.ravel() for arr in (y,yt,p,q,p))
    return h,ht,p.prod(1),q.prod(1),p.min(1)


def report(memo,target,radius):
    usable = {m:rows for m,(rows,_,_) in memo.items() if rows}
    count = sum(map(len,usable.values()))
    errors = np.array([e for _,v,_ in memo.values() for e in v])
    status = sum((c for _,_,c in memo.values()),Counter())
    print("support",target,radius,"minutes queries unique multi shift_multi target_zero target_clip",
          len(usable),count,*(status[k] for k in ("unique","multi","control_multi","target_zero","target_clip")))
    if not count:
        return "insufficient"
    noise = np.array([row[-2:] for rows in usable.values() for row in rows])
    print("noise median_current_alternate",format_values(np.median(noise,axis=0)))
    if len(errors):
        print("level n median_error median_abs",len(errors),
              format_values([np.median(errors),np.median(abs(errors))]))
    ok = [len(errors)>0 and np.median(abs(errors))<=6]
    for metric in ("marks","sequence"):
        values = []
        print(metric,"minute n actual shift prediction brier alt_noise_brier baseline_p baseline_brier shared_p shared_brier")
        for minute,rows in usable.items():
            y,shift,p,alt,shared = group(rows,metric)
            train = [group(r,metric)[0] for k,r in usable.items() if k!=minute]
            baseline = (1+sum(a.sum() for a in train))/(2+sum(map(len,train)))
            def brier(a):
                return np.mean((y-a)**2)
            row = [y.mean(),shift.mean(),p.mean(),brier(p),brier(alt),baseline,brier(baseline),
                   shared.mean(),brier(shared)]
            values.append(row)
            print(metric,minute,len(y),format_values(row))
        vals = np.array(values)
        avg = vals.mean(0)
        print(metric,"equal_minutes",format_values(avg))
        gains = vals[:,6]-vals[:,3]
        if len(gains)>1:
            drop = (gains.sum()-gains)/(len(gains)-1)
            print(metric,"gain omit_min omit_max",format_values([gains.mean(),drop.min(),drop.max()]))
            ok.append(avg[0]>avg[1] and abs(avg[0]-avg[2])<=.1 and gains.mean()>=.01
                      and min(drop)>0 and avg[3]<avg[4])
    if len(usable)<3 or count<10 or status["unique"]<3:
        return "insufficient"
    return "pass" if all(ok) else "fail"


def run(folder):
    manifest = Path("experiments/vertical.sha256").read_text().splitlines()
    paths,tracks,points = {},{},{}
    print("select minute hidden eligible absent multiple unique disjoint zero_marks clipped_marks scored")
    for m in MINUTES:
        pin,name = manifest[m-1].split()
        path = folder/name
        with path.open("rb") as f:
            if file_digest(f,"sha256").hexdigest()!=pin:
                raise ValueError(name)
        paths[m] = path
        data = read(path)
        for k in (3,4,5):
            tracks[m,k] = channel(data[:,k-1])
        print("peaks",m,*(len(tracks[m,k][0]) for k in (3,4,5)))
        for k in (4,5):
            points[m,k] = queries(m,k,tracks[m,3],tracks[m,9-k])
    levels = {}
    for previous,m in RING:
        data = read(paths[m])
        for k in (4,5):
            stream = signal.resample_poly(data[:,k-1].astype(float)/32768,1,3)
            y = filter_band(stream,2800,5700)
            times = {t[0] for i in (previous,m) for t,lag,v in points[i,k]}
            levels[m,k] = {t:noise(y,t) for t in times}
    verdicts = []
    for k,radius in product((4,5),(17,13)):
        memo = {m:evidence(points[m,k],tracks[m,k],tracks[alt,k],
                           levels[m,k],levels[alt,k],radius) for m,alt in RING}
        result = report(memo,k,radius)
        print("decision",k,radius,result)
        verdicts.append(result)
    print("joint","insufficient" if "insufficient" in verdicts else
          ("fail" if "fail" in verdicts else "pass"))


if __name__=="__main__":
    if not __debug__:
        raise SystemExit("use assertions")
    run(Path(sys.argv[1]))

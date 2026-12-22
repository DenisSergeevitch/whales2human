from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def files(root, directory):
    pins = {}
    for source in ("inputs.sha256", "may-audio.sha256"):
        for line in (directory/source).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                pins[Path(name).name] = digest
    names = sorted(k[:-5] for k in pins if k.endswith(".flac"))
    assert len(names) == 27
    table, repeat = {}, set()
    for name in names:
        for ext in (".xls", ".flac"):
            path = root/(name+ext)
            if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                raise ValueError("Wrong S04 version for "+path.name)
        sheet = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
        for row in range(1, sheet.nrows):
            r = sheet.row_values(row)
            marks = [round(v*60000) for v in r[4:] if v != ""]
            if marks:
                assert len(marks) == r[0] and np.all(np.diff(marks) > 0)
                table[name, row+1] = np.array(marks)
    by = defaultdict(list)
    for key, t in table.items():
        name = key[0]
        for other, gaps in by[name[:5], len(t)]:
            if name[5] != other[0][5] and np.all(abs(np.diff(t)-gaps) <= 120):
                repeat.update([key, other])
        by[name[:5], len(t)].append((key, np.diff(t)))
    for name in names:
        x, rate = sf.read(root/(name+".flac"), dtype="int16")
        assert rate == 60000 and x.ndim == 1
        marks = [(i, int(t), (n, i) in repeat)
                 for (n, i), times in table.items() if n == name for t in times]
        yield int(name[3:5])-20, name, x.astype(float), marks



import csv


def bank(path):
    pin = "1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2"
    if sha256(path.read_bytes()).hexdigest()!=pin:
        raise ValueError("Unexpected S01")
    rows = []
    with path.open() as stream:
        for line in csv.DictReader(stream):
            if int(line["nClicks"])==6:
                gaps = np.array([float(line[f"ICI{i}"]) for i in range(1,6)])
                rows.append((line["REC"][:6],gaps,np.rint(gaps*60000)))
    candidates = []
    copies = 0
    for tag,g,rounded in rows:
        if any(tag[:5]==k[:5] and tag!=k and max(abs(q-rounded))<=120 for k,_,q in rows):
            copies += 1
            continue
        v = g[:4]/g[:4].mean()*4500
        if min(v)>=2000 and max(v)<=7000:
            candidates.append((v,v.std()/4500))
    mid = np.median([x[1] for x in candidates])
    print("S01 six, shared, usable, CV",len(rows),copies,len(candidates),mid)
    return [(v,cv<=mid) for v,cv in candidates]


def inventory(x,marks,stats):
    t = np.array([z for _,z,_ in marks])
    rows = defaultdict(list)
    shared = set()
    for row,pos,repeat in marks:
        rows[row].append(pos)
        if repeat:
            shared.add(row)
    for row,positions in rows.items():
        stats["total"]+=1
        if len(positions)<4:
            stats["short"]+=1
        elif row in shared:
            stats["shared"]+=1
        elif min(positions)<150 or max(positions)+810>=len(x):
            stats["edge"]+=1
        elif any(np.sum(abs(t-p)<=1800)>1 for p in positions):
            stats["close"]+=1
        elif any(abs(x[p-150:p+811]).max()>=32735 for p in positions):
            stats["rail"]+=1
        else:
            peaks = []
            for p in positions:
                z = x[p-60:p+61]
                peaks.append(p-60+int(np.argmax(abs(z-z.mean()))))
            yield row,x[np.array(peaks)[:,None]+np.arange(-48,720)]


def center(a):
    return a-a.mean(axis=-1,keepdims=True)


def lag_search(a):
    x = center(a[:-1,:96])
    y = np.lib.stride_tricks.sliding_window_view(a[:-1,150:696],96,axis=1)
    y = center(y)
    den = np.linalg.norm(x,axis=1)[:,None]*np.linalg.norm(y,axis=2)
    corr = np.divide((x[:,None,:]*y).sum(axis=2),den,out=np.zeros_like(den),where=den>0)
    mean = abs(corr.mean(axis=0))
    return mean.max(),150+mean.argmax()


def design(a):
    x = center(a[:,:96])
    return np.lib.stride_tricks.sliding_window_view(np.pad(x,((0,0),(4,4))),9,axis=1)[:,:,::-1]


def errors(a,b,k):
    def fit(v):
        f = design(v[:-1]).reshape(-1,9)
        y = center(v[:-1,k:k+96]).ravel()
        energy = sum(f[:,4]**2)
        kernel = np.linalg.solve(f.T@f+.01*energy*np.eye(9),f.T@y)
        return kernel,f[:,4]@y/energy
    kernel,scale=fit(a)
    foreign,_=fit(b)
    z = design(a[-1:])[0]
    predicted = np.array([z@kernel,z[:,4]*scale,z@foreign])
    def loss(delay):
        true = center(a[-1,delay:delay+96])
        return ((predicted-true)**2).sum(axis=1)/(true@true)
    return np.r_[loss(k),loss(k+72)]


def windows(x,marks):
    t = np.array([z for _,z,_ in marks])
    total = 0
    for i in range(len(x)//36000):
        start=36000*i
        if np.any((t>=start-1200)&(t<start+37200)):
            continue
        a = x[start:start+36000]
        if abs(a).max()>=32735 or not np.ptp(a):
            continue
        yield i,(a-a.mean())/a.std()
        total+=1
        if total==10:
            return


def probes(x,ordinal,spec):
    gaps,regular=spec
    t = np.arange(60)
    h = np.cos(2*np.pi*t/6)*np.exp(-t/8)
    b = np.cos(2*np.pi*t*.29)*np.exp(-t/8)
    echo = []
    for g in (gaps,np.roll(gaps,1)):
        pos = 1000+np.rint(np.r_[0,g.cumsum()]).astype(int)
        v=x.copy()
        for j in pos:
            v[j:j+60]+=12*h
            v[j+4500:j+4560]+=5*h
        pred=2*pos[-1]-pos[-2]
        dist=abs(pred-pos[-1]-4500)
        echo.append((regular,int(dist>30)+int(dist>120),abs(v[pred-30:pred+31]).max()>4))
    contrasts=[]
    rise = np.arange(2,9)
    for levels in (rise,rise[::-1],np.repeat(5,7),np.random.default_rng(ordinal).permutation(rise)):
        y=x.copy()
        centers = 1000+np.arange(7)*4500
        y[centers[:,None]+t]+=levels[:,None]*h
        detected = np.flatnonzero(abs(y[centers[:,None]+np.arange(-12,13)]).max(axis=1)>4)
        steps=np.diff(detected)
        contrasts.append(steps[-1]-steps[0] if len(steps)>=2 else np.nan)
    scores=[]
    templates=np.stack([h/np.linalg.norm(h),b/np.linalg.norm(b)])
    for swap in (False,True):
        z = x.copy()
        z[10050:10110]+=9*b
        for i,p in enumerate((10000,10100,10200)):
            z[p:p+60]+=12*b if swap and i==1 else 6*h
        index=10000+100*np.arange(3)[:,None]+np.arange(-55,56)
        projections=abs(z[index[:,:,None]+t]@templates.T)
        winners=projections.argmax(axis=2)
        best=projections.max(axis=2)
        single=best.argmax(axis=1)
        forward=np.maximum.accumulate(best[0])
        backward=np.maximum.accumulate(best[2,::-1])[::-1]
        j=np.arange(111)
        u=(forward[np.minimum(110,j+40)]+best[1]+backward[np.maximum(0,j-40)]).argmax()
        v=max(0,u-40)
        unique=[best[0,:u+41].argmax(),u,v+best[2,v:].argmax()]
        for arg in (single,unique):
            labels=winners[np.arange(3),arg]
            scores.append(np.mean(np.diff(labels)!=0))
    return echo,np.array(contrasts),np.array(scores)

def matched(cases):
    table=np.zeros((2,3,2))
    for observations in cases.values():
        for r in observations:
            for regular,group,hit in r[0]:
                table[int(regular),group]+=np.array([1.,float(hit)])/(2*len(observations))
    size=table[:,:,0]
    weights=size.min(axis=0)
    rates=table[:,:,1]/np.where(size>0,size,1)
    if weights.sum()==0:
        return np.full(2,np.nan)
    return rates@weights/weights.sum()


def summary(day,cases,trains):
    print("date",day,"waveform files",len(trains))
    means=[]
    results=[item for group in trains.values() for item in group]
    if results:
        z=np.array([item[2] for item in results])
        lags=np.array([item[1] for item in results])
        print("median",np.round(np.median(z,axis=0),6),"wins",np.sum(z[:,0:1]<z[:,1:3],axis=0),
              "lags min median max",min(lags),np.median(lags),max(lags),"lower edge",(lags==150).sum())
    for name,records in trains.items():
        a=np.array([e for _,_,e in records])
        means.append(a.mean(axis=0))
        ex = max(records,key=lambda t:t[2][0]-t[2][1])
        print("late",name,len(a),np.round(a.mean(axis=0),6),"example",ex[0],ex[1],np.round(ex[2],6))
    if means:
        m = np.array(means)
        delta=m[:,1:3]-m[:,0,None]
        drop=(delta.sum(axis=0)-delta)/(len(m)-1)
        print("held mean",np.round(m.mean(axis=0),7),"omission",np.round(drop.min(axis=0),7),np.round(drop.max(axis=0),7))
    pool=[row for group in cases.values() for row in group]
    print("probes",day,len(cases),len(pool))
    for order in range(2):
        for regular in (False,True):
            a = [row[0][order][-1] for row in pool if row[0][order][0]==regular]
            print("echo order class",order,regular,len(a),sum(a))
    for level in range(3):
        for regular in (False,True):
            hits=[hit for row in pool for bit,k,hit in row[0] if bit==regular and level==k]
            print("echo matched bin",level,regular,len(hits),sum(hits))
    print("matched irregular regular",matched(cases))
    for k in (1,2):
        values = np.array([row[k] for row in pool])
        means = np.array([np.nanmean([r[k] for r in g],axis=0) for g in cases.values()])
        print("ramp" if k==1 else "changes","den",np.isfinite(values).sum(axis=0),
              "sums",np.nansum(values,axis=0),"file mean",np.nanmean(means,axis=0))


def ipi_split(day,source,trains):
    # Post hoc. The worksheet row includes the header. Only consult IPI after scoring.
    groups = {"near": defaultdict(list), "away": defaultdict(list)}
    below = near_below = 0
    for name,records in trains.items():
        sheet = xlrd.open_workbook(str(source/(name+".xls"))).sheet_by_index(0)
        column = sheet.row_values(0).index("IPI [ms]")
        for row,lag,loss in records:
            ms = sheet.cell_value(row-1,column)
            assert np.isfinite(ms) and ms > 0
            near = abs(int(lag)-60*ms) <= 15
            groups["near" if near else "away"][name].append(loss[:3])
            if ms < 2.5:
                below += 1
                near_below += int(near)
    print("post hoc IPI",day,"below 2.5 ms",below,"of which near",near_below)
    for label,files in groups.items():
        averages = [np.mean(rows,axis=0) for rows in files.values()]
        local,scale,other = np.mean(averages,axis=0)
        print("post hoc IPI",day,label,sum(map(len,files.values())),"files",len(files),
              "local scale other gain",*(f"{x:.7f}" for x in (local,scale,other,scale-local)))


def run(search,fit,plant,split):
    source=Path(sys.argv[1])
    specs=bank(Path(sys.argv[2]))
    directory=Path(sys.argv[3]) if len(sys.argv)>3 else Path(__file__).parent
    limits=defaultdict(Counter)
    groups=defaultdict(list)
    synthetic=defaultdict(lambda:defaultdict(list))
    counter=0
    for day,name,x,marks in files(source,directory):
        stats=limits[day]
        for row,a in inventory(x,marks,stats):
            score,lag=search(a)
            if score<.25:
                stats["low"]+=1
            elif any(np.ptp(a[-1,j:j+96])==0 for j in (lag,lag+72)):
                stats["flat"]+=1
            else:
                stats["eligible"]+=1
                groups[day].append((name,row,a,lag))
        for i,bg in windows(x,marks):
            synthetic[day][name].append(plant(bg,i,specs[counter%len(specs)]))
            counter+=1
    for day,items in synthetic.items():
        print("selection",day,dict(limits[day]))
        results=defaultdict(list)
        rows=groups[day]
        for i,(name,row,a,k) in enumerate(rows):
            donor=next((v for f,_,v,_ in rows[i+1:]+rows[:i] if f!=name),None)
            if donor is not None:
                results[name].append((row,k,fit(a,donor,k)))
        summary(day,items,results)
        split(day,source,results)


if __name__=="__main__":
    run(lag_search,errors,probes,ipi_split)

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


def fmt(a):
    return np.array2string(np.asarray(a), precision=7, max_line_width=240)


def run():
    root = Path(sys.argv[1])
    here = Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent
    data = defaultdict(list)
    for day, name, x, marks in files(root, here):
        data[day].append(measure(name, x, marks))
    summarize(data)
def restore(x):
    rail = .6*np.max(abs(x),axis=1,keepdims=True)
    y = np.clip(x,-rail,rail)
    lost = abs(y)>=rail
    linear = y.copy()
    for p, mask in zip(linear,lost):
        p[mask] = np.interp(np.flatnonzero(mask),np.flatnonzero(~mask),p[~mask])
    z = y.copy()
    hz = np.fft.rfftfreq(256,1/60000)
    for _ in range(20):
        spectrum = np.fft.rfft(z)
        spectrum[:,(hz<2000)|(hz>18000)] = 0
        v = np.fft.irfft(spectrum)
        z = np.where(lost,np.sign(y)*np.maximum(np.sign(y)*v,rail),y)
    groups = np.array([1 if k==1 else 2 if k==2 else 3 if k<5 else 5 for k in lost.sum(axis=1)])
    return np.column_stack([groups,*[(a*a).sum(axis=1) for a in (x,y,linear,z)]])


def locate(x):
    v = x*np.hanning(256)
    y = abs(np.fft.rfft(v))
    idx = np.arange(len(x))
    k = np.argmax(y[:,10:77],axis=1)+10
    a,b,c = y[idx,k-1], y[idx,k], y[idx,k+1]
    d = np.divide(.5*(a-c),a-2*b+c,out=np.zeros(len(x)),where=a-2*b+c!=0)
    fine = abs(np.fft.rfft(v,n=8192))[:,320:2433].argmax(axis=1)/32+10
    return k,k+np.clip(d,-.5,.5),fine


def singles(bg):
    t = np.arange(256)
    envelope = np.exp(-t/180)
    x = bg+8*np.cos(2*np.pi*40.4*t/256)*envelope
    y = x+2*np.cos(2*np.pi*47.6*t/256)*envelope
    flags = []
    for weight in (1,np.hanning(256)):
        powers = abs(np.fft.rfft(np.stack((x,y))*weight))
        scores = powers[:,:,46:51].max(axis=2)/powers[:,:,38:43].max(axis=2)
        k = np.argsort(-scores[1],kind="stable")[4*len(x)//5-1]
        hits = (scores>scores[1,k])|((scores==scores[1,k])&(np.arange(len(x))<=k))
        assert hits[1].sum()==4*len(x)//5
        flags.append(hits[0])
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

"""One-channel review of both continuations of a #443 stereo trial."""
from collections import Counter
import contextlib
import csv
from functools import lru_cache
import io
from pathlib import Path
import sys
import numpy as np
from scipy.signal import resample_poly
import soundfile as sf
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from experiments import stereo_drift as drift
from experiments.id_driftvoice_data import chosen

FS = drift.FS


def trials(path):
    with np.load(path) as z:
        pulses = z['pulses']
    t = pulses[:,0].astype(int)
    lag,sign,clip = pulses[:,1],np.sign(pulses[:,2]),pulses[:,3]
    seq = list(drift.series(t,lag,Counter()))
    positions = {h[-1]:j for j,h in enumerate(seq)}
    capture = io.StringIO()
    with contextlib.redirect_stdout(capture):
        list(drift.measure(path))
    for line in capture.getvalue().splitlines():
        fields = line.split()
        if fields[0]!='trial' or fields[11]!='scored':
            continue
        a,b = list(map(int,fields[2:6])),list(map(int,fields[6:10]))
        ib = int(fields[10])
        i = a[-1]
        for nxt in seq[positions[i]+1:]:
            ia = nxt[-1]
            if t[ia]-t[i] > 1.5*FS:
                break
            if abs(lag[ia]-lag[i])>16:
                continue
            if (t[ia]>t[i]+.05*FS and len(nxt)>=2 and nxt[-2]==i and
                sign[ia]==sign[i] and not clip[ia] and abs(t[ia]-t[ib])>=.030*FS):
                yield a,b,ia,ib,t
            break


def evaluate(path):
    trials_here = sorted(trials(path.with_suffix('.npz')),key=lambda r:r[4][r[0][-1]])
    if not trials_here:
        return
    with sf.SoundFile(path) as f:
        rate = f.samplerate
        f.seek(54*rate)
        raw = f.read(always_2d=True)[:,0].copy()
    x = resample_poly(raw,FS,rate)
    hz = np.fft.rfftfreq(1024,1/FS)
    edges = np.linspace(3500,24000,13)
    @lru_cache(maxsize=None)
    def feature(sample):
        j = sample-54*FS
        v = x[j-384:j+384]
        assert len(v)==768
        v = v-v.mean()
        peak = 20*np.log10(abs(v).max()+1e-12)
        p = abs(np.fft.rfft(v*np.hanning(len(v)),n=1024))**2
        spec = np.array([10*np.log10(p[(hz>=l)&(hz<h)].mean()+1e-12)
                         for l,h in zip(edges,edges[1:])])
        return spec-spec.mean(),peak

    def describe(ids,t):
        times = t[ids]
        shape,level = map(np.array,zip(*(feature(j) for j in times)))
        early = np.stack([feature(j-2400)[0] for j in times])
        center = np.median(shape,axis=0)
        return center,np.median(level),times[-1]+np.median(np.diff(times)),np.median(early,axis=0),2*np.median(np.linalg.norm(shape-center,axis=1))

    def compare(j,t,profile):
        center,level,next_time,early,radius = profile
        v,peak = feature(t[j])
        dist = np.linalg.norm(v-center)
        return np.array([dist,abs(peak-level),abs(t[j]-next_time),
                         np.linalg.norm(feature(t[j]-2400)[0]-early)]),dist<=radius

    end = -1
    for a,b,ia,ib,t in trials_here:
        lo,hi = min(t[a[0]],t[b[0]]),max(t[ia],t[ib])
        independent = lo>end
        if independent:
            end = hi
        pa,pb = describe(a,t),describe(b,t)
        for side,idx,own,other in [('A',ia,pa,pb),('B',ib,pb,pa)]:
            yes,inside = compare(idx,t,own)
            no,wrong = compare(idx,t,other)
            right = yes[0]<no[0] and inside
            false = no[0]<yes[0] and wrong
            yield [path.stem,drift.day(path.stem),int(independent),*a,*b,ia,ib,side,
                   *((yes<no)+.5*(yes==no)),int(right),int(false),int(wrong)]


def report(rows,title):
    dates = sorted({r[1] for r in rows})
    groups = []
    for day in dates:
        sub = [r for r in rows if r[1]==day]
        x = np.array([r[-7:] for r in sub])
        groups.append(x.mean(0))
        print(title,day,len(sub)//2,*np.round(x[:,:4].mean(0),6),*x[:,4:].sum(0).astype(int))
    if groups:
        print(title,'mean',len(dates),len(rows)//2,*np.round(np.mean(groups,0),6))
        if len(groups)>1:
            diff = [np.delete(groups,i,axis=0).mean(0) for i in range(len(groups))]
            print(title,'minimum omission gains over level and early',
                  *np.round([min(v[0]-v[j] for v in diff) for j in (1,3)],6))


if __name__ == '__main__':
    folder,output = map(Path,sys.argv[1:3])
    rows = []
    with output.open('w') as f:
        writer = csv.writer(f)
        writer.writerow('station file day disjoint a1 a2 a3 a4 b1 b2 b3 b4 a5 b5 target spectrum level timing early right wrong masked'.split())
        for _,station,name,*_ in chosen('--middle' in sys.argv):
            trials_here = list(evaluate(folder/name))
            print('file',station,name,len(trials_here)//2,flush=True)
            writer.writerows([[station]+r for r in trials_here])
            rows.extend([(station,r) for r in trials_here])
    print('group date trials spectrum level timing early right wrong masked (date totals, mean row gives rates)')
    report([r for _,r in rows],'all')
    report([r for _,r in rows if r[2]],'disjoint')
    for s in ('4','17'):
        report([r for k,r in rows if k==s],'station'+s)

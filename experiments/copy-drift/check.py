"""Cross-receiver test for a drifting acoustic copy. Units below are 50 kHz samples."""
from pathlib import Path
import csv
import hashlib
import subprocess
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
from scipy.ndimage import maximum_filter1d

LO, HI = 250, 75000
GRID = np.arange(LO, HI+1, 5)
SOS = butter(4, [2000, 18000], fs=500000, btype='bandpass', output='sos')


def verify(path, expected):
    with path.open('rb') as f:
        if hashlib.file_digest(f, 'sha256').hexdigest() != expected:
            raise ValueError(path)


def records(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def audio(path, pair):
    buf = subprocess.check_output(['ffmpeg','-v','error','-i',str(path),
                                   '-f','s16le','-acodec','pcm_s16le','-'])
    raw = np.frombuffer(buf, '<i2').reshape(30000000, 6)
    return [sosfiltfilt(SOS, raw[:,k])[::10].copy() for k in pair]


def correlations(y, t):
    # Index by lag. Include headroom for displaced controls.
    x = y[t-50-HI-510:t+50]
    template = x[-100:]
    energy = np.correlate(x*x, np.ones(100))
    den = np.sqrt(energy*(template @ template))
    num = np.abs(np.correlate(x, template))
    return np.divide(num, den, out=np.zeros_like(num), where=den>0)[::-1]


def predict(y, marks):
    r = np.stack([correlations(y,t)[:HI+1] for t in marks])
    r[:,:LO] = 0
    score = np.median(maximum_filter1d(r,11,axis=1)[:,GRID], axis=0)
    seed = GRID[score.argmax()]
    a, b = max(LO,seed-50), min(HI,seed+50)
    lags = a + r[:,a:b+1].argmax(axis=1)
    i,j = np.triu_indices(len(marks),1)
    slope = np.median((lags[j]-lags[i])/(marks[j]-marks[i]))
    x = marks - marks[0]
    line = np.median(lags-slope*x) + slope*x
    return seed, slope, (np.full(len(x), np.median(lags)), line)


def evaluate(r, pred, width):
    def at(z,lag):
        if not LO <= lag <= HI:
            return [0.,0.]
        k = round(lag)
        return [max(z[k+offset-width:k+offset+width+1]) for offset in (0,500)]
    peaks = [at(z,lag) for z,lag in zip(r,pred)]
    s,c = np.median(peaks, axis=0)
    return s,c,int(s>=.55 and s-c>=.15)


def measure(channels, row, origin):
    gaps = np.array(row['gaps_ms'].split(), dtype=float)
    marks = np.rint(50000*(float(row['start'])-origin) +
                    50*np.cumsum(np.r_[0,gaps])).astype(int)
    assert len(marks)==int(row['clicks']) and min(np.diff(marks))>0
    seed,slope,models = predict(channels[0],marks)
    r = [correlations(channels[1],t) for t in marks]
    return (seed/50,slope*1000,
            {w:[evaluate(r,p,w) for p in models] for w in (5,2,10)})


def flagged(r):
    return 'double' in r['flags'].split()


def run(root, directory):
    calls = root/'hawaii-codas.csv'
    enc = root/'hawaii-codas-encounters.csv'
    verify(calls,'04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0')
    verify(enc,'5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66')
    rows = records(calls)
    pairs = {r['encounter']:list(map(int,r['pair'].split())) for r in records(enc)}
    output = []
    for m in records(Path(__file__).with_name('manifest.csv')):
        day, t = m['encounter'],int(m['origin'])
        path = directory/m['url'].split('/')[-1]
        verify(path,m['sha256'])
        channels = audio(path,pairs[day])
        pool = {i:r for i,r in enumerate(rows) if r['encounter']==day and
                t+1.55<=float(r['start']) and float(r['end'])<=t+59.95}
        for i,q in pool.items():
            if not flagged(q):
                continue
            def rank(j):
                return (abs(int(q['clicks'])-int(rows[j]['clicks'])),
                        abs(float(q['start'])-float(rows[j]['start'])),j)
            choices = [j for j,r in pool.items() if not flagged(r) and
                       (float(r['end'])<float(q['start']) or float(q['end'])<float(r['start']))]
            other = min(choices,key=rank,default=None)
            for k in (i,other):
                if k is not None:
                    output.append((day[:10],i,k,*measure(channels,rows[k],t)))
    assert sorted(i for _,i,k,*_ in output if i==k)==[i for i,r in enumerate(rows) if flagged(r)]
    return sorted(output)


def summarize(label, group, w):
    if not group:
        print(label,0)
        return
    fixed,line = np.array([x[-1][w] for x in group]).transpose(1,0,2)
    print(label,len(group),'median fixed/line/gain',
          *(f'{np.median(v):.4f}' for v in (fixed[:,0],line[:,0],line[:,0]-fixed[:,0])),
          'pass',int(fixed[:,2].sum()),int(line[:,2].sum()))


if __name__=='__main__':
    data = run(Path(sys.argv[1]),Path(sys.argv[2]))
    for width in (5,2,10):
        print('radius ms',width/50)
        print('date flag tested seed_ms slope_ms/s fixed displaced pass line displaced pass')
        for day,i,k,seed,slope,res in data:
            print(day,i,k,f'{seed:.2f}',f'{slope:.4f}',
                  *(f'{s:.4f} {c:.4f} {p}' for s,c,p in res[width]))
        for flag in (True,False):
            rows = [x for x in data if (x[1]==x[2])==flag]
            summarize('flags' if flag else 'controls',rows,width)
            for day in sorted({x[0] for x in data}):
                summarize(day,[x for x in rows if x[0]==day],width)
                summarize('omit '+day,[x for x in rows if x[0]!=day],width)

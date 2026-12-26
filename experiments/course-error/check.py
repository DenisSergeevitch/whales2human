"""Independent streaming endpoint recount and post-score audio positive control."""
from pathlib import Path
import sys
import numpy as np
import soundfile as sf

root = Path(sys.argv[1])
cases = {'sw18_140a': (0, [13980,13800,20700,20940,31140,30840]),
         'sw21_215b': (13570.05, [20040,20160,42120,42180])}
latest = {}
with (root/'clall.txt').open() as stream:
    next(stream)
    for line in stream:
        _, stamp, name, depth = line.split()
        tag = name.strip('"')
        if tag in cases and depth != 'NA':
            offset, issues = cases[tag]
            time = float(stamp)+offset
            for t in issues:
                for end in range(t-60,t+21,20):
                    key = tag,end
                    if end-2 <= time <= end and time > latest.get(key,(-1,))[0]:
                        latest[key] = time,float(depth)
for tag, (_, issues) in cases.items():
    errors = []
    for t in issues:
        z = [latest[tag,end][1] for end in range(t-60,t+21,20)]
        steps = [y-x for x,y in zip(z,z[1:])]
        errors.append([abs(steps[3]-steps[2]),abs(steps[1]-steps[0])])
    print(tag, np.mean(np.subtract(errors[::2],errors[1::2]),axis=0))

# Is there any common impulse structure at the published offsets?
def envelope(stem):
    x, rate = sf.read(root/'S04'/f'sw140{stem}.flac')
    assert rate == 60000
    d = abs(np.diff(x))
    y = np.log1p(d[:len(d)//60*60].reshape(-1,60).max(axis=1)/np.median(d))
    y -= y.mean()
    return y/np.linalg.norm(y)


for i,j,lag in [(15,19,1190),(16,21,-18280)]:
    a,b = envelope(f'a_Coda_{i}'),envelope(f'b_Coda_{j}')
    n = len(a)+len(b)-1
    corr = np.fft.irfft(np.fft.rfft(a[::-1],n)*np.fft.rfft(b,n),n)
    for center in (lag,lag+1000,lag-1000):
        left = len(a)-1+center-100
        peak = left+corr[left:left+201].argmax()
        print(i,j,center,peak-len(a)+1,round(float(corr[peak]),5))

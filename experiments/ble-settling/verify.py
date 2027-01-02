"""Independent primary recount via pair differences, full FFT and list medians."""
from hashlib import sha256
from itertools import combinations
from math import log10
from pathlib import Path
from statistics import median
import sys

import numpy as np
import soundfile as sf


def extract(path, digest):
    assert sha256(path.read_bytes()).hexdigest() == digest
    v, l = [], []
    pairs = list(combinations(range(4),2))
    old = None
    with sf.SoundFile(path) as f:
        while True:
            data = f.read(80000)
            if len(data) < 80000:
                return v,l
            assert f.samplerate == 16000 and f.channels == 4
            data = data.T
            # Four-channel residual energy equals one fourth of the
            # sum of squared pairwise differences.
            z = np.fft.fft(data*np.hanning(80000))[:,100:501]
            numerator = sum(np.vdot(z[i]-z[j],z[i]-z[j]).real for i,j in pairs)/4
            l.append(10*log10(numerator/(abs(z)**2).sum()))
            frames = np.lib.stride_tricks.sliding_window_view(data,1024,axis=1)[:,:155*512:512]
            ft = np.fft.fft(frames*np.hanning(1024))[:,:,26:225]
            c = np.stack([(ft[i]*ft[j].conj()).mean(axis=0) for i,j in pairs])
            unit = c/(abs(c)+1e-20)
            if old is not None:
                mismatch = (abs(unit-old)**2 + 2-abs(unit)**2-abs(old)**2)/2
                v.append(float(mismatch.mean()))
            old = unit


def scan(v,l):
    choices = []
    for t in range(12,len(l)-11):
        delta = median(v[:t-1])-median(v[t:])
        drop = median(l[:t])-median(l[t:])
        choices.append((min(delta*10,drop/3), -t, delta, drop))
    return max(choices)


def check(root):
    lines = Path(__file__).with_name("plan.md").read_text().splitlines()
    items = [s.split("|")[1:4] for s in lines if s.startswith(("| A |","| B |"))]
    arrays = []
    for unit, stamp, digest in items:
        code = "384" if unit.strip()=="A" else "705"
        fn = root / ("AMAR"+code+".20191028T"+stamp.strip()+"Z.flac")
        arrays.append(extract(fn,digest.strip()))
    a, b, l1, l2 = arrays
    v,l = b
    assert [len(p) for x,p in arrays] == [107,107,59,107]
    # A block zero begins 331 seconds after B, nearest B index 66.
    for key, series, off in (("B",b,0),("later1",l1,0),("later2",l2,0),
                             ("A part",(a[0][:40],a[1][:41]),0),("B part",(v[66:],l[66:]),66)):
        j, negcut, dv, dl = scan(*series)
        print(key, (off-negcut)*5, "J %.5f dV %.5f dL %.5f" % (j,dv,dl))
    j, negcut, *_ = scan(v,l)
    n = sum(scan(v,l[t:]+l[:t])[0] >= j for t in range(1,len(l)))
    print("rotation rivals",n,"of",len(l)-1,"matched post",len(l)-max(66,-negcut))
    print("L differences %.5f %.5f" % tuple(median(l[-negcut:])-median(p) for _,p in [l1,l2]))


if __name__=="__main__":
    check(Path(sys.argv[1]))

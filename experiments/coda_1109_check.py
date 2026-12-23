"""Independent T-1109 check with direct mixed windows and BA coefficients."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import fmean
import sys

import numpy as np
import soundfile
import xlrd


def recordings(root, directory):
    expected = {}
    for manifest in ("may-audio.sha256", "inputs.sha256"):
        for line in (directory/manifest).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                expected[Path(name).name] = digest
    keys = sorted(k[:-5] for k in expected if k.endswith(".flac"))
    assert len(keys) == 27
    for file in keys:
        for ext in (".flac", ".xls"):
            with (root/(file+ext)).open("rb") as data:
                if sha256(data.read()).hexdigest() != expected[file+ext]:
                    raise ValueError("Digest mismatch")
        sheet = xlrd.open_workbook(str(root/(file+".xls"))).sheets()[0]
        labels = {}
        for r in range(1, sheet.nrows):
            vals = sheet.row_values(r, start_colx=4)
            if any(t != "" for t in vals):
                labels[r+1] = [int(np.rint(v*60000)) for v in vals if v != ""]
        signal, fs = soundfile.read(root/(file+".flac"), dtype="float64")
        assert fs == 60000 and signal.ndim == 1
        yield file, labels, signal*32768


def focus(x, t):
    v = x[t-120:t+121]
    return t-120+int(np.argmax(abs(v*len(v)-sum(v))))


from scipy.signal import butter, lfilter, filtfilt, freqz


def selected(signal, times):
    for i in range(len(signal)//4096):
        first = 4096*i
        j = np.searchsorted(times, first-1200)
        if j < len(times) and times[j] < first+4096+1200:
            continue
        y = signal[first:first+4096]
        if y.max() == y.min() or max(y.max(), -y.min()) >= .999*32768:
            continue
        if bytes(64) in (y != 0).astype("uint8").tobytes():
            continue
        yield i


def recount(x, keep, filt, shift):
    b, a = filt
    addition = np.zeros(4096)
    j = np.arange(60)
    addition[2048:2108] = 20*np.cos(2*np.pi*j*10000/60000)*np.exp(-j/8)
    scores = []
    for i in range(0,len(keep),64):
        waves = x[keep[i:i+64,None]*4096+np.arange(4096)]
        original = (waves-waves.mean(axis=1, keepdims=True))/waves.std(axis=1, keepdims=True)
        combined = np.stack((original, original+addition))
        forward = lfilter(b,a,lfilter(b,a,combined))
        fb = filtfilt(b,a,combined)
        earlier = slice(1988,2048)
        later = slice(1988+shift,2048+shift)
        scores.append(np.stack([abs(v).max(axis=-1) for v in (
            combined[:,:,earlier], fb[:,:,earlier], forward[:,:,earlier], forward[:,:,later])]))
    scores = np.concatenate(scores,axis=2)
    counts = []
    for blank, added in scores:
        level = sorted(zip(blank,-keep))[-(len(keep)//20)]
        no = [z < level for z in zip(blank,-keep)]
        yes = [z >= level for z in zip(added,-keep)]
        assert len(keep)-sum(no) == len(keep)//20
        counts.append(sum(a and b for a,b in zip(no,yes)))
    return np.array(counts)


def verify(root, directory):
    b,a = butter(4,[1/15,.6],btype="band")
    impulse = np.zeros(4096)
    impulse[0] = 1.
    power = lfilter(b,a,lfilter(b,a,impulse))**2
    shift = round(sum(i*v for i,v in enumerate(power))/sum(power))
    _, h = freqz(b,a,worN=2048)
    _, h2 = freqz(np.convolve(b,b),np.convolve(a,a),worN=2048)
    print("shift, polynomial magnitude error",shift, max(abs(abs(h)**2-abs(h2))))
    results = defaultdict(list)
    for name, labels, x in recordings(root,directory):
        keep = np.array(list(selected(x, np.array(sorted(t for r in labels.values() for t in r)))))
        if len(keep) >= 40:
            counts = recount(x, keep, (b,a), shift)
            print(name, len(keep), *counts, flush=True)
            results[name[:5]].append((len(keep),counts))
    for day,v in results.items():
        print(day,len(v),sum(n for n,c in v),np.sum([c for n,c in v],axis=0),
              np.mean([c/n for n,c in v],axis=0))


if __name__ == "__main__":
    verify(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent)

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
def seam(z):
    energies = np.convolve(z*z, np.ones(31), mode="same")
    start = 1024-60
    anchor = start+int(energies[start:start+121].argmax())
    flank = np.median(energies[(1024+np.arange(240,961)[:,None]*[-1,1])])
    scores = []
    for shift, pad in [(0, 0), (256, 0), (0, 16)]:
        values = []
        for offset in (-12, -6, 0, 6, 12):
            boundary = anchor+offset+shift
            samples = np.arange(start, start+121)
            left = boundary+512*((samples-boundary)//512)
            a = np.maximum(samples-15, left-pad)
            b = np.minimum(samples+16, left+512+pad)
            cumulative = np.r_[0., np.cumsum(z*z)]
            values.append(np.max(cumulative[b]-cumulative[a]))
        scores.append(values)
    return energies[anchor], flank, np.array(scores)


def windows(x, times):
    m = len(x)//4096
    w = x[:m*4096].reshape(m,4096)
    clean = np.array([not np.any((times>=4096*i-1200) & (times<4096*(i+1)+1200))
                      for i in range(m)])
    keep = clean & (abs(w).max(axis=1)<.999*32768) & (np.ptp(w, axis=1)>0)
    w = w[keep]
    w = w[[bytes(64) not in (v!=0).astype("u1").tobytes() for v in w]]
    background = (w[:,2043:2210]-w.mean(axis=1)[:,None])/w.std(axis=1)[:,None]
    u = np.arange(-5,162)
    raw = np.zeros((len(w),5,3,2))
    def pulse(t):
        return np.cos(np.pi*t/3)*np.exp(-t/8)*((t>=0) & (t<60))
    for j, d in enumerate((30,60,90,120,150)):
        for k, amp in enumerate((3,7,0)):
            a = background+18*pulse(u)+amp*pulse(u-d)
            energy = np.cumsum(np.pad(a*a,((0,0),(1,0))),axis=1)
            rms = np.sqrt(np.maximum(0, (energy[:,11:]-energy[:,:-11])/11))
            low = (rms[:,1:]<2.5)
            ready = np.lib.stride_tricks.sliding_window_view(low,5,axis=1).all(axis=2)
            idx = np.arange(d-6,d+7)
            active = np.maximum.accumulate(ready,axis=1)[:,idx-6]
            raw[:,j,k,0] = (rms[:,idx]*(idx>=90)).max(axis=1)
            raw[:,j,k,1] = (rms[:,idx]*active).max(axis=1)
    flat = raw.reshape(-1,3,2)
    order = np.argsort(-flat[:,0],axis=0,kind="stable")[len(flat)//20-1]
    cut = flat[order,0,np.arange(2)]
    assert np.all(cut>0)
    ok = (flat>cut) | ((flat==cut) & (np.arange(len(flat))[:,None,None]<=order))
    assert np.all(ok[:,0].sum(axis=0)==len(flat)//20)
    return ok.reshape(raw.shape)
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

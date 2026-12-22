"""T-1109. Synthetic onsets at fixed empty-window alarm counts."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
import xlrd


def files(root, directory):
    launch = {Path(s).stem for s in (directory/"launch-files.txt").read_text().splitlines()
              if s.startswith("S04/")}
    pins = {}
    for source in ("inputs.sha256", "may-audio.sha256"):
        for line in (directory/source).read_text().splitlines():
            digest, name = line.split()
            if name.startswith("S04/"):
                pins[Path(name).name] = digest
    assert len(launch) == 27
    for name in sorted(launch):
        for ext in (".xls", ".flac"):
            path = root/(name+ext)
            if sha256(path.read_bytes()).hexdigest() != pins[path.name]:
                raise ValueError("Wrong S04 version for "+path.name)
        x, rate = sf.read(root/(name+".flac"), dtype="int16")
        assert rate == 60000 and x.ndim == 1
        s = xlrd.open_workbook(str(root/(name+".xls"))).sheet_by_index(0)
        rows = {}
        for i in range(1, s.nrows):
            r = s.row_values(i)
            marks = [round(v*rate) for v in r[4:] if v != ""]
            if marks:
                assert len(marks) == r[0] and np.all(np.diff(marks) > 0)
                rows[i+1] = marks
        assert name.startswith(("sw140", "sw143"))
        yield 20 if name.startswith("sw140") else 23, name, x.astype(float), rows


def peak(x, mark):
    w = x[mark-120:mark+121]
    return int(mark-120+np.argmax(abs(w-w.mean())))


def fmt(v):
    return " ".join(f"{x:.7f}" for x in v)


from scipy.signal import butter, freqz_sos, sosfilt, sosfiltfilt

N = 4096
MID = 2048
NAMES = ("raw", "forward-backward", "forward", "corrected")


def select(x, marks, stats):
    n, tail = divmod(len(x), N)
    stats.update(blocks=n, tail=tail)
    for i, v in enumerate(x[:n*N].reshape(n, N)):
        if np.any((marks >= i*N-1200) & (marks <= i*N+N-1+1200)):
            stats["near"] += 1
            continue
        if abs(v).max() >= .999*32768:
            stats["rail"] += 1
            continue
        if not np.ptp(v):
            stats["flat"] += 1
            continue
        if np.diff(np.r_[-1,np.flatnonzero(v),N]).max() > 64:
            stats["zero"] += 1
            continue
        yield i


def methods(x, sos, delay):
    raw = x[..., MID-60:MID+61]
    fb = sosfiltfilt(sos,x,axis=-1)[...,MID-60:MID+61]
    ff = sosfilt(sos,sosfilt(sos,x,axis=-1),axis=-1)
    return np.stack([raw,fb,ff[...,MID-60:MID+61],ff[...,MID+delay-60:MID+delay+61]],axis=-2)


def tally(name, empty, positions, pulse, examples):
    n = len(positions)
    maxima = abs(empty[:, :, :60]).max(axis=2)
    # Sorting is stable in the retained original block order.
    idx = np.argsort(-maxima, axis=0, kind="stable")[n//20-1]
    cutoff = maxima[idx, np.arange(4)]

    def crossings(y):
        amp = abs(y)
        return ((amp > cutoff[:, None]) |
                ((amp == cutoff[:, None]) & (positions[:, None, None] <= positions[idx][None, :, None])))

    alarm = crossings(empty)[:, :, :60].any(axis=2)
    assert np.all(alarm.sum(axis=0)==n//20)
    answers = []
    for strength in (10,20,40):
        reached = crossings(empty+strength*pulse)
        early = reached[:, :, :60].any(axis=2) & ~alarm
        answers.append(early)
        if strength == 20:
            first = np.where(reached.any(axis=2), reached.argmax(axis=2)-60, np.nan)
            for i in range(n):
                key = bool(early[i,1]), bool(early[i,3])
                examples.setdefault(key, (name,int(positions[i]),first[i].tolist()))
    print("file",name,n,"null",n//20,"new",*answers[1].sum(axis=0),"cutoff",fmt(cutoff))
    return np.stack(answers,axis=1), first, n//20


def run(root, directory):
    sos = butter(4,[2000,18000],btype="bandpass",fs=60000,output="sos")
    _, z = freqz_sos(sos, worN=2048)
    _, zz = freqz_sos(np.vstack([sos,sos]), worN=2048)
    error = np.max(abs(abs(z)**2-abs(zz)))
    assert error < 1e-12
    impulse = np.zeros(N)
    impulse[0] = 1.
    energy = sosfilt(sos,sosfilt(sos,impulse))**2
    centroid = np.average(np.arange(N),weights=energy)
    delay = round(float(centroid))
    print("delay", centroid, delay, "magnitude error",error)
    signal = np.zeros(N)
    j = np.arange(60)
    signal[MID:MID+60] = np.cos(j*np.pi/3)*np.exp(-j/8)
    pulse = methods(signal,sos,delay)
    dates, examples, stats = defaultdict(list),defaultdict(dict),defaultdict(Counter)
    for day, name, x, rows in files(root, directory):
        marks = np.array(sum(rows.values(),[]))
        positions = np.array(list(select(x,marks,stats[day])))
        if len(positions) < 40:
            print("too few",name,len(positions))
            continue
        parts = []
        for start in range(0,len(positions),128):
            v = x[positions[start:start+128,None]*N+np.arange(N)]
            v -= v.mean(axis=1,keepdims=True)
            v /= np.sqrt((v*v).mean(axis=1,keepdims=True))
            parts.append(methods(v,sos,delay))
        dates[day].append(tally(name,np.vstack(parts),positions,pulse,examples[day]))
    for day, summaries in sorted(dates.items()):
        records, times, counts = zip(*summaries)
        totals = np.concatenate(records)
        means = np.stack([r.mean(axis=0) for r in records])
        print("May",day,dict(stats[day]),"files windows alarms",len(records),len(totals),sum(counts))
        print("order", *NAMES)
        for k, amp in enumerate((10,20,40)):
            print(amp,"induced",*totals[:,k,:].sum(axis=0),"means",fmt(means[:,k,:].mean(axis=0)))
        first = np.vstack(times)
        print("median first sample",fmt(np.nanmedian(first,axis=0)),"missing",*np.isnan(first).sum(axis=0))
        gain = means[:,1,1:2]-means[:,1,[0,3]]
        omitted = (gain.sum(axis=0)-gain)/(len(means)-1)
        print("real gains",fmt(gain.mean(axis=0)),"omit",fmt(omitted.min(axis=0)),"to",fmt(omitted.max(axis=0)))
        print("examples (fb, corrected)",examples[day])


if __name__ == "__main__":
    run(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv)>2 else Path(__file__).parent)

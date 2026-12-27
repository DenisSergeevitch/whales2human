"""Check pre-event directions at selected peaks without refitting delays to the event."""
import csv
import sys
from collections import Counter
from itertools import combinations
from pathlib import Path

import numpy as np
import soundfile as sf
from scipy.signal import butter, resample_poly, sosfilt

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sources
from directions import FS, MS, cones, load_clicks
from recordings import selected, recording
from score import write

FILTER = butter(4, [2000,7600], btype="bandpass", fs=FS, output="sos")
TRIPLES = [[(i,j) for i,j in combinations(range(4),2) if k not in (i,j)] for k in range(4)]


def alignment(y, arms, direction):
    """Mean of the three pairwise correlations remaining after each channel deletion."""
    delay = np.zeros(4)
    delay[[1,3,0]] = -direction * arms * FS / 1500
    q = np.rint(delay * 16).astype(int)
    index = (1024 + np.arange(-12,12)[:,None])*16 + q[None,:]
    z = y[index,np.arange(4)]
    size = np.linalg.norm(z,axis=0)
    if np.any(size == 0):
        return np.full(4,np.nan)
    gram = (z/size).T @ (z/size)
    return np.array([np.mean([gram[i,j] for i,j in pairs]) for pairs in TRIPLES])


def measure(stream, sample, arms, expected, other):
    stream.seek(sample-1024)
    x = stream.read(2049, dtype="float64", always_2d=True)
    if x.shape != (2049,4) or stream.samplerate != FS:
        raise ValueError("Check file")
    y = sosfilt(FILTER,x,axis=0)
    e = np.convolve(np.sum(y[1019:1029]**2,axis=1),np.ones(8),"valid")
    up = resample_poly(y,16,1,axis=0)
    margin = alignment(up,arms,expected)-alignment(up,arms,other)
    return float(e[1]), int(e[1]>=e[0] and e[1]>e[2]), float(margin.min())


def check(folder):
    sources.verify(folder)
    with (folder/"audio.csv").open() as f:
        changed = {(r["unit"],r["anchor"]):r for r in csv.DictReader(f)}
    with (sources.TABLES/"recorders.csv").open() as f:
        arms = {r["recorder"]:np.array([float(r[k])/100 for k in ("x_cm","y_cm","up_cm")])
                for r in csv.DictReader(f)}
    cases = selected(folder)
    records, anchors = [], []
    for unit in sources.UNITS[:2]:
        table = load_clicks(folder / (unit+".parquet"),
                            [g[0]["stamp"] for _,g in cases.values() if g[0]["unit"]==unit])
        for name,(digest,group) in cases.items():
            if group[0]["unit"]!=unit:
                continue
            with sf.SoundFile(recording(folder,name,digest)) as stream:
                for r in group:
                    m = changed.pop((unit,r["anchor"]))
                    offset = int(r["shift"])*FS
                    h = int(r["h"])*FS + offset
                    frozen = cones(table[r["stamp"]],h,Counter())
                    A,B = (frozen[int(r[k])].centre for k in ("A","B"))
                    a,b,p = (int(r[k]) for k in ("a","b","p"))
                    energy, ap, am = measure(stream,offset+a,arms[unit],A,B)
                    _, bp, bm = measure(stream,offset+b,arms[unit],B,A)
                    ref = dict(unit=unit, stamp=r["stamp"], anchor=r["anchor"],
                               a_peak=ap, b_peak=bp, a_margin=am, b_margin=bm)
                    anchors.append(ref)
                    for label,delta in (("close",0),("early",-100),("late",100)):
                        if m[label] != "1":
                            continue
                        due = a + delta*MS
                        t = min(map(int,m["new_times"].split()),key=lambda x: (abs(x-due),x))
                        if abs(t-due) > 8*MS:
                            raise ValueError("Peak outside gate")
                        level, peak, margin = measure(stream,offset+t,arms[unit],B,A)
                        error = t-b-p-int(r["residual"]) if int(r["first"]) else None
                        records.append(dict(**ref,gate=label,offset=t-a,new_peak=peak,
                                            new_margin=margin,weaker=int(level<energy),error=error))
    if changed:
        raise ValueError("Missing comparisons")
    write(folder/"anchors.csv",anchors)
    write(folder/"wave.csv",records)
    print("gate n A_peak B_peak A B new_peak new_B A+new_B new_weaker")
    for group in ("all","close","early","late"):
        rows = anchors if group=="all" else [r for r in records if r["gate"]==group]
        print(group, len(rows), sum(r["a_peak"] for r in rows), sum(r["b_peak"] for r in rows),
              sum(r["a_margin"]>0 for r in rows), sum(r["b_margin"]>0 for r in rows),
              *([] if group=="all" else [sum(r["new_peak"] for r in rows),
                 sum(r["new_margin"]>0 for r in rows),
                 sum(r["a_margin"]>0 and r["new_margin"]>0 for r in rows),
                 sum(r["weaker"] for r in rows)]))
    print("anchor gate offset A_margin B_margin new_margin weaker witness_error_samples")
    for r in records:
        print(r["anchor"],r["gate"],r["offset"],
              *(f"{r[k]:+.4f}" for k in ("a_margin","b_margin","new_margin")),
              r["weaker"], "-" if r["error"] is None else r["error"])


if __name__ == "__main__":
    check(sources.external(sys.argv[1]))

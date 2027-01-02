"""Post hoc rival-peak audit under the recorded selection rule."""
from pathlib import Path
import sys

import numpy as np
import soundfile as sf
from scipy.signal import sosfiltfilt

sys.path.insert(0,str(Path(__file__).resolve().parent))
from bands import data, angle, I, J, FILTERS, measure, ray, fit, assessment


def near(peaks, wide):
    choices = []
    for curve, lag in zip(peaks.T,wide):
        ids = np.flatnonzero((curve[1:-1]>curve[:-2]) & (curve[1:-1]>=curve[2:])
                             & (curve[1:-1]>=.4))+1
        if len(ids)==0:
            return None
        choices.append(min(ids,key=lambda j: abs((j-144)/16-lag)))
    return (np.array(choices)-144)/16,peaks[choices,np.arange(6)]


def check(tables,audio):
    total = changed = absent = failed = 0
    for case,station,path,ticks,sites,refs in data(tables,audio):
        design = sites[J]-sites[I]
        for role,t in zip("AB",ticks):
            x,sr = sf.read(path,start=t-3200,frames=6400)
            v = measure(x,sites)
            filters = [sosfiltfilt(f,x,axis=0) for f in FILTERS]
            for w,start in enumerate((3176,3152)):
                _,broad = ray(x,filters[0],start,design,True)
                assert v[0,w] is not None
                for b in (1,2):
                    if v[b,w] is None:
                        continue
                    total += 1
                    curves,old = ray(x,filters[b],start,design,True)
                    result = near(curves,broad)
                    if result is None:
                        absent += 1
                        continue
                    tau,heights = result
                    alt = fit(tau,design,heights)
                    if np.array_equal(tau,old):
                        assert alt is not None
                        continue
                    changed += 1
                    print(case,station,role,"band",b,"window",w)
                    for k in np.flatnonzero(tau!=old):
                        print("pair",I[k]+1,J[k]+1,"wide, old, alt lags",broad[k],old[k],tau[k],
                              "old, alt correlation",f"{max(curves[:,k]):.6f}",f"{heights[k]:.6f}")
                    if alt is None:
                        failed += 1
                        print("alternative fails fit")
                        continue
                    rival = dict(v)
                    rival[b,w] = alt
                    ok,radius,_ = assessment(rival)
                    print("angle to broad before and after",
                          f"{angle(v[0,w],v[b,w]):.4f}",f"{angle(v[0,w],alt):.4f}",
                          "new joint radius",f"{radius:.4f}","testable",ok)
    print("eligible, changed, no choice, failed new fit",total,changed,absent,failed)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    check(Path(sys.argv[1]),Path(sys.argv[2]))

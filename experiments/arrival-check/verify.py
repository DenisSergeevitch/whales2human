"""Alternative replay: explicit face formulas, interpolated traces and window matrices."""
import itertools
from collections import Counter
from hashlib import sha256
from math import cos, sin, radians, sqrt, fsum, atan2, asin
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfilt
import soundfile as sf

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roster import verified


def delays(p, k, angle=None):
    t,a,b,j = map(radians,(1.7,125,p.bearing-90,p.height))
    if angle is not None:
        # Great-circle step in local azimuth/elevation coordinates.
        g,r = radians(6), radians(angle)
        b += atan2(sin(g)*cos(r), cos(g)*cos(j)-sin(g)*sin(r)*sin(j))
        j = asin(cos(g)*sin(j)+sin(g)*sin(r)*cos(j))
    h,i,z = sin(t)*cos(a),sin(t)*sin(a),cos(t)
    length = sqrt(i*i+z*z)
    u = sin(j)*h - cos(j)*sin(b)*length
    v = sin(j)*i + cos(j)*(cos(b)*z + sin(b)*h*i)/length
    w = sin(j)*z + cos(j)*(-cos(b)*i + sin(b)*h*z)/length
    scale = 16000/1500
    offsets = [-.504*w*scale, -.487*u*scale, 0., -.488*v*scale]
    if k != 2:
        rival = -offsets[k]  # Opposite coordinate plane
    else:
        # Other three lie in x/.487 + y/.488 + z/.504 = 1.
        projection = u/.487 + v/.488 + w/.504
        rival = -2*scale*projection / (.487**-2 + .488**-2 + .504**-2)
    keep = [q for q in range(4) if q!=k]
    anchor = fsum(offsets[q] for q in keep)/3
    return keep, np.subtract([offsets[q] for q in keep+[k]]+[rival],anchor)


def cosine(a,b):
    lengths = sqrt(float(sum(a*a)*sum(b*b)))
    return float(sum(a*b))/lengths if lengths else float("nan")


def decisions(samples, filtered, q, order, d, fixed=None, details=False):
    # Interpolate on an integer grid local to the centre.
    grid = np.arange(-300,301)
    interp = np.arange(-260,261)
    curves = np.array([np.interp(interp+delay,grid,filtered[q+grid,i])
                       for i,delay in zip(order,d,strict=True)])
    tri = curves[:3]
    summed = tri.sum(axis=0)
    power = np.lib.stride_tricks.sliding_window_view(summed**2,8).sum(axis=1)[16:497]
    j = int(power.argmax()) if fixed is None else fixed-q+240
    peak = q+j-240
    start = (q//16000)*16000
    x = filtered[start:start+16000,order[:3]]
    # Both powers differ by the same factor of 24 from their means.
    med = np.median(np.add.reduceat((x**2).sum(axis=1),np.arange(0,16000,8)))
    ok = med>0 and power[j]>=4*med and np.all(np.abs(samples[peak-32:peak+32])<.999)
    answers = []
    for shift in (-1,0,1):
        sel = slice(j+8+shift,j+40+shift)
        mask = ok and all(cosine(a,b)>=.35 for a,b in itertools.combinations(tri[:,sel],2))
        x,y = (cosine(z[sel],summed[sel]) for z in curves[3:])
        def vote(a,b):
            if not (mask and np.isfinite(a+b)):
                return 0
            return int(a>=.25 and a-b>=.1) - int(b>=.25 and b-a>=.1)
        answers.append(vote(x*x,y*y))
        if shift==0:
            signed = vote(max(x,0)**2,max(y,0)**2)
            strength = x*x
    if details:
        return peak, answers[1], strength
    return peak, *answers, signed


def witness(p,x,y):
    def test(angle, fixed=None):
        found, strengths = [], []
        for k in range(4):
            keep,d = delays(p,k,angle)
            row = decisions(x,y,p.time,keep+[k,k],d,None if fixed is None else fixed[k],True)
            if row[1] != 1:
                return None
            found.append(row[0])
            strengths.append(row[2])
        return (found,strengths) if max(found)-min(found)<=16 else None
    nominal = test(None)
    if nominal is None:
        return None
    base, strengths = nominal
    wins, strict, dominates = [], [], []
    for a in range(0,360,45):
        fixed = test(a,base)
        if fixed:
            wins.append(a)
            if all(v>=w for v,w in zip(fixed[1],strengths)):
                dominates.append(a)
            new = test(a)
            if new and max(abs(u-v) for u,v in zip(base,new[0]))<=16:
                strict.append(a)
    if p.index in (168,220):
        print("Probe",p.index,"fixed",wins,"both",strict)
    return wins,strict,dominates


def main(tables, audio):
    # PCM24 maps exactly into float32. Convert to double before filtering.
    sos = butter(4,(.25,.95),btype="bandpass",output="sos")
    out, sectors = {}, {}
    for name, probes in verified(tables,audio).items():
        if not probes:
            continue
        with sf.SoundFile(audio/name) as f:
            assert (f.samplerate,f.channels,f.subtype)==(16000,4,"PCM_24")
            end = (max(p.time for p in probes)//16000+2)*16000
            x = f.read(end,dtype="float32")
        y = np.empty(x.shape,dtype="float64")
        for channel in range(4):
            y[:,channel] = sosfilt(sos,x[:,channel].astype(float))
        for p in probes:
            test = witness(p,x,y)
            if test is not None:
                sectors[p] = test
            for k in range(4):
                keep, times = delays(p,k)
                for dt in ((0,) if p.kind=="visible" else (0,-1920,1920)):
                    d = decisions(x,y,p.time+dt,keep+[k,k],times)
                    out[p.index,k,dt] = (p,d)
        del x,y
    for key in ("visible","gap","unlisted"):
        rows = [v for p,v in sectors.items() if p.kind==key or (key=="unlisted" and not p.listed)]
        print(key,"total, fixed, both, dominates",len(rows),
              *(sum(bool(v[i]) for v in rows) for i in range(3)))
        print("Strict counts by angle",
              *(sum(a in row[1] for row in rows) for a in range(0,360,45)))
    manifest, combined = [], []
    for k in range(4):
        counts = Counter()
        for i in range(1,373):
            p = out[i,k,0][0]
            for dt in ((0,) if p.kind=="visible" else (0,-1920,1920)):
                peak,early,value,late,pos = out[i,k,dt][1]
                entry = f"{i},{dt},{peak},{early},{value},{late},{pos}\n"
                combined.append(entry)
                if k==0:
                    manifest.append(entry)
                counts[p.kind,dt,value] += 1
        print("Withheld",k+1,"(earlier, mirror, tie), visible, gap, early, late",
              *(tuple(counts[g,t,v] for v in (1,-1,0))
                for g,t in (("visible",0),("gap",0),("gap",-1920),("gap",1920))))
    for name, rows in (("Mast",manifest), ("All",combined)):
        print(name,"rows",len(rows),"SHA-256",sha256("".join(rows).encode()).hexdigest())
    cases = {}
    for (i,k,dt),(p,answer) in out.items():
        if p.kind=="gap" and k==0:
            cases.setdefault(p.case,{}).setdefault(dt,[]).append(answer[2])
    avgs = [np.mean([np.mean(v[t]) for v in cases.values()]) for t in (0,-1920,1920)]
    print("Mast margin",f"{avgs[0]-max(0,*avgs[1:]):.8f}")


if __name__=="__main__":
    main(*map(Path,sys.argv[1:]))

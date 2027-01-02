"""T-4890. Local directions from the T-4535 broad band and two halves."""
import csv
from hashlib import sha256, file_digest
from itertools import combinations
from pathlib import Path
import sys

import numpy as np
from scipy.signal import butter, sosfiltfilt
import soundfile as sf


PINS = {
    "two-clocks/angles.csv": "848aba6e00eec2dc87b0f1e911ed71164042eb9235cbc21e84a4dc7b474f5c43",
    "whale-minutes/recorders.csv": "5c5d41b30872180a477bbbc8db9d0e9bf4c495c75f937faf2fc815b2bcb0b12e",
    "ble-missing-middle/cases.csv": "dfd878c3e373af23e338fe56591aa994475a7f765d92cd00d5b518657af93a6e",
    "ble-missing-middle/echo-cases.txt": "f36bc12fc8026e1b6f608c8e4328ec5863c25ef2a34f0e3b1e527c09ed6d1ecf",
    "ble-missing-middle/audio.sha256": "4df0ae3af9c768fe311ff57bdf5f966c067bd6a6730aed525d3e2d2d1bbcbfc9",
    "ble-missing-middle/echo.sha256": "5a105d725aca445d9e749d8a55dec68c2fe0ce2ee6193c05cd8230941cc9f0db",
}
FILTERS = [butter(4, cut, btype="bandpass", fs=16000, output="sos")
           for cut in [(2500,7200), (2500,4850), (4850,7200)]]
I,J = np.array(list(combinations(range(4),2))).T


def data(root, audio):
    tables = {}
    for rel, digest in PINS.items():
        path = root/rel if (root/rel).is_file() else root/Path(rel).name
        s = path.read_bytes().replace(b"\r\n",b"\n")
        if sha256(s).hexdigest() != digest:
            raise ValueError(path)
        tables[path.name] = s.decode().splitlines()
    hashes = {}
    for line in tables["audio.sha256"]+tables["echo.sha256"]:
        code, name = line.split()
        assert hashes.setdefault(name,code) == code
    meta = {r["recorder"]:r for r in csv.DictReader(tables["recorders.csv"])}
    cases = [r for r in csv.DictReader(tables["cases.csv"]) if r["shift"]=="0"]
    angles = {(int(r["case"]),r["station"],r["view"]):r
              for r in csv.DictReader(tables["angles.csv"])}
    lines = tables["echo-cases.txt"]
    first = next(i for i,l in enumerate(lines) if l.startswith("Unique pairs and ambiguous peaks"))
    ticks = {int(t[0]):t[1:] for t in map(str.split,lines[first+1:]) if t}
    assert len(cases)==24
    for i in (9,18):
        row = cases[i-1]
        pos = list(map(int,ticks[i]))
        assert row["target"] in ("705","384") and len(pos)==4
        if row["target"]=="384":
            pos = pos[2:]+pos[:2]
        for station,key in [("384","BLE2018-384"),("705","BLE2019-705")]:
            info = meta[key]
            assert info["corner"]=="3" and info["samples_per_s"]=="16000"
            sites = np.zeros((4,3))
            sites[[1,3,0],range(3)] = [float(info[k])/100 for k in ("x_cm","y_cm","up_cm")]
            name = "AMAR"+station+"."+row["file"+station]+".flac"
            with (audio/name).open("rb") as inp:
                if file_digest(inp,"sha256").hexdigest() != hashes[name]:
                    raise ValueError(name)
            a,b = pos[:2] if station=="384" else pos[2:]
            refs = [angles[i,station,v] for v in ("rays","second")]
            assert all(int(r["gap_ticks"])==b-a for r in refs)
            yield i,station,audio/name,(a,b),sites*16000/1500,refs


def ray(x, y, start, design, curves=False):
    # Retain T-4535's signed peak convention, screening thresholds and grid.
    if np.max(np.abs(x[start:start+96])) >= 1-2**-23:
        return None
    a = np.hanning(96)[:,None]*y[start:start+96]
    scale = np.linalg.norm(a,axis=0)
    z = np.fft.rfft(a,n=192,axis=0)
    r = z[:,I]*z[:,J].conj()
    r[-1] /= 2
    grid = np.arange(-144,145)
    peaks = np.fft.irfft(r,n=3072,axis=0)[grid]*16
    peaks /= np.maximum(1e-24,scale[I]*scale[J])
    tau = grid[peaks.argmax(axis=0)]/16
    if curves:
        return peaks,tau
    return fit(tau,design,peaks.max(axis=0))


def fit(tau,design,heights):
    vector = np.linalg.lstsq(design,tau,rcond=None)[0]
    size = np.linalg.norm(vector)
    rms = np.sqrt(np.mean((design @ vector-tau)**2))
    if min(heights)<.4 or abs(size-1)>=.12 or rms>.5:
        return None
    return vector/size


def measure(x, sites):
    design = sites[J]-sites[I]
    out = {}
    for b, filt in enumerate(FILTERS):
        y = sosfiltfilt(filt,x,axis=0)
        for w, start in enumerate((3176,3152)):
            out[b,w] = ray(x,y,start,design)
    return out


def angle(x,y):
    return float(np.rad2deg(np.arctan2(np.linalg.norm(np.cross(x,y)),np.dot(x,y))))


def cap(vec):
    # A minimal cap below a hemisphere has 1, 2 or 3 active rays.
    if not vec:
        return None,None
    candidates = list(vec)
    candidates += [a+b for a,b in combinations(vec,2)]
    for a,b,c in combinations(vec,3):
        n = np.cross(a-b,a-c)
        candidates.extend((n,-n))
    centers = np.array([c/np.linalg.norm(c) for c in candidates if np.linalg.norm(c)>1e-12])
    radius = min(max(angle(c,v) for v in vec) for c in centers)
    diameter = max((angle(a,b) for a,b in combinations(vec,2)),default=0.)
    assert radius+1e-7 >= diameter/2
    return radius,diameter


def assessment(v, windows=(0,1)):
    good = [(b,w) for b,w in v if w in windows and v[b,w] is not None]
    ok = all((0,w) in good for w in windows) and {b for b,w in good}=={0,1,2}
    radius,diameter = cap([v[p] for p in good])
    return ok, radius, diameter


def counts(rows):
    a = [assessment(x) for x in rows]
    print("total, broad both, testable, testable fit, any pair over 10",
          len(a),sum(all(v[0,w] is not None for w in (0,1)) for v in rows),
          sum(q for q,r,d in a),sum(q and r<=5 for q,r,d in a),
          sum(d is not None and d>10 for q,r,d in a))


def main(tables,audio):
    rows,ideal,early,late = [],[],[],[]
    print("case station peak | broad low high (+ pass) | testable radius diameter | window radii")
    for i,s,path,ticks,sites,refs in data(tables,audio):
        with sf.SoundFile(path) as f:
            assert f.samplerate==16000 and f.channels==4 and f.format=="FLAC"
            def at(t):
                f.seek(t-3200)
                x = f.read(6400,dtype="float64")
                assert x.shape==(6400,4)
                return measure(x,sites)
            pair = [at(t) for t in ticks]
            for w,r in enumerate(refs):
                aperture = angle(pair[0][0,w],pair[1][0,w])
                assert abs(aperture-int(r["aperture_mdeg"])/1000) <= .002
            for j,(v,t) in enumerate(zip(pair,ticks)):
                rows.append(v)
                good,r,d = assessment(v)
                flags = ["".join("+" if v[b,w] is not None else "-" for w in (0,1)) for b in range(3)]
                single = [assessment(v,(w,)) for w in (0,1)]
                print(i,s,"AB"[j],*flags,int(good),f"{r:.4f}",f"{d:.4f}",
                      *(f"{a:.4f}" if q else "-" for q,a,_ in single))
                early.append(at(t-1600))
                late.append(at(t+1600))
                times = (np.arange(-3200,3200)[:,None]+sites @ v[0,0])/16000
                x = .3*np.exp(-.5*(times/.00015)**2)*np.cos(2*np.pi*4850*times)
                ideal.append(measure(x,sites))
    for name,panel in [("9",rows[:4]),("18",rows[4:]),("earlier",early),("later",late),("ideal",ideal)]:
        print(name,end=" ")
        counts(panel)
    for w in (0,1):
        v = [assessment(x,(w,)) for x in rows]
        print("window",w,"testable, fit",sum(q for q,r,d in v),sum(q and r<=5 for q,r,d in v))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Keep assertions enabled")
    main(Path(sys.argv[1]),Path(sys.argv[2]))

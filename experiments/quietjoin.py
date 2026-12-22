"""Joint waiting gaps with both tracks' endpoints fixed."""
import argparse
import csv
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path

import numpy as np


def source(pdf):
    lib = Path(__file__).with_name("sparring_level.py")
    if sha256(lib.read_bytes()).hexdigest()!="1ac1a5b477c97d7b55a632552b7ba6fb1fd7c7594435d05fbf26f64582d459c5":
        raise ValueError("unexpected detector")
    if sha256(pdf.read_bytes()).hexdigest()!="7488d49345b84da6364e8e38933ccd4db3ac206b452c4ff6d4b494ed068e38aa":
        raise ValueError("expected S130 v1")
    spec = spec_from_file_location("sparring_level",lib)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    tracks = {}
    for scene,panel in sorted(module.read(pdf,False).items()):
        _,_,(x0,start),(x1,end),_ = module.PLOTS[scene]
        step = (end-start)/(x1-x0)
        x = [start+(panel[k][0]-x0)*step for k in ("Ali","Daren")]
        tracks[scene] = start,end,step,x
        print("scene",scene,"seconds per pixel",step,"Ali and Daren marks",*map(len,x))
    return tracks


def rotate(t):
    gaps = np.diff(t)
    index = np.arange(len(gaps))
    shifts = gaps[(index[:,None]+index[None,:])%len(gaps)]
    out = np.column_stack((np.full(len(gaps),t[0]),t[0]+np.cumsum(shifts,axis=1)))
    if not np.allclose(out[:,-1],t[-1],atol=1e-12,rtol=0):
        raise ValueError("moved endpoint")
    return out


def grid(data, origin=0, jitter=None, verbose=False):
    windows = {}
    total = 0
    for scene,(start,end,step,tracks) in data.items():
        if jitter is not None:
            tracks = [np.sort(x+step*jitter.uniform(-.5,.5,len(x))) for x in tracks]
        for a in np.arange(start+origin,end-1.999,2):
            total += 1
            x,y = [v[(v>=a)&(v<a+2)]-a for v in tracks]
            if min(len(x),len(y))<3:
                continue
            left,right = rotate(x),rotate(y)
            together = np.column_stack((np.repeat(left,len(right),axis=0),np.tile(right,(len(left),1))))
            distribution = np.max(np.diff(np.sort(together,axis=1),axis=1),axis=1)
            windows[scene,a] = len(x),len(y),distribution
    if verbose:
        print("windows before/after",total,len(windows))
    return windows


def scores(windows, omit=None, rng=None):
    panel = {}
    for (scene,t),(n,m,null) in windows.items():
        if scene==omit:
            continue
        values = [null[0],null.mean()]
        if rng is not None:
            values.extend(rng.choice(null,size=9999))
        panel.setdefault(scene,[]).append(values)
    means = [np.mean(v,axis=0) for v in panel.values()]
    return len(panel),np.mean(means,axis=0)


def summary(name,windows,omit=None):
    n,m = scores(windows,omit)
    print(name,"panels",n,"windows",sum(k[0]!=omit for k in windows),
          "observed expected ms",*np.round(m*1000,6),"reduction %",100*(1-m[0]/m[1]))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("--details",type=Path,required=True)
    args = p.parse_args()
    tracks = source(args.pdf)
    samples = grid(tracks,verbose=True)
    with args.details.open("x",newline="") as f:
        writer = csv.writer(f,delimiter="\t")
        writer.writerow("scene start Ali Daren rotations actual expected".split())
        for (scene,t),(na,nd,v) in samples.items():
            writer.writerow([scene,t,na,nd,len(v),v[0],v.mean()])
            print("scene window counts rotations observed expected ms",scene,t,na,nd,len(v),
                  *np.round(1000*np.array([v[0],v.mean()]),6))
    summary("primary",samples)
    n,v = scores(samples,rng=np.random.default_rng(35789))
    print("as small of 9999",sum(v[2:]<=v[0]+1e-12))
    for scene in tracks:
        summary("only "+str(scene),{k:v for k,v in samples.items() if k[0]==scene})
        summary("omit "+str(scene),samples,scene)
    for k in range(1,8):
        summary("origin "+str(k/4),grid(tracks,k/4))
    rng = np.random.default_rng(35790)
    delta = []
    for _ in range(199):
        n,v = scores(grid(tracks,jitter=rng))
        if n==4:
            delta.append(1000*(v[1]-v[0]))
    print("jittered complete draws and gain percentiles ms",len(delta),np.quantile(delta,[.025,.5,.975]))


if __name__=="__main__":
    main()

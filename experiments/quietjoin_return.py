"""T-789. Seek T-974's 5- and 7-mark readings anywhere in stereo WhAM."""
from collections import Counter, defaultdict
import csv
from decimal import Decimal, ROUND_HALF_DOWN
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_edges import powers, wham, SEC, SHA
from quietjoin_spectra import nearest


def templates(root):
    path = root/"S19A/retag.csv"
    if sha256(path.read_bytes()).hexdigest() != SHA:
        raise ValueError("Check S19A version")
    with path.open(encoding="utf-8-sig",newline="") as f:
        rows = dict(enumerate(csv.DictReader(f),2))

    def gaps(line,code,tag,count):
        r = rows[line]
        assert int(r["codaNUM2018"]) == code and r["Tag"] == tag
        assert int(r["nClicks"])>=count and (tag=="sw061b" or int(r["nClicks"])==count)
        v = [Decimal(r[f"ICI{j}"]) for j in range(1,count)]
        assert min(v)>0
        return v

    a = gaps(2033,6980,"sw090a",5)
    b = gaps(2318,7270,"sw090b",7)
    alt = [b[0]+b[1],b[2]+b[3],*b[4:]]
    assert list(accumulate(alt)) == list(accumulate(b))[1:4:2]+list(accumulate(b))[4:]
    controls = {1258:gaps(56,4985,"sw061b",5),1260:gaps(58,4987,"sw061b",5)}
    return {"a5":a,"b7":b,"b5":alt},controls


def scores(x,fs):
    # T02 power with uniform filtering and separate explicit convolution.
    power,again = powers(x.astype(float),fs)
    a,b = power[:,1:],again[:,1:]
    if min(np.median(a,axis=0))<=0:
        return None
    radius = round(fs*.00015)
    width = 2*radius+1
    peak = maximum_filter1d(a/np.median(a,axis=0),width,axis=0)
    merged = peak[radius:-radius].min(1)
    # Separately ask if either channel lacks a passing sample in the window.
    binary = b>=100*np.median(b,axis=0)
    prefix = np.vstack([np.zeros(2,dtype=int),binary.cumsum(0)])
    good = (prefix[width:]>prefix[:-width]).all(1)
    np.testing.assert_array_equal(merged>=100,good)
    return merged,np.flatnonzero(good),radius


def slide(times,fs,merged,passing,radius):
    tick = [int(v*SEC) for v in times]
    t = [nearest(j*fs,SEC) for j in accumulate(tick,initial=0)]
    rest = len(merged)-t[-1]
    if rest<=0:
        return None
    value = merged[:rest].copy()
    for lag in t[1:]:
        np.minimum(value,merged[lag:lag+rest],out=value)
    hits = np.flatnonzero(value>=100)
    center = int(np.argmax(value))
    # Check allowed starts backwards, from the last mark, with decimal times.
    offsets = [int((sum(times[:i],Decimal(0))*fs).to_integral_value(ROUND_HALF_DOWN))
               for i in range(len(times)+1)]
    assert offsets==t
    reverse = passing[passing>=offsets[-1]]-offsets[-1]
    for j in reversed(offsets[:-1]):
        if not len(reverse):
            break
        ids = np.searchsorted(passing,reverse+j)
        reverse = reverse[passing[ids]==reverse+j]
    np.testing.assert_array_equal(hits,reverse)
    return rest,float(value[center]),center+radius,hits+radius


def main(root):
    source,controls = templates(root)
    wav = root/"S07"
    wham.check(wav)
    tally,coverage = Counter(),Counter()
    totals = defaultdict(list)
    result = {}
    for i in range(1,1502):
        fs,x = wham.pcm(wav,i)
        assert x.shape[1] in (1,2)
        if x.shape[1]!=2:
            tally["mono"]+=1
            continue
        tally["stereo"]+=1
        s = scores(x,fs)
        if s is None:
            tally["zero"]+=1
            continue
        if i in controls:
            n,v,anchor,hits = slide(controls[i],fs,*s)
            result[i] = bool(np.any(abs(hits-fs//2)<=fs*.002))
            print("control",i,fs,n,len(hits),v,anchor/fs,result[i])
        for label,original in source.items():
            orders = [original,original[::-1]]+[original[k:]+original[:k]
                                                  for k in range(1,len(original))]
            for k,g in enumerate(orders):
                out = slide(g,fs,*s)
                if out is None:
                    if k==0:
                        tally[label+" short"]+=1
                    break
                n,v,anchor,hits = out
                if k==0:
                    coverage[label,fs]+=1
                totals[label,k].append((v,i,fs,anchor,n,len(hits)))
                if len(hits):
                    print("pass",label,k,i,fs,len(hits),v,anchor/fs)
    print("files",tally,coverage)
    for label,g in source.items():
        ok = []
        for k in range(len(g)+1):
            rows = totals[label,k]
            ok.append(sum(z[-1]>0 for z in rows))
            print("test",label,k,"files",len(rows),"starts",sum(z[-2] for z in rows),
                  "passing files",ok[-1],"positions",sum(z[-1] for z in rows),
                  "best score/file/rate/sample",*(max(rows)[:4] if rows else ()))
        print("specific",label,ok[0]==1 and not any(ok[1:]) and
              result=={1258:True,1260:True})


if __name__=="__main__":
    main(Path(sys.argv[1]))

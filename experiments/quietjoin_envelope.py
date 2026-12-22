"""T-789. Test every complete spectral window without a power selection."""
import csv
from decimal import Decimal, ROUND_HALF_DOWN
from hashlib import sha256
from itertools import accumulate
from pathlib import Path
import sys

import numpy as np
from scipy.signal import resample_poly, welch
from scipy.ndimage import maximum_filter1d

sys.path.insert(0, str(Path(__file__).resolve().parent))
from quietjoin_slide import CHECK, CONTROLS, QUERIES, reference, wham

RATE = reference.RATE


def convert(t):
    return int((t*RATE).to_integral_value(ROUND_HALF_DOWN))


def scores(x, reference_power):
    # peak[j] corresponds to potential centre j. Outer 18 samples cannot
    # produce a complete search window, so leave them marked invalid.
    peak = np.full(len(x),-1,dtype=int)
    maxima = np.lib.stride_tricks.sliding_window_view(abs(x),37)
    peak[18:-18] = np.arange(len(maxima))+maxima.argmax(axis=1)
    assert np.array_equal(abs(x[peak[18:-18]]),maximum_filter1d(abs(x),37)[18:-18])
    ok = (peak>=240)&(peak+180<=len(x))
    picks = np.unique(peak[ok])
    bins = reference.BINS
    axis = np.arange(420)
    fourier = np.exp(-2j*np.pi*np.outer(axis,bins)/512)
    taper = .5-.5*np.cos(2*np.pi*axis/420)
    weights = reference_power/reference_power.sum(axis=1,keepdims=True)
    raw = np.full((len(x),5),np.nan)
    alt = raw.copy()
    for first in range(0,len(picks),2048):
        at = picks[first:first+2048]
        y = x[at[:,None]+axis-240]
        _, power = welch(y,fs=RATE,window='hann',nperseg=420,nfft=512,detrend='constant')
        power = power[:,bins]
        assert np.all(power.sum(1)>0)
        raw[at] = np.sqrt(power/power.sum(axis=1,keepdims=True))@np.sqrt(weights).T
        amplitude = abs(((y-y.mean(axis=1,keepdims=True))*taper)@fourier)
        unit = amplitude/np.linalg.norm(amplitude,axis=1,keepdims=True)
        distance = unit[:,None,:]-np.sqrt(weights)
        alt[at] = 1-.5*np.sum(distance**2,axis=2)
    np.testing.assert_allclose(raw,alt,atol=1e-10,rtol=0)
    return raw[peak],alt[peak]


def audit(data,starts,row,key,refs,vals):
    """Post hoc. Re-evaluate every .85 hit in clip 1499 against the library."""
    codes,labels,raw = refs
    matched = [i for i,k in enumerate(codes) if labels.get(k)==labels[key]]
    root = np.sqrt(raw/raw.sum(axis=-1,keepdims=True))
    ranks = []
    for origin,expected in zip(starts,vals):
        x = reference.windows(data,RATE,int(origin),row)
        q = abs(np.fft.rfft((x-x.mean(1,keepdims=True))*np.hanning(421)[:-1],512))
        q = q[:,reference.BINS]
        y = q/np.linalg.norm(q,axis=1,keepdims=True)
        all_scores = 1-.5*((root-y)**2).sum(2).mean(1)
        score = all_scores[codes.index(key)]
        assert abs(score-expected)<1e-10
        ranks.append((int(sum(all_scores>=score)),int(sum(all_scores[matched]>=score))))
    if ranks:
        print("audit",len(ranks),"best ranks",min(a for a,b in ranks),
              min(b for a,b in ranks),"both gates",sum(a<=14 and b==1 for a,b in ranks))


def search(i,row,key,fs,x,refs):
    data = x if fs==RATE else resample_poly(x,5,2)
    gaps = [Decimal(row[f"ICI{k}"]) for k in range(1,5)]
    offsets = np.array([convert(t) for t in accumulate(gaps,initial=Decimal(0))])
    last = int((sum(gaps)*fs).to_integral_value(ROUND_HALF_DOWN))
    radius = round(.00015*fs)
    native = range(radius,len(x)-last-radius)
    origins = np.array([reference.nearest(t*RATE,fs) for t in native])
    all_origins = np.arange(origins[0],origins[-1]+1)
    bank,check = scores(data,refs[2][refs[0].index(key)])
    for label,grid in (("native",origins),("fine",all_origins)):
        centers = grid[:,None]+offsets
        centers = centers[centers[:,-1]<len(data)]
        for order in (range(5),range(4,-1,-1)):
            vals = bank[centers,list(order)].mean(1)
            direct = np.array([check[center,rank] for center,rank in zip(centers.T,order)]).mean(0)
            keep = np.isfinite(vals)
            assert np.array_equal(keep,np.isfinite(direct))
            assert np.array_equal(vals>=.85,direct>=.85)
            j = np.nanargmax(vals)
            start = int(centers[j,0])
            assert abs(vals[j]-np.nanmax(direct))<1e-10
            print(i,fs,label,"forward" if order[0]==0 else "reverse",
                  "total complete passing",len(grid),sum(keep),sum(vals>=.85),
                  "maximum",round(vals[j],8),"onset",start,round(start/RATE,8))
            if order[0]==0:
                reference.evaluate(i,RATE,data,start,row,key,refs)
                if i==1499:
                    audit(data,centers[vals>=.85,0],row,key,refs,vals[vals>=.85])


def main(root):
    for name,digest in CHECK.items():
        if sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError(name)
    with (root/"S19A/retag.csv").open(encoding="utf-8-sig",newline="") as f:
        rows = dict(enumerate(csv.DictReader(f),2))
    refs = reference.library(root)
    for i,line,key,tag in CONTROLS + [QUERIES[-1]]:
        row = rows[line]
        assert int(row["codaNUM2018"])==key and row["Tag"]==tag
        fs,data = wham.pcm(root/"S07",i)
        x = data[:,1].astype(float)
        search(i,row,key,fs,x,refs)
        if fs==RATE:
            search(i,row,key,48000,resample_poly(x,2,5),refs)


if __name__=="__main__":
    main(Path(sys.argv[1]))

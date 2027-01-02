"""Clock sensitivity of the order of tilts and deep-dive crossings.

Retrospective companion to tilt_warning.py. CPython 3.13, NumPy and SciPy.
"""
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
from io import BytesIO
from itertools import combinations, product
from pathlib import Path
import sys

import numpy as np
from scipy.io import loadmat

PIN = "760f888253b08ed913292264147f28a837d188f730019059662a85372587cda0"
OFFSET = dict(zip("119b 061c 078b 078c 090b 091b 133b".split(),
                  [187017,383384,122422,246684,144972,201147,10928]))
STOP = dict(zip("119a 119b 061b 078a 090b 078c".split(),
                [33440,31590,26800,35570,32455,16316]))
SCALE = 200_000_000  # ticks per second. Exact 12.5 Hz, centiseconds, drift at integer ppm.


def load(root,manifest):
    if manifest.is_symlink() or not manifest.is_file() or manifest.stat().st_size>4096:
        raise ValueError('Check manifest')
    raw = manifest.read_bytes()
    if not __debug__ or sha256(raw).hexdigest()!=PIN:
        raise ValueError("Check manifest and enable assertions")
    records = {}
    for entry in raw.decode("ascii").splitlines():
        digest,name = entry.split()
        path = root/name
        if path.is_symlink() or not path.is_file() or path.stat().st_size>100_000_000:
            raise ValueError("Check file")
        data = path.read_bytes()
        if sha256(data).hexdigest()!=digest:
            raise ValueError("Check file version")
        tag = name[9:13]
        m = loadmat(BytesIO(data),variable_names=["p","pitch","fs"],squeeze_me=True)
        fs = float(m["fs"])
        assert fs in (10,12.5)
        step = int(100/fs)
        pitch = np.degrees(m["pitch"].astype(float))
        depth = m["p"].astype(float)
        assert pitch.shape==depth.shape and pitch.ndim==1
        local = np.arange(len(depth),dtype=np.int64)*step
        add = OFFSET.get(tag,0)
        time = local+add+(1123*(local>643200) if tag=="091a" else 0)
        end = min(len(depth)*step,100*STOP.get(tag,10**6))
        pitch[local>=end] = np.nan
        if tag=="091a":
            pitch[abs(local-643200)<=3000] = np.nan
            end += 1123
        # Original #1546 eligibility and a second pass with earlier guards.
        def dives(stop):
            z = depth[local<stop*100]
            index = np.nonzero(np.diff(np.r_[0,(z>=10).astype(int),0]))[0]
            return [int(time[i]) for i,j in index.reshape(-1,2)
                    if local[i]>6000 and max(z[i:j])>=200]
        old = dives(16346 if tag=="078c" else 10**6)
        guarded = dives(STOP.get(tag,10**6))
        records[tag] = add,add+end,time,pitch,old,guarded,step
    assert len(records)==13
    return records


def roster(records, which=4):
    result = []
    bins = Counter()
    for a,b in combinations(sorted(records),2):
        if a[:3]!=b[:3]:
            continue
        for A in records[a][which]:
            age = A-records[b][0]
            if age<0:
                continue
            hits = [B for B in records[b][which] if abs(A-B)<=6000]
            assert len(hits)<=1
            bins[age>=1080000,bool(hits)] += 1
            if hits:
                result.append((a,b,A,hits[0]))
    print("earlier, later denominators and joint",
          [(bins[l,False]+bins[l,True],bins[l,True]) for l in (False,True)])
    return result


def drops(theta):
    # 42 medians for the preceding 30 issues with 12 seconds of history.
    assert len(theta)==42
    ref = np.lib.stride_tricks.sliding_window_view(theta,9)[:30]
    return np.median(ref,axis=1)-theta[12:]


def first(d,angle):
    if not np.all(np.isfinite(d)) or d[0]>=angle:
        return None
    ids = np.flatnonzero((d[:-1]>=angle)&(d[1:]>=angle))
    return int(ids[0]) if len(ids) else None


def observation(stream,C,center2,shift=0,ppm=0):
    # In hundredths and half-hundredths before converting to ticks.
    def clock(v):
        return v*2_000_000+(2*v-center2)*ppm+shift*SCALE
    _,_,t,p,_,_,_ = stream
    crossing = clock(C)
    end = crossing//SCALE
    # Invert the clock only near the crossing.
    segment = slice(*np.searchsorted(t,[C-4600,C+200]))
    indices = np.searchsorted(clock(t[segment]),np.arange(end-42,end+1)*SCALE)
    values = p[segment]
    assert min(np.diff(indices))>=9
    d = drops(np.array([np.median(values[i:j]) for i,j in zip(indices,indices[1:])]))
    return crossing,{deg: (None if (i:=first(d,deg)) is None else end-29+i)
                     for deg in (15,20,25)}


def grid(records,pairs):
    totals = Counter()
    for k,(a,b,A,B) in enumerate(pairs,1):
        left,right = records[a],records[b]
        center2 = max(left[0],right[0])+min(left[1],right[1])
        ca,xa = observation(left,A,center2)
        leads = {1:[],3:[]}
        for ds,ppm in product((-3,-1,0,1,3),(-10,0,10)):
            cb,xb = observation(right,B,center2,ds,ppm)
            assert abs(ca-cb)<=60*SCALE
            for deg in (15,20,25):
                x,y = xa[deg],xb[deg]
                lead = -float("inf") if None in (x,y) else min(ca,cb)/SCALE-max(x,y)
                if ds==ppm==0 and deg==20:
                    totals[0,0] += lead>0
                    totals[0,1] += lead>1
                for width in leads:
                    if abs(ds)<=width:
                        leads[width].append(lead)
        for width,values in leads.items():
            for confirm in (0,1):
                totals[width,confirm] += min(values)>confirm
        print("episode",k,a,b,"minimum seconds before first crossing",
              *(round(min(v),4) for v in leads.values()))
    print("both earlier first / confirmation",[(w,totals[w,0],totals[w,1]) for w in (0,1,3)])
    return totals


def phases(drift):
    """For every bin assignment, lower bound the crossing's phase in microseconds."""
    choices = {}
    j = np.arange(42,-1,-1)
    for edge in ((-1,0,1) if drift else (0,)):
        # Corrected sample interval at a rate endpoint, in microseconds.
        step = 100000+edge
        for lag in range(43):
            for m in range(10*lag,10*lag+12):
                f = m*step-lag*1000000
                if 0<=f<1000000:
                    key = tuple(((f+j*1000000)//step).tolist())
                    choices[key] = min(choices.get(key,1000000),f,f-edge*m)
    return np.array(list(choices)),np.array(list(choices.values()))


def last_tilt(stream,C,bins):
    _,_,t,p,_,_,step = stream
    assert step==10
    i = np.searchsorted(t,C)
    assert t[i]==C and np.all(np.diff(t[i-440:i+1])==10)
    indices,lower = bins
    n = -np.diff(indices,axis=1)
    assert 9<=n.min()<=n.max()<=11
    window = i-indices[:,:-1,None]+np.arange(11)
    assert 0<=window.min() and window.max()<len(p)
    use = np.arange(11)<n[:,:,None]
    assert np.isfinite(p[window][use]).all()
    med = np.nanmedian(np.where(use,p[window],np.nan),axis=2)
    d = np.array([drops(row) for row in med])
    high = d>=25
    both = high[:,:-1]&high[:,1:]
    if (d[:,0]>=15).any() or not both.any(axis=1).all():
        return None
    return F(int(np.max(1000000*(both.argmax(axis=1)-29)-lower)),1000000)


def continuous(records,pairs):
    """After the grid. Enlarge to all fractional clocks and phases."""
    fixed,drift = phases(False),phases(True)
    print("phase patterns",len(fixed[0]),len(drift[0]))
    leads = {1:[],3:[]}
    separate = {1:[],3:[]}
    for a,b,A,B in pairs:
        left,right = records[a],records[b]
        u,v = last_tilt(left,A,fixed),last_tilt(right,B,drift)
        if u is None or v is None:
            continue
        mid2 = max(left[0],right[0])+min(left[1],right[1])
        drift_error = F(abs(2*B-mid2),20_000_000)
        for width in leads:
            d = width+drift_error
            gap = F(B-A,100)
            leads[width].append(min(-u,-v,gap-d-u,-gap-d-v))
            if a[:3] not in ('090','091'):
                separate[width].append(leads[width][-1])
    for width,values in leads.items():
        for charge in (0,1):
            margins = [v-charge for v in values if v>charge]
            print("continuous",width,"charge",charge,len(margins),
                  "minimum lead",float(min(margins)),"after one sample",sum(m>F(1,10) for m in margins))
            # Exhibit a single setting per pair with no more qualifying cases.
            found = 0
            for a,b,A,B in pairs:
                shift,rate = 0,0
                if width==3:
                    if b=="061c":
                        shift = -3
                    if b=="091b":
                        shift,rate = 3,-10*charge
                left,right = records[a],records[b]
                mid2 = max(left[0],right[0])+min(left[1],right[1])
                ca,xa = observation(left,A,mid2)
                cb,xb = observation(right,B,mid2,shift,rate)
                x,y = xa[25],xb[25]
                if None not in (x,y) and SCALE*(max(x,y)+charge)<min(ca,cb):
                    found += 1
            assert found==len(margins)
            print('excluding March 31 and April 1',sum(v>charge for v in separate[width]),
                  'of',sum(a[:3] not in ('090','091') for a,b,A,B in pairs))


def test():
    assert first(drops(np.zeros(42)),15) is None
    v = np.zeros(42)
    v[-4:-2] = -20
    assert first(drops(v),20)==26 and first(drops(v),25) is None
    v[12] = -30
    assert first(drops(v),20) is None
    print("synthetic tilt checks passed")


if __name__=="__main__":
    test()
    data = load(Path(sys.argv[1]),Path(__file__).with_name("after-tagging")/"inputs.sha256")
    pairs = roster(data)
    assert roster(data,5)==pairs and len(pairs)==12
    grid(data,pairs)
    continuous(data,pairs)

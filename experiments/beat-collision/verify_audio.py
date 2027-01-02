"""Reconstruct selected centers separately, check the search by FFT and audit the peak picker."""
from pathlib import Path
import runpy
import sys
import csv
import gzip

import numpy as np
from scipy.signal import butter, sosfiltfilt, find_peaks

HERE = Path(__file__).resolve().parent
again = runpy.run_path(HERE/"recount.py")
# day, B sample, partner and expected results from the first calculation
CASES = [("2023-12-29",1792315,"C",1835663,None),
         ("2023-12-29",9776523,"A",9840775,9840743),
         ("2024-01-11",13232374,"A",13298949,None),
         ("2024-01-11",19348358,"A",19393141,19393212)]


def endpoints(seq, peaks):
    delays = peaks[None, :] - seq[:, None]
    combinations = set()
    for delta in delays[0, abs(delays[0])<=80000]:
        which = np.argmin(np.where(abs(delays)<=80000, abs(delays-delta), np.inf), axis=1)
        offsets = peaks[which]-seq
        if np.max(abs(offsets))<=80000 and np.ptp(offsets)<=800 and min(np.diff(which))>0:
            combinations.add(tuple(peaks[which]))
    chosen, = combinations
    return np.array(chosen)


def search(Y, location, a, direction, rival, half):
    noise = np.median(np.mean(Y[0].reshape(-1,50)**2, axis=1))
    candidates = []
    top = abs(Y[0])
    for k in range(location-400, location+401):
        if abs(a-k)<100 or top[k] <= top[k-1] or top[k]<top[k+1]:
            continue
        if np.mean(top[k-25:k+25]**2)<noise*10**1.3:
            continue
        samples = Y[:, k-half:k+half]
        normed = samples/np.linalg.norm(samples,axis=1)[:,None]
        spectra = np.fft.rfft(normed,n=1024)
        cc = np.fft.irfft(spectra[0]*np.conj(spectra[1:]),n=1024)[:,np.arange(-45,46)]
        strength = min(cc.max(axis=1))
        v = (cc.argmax(axis=1)-45)/100
        if (strength>=.55 and np.linalg.norm(v-direction)<=.04 and
                np.linalg.norm(v-direction)<np.linalg.norm(v-rival)):
            candidates.append((-strength, k))
    return min(candidates)[1] if candidates else None


def audit(cache):
    groups = again["inputs"]()
    rows = list(again["pairs"](groups))
    with gzip.open(HERE.parent/"s09-wideband-rows/partner_timestamps.csv.gz","rt") as fp:
        table = list(csv.DictReader(fp))
    with (HERE.parent/"third-buoy/gaps.csv").open() as fp:
        earlier = list(csv.DictReader(fp))
    print("day B_sample group offset_ms listed_ratio candidate_ratio controls "
          "local_max_bins_refining_to_pick kept_at_30 earlier_gap_centers_within_5ms")
    for day, t, buoy, narrow, wide in CASES:
        group = groups[day]
        match = []
        for dt, c, b, a, end, late, x in rows:
            if dt != day or c != t:
                continue
            B, A = group[b], group[a]
            j = np.searchsorted(B[:,0],t)
            mid = (B[j,0]+B[j+1,0])/2
            i = np.argmin(abs(A[:,0]-mid))
            if abs(A[i,0]-mid) <= 1500:
                match.append((a,b,i,j,x))
        (a,b,i,j,x), = match
        B, A = group[b], group[a]
        peaks = np.array(sorted(int(r["c"]) for r in table if r["date"]==day and r["buoy"]==buoy))
        bound = B[j-2:j+2,0]
        found = endpoints(bound, peaks)
        aa = A[np.searchsorted(A[:,0],t)-3:np.searchsorted(A[:,0],t),0]
        links = endpoints(np.r_[aa,A[i,0]], peaks)
        middle = (found[2]+found[3])/2
        q = min(set(peaks)-set(found), key=lambda p:(abs(p-middle),p))
        assert abs(q-middle)<=3000 and q != links[-1]
        assert abs(np.median(links-np.r_[aa,A[i,0]])-np.median(found-bound))>=5000
        ratio = (q-found[2])/(found[3]-found[2])
        center = round(t+ratio*(bound[3]-t))
        goal = B[j,2:]*(1-ratio)+B[j+1,2:]*ratio
        start = t//100000-2
        base = start*100000
        block = np.fromfile(cache/f"{day}-{start}.f32",dtype="<f4").reshape(4,-1)
        filt = butter(4,[.04,.4],btype="bandpass",output="sos")
        y = np.stack([sosfiltfilt(filt,channel) for channel in block])
        for half, expected in ((50,narrow),(250,wide)):
            for shift in (-6000,0,6000):
                k = search(y,center+shift-base,A[i,0]-base,goal,A[i,2:],half)
                assert (k+base if k else None) == (expected if shift==0 else None)
        level = np.linalg.norm(y[0].reshape(-1,50),axis=1)
        bins = [i for i in find_peaks(level)[0] if abs(i*50+base-narrow)<=250 and
                base+i*50-250+abs(y[0,i*50-250:i*50+250]).argmax()==narrow]
        # All local maxima, with no amplitude cutoff. This is diagnostic only.
        kept = set(find_peaks(level, distance=30)[0])
        earlier_hits = sum(r["date"]==day and r["target"]=="B" and
                           abs(int(r["at_q"])/16000-narrow/100000)<=.005 for r in earlier)
        print(day, t, "near" if x[-1] else "flank", f"{(narrow-center)/100:+.2f}",
              f"{(bound[3]-t)/1e5/x[0]:.4f}", f"{(narrow-t)/1e5/x[0]:.4f}",
              "0/4", len(bins), len(kept.intersection(bins)), earlier_hits)
        around = set()
        blockers = set()
        for bin_id in find_peaks(level)[0]:
            peak = bin_id*50
            if abs(peak+base-narrow)>350:
                continue
            refined = int(peak-250+abs(y[0,peak-250:peak+250]).argmax())
            if abs(refined+base-narrow)<=100:
                wave = y[:,refined-250:refined+250]
                spectra = np.fft.rfft(wave/np.linalg.norm(wave,axis=1)[:,None],n=1024)
                xc = np.fft.irfft(spectra[0]*np.conj(spectra[1:]),n=1024)[:,np.arange(-45,46)]
                rho = min(xc.max(axis=1))
                around.add((refined+base-narrow, bin_id in kept, round(float(rho),4)))
                for kept_id in kept:
                    if abs(bin_id-kept_id)<30 and level[kept_id]>level[bin_id]:
                        u = kept_id*50
                        pick = int(u-250+abs(y[0,u-250:u+250]).argmax())
                        blockers.add((int(kept_id-bin_id), int(pick+base-A[i,0])))
        shifted = [ms for ms in range(-200,201,10) if ms and
                   search(y,center+100*ms-base,A[i,0]-base,goal,A[i,2:],50) is not None]
        print("within_1ms (sample offset, survives spacing, rho)", sorted(around),
              "passing shifts of 40 (ms)", shifted)
        print("stronger neighbors (difference in bins, refined offset from A)", sorted(blockers))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))

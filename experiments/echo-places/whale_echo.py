"""Stack the sound after a whale's clicks at one buoy; compare with the echoes expected from the four-buoy place."""
import sys;sys.path[:0]=['.'];from whale_place import *;from echofit import bounces
from norway import seabed
from scipy.signal import butter,sosfiltfilt
FS=100000;SOS=butter(4,[3000,20000],'bandpass',fs=FS,output='sos');BIN=20
def stack(r,times,span=.7,pre=.7):
    """median over clicks of log level (.2 ms bins) from -pre to span around the click; aligned to the click's own peak"""
    out=[];t0=max(0,min(times)-pre-.1);t1=max(times)+span+.1
    with h5py.File(F,'r') as f:
        d=f['recorders'][RR[r]]['channels'];e=0
        for c in d:x=sosfiltfilt(SOS,d[c][int(t0*FS):int(t1*FS)].astype(float));e=e+x*x
    for t in times:
        i=int((t-t0)*FS);i=i-60+int(e[max(0,i-60):i+60].argmax());a,b=i-int(pre*FS),i+int(span*FS)
        if a<0 or b>len(e):continue
        out.append(np.log(e[a:b].reshape(-1,BIN).mean(1))/2)
    out=np.array(out);return np.arange(-pre,span-1e-9,BIN/FS),out

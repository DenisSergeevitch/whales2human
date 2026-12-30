"""1 January 2024, PRACTICE part only (first 600 s): clicks per buoy, geometry."""
import h5py,numpy as np,sys
sys.path[:0]=['.'];from norway import seabed
from scipy.signal import butter,sosfilt,find_peaks
from concurrent.futures import ProcessPoolExecutor
import os;F=os.environ.get('NORWAY_FILE',os.path.join(os.environ.get('ECHO_DATA','data'),'2024-01-01--17-01-42--00-25-39.hdf5'));FS=100000
sos=butter(4,[3000,20000],'bandpass',fs=FS,output='sos')
def clicks(a):
    r,s=a
    with h5py.File(F,'r') as f:
        d=f['recorders'][r]['channels'];e=0
        for c in d:x=sosfilt(sos,d[c][s*FS:(s+20)*FS].astype(float));e=e+x*x
    n=20;v=np.sqrt(e[:len(e)//n*n].reshape(-1,n).mean(1)/4);m=np.median(v);p,q=find_peaks(v,height=6*m,distance=25);return r,s,m,p*n/FS+s,q['peak_heights']/m
if __name__=='__main__':
    with h5py.File(F,'r') as f:
        print({r:(f['recorders'][r]['channels'].attrs['array_depth_m'],[round(float(f['recorders'][r]['track'][c][300]),1) for c in 'xyz'],[round(float(f['recorders'][r]['track'][c][-1]-f['recorders'][r]['track'][c][0]),1) for c in 'xy'],round(seabed(*[float(f['recorders'][r]['track'][c][300]) for c in 'xy']))) for r in f['recorders']})
        for k in f['depth_profiles']:g=f['depth_profiles'][k];d=g['depth'][:];print(k,[(round(d[i]),round(g['sound_velocity'][i],1)) for i in range(0,len(d),max(1,len(d)//10))])
        print({a:str(v)[:600] for a,v in f['excursion'].attrs.items() if a in('title','excursion_summary','explanation')})
    with ProcessPoolExecutor(8) as p:R=list(p.map(clicks,[(r,s) for r in('Rec-A','Rec-B','Rec-C','Rec-D') for s in range(0,600,20)]))
    for r in('Rec-A','Rec-B','Rec-C','Rec-D'):
        x=[q for q in R if q[0]==r];h=np.concatenate([q[4] for q in x]);print(r,'noise Pa',np.median([q[2] for q in x]).round(4),'peaks',len(h),'over 26 dB',(h>20).sum(),'over 40 dB',(h>100).sum(),'per 20 s over 20x',[int((q[4]>20).sum()) for q in x])
    np.save(__import__('os').environ.get('ECHO_DATA','data')+'/pk.npy',np.array([(int('ABCD'.index(q[0][-1])),t,h) for q in R for t,h in zip(q[3],q[4])]))

"""after the first score: the noise against the whales in every recording with a whale, not only those with a pair. A recorder that turns moves the noise in all bands, whichever whale is heard. usage: noise_all.py stem k n out"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,chain,score,turning,json
s,k,n,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]; T=pd.read_csv(s+'-tracks.csv.gz'); T=T[T.station_day!=score.DEV]; J=json.load(open(s+'-array.json')); R=[]
for rec,g in list(T.sort_values('second').groupby('recording'))[k::n]:
    N=np.load(f'data/clk/{rec}.noise.npy'); j=J[rec[:7]]; O={b:turning.flow(N,np.array(j['S']),np.array(j['up']),*x) for b,x in dict(low=(40,150),mid=(150,400),high=(400,900)).items()}; t=(np.arange(len(N))+.5)*30
    for w,h in g.groupby('whale'):
        sec=h.second.values.astype(float); kw,ew,b,_=chain.drift(sec,h.bearing.values); m=(t>=sec[0])&(t<=sec[-1])
        for band,o in O.items():
            q=m&(o[:,2]>.4)
            if q.sum()>=4: kn,en,_,_=chain.drift(t[q],o[q,0]); R.append((rec,chain.day_of(rec),w,band,kw,ew,kn,en,float(np.median(o[q,2])),float(np.median(np.abs(chain.turn(o[q,0]-np.interp(t[q],sec,np.degrees(np.unwrap(np.radians(h.bearing.values)))))))),float(b),int(q.sum()),len(sec)))
pd.DataFrame(R,columns='recording day whale band kw ew kn en strength off bearing windows steps'.split()).to_csv(out,index=False)

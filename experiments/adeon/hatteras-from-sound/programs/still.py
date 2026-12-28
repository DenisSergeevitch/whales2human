"""after the first score: is the source that stands still outside the recorder, or its own sound? Its direction, height and strength in each recording of 28-30 June and 3-7 October 2018 (AMAR381), three bands. usage: still.py stem"""
import sys; sys.path.insert(0,'work'); import numpy as np,pandas as pd,json,glob,chain,turning
J=json.load(open(sys.argv[1]+'-array.json'))['AMAR381']; S,up=np.array(J['S']),np.array(J['up']); R=[]
for f in sorted(glob.glob('data/clk/AMAR381.*.noise.npy')):
    N=np.load(f); r=f.split('/')[-1][:-10]; t=(np.arange(len(N))+.5)*30
    for b,x in dict(low=(40,150),mid=(150,400),high=(400,900)).items():
        o=turning.flow(N,S,up,*x); q=o[:,2]>.4
        if q.sum()>=8:
            k,e,m,_=chain.drift(t[q],o[q,0]); R.append((r,b,float(chain.turn(m)),k,e,np.median(o[q,1]),np.median(o[q,2]),q.sum()))
R=pd.DataFrame(R,columns='recording band direction drift error height strength windows'.split()); R.to_csv(sys.argv[1]+'-still.csv',index=False)
d=R.recording.str[8:17]; print(R[(d>='.20181003')&(d<='.20181005')&(R.error<.2)].round(2).to_string()); print(R[(d>='.20180628')&(d<='.20180630')&(R.error<.2)].round(2).to_string())
for b,g in R[R.error<.2].groupby('band'): print(b,len(g),'recordings with error under 0.2; still (under 0.1):',(g.drift.abs()<.1).sum(),'; directions per 30 deg, all',np.histogram(g.direction,np.arange(-180,181,30))[0],'still',np.histogram(g.direction[g.drift.abs()<.1],np.arange(-180,181,30))[0])

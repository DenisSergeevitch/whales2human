"""made-up recordings of one kind as if they were recordings of AMAR381, three a day. usage: made_stem.py dir kind stem"""
import sys,os,glob,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,chain
d,kind,stem=sys.argv[1:4]; T=[];C={};tr=[]
for i,f in enumerate(sorted(glob.glob(f'{d}/{kind}-*.npz'))):
    z=dict(np.load(f)); S,up,_=chain.array([z]); rec='AMAR381.%sT%02d0000Z'%((pd.Timestamp('2015-01-01')+pd.Timedelta(days=i//3)).strftime('%Y%m%d'),i%3); R,c=chain.whales(z,S,up); T+=[(rec,chain.day_of(rec),'main',*x) for x in R]; C.update({f'{rec}|{w}':x for w,x in c.items()}); tr.append((rec,f,float(z['turn'])))
pd.DataFrame(T,columns='recording station_day tilt whale second bearing n'.split()).to_csv(stem+'-tracks.csv.gz',index=False); np.savez(stem+'-trains.npz',**C); json.dump({},open(stem+'-array.json','w')); pd.DataFrame(tr,columns='recording file turn'.split()).to_csv(stem+'-truth.csv',index=False)

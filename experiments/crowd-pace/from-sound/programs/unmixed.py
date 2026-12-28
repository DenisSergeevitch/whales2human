"""unmixed.py CLICK_FOLDER RECORDER OUT.pkl [CAL.pkl] : calibration from the tables of the folder (far.make's rule), then the whales of every recording"""
import glob,os,pickle,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np, chain
from chain import far
F,O=sys.argv[1],sys.argv[2]; T={}
for p in sorted(glob.glob(F+'/*.npz')):
    with np.load(p) as z: T[os.path.basename(p)[:-4]]=(z['d'],z['noise'])
if len(sys.argv)>3: cal=pickle.load(open(sys.argv[3],'rb'))['cal']
else: cal=far.calibrate([d[d[:,8]<4.2] for d,_ in T.values() if len(d)<=40000 and (d[:,8]<4.2).sum()>=30])
box=O+'.box'; os.makedirs(box,exist_ok=True); R={}
for n,(d,noise) in T.items():
    R[n]=dict(noise=float(np.median(noise)),seconds=len(noise),n=len(d),whales=chain.found(d,noise,cal,n,box))
pickle.dump(dict(cal=cal,rec=R),open(O,'wb')); os.rmdir(box)
print(len(T),'recordings',{k:(np.round(v,3).tolist() if isinstance(v,np.ndarray) else round(v,3)) for k,v in cal.items() if k in('on_ellipsoid','off_horizon')},sum(len(r['whales']) for r in R.values()),'whales')

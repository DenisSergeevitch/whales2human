"""click tables -> places of the whales of BLE AMAR705, one shard. Prints counts only, no score. usage: tracks705.py calib.json shard nshard out.pkl [period=calib-period.json] [bent=1] [mis=3] [span=30]"""
import sys,glob,json,pickle; import numpy as np,pipeline as P,positions
j=json.load(open(sys.argv[1])); S,up=np.array(j['S']),np.array(j['up']); kw=dict(a.split('=') for a in sys.argv[5:]); per=json.load(open(kw['period'])) if 'period' in kw else None; positions.SPAN=float(kw.get('span',positions.SPAN)); opt=dict(bent='bent' in kw,mis=float(kw.get('mis',5))); D=[]
for f in sorted(glob.glob('../data/clk/AMAR705.*.npz'))[int(sys.argv[2])::int(sys.argv[3])]:
    z=np.load(f); nm=f.split('/')[-1][:-4]; t,u=P.good(z['t'],z['d'],z['res'],S); q=up
    if per: q=np.array(next(p['up'] for p in per if p['from']<=nm[8:16]<=p['to']))
    if len(t)<50: continue
    r=P.recording(t,u,q,868.,float(z['dur']),**opt)
    if len(r['W']): D.append({**P.tag(nm),**r,'dur':float(z['dur'])})
pickle.dump(D,open(sys.argv[4],'wb')); print(len(D),'recordings',sum(len(d['W']) for d in D),'whales')

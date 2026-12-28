"""gate 1: whales on Blake Escarpment with the echo sought at the right time (0) and 4.3 and 6.9 s too late; and the late search on real echoes moved by hand. Counts only. usage: ghost705.py calib.json shard nshard out.csv"""
import sys,glob,json; import numpy as np,pandas as pd,finder,pipeline as P
j=json.load(open(sys.argv[1])); S,up=np.array(j['S']),np.array(j['up']); H=868.; rows=[]
def keep(W,x): return [w for w in W for p in [finder.place(w,x[0],x[1],H)] if finder.full(p) and abs(p['misfit'])<=5]
for f in sorted(glob.glob('../data/clk/AMAR705.*.npz'))[int(sys.argv[2])::int(sys.argv[3])]:
    z=np.load(f); t,u=P.good(z['t'],z['d'],z['res'],S)
    if len(t)<50: rows.append((f.split('/')[-1][:-4],float(z['dur']),len(t),0,0,0,0,0)); continue
    n={}; 
    for off in (0.,4.3,6.9):
        W,x=finder.whales(t,u,up,H,off); n[off]=keep(W,x)
    re=[]
    for off in (4.3,6.9):
        mv=np.zeros(len(t),bool)
        for w in n[0.]: mv[w['j']]=True
        t2=t.copy(); t2[mv]+=off; o=np.argsort(t2,kind='stable'); W,x=finder.whales(t2[o],u[o],up,H,off); re.append(len(keep(W,x)))
    rows.append((f.split('/')[-1][:-4],float(z['dur']),len(t),len(n[0.]),len(n[4.3]),len(n[6.9]),*re))
pd.DataFrame(rows,columns='recording seconds clicks real false43 false69 moved43 moved69'.split()).to_csv(sys.argv[4],index=False)

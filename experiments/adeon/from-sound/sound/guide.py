"""after the first score: is the array a right-angled one, as the makers' guide says (#2986: arms of BLE2019-705 48.7, 48.8 and 50.4 cm, of BLE2018-384 48.8, 49.0 and 49.9 cm)? The upright by our own echoes with that shape, beside our own fitted shape.
usage: guide.py season|384|705"""
import sys,glob,json; import numpy as np,pandas as pd,pipeline as P
ang=lambda a,b:float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1)))); arms=lambda up,x,y:np.diag([(1500/up)**2,(1500/x)**2,(1500/y)**2])
A={'season':(.504,.487,.488),'705':(.504,.487,.488),'384':(.499,.488,.490)}
if __name__=='__main__':
    k=sys.argv[1]; O=json.load(open('dev/two-calib.json')); own=O['season705'] if k=='season' else O[k]; X=pd.read_csv('../data/list/two-pairs.csv')
    F=sorted(glob.glob('../data/clk/AMAR705.*.npz')) if k=='season' else [f'../data/clk2/{b}.npz' for b in X[f'recording_{k}']]; L=[]
    for f in F: z=np.load(f); L.append((z['t'],z['d'],z['res']))
    out={}
    for n,S in (('our own shape',np.array(own['S'])),('right angles, '+' '.join(str(round(100*a,1)) for a in A[k])+' cm',arms(*A[k])),('right angles, arms the other way about',arms(A[k][0],A[k][2],A[k][1]))):
        Z=[P.good(*l,S) for l in L]; tot=sum(len(z[0]) for z in Z); big=[z for z in Z if len(z[0])>=100]; big=big[::max(1,len(big)//80)]; up,_,h=P.vertical(big,868.,own['up']); out[n]=dict(S=S.tolist(),up=up.tolist()); print(k,n,'| clicks kept',tot,'| upright',np.round(up,4),'lean from the mast %.2f deg'%ang(up,(1,0,0)),'| last step',h[-1],'| to our upright %.2f deg'%ang(up,own['up']))
    json.dump(out,open(f'dev/guide-{k}.json','w'))

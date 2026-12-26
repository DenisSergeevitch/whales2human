"""tracks (stem-?.pkl) -> three small tables that hold everything final.py, match.py and swap.py use. usage: export.py stem folder"""
import sys,os,gzip; import numpy as np,final
D=final.load(sys.argv[1]); o=sys.argv[2]; os.makedirs(o,exist_ok=True); n=0; f_=lambda x,k:f'{x:.{k}f}' if np.isfinite(x) else ''
with open(f'{o}/whales.csv','w') as w,open(f'{o}/pairs.csv','w') as p,gzip.GzipFile(f'{o}/windows.csv.gz','wb',mtime=0) as z:
    w.write('recording,night,windows,whale,echoes,first_s,last_s,range,echo_misfit\n'); p.write('recording,whale_a,whale_b\n'); z.write(b'recording,whale,window,speed,error,bearing,range,depth\n')
    for d in D:
        r=d['name'].split('.')[1]
        for i,(v,far,q,t) in enumerate(zip(d['W'],d['far'],d['info'],d['tracks'])):
            w.write(f"{r},{d['day'][3:]},{len(v)},{i},{len(t)},{t.min():.1f},{t.max():.1f},{far:.2f},{q['misfit']:.3f}\n")
            for k in np.flatnonzero(np.isfinite(v[:,2:]).any(1)): z.write((f'{r},{i},{k},{f_(v[k,0],5)},{f_(v[k,1],5)},{f_(v[k,2],6)},{f_(v[k,3],2)},{f_(v[k,4],2)}\n').encode()); n+=1
        for a,b in np.argwhere(np.triu(d['apart'],1)): p.write(f'{r},{a},{b}\n')
print(len(D),'recordings',sum(len(d['W']) for d in D),'whales',n,'windows')

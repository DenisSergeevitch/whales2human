"""array shape and upright of BLE AMAR705 from the click tables, whole season and by date. usage: calib705.py out.json"""
import sys,glob,json; import numpy as np,pipeline as P
F=sorted(glob.glob('../data/clk/AMAR705.*.npz')); L=[]
for f in F:
    z=np.load(f); L.append((z['t'],z['d'],z['res'],z['cor'],z['snr']))
day=np.array([f.split('.')[-2][:8] for f in F]); S,sh,n=P.shape(L); print(len(F),'recordings; loud clicks',n,'on the ellipsoid',round(sh,4),'spacing cm',np.round(150000/np.sqrt(np.linalg.eigvalsh(S)),1)); Z=[P.good(*l[:3],S) for l in L]
ang=lambda a,b:np.degrees(np.arccos(np.clip(a@b,-1,1))); big=[i for i in range(len(F)) if len(Z[i][0])>=100]; res={}
sub=big[::max(1,len(big)//80)]; up,A,h=P.vertical([Z[i] for i in sub],868.); print('season',np.round(up,4),h)
for i0 in ((np.cos(np.radians(15)),np.sin(np.radians(15)),0),(np.cos(np.radians(15)),-np.sin(np.radians(15)),0),(np.cos(np.radians(15)),0,np.sin(np.radians(15))),(np.cos(np.radians(15)),0,-np.sin(np.radians(15)))): u2,_,g=P.vertical([Z[i] for i in sub],868.,i0); print('  another start:',None if u2 is None else round(ang(up,u2),2),'degrees away',g[-1:])
for a,b in (('201911','20200199'),('202002','20200399'),('202004','20200499'),('202005','20200615'),('20200616','20200630'),('202007','20200799'),('202008','20201099')):
    k=[i for i in big if a<=day[i]<=b]; k=k[::max(1,len(k)//60)]
    if len(k)<5: continue
    S2,_,_=P.shape([L[i] for i in k]); u3,_,g=P.vertical([Z[i] for i in k],868.,up); print(a,b,len(k),'recordings: upright',None if u3 is None else round(ang(up,u3),2),'degrees from the season\'s',g[-1:],'| shape alone changes directions by',round(float(np.degrees(np.abs(np.linalg.eigvalsh(__import__("geom").root(S2)@np.linalg.inv(__import__("geom").root(S))+(__import__("geom").root(S2)@np.linalg.inv(__import__("geom").root(S))).T)/2-1).max())),2))
json.dump(dict(S=S.tolist(),up=up.tolist(),share=sh,n=n,hist=h,files=len(F)),open(sys.argv[1],'w'))

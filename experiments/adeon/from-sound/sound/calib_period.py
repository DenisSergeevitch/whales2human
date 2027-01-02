"""upright for each part of the season. usage: calib_period.py calib.json out.json"""
import sys,glob,json; import numpy as np,pipeline as P
j=json.load(open(sys.argv[1])); S,up=np.array(j['S']),np.array(j['up']); F=sorted(glob.glob('../data/clk/AMAR705.*.npz')); O=[]
for a,b in (('20191100','20200199'),('20200200','20200399'),('20200400','20200499'),('20200500','20200615'),('20200616','20200630'),('20200700','20200799'),('20200800','20201199')):
    Z=[]
    for f in F:
        if a<=f.split('.')[-2][:8]<=b: z=np.load(f); q=P.good(z['t'],z['d'],z['res'],S); Z+=[q] if len(q[0])>=100 else []
    u,_,h=P.vertical(Z[::max(1,len(Z)//60)],868.,up); O.append(dict(**{'from':a},to=b,up=u.tolist(),recordings=len(Z),away=float(np.degrees(np.arccos(min(1,u@up)))),hist=h[-1])); print(a,b,len(Z),round(O[-1]['away'],2),h[-1])
json.dump(O,open(sys.argv[2],'w'))

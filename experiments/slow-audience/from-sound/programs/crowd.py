"""third run: misses and extra rows with 0 or 1 and with 3 or more other whales; how close the page's array and rows are; chance rows in all. usage: crowd.py prefix"""
import sys,numpy as np,pandas as pd
p=sys.argv[1]; L=pd.read_csv(p+'-listed.csv'); A=pd.read_csv(p+'-rec.csv').set_index('recording'); B=pd.read_csv(p+'-rows-turned.csv'); C=pd.read_csv(p+'-counts.csv').set_index('recording'); ls=set(L.recording); f=L.mine>=0
for n,k in (('0 or 1',L.others<=1),('3 or more',L.others>=3)): print('listed rows missed with',n,'others: %d of %d (%.0f%%)'%((~f&k).sum(),k.sum(),100*(~f&k).sum()/k.sum()))
free=C[~C.index.isin(ls)]; has=free.index.isin(B.recording)
for n,k in (('0 or 1',free.table<=1),('3 or more',free.table>=3)): print('comparison recordings with a row of mine,',n,'whales: %d of %d'%((has&k).sum(),k.sum()))
print('rows',len(B),'chance rows, mean of 10 passes %.1f'%A.chance.sum(),'in recordings with a listed row %.1f of %d rows'%(A.chance[A.index.isin(ls)].sum(),B.recording.isin(ls).sum()),'| comparison %.1f of %d'%(A.chance[~A.index.isin(ls)].sum(),(~B.recording.isin(ls)).sum()))
if f.all():
    g=B.loc[L.mine]; print('largest difference to the list: begin %.3f s, gap %.3f s, bearing %.2f deg, clicks %d'%(np.abs(g.begin.values-L.begin).max(),np.abs(g.gap.values-L.gap).max(),np.abs((g.bearing.values-L.bearing+180)%360-180).max(),np.abs(g.n.values-L.clicks).max()))

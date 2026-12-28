import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from core import *
t,x,y,tr=load(); C=cases(t,x,y,tr)
print('cases',len(C['A']),'zero base',np.mean(C['base']==0),'days',len(np.unique(C['day'])),'tracks',len(np.unique(C['B'])))
edges=np.arange(10,46,5); g=np.digitize(C['D'],edges)-1
bins=np.r_[np.arange(-120,121,4)]
print('cases/bin',np.bincount(g)); 
P=[]
for k in range(7):
    m=g==k; h=np.histogram(C['lag'][m[C['c']]],bins)[0]; P.append(h/(4*C['base'][m].sum()))
P=np.array(P)
for b,row in zip(bins,P.T): print('%5d'%b,' '.join('%.2f'%v for v in row))

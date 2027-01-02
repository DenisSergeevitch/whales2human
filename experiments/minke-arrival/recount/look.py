import os,sys;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from load import *
t,x,y,tr=load(); n=np.bincount(tr)
print(len(t),tr.max()+1,np.percentile(n,[5,25,50,75,95]),np.percentile(x,[0,1,50,99,100]),np.percentile(y,[0,1,50,99,100]))
g=np.diff(t)[np.diff(tr)==0]; print('gaps',np.percentile(g,[1,5,10,25,50,75,90,99]),(g<=0).sum())
print('subsecond',np.mean(t%1!=0), len(np.unique(t//86400)))
h,_=np.histogram(g,np.arange(0,700,20));print(h)
# overlapping tracks: near-duplicates
o=np.argsort(t);tt=t[o];print('other-track calls within 2s', np.mean((np.diff(tt)<2)&(tr[o][1:]!=tr[o][:-1])))
d=np.hypot(np.diff(x[o]),np.diff(y[o]));m=(np.diff(tt)<2)&(tr[o][1:]!=tr[o][:-1]);print(np.percentile(d[m],[1,5,25,50,75,95]))

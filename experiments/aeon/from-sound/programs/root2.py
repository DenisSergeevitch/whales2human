"""the same scores with the page's error of a drift (errors times root 2, floor 0.05 deg), looked up in far.py"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,course
def drift(t,b):
    y=np.degrees(np.unwrap(np.radians(b))); x=t/60.; x0=x-x.mean(); s=(x0*(y-y.mean())).sum()/(x0**2).sum(); r=y-y.mean()-s*x0; n=len(y); return s,np.sqrt(2*max((r**2).sum()/max(n-2,1),.05**2)/(x0**2).sum()),y.mean()
course.drift=drift; g1=set(pd.read_csv('pairs-table.csv').recording); T=pd.read_csv('../../repo/experiments/aeon/inner-tracks.csv.gz'); T=T[T.tilt==0]
for n in ('table','mine','first-loud','strict3','strict6','loose3','strict3-faint'):
    X=T if n=='table' else pd.read_csv(n+'.csv')
    if n!='table': X['station_day']=X.deployment+X.recording.str.extract(r'(\d{8})')[0]
    P=course.pairs(X[X.recording.isin(g1)]); P['week']=(pd.to_datetime(P.recording.str.extract(r'(\d{8})')[0])-pd.Timestamp('1970-01-01')).dt.days//7; print(n,'%+.3f (%+.3f to %+.3f) %d pairs %d weeks'%tuple(course.score(P,unit='week')[:5]))

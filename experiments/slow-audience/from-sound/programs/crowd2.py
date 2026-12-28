"""misses and extra rows by number of other whales, both ways of counting 'other whales' in the comparison recordings.
usage: crowd2.py prefix (reads prefix-listed.csv, prefix-rows-turned.csv, prefix-counts.csv, prefix-audience.csv, sets.csv)"""
import sys,pandas as pd
p=sys.argv[1]; L=pd.read_csv(p+'-listed.csv'); B=pd.read_csv(p+'-rows-turned.csv'); C=pd.read_csv(p+'-counts.csv').set_index('recording'); A=pd.read_csv(p+'-audience.csv'); S=pd.read_csv('sets.csv')
f=L.mine>=0
print(A.columns.tolist(),len(A),A.recording.nunique() if 'recording' in A else '')
for n,k in (('0 or 1',L.others<=1),('3 or more',L.others>=3)): print('listed rows missed, whales more than 90 degrees from the row:',n,(~f&k).sum(),'of',k.sum())
ls=set(L.recording); F=C[~C.index.isin(ls)]; has=F.index.isin(B.recording)
for n,k in (('0 or 1',F.table<=1),('3 or more',F.table>=3)): print('comparison recordings with a row of mine, all hunting whales:',n,(has&k).sum(),'of',k.sum())
Q=A[~A.recording.isin(ls)]; h=Q.recording.isin(B.recording)
for n,k in (('0 or 1',Q.table<=1),('3 or more',Q.table>=3)): print('the same, whales more than 90 degrees from the direction of the set, each appearance:',n,(h&k).sum(),'of',k.sum())

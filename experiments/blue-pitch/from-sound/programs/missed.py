"""Our calls that the published table does not have, by year and by level (four equal classes of our looser list): how many, and their middle pitch beside that of the shared calls. Planned in v1."""
import sys;sys.path.insert(0,'work');import pandas as pd
C=pd.read_csv('data/my_calls.csv');C['year']=C.date.str[:4].astype(int);C['level_class']=pd.qcut(C.level_db,4,labels=False)+1;C['missed']=~C.index.isin(pd.read_csv('data/matched_9_2.csv').i)
g=C.groupby(['year','level_class']);T=pd.DataFrame({'calls':g.size(),'missed':g.missed.sum(),'middle_missed':C[C.missed].groupby(['year','level_class']).mid_hz.mean().round(3),'middle_shared':C[~C.missed].groupby(['year','level_class']).mid_hz.mean().round(3)}).reset_index();T.to_csv('data/missed.csv',index=False);print(T.to_string(index=False))

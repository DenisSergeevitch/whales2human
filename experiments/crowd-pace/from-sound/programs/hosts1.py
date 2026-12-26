"""hosts1.py : the repair. pick.py took the hosts by the number of OTHERS of a whale, so they hold 2, 3 to 4 and 5 to 8 whales and not 1, 2 to 3 and 4 to 7 as the plan says.
Drawn here: 40 recordings for each recorder with exactly one whale in the table, whether even or not (nine minutes, no development recording), with a seed of their own."""
import numpy as np,pandas as pd
T=pd.read_csv('../../repo/experiments/crowd-pace/atlantic.csv.gz',dtype=dict(day=str))
for r in ('384','705'):
    t=T[T.recorder=='bleAMAR'+r]; c=t.recording.value_counts(); dev={l.strip().split('/')[-1][:-5] for l in open(f'dev-{r}.txt')}; L=pd.read_csv(f'ble{r}.csv'); L['stem']=L.name.str.split('/').str[-1].str[:-5]; L=L.set_index('stem')
    one=sorted(n for n in c.index[c==1] if n.split('.')[1][11:13] not in ('26','19') and n not in dev); x=sorted(np.random.default_rng([20261225,int(r),3]).choice(one,40,replace=False))
    pd.DataFrame(dict(recording=x,group='one',file=L.name[x].values,bytes=L['size'][x].values)).to_csv(f'sample-{r}-one.csv',index=False); print(r,len(one),'recordings with one whale, 40 drawn, candidates for a lone whale among them',len(set(x)&set(pd.read_csv(f'sample-{r}-all.csv').recording)))

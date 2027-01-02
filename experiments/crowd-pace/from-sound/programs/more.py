"""more.py : the amended sample. The drawn sample of pick.py, plus every other lone whale that fits its rule"""
import pandas as pd
for r in ('384','705'):
    S=pd.read_csv(f'sample-{r}.csv'); dev={l.strip().split('/')[-1][:-5] for l in open(f'dev-{r}.txt')}; L=pd.read_csv(f'ble{r}.csv'); L['stem']=L.name.str.split('/').str[-1].str[:-5]; L=L.set_index('stem')
    T=pd.read_csv('../../repo/experiments/crowd-pace/atlantic.csv.gz',dtype=dict(day=str)); T['un']=pd.read_csv('../../repo/experiments/crowd-pace/atlantic-even.csv.gz').unevenness; T=T[T.recorder=='bleAMAR'+r].copy(); T['n']=T.groupby('recording').interval.transform('size')-1
    T=T[(T.n==0)&(T.un<.10)&~T.recording.str.split('.').str[1].str[11:13].isin(('26','19'))&~T.recording.isin(dev)]; x=sorted(set(T.recording)-set(S.recording)); assert set(S.recording[S.group=='lone'])<=set(T.recording)
    A=pd.concat([S,pd.DataFrame(dict(recording=x,group='lone',file=L.name[x].values,bytes=L['size'][x].values))]); A.to_csv(f'sample-{r}-all.csv',index=False); print(r,A.group.value_counts().to_dict(),A.bytes.sum()/1e9)

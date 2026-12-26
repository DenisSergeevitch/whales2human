"""the small tables of from-sound/ in the shape score.py reads"""
import numpy as np,pandas as pd
def load(folder,station='ble',lander='AMAR705'):
    w,z,p=pd.read_csv(f'{folder}/whales.csv'),pd.read_csv(f'{folder}/windows.csv.gz'),pd.read_csv(f'{folder}/pairs.csv'); D=[]; z=dict(list(z.groupby('recording'))); p=dict(list(p.groupby('recording')))
    for r,a in w.groupby('recording'):
        n=len(a); W=[np.full((int(a.windows.iloc[0]),5),np.nan) for _ in range(n)]; A=np.zeros((n,n),bool)
        for x in (z[r].itertuples() if r in z else ()): W[x.whale][x.window]=x.speed,x.error,x.bearing,x.range,x.depth
        if r in p: b=p[r]; A[b.whale_a,b.whale_b]=A[b.whale_b,b.whale_a]=True
        D.append(dict(name=f'{lander}.{r}.flac',station=station,date=station+r[:8],day=station+str(a.night.iloc[0]),hour=(pd.to_datetime(r,format='%Y%m%dT%H%M%SZ')-pd.Timestamp('2018-01-01')).total_seconds()/3600,W=W,far=a.range.tolist(),apart=A,info=[dict(misfit=m) for m in a.echo_misfit],rule=a.author_rule.to_numpy(bool) if 'author_rule' in a else None))
    return D

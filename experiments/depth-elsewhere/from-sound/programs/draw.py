import pandas as pd,numpy as np,glob,itertools,sys
W='../..'
d=pd.read_csv(f'{W}/repo/experiments/depth-elsewhere/elsewhere.csv'); rng=np.random.default_rng(20261225)
pair=set()
for k,g in d.groupby(['deployment','file']):
    if any(abs((a-b+180)%360-180)>=15 for a,b in itertools.combinations(g.bearing,2)): pair.add(k)
tab={(a,b) for a,b in zip(d.deployment,d.file)}
L=[]
for f in sorted(glob.glob(f'{W}/data/list/*.csv')):
    dep=f.split('/')[-1][:6]
    if dep not in set(d.deployment): continue
    x=pd.read_csv(f); x=x[x.name.str.endswith('.flac')]; x['deployment']=dep; x['file']=x.name.str.extract(r'\.(\d{8}T\d{6})Z')[0]; L.append(x)
L=pd.concat(L); n=L.groupby(['deployment','file']).agg(parts=('name','size'),size=('size','sum'))
need={k:(1 if k in('sav509','sav679','wil504','wil532') else 4) for k in set(d.deployment)}
ok=n[[n.parts.iloc[i]==need[n.index[i][0]] for i in range(len(n))]]
print('recordings listed',len(n),'complete',len(ok)); miss=[k for k in tab if k not in ok.index]; print('table recordings not in the archive list',miss)
t=pd.to_datetime([k[1] for k in ok.index],format='%Y%m%dT%H%M%S'); ok=ok.assign(t=t)
rest=sorted(tab-pair); other=[rest[i] for i in rng.choice(len(rest),30,replace=False)]
near=[];far=[]
for dep,g in ok.groupby(level=0):
    tt=np.sort(pd.to_datetime([k[1] for k in tab if k[0]==dep],format='%Y%m%dT%H%M%S').values)
    for k,x in zip(g.index,g.t.values):
        if k in tab: continue
        (near if np.abs(tt-x).min()<=np.timedelta64(3,'h') else far).append(k)
near.sort(); far.sort(); print('near',len(near),'far',len(far))
c=[near[i] for i in rng.choice(len(near),40,replace=False)]; e=[far[i] for i in rng.choice(len(far),20,replace=False)]
rows=[(g,)+k for g,ks in (('pairs',sorted(pair)),('table',other),('near',c),('far',e)) for k in ks]
s=pd.DataFrame(rows,columns=['group','deployment','file']); s['size']=[ok['size'].get((a,b),0) for a,b in zip(s.deployment,s.file)]
s.to_csv(f'{W}/work/depth/sample.csv',index=False); L.merge(s[['deployment','file']]).to_csv(f'{W}/work/depth/sample-files.csv',index=False)
print(s.groupby('group')['size'].agg(['size','sum'])); print(s.groupby(['group','deployment']).size().unstack(0))

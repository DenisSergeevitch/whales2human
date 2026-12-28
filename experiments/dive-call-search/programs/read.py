"""Counts per hour by place, fives against controls, whole days redrawn."""
from lib import *;import pickle
D=[d for p in glob.glob(str(H/'peaks/*.pkl')) for d in pickle.load(open(p,'rb'))];print('files',len(D),'errors',sum('error' in d for d in D));D=[d for d in D if 'hits' in d];rg=np.random.default_rng(0)
for d in D:
    b=os.path.basename(d['path']);m=re.search(r'(20\d{6})',b) or re.search(r'(?<!\d)(\d{6})(?=[_-]\d{6})',b);d['day']=m[1] if m else b
K=list(D[0]['hits'])
for q in dict.fromkeys(d['kind'] for d in D):
    x=[d for d in D if d['kind']==q];h=sum(d['s'] for d in x)/3600;n={k:sum(len(d['hits'][k]) for d in x) for k in K};days=sorted({d['day'] for d in x});i={v:j for j,v in enumerate(days)};A=np.zeros((len(days),3))
    for d in x:u=[len(d['hits'][k]) for k in K];A[i[d['day']]]+=[u[0],max(sum(u[1:5])/4,0),(u[5]+u[6])/2]
    b=A[rg.integers(0,len(A),(5000,len(A)))].sum(1);c=lambda v:np.percentile(v,[2.5,97.5]).round(0);print(f"{q:12s} {h:7.1f} h {len(days):4d} days | {n} | five - uneven {A[:,0].sum()-A[:,1].sum():.0f} {c(b[:,0]-b[:,1])} | five - four/six mean {A[:,0].sum()-A[:,2].sum():.0f} {c(b[:,0]-b[:,2])}; days with five {(A[:,0]>0).sum()}, biggest day {A[:,0].max():.0f}")
json.dump([dict(kind=d['kind'],path=d['path'],day=d['day'],rhythm=k,h=list(map(float,z))) for d in D for k in K for z in d['hits'][k]],open(H/'hits.json','w'))

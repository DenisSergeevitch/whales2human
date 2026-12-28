"""Read the scan: patterns v decoys by place, chance that a match is real, share of marked Dominica calls found, direction for the hits. python seareadd.py [fake]"""
from seascan import *
def load():
    Z=[z for f in sorted(OUT.glob('*.pkl')) for z in pickle.load(open(f,'rb'))];return {z['path']:z for z in Z}.values()
def table(Z):
    r=[]
    for z in Z:
        b=os.path.basename(z['path']);m=re.search(r'(20\d{6})',b) or re.search(r'(?<!\d)(\d{6})(?=[_-]\d{6})',b);day=m[1] if m else b.split('_')[0]+b[:12]
        for t,a,c,i,j in z.get('hits',[]):r.append((z['kind'],z['path'],day,t,a,c,i,j))
    return pd.DataFrame(r,columns=['kind','path','day','t','call','decoy','i','j'])
def chance(D):
    """per place: 1 - decoy wins/pattern wins at or above this similarity, made to rise with similarity (1 added to decoys)"""
    D=D.copy();D['best']=D[['call','decoy']].max(axis=1);D['won']=D.call>D.decoy;D['q']=0.
    for k,g in D.groupby('kind'):
        g=g.sort_values('best',ascending=False);n1=g.won.cumsum();n0=(~g.won).cumsum();f=np.minimum(1,(n0+1)/np.maximum(n1,1));f=np.minimum.accumulate(f.to_numpy()[::-1])[::-1];D.loc[g.index,'q']=1-f
    return D
if __name__=='__main__':
    Z=list(load());H0={};bad=[z for z in Z if 'error' in z];print(len(Z),'files; errors',len(bad),[b['error'] for b in bad[:2]])
    for z in Z:
        if 's' in z:H0[z['kind']]=H0.get(z['kind'],0)+z['s']/3600
    D=chance(table(Z));D.to_pickle(H/'sea_hits.pkl');rg=np.random.default_rng(0)
    for k,h in sorted(H0.items(),key=lambda v:-v[1]):
        g=D[D.kind==k];s=f'{k:13s}{h:7.1f} h'
        for th in(.4,.45,.5,.55,.6,.7):
            a=g[g.best>=th];s+=f' | {th}: {int(a.won.sum())} v {int((~a.won).sum())}'
        r=[a for a in g[g.q>=.9].best];print(s,'| real chance 90%+ from',round(min(r),3) if r else None,':',int((g.q>=.9).sum()))
    c=pd.read_csv(H.parent/'dominica-remine/clean_calls.csv');by={os.path.basename(z['path']):z for z in Z if z['kind']=='dominica'};L=[]
    for _,r in c.iterrows():
        if r.file in by:
            t0=float(r.clicks_s.split()[0]);h=[(a,b) for t,a,b,*_ in by[r.file].get('hits',[]) if abs(t+1.3*WIN/32-t0)<.1];L.append((r.set,r.five,max([a for a,b in h if a>b],default=0)))
    L=pd.DataFrame(L,columns=['set','five','sim'])
    if len(L):print('marked calls found (all kinds of calls; quick fives)');print(pd.DataFrame({f'>={th}':L.assign(k=L.sim>=th).groupby(['five','set']).k.mean() for th in(.4,.45,.5,.55,.6)}).assign(n=L.groupby(['five','set']).size()).round(2))

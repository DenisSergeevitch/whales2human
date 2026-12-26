"""cornell.py GoMexSpermWhalePresence-2010-2012_wNA.csv : the same weekend contrast on 16 other recorders, daily hours with whales"""
import sys,csv,collections,datetime as D,numpy as np
rng=np.random.default_rng(16); X=collections.defaultdict(dict)
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')):
    if r['Proportion_Presence'] in ('NA',''): continue
    X[r['Site_HF']][D.date(int(r['Year']),int(r['Month']),int(r['Day']))]=float(r['Proportion_Presence'])
L=np.mean([np.mean(list(v.values())) for v in X.values()]); d0=D.date(2010,6,26)
def con(P,off):
    out=[]
    for w in range(0,620//P):
        s=d0+D.timedelta(days=w*P+off); row=[]
        for k in X:
            v=[X[k].get(s+D.timedelta(days=i)) for i in range(-2,4)]
            row.append(np.nan if None in v else (v[2]+v[3])/2-(v[0]+v[1]+v[4]+v[5])/4)
        out.append(row)
    return np.array(out)
def vote(C):
    g=np.arange(len(C))//4; n=np.isfinite(C).sum(); s=np.array([np.nansum(C[g==i]) for i in range(g.max()+1)])/n; f=rng.choice((-1,1),(20000,len(s)))@s
    return 100*s.sum()/L,100*f.std()/L,(1+(abs(f)>=abs(s.sum())-1e-15).sum())/20001,n
print(len(X),'recorders, mean share of hours %.3f'%L)
for P,o,nm in ((7,0,'Saturday and Sunday against Thu, Fri, Mon, Tue'),(6,0,'false week of 6 days'),(8,0,'false week of 8 days')): print(nm,'%+.1f%%, error %.1f%%, p %.3f, %d site-weekends'%vote(con(P,o)))

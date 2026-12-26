"""vote.py FOLDER: the votes of plan.md"""
import sys,csv,numpy as np
SH={'S6 685 m':['dep01_s6','dep02_s6','dep03_s6','dep04_s6'],'S3 712 m':['dep01_s3','dep02_s3'],'S9 1,067 m':['dep02_s9_2']}; DE={'S3 1,375 m':['dep03_s3','dep04_s3'],'S1 1,413 m':['dep01_s1','dep02_s1'],'S9 1,526 m':['dep03_s9','dep04_s9'],'S1 2,148 m':['dep03_s1']}
rng=np.random.default_rng(21); PART=lambda o:0 if o<-.5 else 1 if o<1 else 2
def days(names,has):
    out=[]
    for n in names:
        d={}
        for r in csv.DictReader(open(sys.argv[1]+'/'+n+'.csv')): d.setdefault(r['date'],([],[],[]))[PART(float(r['offset_h']))].append(has(r))
        out+=[[np.mean(q) for q in d[k]] for k in sorted(d) if all(d[k])]
    return np.array(out)
rel=lambda x:x[:,1].mean()/((x[:,0].mean()+x[:,2].mean())/2)-1
def boot(x,n=10000): b=len(x)//7; s=x[:b*7].reshape(b,7,3).sum(1)[rng.integers(0,b,(n,b))].sum(1); return s[:,1]/((s[:,0]+s[:,2])/2)-1
def flips(x,side=None,n=20000): d=x[:,1]-((x[:,0]+x[:,2])/2 if side is None else x[:,side]); s=np.bincount(np.arange(len(d))//7,d); f=(rng.choice((-1,1),(n,len(s)))@s)/len(d); return (1+(f<=d.mean()).sum())/(n+1)
def line(nm,x): b=boot(x); print('%-22s %+.0f%% (%+.0f to %+.0f), against before %+.0f%%, after %+.0f%%, shares %.3f %.3f %.3f, %d evenings'%(nm,100*rel(x),*100*np.percentile(b,[2.5,97.5]),100*(x[:,1].mean()/x[:,0].mean()-1),100*(x[:,1].mean()/x[:,2].mean()-1),*x.mean(0),len(x))); return b
for lab,has in (('3 clicks or more (the rule)',lambda r:float(r['sperm'])>=3),('1 click or more',lambda r:float(r['sperm'])>=1),('6 clicks or more',lambda r:float(r['sperm'])>=6),('more than 4 clicks a second',lambda r:float(r['sperm'])>4*float(r['sec'])),('dolphins, 10 high clicks or more',lambda r:float(r['high'])>=10)):
    print('==',lab); a=days(sum(SH.values(),[]),has); d=days(sum(DE.values(),[]),has); A=line('SHALLOW, 685 to 1,067 m',a); B=line('DEEP, 1,375 m and more',d)
    if lab.startswith('3'): print('VOTE 1, below both sides together: one-sided p %.4f'%flips(a)); print('HOLE, below each side: before p %.4f, after p %.4f'%(flips(a,0),flips(a,2)))
    print('shallow minus deep %+.0f points (%+.0f to %+.0f), one-sided p %.4f'%(100*(rel(a)-rel(d)),*100*np.percentile(A-B,[2.5,97.5]),(A>=B).mean()))
    for g in (SH,DE):
        for k,v in g.items(): line('  '+k,days(v,has))

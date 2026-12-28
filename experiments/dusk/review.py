"""review.py DUSK_PIECES [DAWN_PIECES]: after the vote, from the review of T-2900 by @crimeacs. (1) the evening without pieces that hold many high clicks, (2) dawn minus dusk.
DAWN_PIECES is experiments/twilight/pieces of T-2802, for S6 the second reading with close sides (s6-near). Whole calendar weeks are drawn anew, all recorders of a week together"""
import sys,csv,datetime as D,collections,numpy as np
rng=np.random.default_rng(29); G={'S6, 685 m':['dep01_s6','dep02_s6','dep03_s6','dep04_s6'],'S3, 712 m':['dep01_s3','dep02_s3'],'S9, 1,067 m':['dep02_s9_2'],'1,375 m and more':['dep03_s3','dep04_s3','dep01_s1','dep02_s1','dep03_s1','dep03_s9','dep04_s9']}
G['S3 and S9 together']=G['S3, 712 m']+G['S9, 1,067 m']; G['shallow, all']=G['S6, 685 m']+G['S3 and S9 together']
def weeks(folder,names,cut,keep=lambda r:True):
    """for each calendar week the summed shares early, middle, late and the number of days"""
    W=collections.defaultdict(lambda:np.zeros(4)); a,b=cut
    for n in names:
        d=collections.defaultdict(lambda:([],[],[]))
        for r in csv.DictReader(open(folder+'/'+n+'.csv')):
            o=float(r['offset_h'])
            if keep(r): d[r['date']][0 if o<a else 1 if o<b else 2].append(float(r['sperm'])>=3)
        for k,v in d.items():
            if all(v): W[D.date.fromisoformat(k).toordinal()//7]+=[*(np.mean(x) for x in v),1]
    return np.array([W[k] for k in sorted(W)])
def out(X,n=10000):
    s=X[rng.integers(0,len(X),(n,len(X)))].sum(1); f=lambda t:np.array([t[...,1]/t[...,0]-1,t[...,1]/t[...,2]-1,2*t[...,1]/(t[...,0]+t[...,2])-1]); return 100*f(X.sum(0)),100*f(s)
R=lambda c,q:'%+.0f%% (%+.0f to %+.0f)'%(c,*np.percentile(q,[2.5,97.5]))
if __name__=='__main__':
    print('EVENING, shallow: against before | against later | against both')
    for nm,lim in (('all pieces',1e9),('fewer than 10 high clicks',10),('fewer than 5',5)):
        X=weeks(sys.argv[1],G['shallow, all'],(-.5,1),lambda r:float(r['high'])<lim); c,q=out(X); print('  %-26s'%nm,' | '.join(R(a,b) for a,b in zip(c,q)),'%d evenings'%X[:,3].sum())
    H=[[],[]]
    for n in G['shallow, all']:
        for r in csv.DictReader(open(sys.argv[1]+'/'+n+'.csv')): H[float(r['high'])>=10].append(float(r['sperm'])>=3)
    print('  a sperm whale by the rule: in %.0f%% of pieces with 10 high clicks or more, in %.0f%% of the others'%(100*np.mean(H[1]),100*np.mean(H[0])))
    if len(sys.argv)>2:
        off=sorted({float(r['offset_h']) for r in csv.DictReader(open(sys.argv[2]+'/dep01_s3.csv'))}); print('DAWN AND DUSK, middle against both sides; dawn offsets',off)
        for k in ('S3, 712 m','S9, 1,067 m','S3 and S9 together','S6, 685 m','1,375 m and more'):
            a,qa=out(weeks(sys.argv[2]+('/s6-near' if k[:2]=='S6' else ''),G[k],(-.75,.5))); b,qb=out(weeks(sys.argv[1],G[k],(-.5,1))); print('  %-20s dawn %s, dusk %s, dawn minus dusk %+.0f points (%+.0f to %+.0f)'%(k,R(a[2],qa[2]),R(b[2],qb[2]),a[2]-b[2],*np.percentile(qa[2]-qb[2],[2.5,97.5])))

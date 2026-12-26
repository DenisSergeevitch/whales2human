"""data, both matchings and the score for round2.py, exchange.py and loud.py. reads mine.csv, mine-match.csv, sample.csv, pairs-table.csv, first-run.txt and the project's inner-tracks.csv.gz.
first: the frozen matching of compare.py, in which one track of mine may stand for several whales. uni: every track for one whale only (after the outcome)."""
import sys,os,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np,pandas as pd,course
from scipy.optimize import linear_sum_assignment as lsa
turn=lambda x:(np.asarray(x,float)+180)%360-180
TA=pd.read_csv('../../repo/experiments/aeon/inner-tracks.csv.gz'); TA=TA[TA.tilt==0]; F=pd.read_csv('sample.csv'); dep=F.set_index('recording').deployment; T=TA[TA.recording.isin(F.recording)].copy(); g1=set(pd.read_csv('pairs-table.csv').recording)
def load(f): M=pd.read_csv(f); return M.assign(station_day=M.deployment+M.recording.str.extract(r'\.(\d{8})')[0])
M=load('mine.csv'); X=pd.read_csv('mine-match.csv')
day=lambda r:(pd.to_datetime(r.str.extract(r'\.(\d{8})')[0])-pd.Timestamp('1970-01-01')).dt.days
WK={'Thu':lambda r:day(r)//7,'Mon':lambda r:(day(r)-4)//7}                                    # 1970-01-01 was a Thursday, 1970-01-05 a Monday
def show(P,n,w='Thu'): s=course.score(P.assign(week=WK[w](P.recording)),unit='week'); print(f'{n} [{w}]: {s[0]:+.4f} ({s[1]:+.4f} to {s[2]:+.4f}), {s[3]} pairs, {s[4]} weeks'); return s[0]
val=lambda P:P.v.sum()/P.v.abs().sum()
PT=course.pairs(T); PM=course.pairs(M); PM1=PM[PM.recording.isin(g1)].copy(); inpair=set(zip(PT.recording,PT.a))|set(zip(PT.recording,PT.b))
turns={m[1]:(int(m[2]),float(m[3])) for m in (re.match(r'(\S+) turn: mirror (-?1) ([+-][\d.]+)',l) for l in open('first-run.txt')) if m}; M['b']=[float(turn(turns[d][0]*b+turns[d][1])) for d,b in zip(M.deployment,M.bearing)]
one=[]
for r,h in T.groupby('recording'):
    m=M[M.recording==r]; A=[(k,g.set_index('second').bearing) for k,g in h.groupby('whale')]; B=[(k,g.set_index('second').b) for k,g in m.groupby('whale')]
    if not B: continue
    C=np.full((len(A),len(B)),99.)
    for i,(_,a) in enumerate(A):
        for j,(_,b) in enumerate(B):
            c=a.index.intersection(b.index)
            if len(c)>=3: C[i,j]=np.median(np.abs(turn(a[c]-b[c])))
    i,j=lsa(np.where(C<=6,C-.01,99.)); one+=[(r,A[x][0],B[y][0]) for x,y in zip(i,j) if C[x,y]<=6]
first={(r.recording,r.whale):int(r.mine) for r in X[X.found].itertuples()}; uni={(r,w):m for r,w,m in one}
tp={(r,frozenset((a,b))) for r,a,b in zip(PT.recording,PT.a,PT.b)}

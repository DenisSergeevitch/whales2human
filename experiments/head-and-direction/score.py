"""Scores each line of clicks from one direction. python -P score.py HALF
Group: up to 10 clicks in a row of one line (6 or more). Head echo: highest score from 2.5 to 9.5 ms; other window 10.5 to 17.5 ms, as in three/ECHO_RULE.md.
Mixed: the same clicks of the same minute, taken in time order whatever their direction (what one microphone would give)."""
import sys,pickle,collections; from pathlib import Path; H=Path(__file__).resolve().parent; R=H.parents[1]; sys.path[:0]=[str(H)]
import numpy as np; from dirs import D,bump
BAR=3.5; I={n:np.flatnonzero((D>=a)&(D<=b)) for n,(a,b) in dict(head=(2.5,9.5),ctrl=(10.5,17.5)).items()}
def two(A,B):
    """both ends of the line: score of each at the delay where the lower of the two (allowing .1 ms) is highest"""
    a,b=bump(A),bump(B); from scipy.ndimage import maximum_filter1d as mx; w=int(.0001*24000)*2+1; m=np.minimum(mx(a,w),mx(b,w)); o={}
    for n,i in I.items():
        k=i[np.argmax(m[i])]; ka=i[np.argmax(a[i])]; kb=i[np.argmax(b[i])]; o[n]=dict(both=float(m[k]),ms=float(D[k]),rear=float(a[ka]),rear_ms=float(D[ka]),front=float(b[kb]),front_ms=float(D[kb]))
    return o
def chunks(n): return [slice(i,i+10) for i in range(0,n,10) if n-i>=6]
def rows(O):
    E=[]
    for r in O:
        if 'T' not in r: continue
        for j,t in enumerate(r['T']):
            for s in chunks(len(t['c'])): c=t['c'][s]; E.append(dict(kind=r['kind'],seen=r['sperm_seen'],day=r['day'],key=r['key'],line=j,t=float(c[:,0].mean()),dB=float(np.median(c[:,1])),u=float(np.median(c[:,2])),gap=float(np.median(np.diff(c[:,0]))),mixed=False,**two(t['rear'][s],t['front'][s])))
        if r['T']:
            c=np.concatenate([t['c'] for t in r['T']]); o=np.argsort(c[:,0]); A,B=np.concatenate([t['rear'] for t in r['T']])[o],np.concatenate([t['front'] for t in r['T']])[o]; c=c[o]
            for s in chunks(len(c)): E.append(dict(kind=r['kind'],seen=r['sperm_seen'],day=r['day'],key=r['key'],line=-1,t=float(c[s][:,0].mean()),dB=float(np.median(c[s][:,1])),u=0.,gap=0.,mixed=True,**two(A[s],B[s])))
    return E
def days(q,f):
    d=collections.defaultdict(list); [d[e['day']].append(bool(f(e))) for e in q]; v=[np.mean(x) for x in d.values() if len(x)>=3]; return f"{np.mean(v) if v else np.nan:.3f} ({len(v)} d)"
def show(E):
    F=dict(rear=lambda e:e['head']['rear']>BAR,both=lambda e:e['head']['both']>BAR,other_window=lambda e:e['ctrl']['rear']>BAR,other_both=lambda e:e['ctrl']['both']>BAR)
    for mixed in (False,True):
        print('--- mixed directions' if mixed else '--- one direction')
        for k in ('whale','whale, mixed','pilot','other','heard dolphin','quiet'):
            q=[e for e in E if e['kind']==k and e['mixed']==mixed]
            if q: print(f"{k:14s} groups {len(q):4d} days {len({e['day'] for e in q})} |",' | '.join(f"{n} {np.mean([f(e) for e in q]):.3f}, days {days(q,f)}" for n,f in F.items()))
if __name__=='__main__':
    O=pickle.load(open(R/f'cache/array/{sys.argv[1]}.pkl','rb')); E=rows(O); pickle.dump(E,open(R/f'cache/array/{sys.argv[1]}_rows.pkl','wb')); show(E)

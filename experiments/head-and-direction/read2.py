"""Reads PLAN2.md once: python -P read2.py"""
import sys,pickle,collections; from pathlib import Path; H=Path(__file__).resolve().parent; R=H.parents[1]; sys.path[:0]=[str(H)]
import numpy as np, score as S; from scipy.stats import beta; from read import line_ok; B=S.BAR
def ci(k,n): return (0. if k==0 else beta.ppf(.025,k,n-k+1)),(1. if k==n else beta.ppf(.975,k+1,n-k))
HALF=sys.argv[1] if len(sys.argv)>1 else 'new'; O=[];E=[]
for f in sorted((R/f'cache/array/full_{HALF}').glob('*.pkl')):   # part by part: rows first, then only the clicks are kept
    for r in pickle.load(open(f,'rb')): E+=S.rows([r]); O.append({**r,'T':[dict(c=t['c']) for t in r['T']]} if 'T' in r else r)
assert HALF!='new' or len(O)==1819,len(O)
K={r['key']:r for r in O}; print(len(O),'minutes; errors',collections.Counter((r['kind'],r['error']) for r in O if 'error' in r))
pickle.dump(E,open(R/('cache/array/full_'+HALF+'_rows.pkl'),'wb')); G=collections.defaultdict(list); [G[e['key'],e['line']].append(e) for e in E if not e['mixed']]
L=[dict(key=k,line=j,kind=q[0]['kind'],day=q[0]['day'],names=K[k]['names'],could=sum(e['gap']>=.2 for e in q)>=2,ok=line_ok(q),q=q,n=len(K[k]['T'][j]['c']),dB=float(np.median([e['dB'] for e in q]))) for (k,j),q in G.items()]
def show(n,s):
    s=list(s); d={l['day'] for l in s if l['could']}; p={l['day'] for l in s if l['ok']}; assert p<=d; a=ci(len(p),len(d)) if d else (0,1); print(f"{n:24s} lines {len(s):5d}, could pass {sum(l['could'] for l in s):4d}, pass {sum(l['ok'] for l in s):4d} | days that could {len(d):2d}, with a passing line {len(p):2d} (95% {a[0]:.3f} to {a[1]:.3f})"); return p
o=[l for l in L if l['kind']=='other']; w=[l for l in L if l['kind']=='whale']; bad=show('ALL OTHER ANIMALS',o)
for n in ('Short-finned pilot whale',"Risso's dolphin",'False killer whale'): show(n+' alone',(l for l in o if l['names']==[n]))
for n in sorted({x for l in o for x in l['names']}): show('  '+n[:22],(l for l in o if n in l['names']))
print('READING:','none seen' if not bad else f'{len(bad)} false days: the rule may not be used alone')
for l in o:
    if l['ok']: p=[(round(e['head']['ms'],2),round(e['head']['both'],1),round(e['gap'],2)) for e in l['q']]; print('  PASSES',l['key'],'line',l['line'],l['names'],'clicks',l['n'],'dB %.0f'%l['dB'],p)
show('SPERM WHALE (harvest)',w); print('whale clicks in passing lines',sum(l['n'] for l in w if l['ok']),'of',sum(l['n'] for l in w),'| minutes',len({l['key'] for l in w if l['ok']}),'of',sum(r['kind']=='whale' for r in O))
for a,b in ((0,12),(12,16),(16,20),(20,25),(25,99)):
    for n,s in (('whale',w),('other',o)): z=[l for l in s if l['could'] and a<=l['dB']<b]; print(f"  {n} {a}-{b} dB: lines that could {len(z)}, pass {np.mean([l['ok'] for l in z]) if z else 0:.3f}")
c=collections.Counter(l['day'] for l in w if l['ok']); print('whale passing lines by day',dict(c))

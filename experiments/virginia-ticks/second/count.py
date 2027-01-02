"""Second program: how many trains, and are the drawn ones among them?"""
import os
import json,csv,collections,numpy as np
S=os.environ['TICKS'].rstrip('/')+'/'
N=('VAC2018-510','VAC2019-510')
R=[r for n in N for r in json.load(open(S+f'second/trains-{n}.json'))]
for by,key in (('by3','interval'),('by6','interval6')):
    A=[r for r in R if r[by] and 'copy' not in r]; iv=np.array([r[key] for r in A]); days=np.array([r['recorder']+r['recording'][:8] for r in A])
    print('\n==== intervals up to',by[2:],'s count. Trains',sum(r[by] for r in R),'without copies',len(A),'recorder', {n:sum(r['recorder']==n for r in A) for n in N})
    for lo,hi in ((1.5,3),(1.5,2.0),(2.0,3),(1.2,1.5),(1.6,2.25),(0.35,1.4),(3.0001,6)):
        m=(iv>=lo)&(iv<=hi); print('  ',lo,hi,m.sum(),'trains',len(set(days[m])),'days', {n:int(sum(m[i] for i in range(len(A)) if A[i]['recorder']==n)) for n in N})
    h,e=np.histogram(iv,np.r_[np.arange(0,3.45,.1),6]); print('  ',' '.join(f'{a:.1f}:{b}' for a,b in zip(e,h)))
    u=np.array([r['uneven' if by=='by3' else 'uneven6'] for r in A]); print('   uneven under 0.5%:',(u<.5).sum(),'at', np.round(iv[u<.5],3)[:40])
    s=(iv>=1.5)&(iv<=3); hr=np.array([int(r['recording'][9:11]) for r in A]); print('   slow hours 0-12:',(hr[s]<12).mean().round(3),'12-21',((hr[s]>=12)&(hr[s]<21)).mean().round(3),'height',np.percentile([A[i]['height'] for i in np.flatnonzero(s)],[10,50,90]).round(1),'khz',np.percentile([A[i]['khz'] for i in np.flatnonzero(s)],[10,50,90]).round(2))
P=list(csv.DictReader(open(S+'out/virginia-all.csv'))); iv=np.array([float(p['interval']) for p in P]); print('\nfirst program: all',len(P),'1.5-3:',((iv>=1.5)&(iv<=3)).sum(),'1.5-2:',((iv>=1.5)&(iv<=2)).sum())
def match(D,tag,rec):
    by=collections.defaultdict(list)
    for r in rec: by[r['recorder'],r['recording']].append(r)
    n=collections.Counter(); miss=[]
    for p in D:
        c=[r for r in by[p['recorder'],p['recording']] if r['first']==int(p['first']) and r['last']==int(p['last']) and r['clicks']==int(p['clicks'])]
        n['same clicks']+=len(c)==1
        if len(c)!=1: miss.append(p); continue
        r=c[0]; n['also even by the 3 s rule']+=r['by3']; n['same interval, 6 s']+=abs((r['interval6'] or 0)-float(p['interval']))<.0011; n['same interval, 3 s']+=r['by3'] and abs(r['interval']-float(p['interval']))<.0011
        n['3 s interval within 2%']+=r['by3'] and abs(r['interval']/float(p['interval'])-1)<.02
        lo,hi=dict(slow=(1.5,3),listed=(1.5,3),usual=(.35,1.4)).get(p.get('role'),(0,9)); n['in the same class by 3 s']+=r['by3'] and lo<=r['interval']<=hi
        n['copy']+='copy' in r
    print(tag,len(D),dict(n),'missing',miss[:3]); return miss
match(P,'all of first program',R)
C=R+[r for n in ('BLE2018-384','BLE2019-705','SAV2018-509','SAV2019-679','2023','2024') for r in json.load(open(S+f'second/trains-{n}.json'))]
for f in ('virginia','listed','pilot','north','sperm'):
    D=list(csv.DictReader(open(S+f'out/{f}.csv')))
    for role in sorted({r['role'] for r in D}): match([r for r in D if r['role']==role],f+' '+role,C)

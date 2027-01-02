"""Second program for idea 8, tempo, number 1 to 3, written from PLAN.md only, standard library. check.py TABLE.csv (run after the score)"""
import csv,math,sys
from collections import defaultdict
KEEP='sw061b sw078a sw085a sw090b sw091b sw097a sw100b sw103a sw106a sw114b sw115b sw119a sw133b sw134a'.split()
rows=defaultdict(list);seen=set()
for r in csv.DictReader(open(sys.argv[1],encoding='utf-8-sig')):
    n=int(float(r['nClicks'] or 0));s=float(r['TsTo'])
    if r['Tag'] not in KEEP or n<3 or (r['Tag'],s) in seen:continue
    g=[float(r[f'ICI{i}'] or 0) for i in range(1,min(n,41))]
    if min(g)<=.001:continue
    seen.add((r['Tag'],s));rows[r['Tag']].append((s,s+sum(g),r['Whale'],(r['guy_coda_type'],n),math.log(sum(g))))
dist=lambda a,b:min(.3,abs(a[4]-b[4]))
num=[defaultdict(float) for _ in range(3)];den=[defaultdict(float) for _ in range(3)];cnt=[defaultdict(int) for _ in range(3)];pairs=ex=0
for tag,R in rows.items():
    R.sort();names=sorted({r[2] for r in R})
    for x in range(len(names)):
        for y in range(x+1,len(names)):
            Z=[r for r in R if r[2] in(names[x],names[y])];E=[];end=-1e9
            if len(Z)<5:continue
            for r in Z:
                if r[0]-end>20:E.append([])
                E[-1].append(r);end=max(end,r[1])
            for e in E:
                p=-1;T=[]
                for k in range(1,len(e)):
                    a,b=e[k-1],e[k]
                    if a[2]==b[2]:continue
                    p+=1
                    if b[0]<=a[1] or a[3]!=b[3]:continue
                    d=dist(a,b);own=[r for r in e[:k] if r[2]==b[2] and r[3]==b[3]];mv=[r for r in R if r[2]==a[2] and r[3]==a[3] and 60<=abs(r[0]-a[0])<=600]
                    T.append((p,-d,dist(own[-1],b)-d if own else None,sum(dist(r,b) for r in mv)/len(mv)-d if len(mv)>2 else None))
                if len(T)<4:continue
                ex+=1;pairs+=len(T)
                for q in range(3):
                    V=[(t[0]/p,t[q+1]) for t in T if t[q+1] is not None];cnt[q][tag]+=len(V)
                    if not V:continue
                    m=sum(u for u,_ in V)/len(V);num[q][tag]+=sum((u-m)*v for u,v in V);den[q][tag]+=sum((u-m)**2 for u,_ in V)
print(pairs,'pairs',ex,'exchanges')
for q,name in enumerate(('closing','beyond own','beyond moved partner')):
    w={t:min(60,cnt[q][t]) for t in den[q] if den[q][t]>0};print(name,'%+.4f'%(sum(w[t]*num[q][t]/den[q][t] for t in w)/sum(w.values())))

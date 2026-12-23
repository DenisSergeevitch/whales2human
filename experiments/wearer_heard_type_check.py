# Independent recount for T-1443: shares no code with wearer_heard_type.py.
import sys
PATH = sys.argv[1]
import csv, collections
r=list(csv.DictReader(open(PATH,encoding='utf-8-sig')))
T=['1+1+3','5R1','4R2','10i','5R2']
c=lambda t:(t if t in T else 'other') if t else None
by=collections.defaultdict(list)
for x in r:
    if x['Tag'] in('sw133b','sw114a') or x['Focal'] not in('0.0','1.0'): continue
    by[x['Tag']].append((float(x['TsTo']),float(x['Duration']),x['Focal']=='1.0',c(x['guy_coda_type'])))
n=cp=ownrep=0; ph=collections.Counter()
for tag,v in by.items():
    v.sort(); W=[a for a in v if a[2]]; O=[a for a in v if not a[2]]
    for P,X in zip(W,W[1:]):
        e=P[0]+P[1]; s=X[0]
        if not 1<=s-e<=20: continue
        h=[o for o in O if o[0]>e and o[0]+o[1]<=s-.5]
        if not h or any(o[0]<s and o[0]+o[1]>s-.5 for o in O): continue
        H=h[-1]
        if None in (P[3],H[3],X[3]): continue
        n+=1; cp+= X[3]==H[3]; ownrep+= X[3]==P[3]
print('opps',n,'X==H',cp,'X==P',ownrep)

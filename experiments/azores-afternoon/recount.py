# Second count of the main row, written from the text of plan.md, no code shared with hours.py:  python3 -I recount.py MONICET
import csv,sys,math,random,datetime as D
from collections import defaultdict as dd
def rd(p):
    f=open(p,encoding='utf8',newline=''); return csv.DictReader(f,delimiter='\t',quoting=csv.QUOTE_NONE)
P=sys.argv[1].rstrip('/')+'/'
ev={r['id']:(r['eventDate'],r['decimalLatitude'],r['decimalLongitude']) for r in rd(P+'event.txt')}
oc={r['occurrenceID']:(r['eventID'],r['recordedBy']) for r in rd(P+'occurrence.txt') if r['scientificName'].startswith('Physeter')}
staged=set();num={}
for r in rd(P+'extendedmeasurementorfact.txt'):
    if r['occurrenceID'] in oc:
        if r['measurementType']=='life stage': staged.add(r['occurrenceID'])
        if r['measurementType'].startswith('count'): num[r['occurrenceID']]=int(r['measurementValue'])
M=[]
for o,(e,f) in oc.items():
    if o in staged or o not in num: continue
    t=D.datetime.strptime(ev[e][0][:16],'%Y-%m-%dT%H:%M')
    if 6<=t.hour<=21: M.append((t,e,f,float(ev[e][1]),float(ev[e][2]),num[o]))
M.sort(); kept=dd(list)
for m in M:
    L=kept[m[2],m[0].date()]
    if any((m[0]-k[0]).total_seconds()<=180 and math.hypot((m[3]-k[3])*111200,(m[4]-k[4])*111200*math.cos(math.radians(m[3])))<100 for k in L): continue
    L.append(m)
wk=dd(lambda:[0.,0.]);pairs=0;c=[0]*4
for (f,d),L in kept.items():
    am=[m[5]>=4 for m in L if m[0].hour<12]; pm=[m[5]>=4 for m in L if m[0].hour>=14]
    if am and pm:
        pairs+=1;n=len(am)+len(pm);w=wk[d.isocalendar()[:2]]
        w[0]+=sum(pm)*(len(am)-sum(am))/n;w[1]+=sum(am)*(len(pm)-sum(pm))/n
        c[0]+=sum(am);c[1]+=len(am);c[2]+=sum(pm);c[3]+=len(pm)
W=list(wk.values());random.seed(3);b=[]
for _ in range(3000):
    s=random.choices(W,k=len(W));b.append(sum(x[0] for x in s)/sum(x[1] for x in s))
b.sort();print('recount',pairs,len(W),c,round(sum(x[0] for x in W)/sum(x[1] for x in W),3),[round(b[i],2) for i in (75,2925)])

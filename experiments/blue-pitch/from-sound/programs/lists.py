"""Draw the hours. Sample: seed 1574, every whole September and October day. Pilot: seed 1575, August and November only."""
import csv,re,numpy as np
r=[x['key'] for x in csv.DictReader(open('data/bucket_2khz.csv')) if x['size']=='518400332']
d=sorted(re.sub(r'.*MARS-(\d{4})(\d\d)(\d\d)T.*',r'\1-\2-\3',k) for k in r)
s=[x for x in d if x[5:7] in('09','10')]
h=np.random.default_rng(1574).integers(0,24,size=len(s))
w=csv.writer(open('data/sample.csv','w'));w.writerow(['date','hour']);w.writerows(zip(s,h.tolist()))
g=np.random.default_rng(1575);out=[]
for y in range(2015,2027):
    for m,k in(('08',2),('11',3)):
        c=[x for x in d if x[:4]==str(y) and x[5:7]==m]
        for x in sorted(g.choice(c,min(k,len(c)),replace=False).tolist() if c else []):out.append((x,int(g.integers(0,24))))
w=csv.writer(open('data/pilot.csv','w'));w.writerow(['date','hour']);w.writerows(out)
print(len(s),len(out),s[0],h[:5])
# spring sound, when B song is nearly absent but other falling sounds are not: 5 hours a year, April to June, seed 1576
g=np.random.default_rng(1576);out=[]
for y in range(2016,2027):
    c=[x for x in d if x[:4]==str(y) and x[5:7] in('04','05','06')]
    for x in sorted(g.choice(c,5,replace=False).tolist()):out.append((x,int(g.integers(0,24))))
w=csv.writer(open('data/spring.csv','w'));w.writerow(['date','hour']);w.writerows(out);print(len(out),'spring hours')

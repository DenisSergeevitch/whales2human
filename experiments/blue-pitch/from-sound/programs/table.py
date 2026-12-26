"""All finds that start inside a sampled hour, one row a call, and one row an hour. Prints the hashes of both files."""
import json,glob,csv,hashlib,sys;sys.path.insert(0,'work');import finder as F
S=[(r['date'],int(r['hour'])) for r in csv.DictReader(open('data/sample.csv'))];C=[];H=[]
for d,h in S:
    z=json.load(open(f'data/finds/{d}_{h:02d}.json'));p=z['pad'];ok=z['zeros']<=0.1*z['n'];n=0
    for r in z['fwd']:
        if ok and p<=r[1]<p+3600:C.append([d,h,round(h*3600+r[1]-p,2)]+r[2:]);n+=r[2]>=12
    H.append([d,h,round(z['zeros']/z['n'],4),int(ok),n,sum(ok and r[2]>=12 and z['seconds']-p-3600<=r[1]<z['seconds']-p for r in z['rev']),z['sha']])
for f,q,k in(('data/my_calls.csv',C,['date','hour','day_s']+F.FIELDS[2:]),('data/my_hours.csv',H,['date','hour','zero_share','used','calls12','backwards12','sha256_of_bytes'])):
    with open(f,'w') as o:w=csv.writer(o,lineterminator='\n');w.writerow(k);w.writerows(q)      # closed before it is hashed; the first run read it too early
    print(hashlib.sha256(open(f,'rb').read()).hexdigest(),f,len(q))

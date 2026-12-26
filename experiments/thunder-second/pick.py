"""pick.py scans SCANS files.csv trains.csv.gz : hours of the satellite to fetch in full (a flash within 60 km in the sample, a train of T-2666 at S6, S3 or S7)
pick.py sound FULL files.csv trains.csv.gz positions.csv : hours of sound to read (three flashes or more within 15 km, a train in this hour or the next)"""
import sys,glob,csv,gzip,numpy as np,datetime as D
U=D.timezone.utc; mode,fold,files,trains=sys.argv[1:5]; F={}
for r in csv.DictReader(open(files)):
    if r['deployment'][-2:] in ('s6','s3','s7'): F.setdefault(r['deployment'],[]).append((D.datetime.fromisoformat(r['start']).replace(tzinfo=U).timestamp(),r['name']))
tr={(r['recorder'],r['file']) for r in csv.DictReader(gzip.open(trains,'rt'))}; a=[np.load(f) for f in sorted(glob.glob(fold+'/*.npy'))]; a=np.concatenate([x for x in a if len(x)])
if mode=='scans':
    H=set((a[:,0]//3600).astype(int).tolist()); out=set()
    for d,v in F.items():
        v.sort(); T=np.array([x[0] for x in v]); has=[(d,n) in tr for _,n in v]
        for h in H:
            for i in (np.searchsorted(T,h*3600+60)-1,np.searchsorted(T,h*3600+60)):
                if 0<=i<len(T)-1 and abs(T[i]-h*3600)<3700 and (has[i] or has[i+1]): out.add(h)
    print('\n'.join(D.datetime.fromtimestamp(h*3600,U).strftime('%Y%m%d:%H') for h in sorted(out)))
else:
    P={r['deployment']:(float(r['latitude']),float(r['longitude'])) for r in csv.DictReader(open(sys.argv[5]))}; P['dep02_s7']=(P['dep02_s7'][0],-89.258); J=[]
    for d,v in F.items():
        v.sort(); T=np.array([x[0] for x in v]); la,lo=P[d]; m=111.2*np.hypot(a[:,1]-la,(a[:,2]-lo)*np.cos(np.radians(la)))<15; i=np.searchsorted(T,a[m,0])-1; ok=(i>=0)&(a[m,0]-T[np.maximum(i,0)]<3600); u,n=np.unique(i[ok],return_counts=True)
        J+=[(int(c),d,v[k][1]) for k,c in zip(u,n) if c>=3 and ((d,v[k][1]) in tr or (k+1<len(v) and (d,v[k+1][1]) in tr))]
    for j in sorted(J,reverse=True): print(*j)

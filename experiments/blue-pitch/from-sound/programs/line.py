"""Is there a steady electronic line? Median spectrum of every hour (0.12 Hz bins): narrow peaks that stand in most hours of a year."""
import json,glob,sys,numpy as np,collections;sys.path.insert(0,'work');from line_fit import ols,s;L={}
F=np.arange(1025)*250/2048;D=collections.defaultdict(list)
for f in sorted(glob.glob('data/finds/*.json')):
    z=json.load(open(f));m=np.array(z['med']);b=np.array([np.median(m[max(0,i-12):i+13]) for i in range(len(m))]);D[int(z['file'][:4])].append(m-b)
for y in sorted(D):
    a=np.median(D[y],0);t=[i for i in np.argsort(-a) if 5<F[i]<118 and a[i]>1.0 and a[i]==a[max(0,i-3):i+4].max()][:8];o=[]
    for i in t:
        if a[i-1]-2*a[i]+a[i+1]<0:o.append((round(F[i]+.5*(a[i-1]-a[i+1])/(a[i-1]-2*a[i]+a[i+1])*F[1],2),round(float(a[i]),1)))
    print(y,len(D[y]),[(float(a),float(b)) for a,b in sorted(o)]);L[y]=sorted(o)
for n,lo,hi in(('lowest tone',13,15),('tone near 43 Hz',41,45)):
    q={y:[float(a) for a,_ in o if lo<=a<=hi][0] for y,o in L.items() if any(lo<=a<=hi for a,_ in o)};print(n,'in',len(q),'years: change a year',s(ols(np.array(list(q)),np.array(list(q.values())))))

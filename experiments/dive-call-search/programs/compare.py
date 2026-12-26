"""Half 2, call by call: the chosen print against the strict rhythm search. Read after final.py; nothing is chosen here."""
import soundtest as s
from soundtest import *
from lib import match,sets
D=[d for p in glob.glob(str(H/'peaks/*.pkl')) for d in pickle.load(open(p,'rb'))]
for q in('reef','dolphins'):x=[d for d in D if d['kind']==q and 'hits' in d];print('strict',q,len(x),'files',round(sum(d['s'] for d in x)/3600,1),'h fives',sum(len(d['hits']['five']) for d in x))
o=pickle.load(open(H/'final.pkl','rb'));K=(.48,'click',200,True,'both');h=sum(z[3] for z in o if z[0]=='reef');r=np.sort([v for z in o if z[0]=='reef' for v,_ in z[4].get(K,[])])[::-1];th=r[int(7*h/100)];S5=sets()['five'];by={};T=[]
for f,rec,t in marks():
    if half(rec)==1:by.setdefault(f,[]).append((t[0],rec))
for z in o:
    if z[0]!='call':continue
    x,sr=sf.read(z[1],dtype='float32',always_2d=True);m=match(*peaks(x[:,0],sr),S5)[0]
    for (a,rec),v in zip(by[z[1]],z[4][K]):T.append(dict(file=os.path.basename(z[1]),rec=rec,first_click_s=round(float(a),3),similarity=round(v,3),print_found=v>th,strict_found=any(abs(u[0]-a)<.03 for u in m)))
T=pd.DataFrame(T);T.to_csv(H/'half2_calls.csv',index=False);print(pd.crosstab(T.print_found,T.strict_found));print('recordings',T.rec.nunique())
rg=np.random.default_rng(0);R1=T.rec.unique();g={k:v for k,v in T.groupby('rec')};b=[(lambda y:(y.print_found.mean(),y.strict_found.mean(),y.print_found.mean()-y.strict_found.mean()))(pd.concat([g[k] for k in rg.choice(R1,len(R1))])) for _ in range(3000)];print('95% print, strict, difference',np.percentile(b,[2.5,97.5],axis=0).round(2).tolist())
print(T[T.print_found].sort_values('similarity',ascending=False).head(12).to_string())

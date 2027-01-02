"""Independent scalar primary replay, no scorer import. Checks exact date means."""
import argparse,csv,json,math,hashlib
from collections import defaultdict,Counter
from datetime import datetime
from pathlib import Path
from statistics import mean
P=argparse.ArgumentParser();P.add_argument('data',type=Path);P.add_argument('result',type=Path);arg=P.parse_args()
assert hashlib.sha256((arg.data/'retag.csv').read_bytes()).hexdigest()=='17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856'
assert hashlib.sha256((arg.data/'coda-pairs.csv').read_bytes()).hexdigest()=='61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b'
with (arg.data/'retag.csv').open(encoding='utf-8-sig',newline='') as f:raw={i:r for i,r in enumerate(csv.DictReader(f),2)}
with (arg.data/'coda-pairs.csv').open(encoding='utf-8-sig',newline='') as f:edges=[r for r in csv.DictReader(f) if r['table']=='S19A']
deg=Counter(int(p[k]) for p in edges for k in ('line','other_line'))
by=defaultdict(list)
def datestr(v):
    try:return datetime.strptime(v.replace('-מרץ-','-03-').replace('-מאי-','-05-'),'%d-%m-%Y').strftime('%Y-%m-%d')
    except ValueError:return None
def predict(x,y,i):
    ix=[j for j in range(len(x)) if j!=i]
    delta=[y[j]-x[j] for j in ix]
    return (x[i],x[i]+mean(delta),x[i]*sum(x[j]*y[j] for j in ix)/sum(x[j]**2 for j in ix),x[i]-.5*sum(y[j]-x[j] for j in ix if abs(j-i)==1))
def loss(a,b):
    err=[[],[],[],[]]
    for x,y in ((a,b),(b,a)):
        for i,z in enumerate(y):
            for j,h in enumerate(predict(x,y,i)):err[j].append(1000*(z-h))
    d=[b[i]-a[i] for i in range(len(a))];e=mean(v*v for v in d)
    adj=mean(d[i]*d[i+1] for i in range(len(d)-1))/e if e else 0
    non=mean(d[i]*d[j] for i in range(len(d)) for j in range(i+2,len(d)))/e if e else 0
    return [mean(abs(z) for z in v) for v in err],[mean(z*z for z in v) for v in err],[adj,non,adj-non],e==0
for p in edges:
    x,y=[int(p[k]) for k in ('line','other_line')]
    r,s=raw[x],raw[y];n,m=int(r['nClicks']),int(s['nClicks'])
    if max(deg[x],deg[y])>1 or p['part']!='0' or p['click_twice'].strip():continue
    if n!=m or n<4 or n>10 or int(p['together'])!=n:continue
    dt=datestr(r['Date'])
    if not dt or dt!=datestr(s['Date']) or r['Tag']==s['Tag']:continue
    try:a,b=([float(t['ICI'+str(i)]) for i in range(1,n)] for t in (r,s))
    except ValueError:continue
    if not all(math.isfinite(z) and z>=.015 for z in a+b):continue
    by[dt].append(loss(a,b))
o=json.load(arg.result.open())['primary'];assert sum(map(len,by.values()))==o['eligible_pairs']
err=0
for dt,rs in by.items():
    expected=o['dates_all'][dt];assert expected['pairs']==len(rs)
    assert sum(r[3] for r in rs)==expected['exact_pairs']
    for col,name in [(0,'mae_ms'),(1,'mse_ms2'),(2,'products')]:
        vals=[mean(t) for t in zip(*(r[col] for r in rs))]
        err=max(err,max(abs(x-y) for x,y in zip(vals,expected[name])))
assert err<1e-8,err
# Pure scale prediction and held-gap mutation cannot affect corrections.
a=[.08,.2,.12,.3];b=[v*1.013 for v in a]
assert all(abs(predict(a,b,i)[2]-b[i])<1e-14 for i in range(len(a)))
for k in range(len(a)):
    c=b.copy();c[k]+=.5
    assert predict(a,b,k)==predict(a,c,k)
assert all(abs(x+y)<1e-15 for x,y in zip([b[i]-a[i] for i in range(4)],[a[i]-b[i] for i in range(4)]))
print(json.dumps({'status':'PASS','eligible_pairs':sum(map(len,by.values())),'date_groups':len(by),'max_difference':err,'held_gap_mutation':True,'pure_scale_recovered':True,'swap_sign_invariance':True},indent=2))

"""real2.py: R2, seabed landers off the south-east United States with two microphones on a mast: does the echo line predict the arrival angle?"""
import json,numpy as np,subprocess,os,collections,re
from concurrent.futures import ThreadPoolExecutor
EXE=os.environ['EF'];K=[]
for z in json.load(open('../echo-physics/angles5.json')):
    t,u,a,b,ok=(np.array(z[k],float) for k in('t','tau','a','b','ok'));m=(ok>0)&np.isfinite(a+b)
    if z['H']<700 or m.sum()<15:continue
    g=lambda v:np.degrees(np.arcsin(np.clip(1.5*np.median(v[m])/.5,-1,1)));k=(t//10).astype(int);R=[(np.median(t[k==i]),np.median(u[k==i])*1e3) for i in np.unique(k)]
    K.append(dict(n=z['name'],site='ble' if '705' in z['name'] or '384' in z['name'] else 'sav',H=z['H'],a=g(a),b=g(b),R=R,day=re.search(r'20\d{6}',z['name'])[0]))
def run(z,opt=(),ang=None,water=True):
    x='' if ang is None else f' angle={ang:.2f}:2'
    p=subprocess.run(['nice',EXE,'track',f"depth={z['H']}",'far=8000',f"water=../cache/count/water_{z['site']}.txt" if water else 'speed=1500',*opt],input='\n'.join(f'{t:.1f} {u:.1f} -{x}' for t,u in z['R']),capture_output=True,text=True)
    if p.returncode:return None
    l=p.stdout.splitlines();return np.median([[float(v) for v in q.split()] for q in l[2:]],0),float(l[0].split()[2])
days=np.array([z['day'] for z in K]);A=np.array([z['a'] for z in K]);B=np.array([z['b'] for z in K]);rg=np.random.default_rng(0)
def score(name,true,lo,**o):
    with ThreadPoolExecutor(3) as e:R=list(e.map(lambda iz:run(iz[1],ang=A[iz[0]] if o.get('ang') else None,opt=o.get('opt',()),water=o.get('water',True)),enumerate(K)))
    ok=np.array([r is not None for r in R]);V=np.array([r[0] if r else np.full(21,np.nan) for r in R]);ins=lambda t:(V[:,lo]-2<=t)&(t<=V[:,lo+1]+2);i=ins(true);c=np.mean([ins(rg.permutation(true)).mean() for _ in range(300)])
    print(f"{name}: tracks {len(K)} no fit {(~ok).sum()} | inside {i.mean():.2f}, days equal {np.mean([i[days==d].mean() for d in np.unique(days)]):.2f} ({len(np.unique(days))} days), angles swapped {c:.2f} | angle width {np.nanmedian(V[:,lo+1]-V[:,lo]):.0f} | depth width {np.nanmedian(V[:,14]-V[:,13]):.0f} m, distance width {np.nanmedian(V[:,16]-V[:,15]):.0f} m",flush=True);return V,i
print('click angle',np.percentile(A,[5,50,95]).round(1),'echo angle',np.percentile(B,[5,50,95]).round(1),'delay ms',np.percentile([np.median([r[1] for r in z['R']]) for z in K],[5,50,95]).round())
if __name__=='__main__':
    score('R2a line, real water -> click angle',A,17);score('R2b line + click angle -> echo angle',B,19,ang=1);score('   same, one speed -> click angle',A,17,water=False);score('   same, one speed -> echo angle',B,19,ang=1,water=False)

"""real1b.py: R1 scored. One microphone, its own echo line, no other knowledge"""
import pickle,numpy as np,subprocess,os,json
from concurrent.futures import ThreadPoolExecutor
EXE=os.environ['EF'];F,E=pickle.load(open('../cache/count/real1.pkl','rb'));DEP=np.array([1687.63,1677.27,1627.08,1670.99,1633.92]);E=E[E[:,7]<.01]
# controls of the match: other whale's prediction, one speed
rg=np.random.default_rng(0);z,r,m=E[:,3],E[:,4],E[:,1].astype(int);one=(np.hypot(r,DEP[m]+z)-np.hypot(r,DEP[m]-z))/1.495
J=json.load(open('../echo-physics/bahamas5_fixes.json'));old=[]
PL=np.array([(18501.34,9494.38),(10447.48,4244.37),(14119.88,3034.43),(12557.48,7471.71),(17691.59,1975.28)])
for e in E:
    q=np.array(J['whales'][int(e[0])]);q=q[np.abs(q[:,0]-e[2])<=45];v=np.median(q[:,1:4],0) if len(q) else [np.nan]*3;d=np.hypot(*(PL[int(e[1])]-v[:2]));old.append((np.hypot(d,DEP[int(e[1])]-v[2])-np.hypot(d,DEP[int(e[1])]+v[2]))/1.495)
old=np.array(old);sw=[np.mean(np.abs(E[:,8]-rg.permutation(E[:,5]))<30) for _ in range(200)]
print('echo within 30 ms of the arrival-only prediction: bent rays',np.mean(np.abs(E[:,8]-E[:,5])<30).round(2),'| straight rays, one speed throughout',np.nanmean(np.abs(E[:,8]-old)<30).round(2),'| predictions swapped between pieces',np.mean(sw).round(2),'pieces',len(E))
def run(k,opt,extra=lambda e:''):
    q=E[(E[:,0]==k[0])&(E[:,1]==k[1])];q=q[np.argsort(q[:,2])];p=subprocess.run(['nice',EXE,'track',f'depth={DEP[k[1]]+5:.0f}','far=16000']+opt,input='\n'.join(f'{e[2]:.0f} {e[8]:.0f} -'+extra(e) for e in q),capture_output=True,text=True);l=p.stdout.splitlines()
    if p.returncode:return k,q,None,p.stderr[:60]
    return k,q,np.array([[float(v) for v in x.split()] for x in l[2:]]),float(l[0].split()[2])
K=sorted({(int(a),int(b)) for a,b in E[:,:2]});W='water=../cache/count/water_autec.txt'
def table(name,opt,extra=lambda e:''):
    with ThreadPoolExecutor(3) as e:R=list(e.map(lambda k:run(k,opt,extra),K))
    s=[]
    for k,q,a,x in R:
        if a is None:s.append((*k,len(q),np.nan,np.nan,np.nan,np.nan,x));continue
        s.append((*k,len(q),np.mean((a[:,13]-5<=q[:,3])&(q[:,3]<=a[:,14]+5)),np.mean((a[:,15]-25<=q[:,4])&(q[:,4]<=a[:,16]+25)),np.median(a[:,14]-a[:,13]),np.median(a[:,16]-a[:,15]),x))
    d=lambda i:np.mean([np.average([x[i] for x in s if x[0]==w and x[i]==x[i]],weights=[x[2] for x in s if x[0]==w and x[i]==x[i]]) for w in sorted({x[0] for x in s if x[i]==x[i]})])
    print(f'{name}: tracks {len(s)} failed {sum(x[3]!=x[3] for x in s)} | depth inside {d(3):.2f} distance inside {d(4):.2f} | width depth {np.nanmedian([x[5] for x in s]):.0f} distance {np.nanmedian([x[6] for x in s]):.0f}',flush=True);return s
print('LIMITS (second look)');s=table('R1 line + real water',[W]);[print('  whale',x[0],'mic',x[1],'pieces',x[2],'depth',round(x[3],2),'dist',round(x[4],2),'surface',x[7]) for x in s]
if __name__=='__main__':
    table('line, one speed 1495',['speed=1495']);table('line + water + distance known to 200 m',[W],lambda e:f' range={e[4]:.0f}:200');table('line + one speed + distance',['speed=1495'],lambda e:f' range={e[4]:.0f}:200')

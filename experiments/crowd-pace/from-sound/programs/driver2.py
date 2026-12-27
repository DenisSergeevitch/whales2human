"""driver2.py RECORDER : the repair, after driver.py is done: hosts with exactly one whale (hosts1.py), groups of the plan (jobs2.py), only the mixes not yet measured. From driver.py: the planned run for one recorder without ever holding more than about 1.5 GB of sound. My own code; the author's finder runs in the sandbox (untrusted.sh, no network).
1 listen: fetch 20 files, click tables, note SHA-256, delete. 2 calibrate, unmixed whales, jobs. 3 hosts in order of noise, six at a time, with the lone whales within 3 dB: fetch what is missing, mix, delete what is no longer needed."""
import base64,concurrent.futures as cf,csv,hashlib,os,pickle,shutil,subprocess,sys,time,urllib.request
r=sys.argv[1]; H=os.path.dirname(os.path.abspath(__file__)); os.chdir(H); D=os.path.abspath(f'../../data/crowd/t{r}'); os.makedirs(D,exist_ok=True); SB=os.path.abspath('../../../tools/untrusted.sh'); B='https://storage.googleapis.com/noaa-passive-bioacoustic/'; W=3
S=list(csv.DictReader(open(f'sample-{r}-all.csv')))+list(csv.DictReader(open(f'sample-{r}-one.csv'))); L={x['name']:x for x in csv.DictReader(open(f'ble{r}.csv'))}; F={s['recording']:s['file'] for s in S}
sha={x[0]:x for x in csv.reader(open(f'sha-{r}-one.csv'))} if os.path.exists(f'sha-{r}-one.csv') else {}; t0=time.time(); got=[0.0]; peak=[0.0]
def say(*a): print(time.strftime('%H:%M:%S',time.gmtime()),*a,flush=True)
def fetch(n):
    p=f'{D}/{n}.flac'; f=F[n]; w=L[f]
    if os.path.exists(p): return
    for k in range(60):
        while shutil.disk_usage(D).free<45e9: time.sleep(5)
        try:
            b=urllib.request.urlopen(B+f,timeout=120).read()
            if len(b)==int(w['size']) and base64.b64encode(hashlib.md5(b).digest()).decode()==w['md5']: break
        except OSError: pass
        time.sleep(min(2**k,20))
    else: raise SystemExit('cannot fetch '+f)
    h=hashlib.sha256(b).hexdigest(); assert f not in sha or sha[f][2]==h,f; sha[f]=[f,str(len(b)),h]; open(p+'.part','wb').write(b); os.rename(p+'.part',p); got[0]+=len(b)/1e9
def hold(names):
    for q in os.listdir(D):
        if q[:-5] not in names: assert q.endswith('.flac') or q.endswith('.part'); os.remove(f'{D}/{q}')
    with cf.ThreadPoolExecutor(16) as ex: list(ex.map(fetch,names))
    csv.writer(open(f'sha-{r}-one.csv','w'),lineterminator='\n').writerows(sorted(sha.values())); peak[0]=max(peak[0],sum(os.path.getsize(f'{D}/{q}') for q in os.listdir(D))/1e9)
def box(*jobs):
    ps=[subprocess.Popen([SB,H+'/box','python','-P',*map(str,j)]) for j in jobs]
    if any([p.wait() for p in ps]): raise SystemExit('a sandboxed program failed')
os.makedirs(f'box/c{r}one',exist_ok=True); one=[s['recording'] for s in S if s['group']=='one']; b=[n for n in one if not os.path.exists(f'box/c{r}/{n}.npz') and not os.path.exists(f'box/c{r}one/{n}.npz')]; say(r,len(b),'recordings to listen to')
if b:
    hold(b); open(f'{D}/DONE','w').close(); box(*[(H+'/watch_clicks.py',D,f'c{r}one',0,k,W) for k in range(W)]); os.remove(f'{D}/DONE')
box((H+'/unmixed.py',f'c{r}one',f'{r}-one.pkl',f'{r}.pkl')); sys.path.insert(0,H); import chain  # noqa: the pickles hold numpy only
u=pickle.load(open(f'box/{r}.pkl','rb')); u['rec'].update(pickle.load(open(f'box/{r}-one.pkl','rb'))['rec']); pickle.dump(u,open(f'box/{r}-all.pkl','wb')); box((H+'/jobs2.py',r)); sys.stdout.flush()
N={n:v['noise'] for n,v in u['rec'].items()}; A=list(csv.DictReader(open(f'box/jobs2-{r}.csv'))); J=[j for j in A if not j['measured_as']]; hosts=sorted({j['host'] for j in J},key=lambda h:(N[h],h)); O=f'new{r}'; os.makedirs(f'box/{O}',exist_ok=True); done=0
for i in range(0,len(hosts),6):
    b=hosts[i:i+6]; js=[j for j in J if j['host'] in b]; done+=len(js); o=f'{O}/{i//6:02d}'
    if all(os.path.exists(f'box/{o}.{k}') for k in range(W)): continue
    hold(sorted(set(b)|{j['lone'] for j in js})); csv.writer(open(f'box/{O}/jobs.csv','w'),lineterminator='\n').writerows([('mix','lone','host','group')]+[(j['mix'],j['lone'],j['host'],j['group']) for j in js])
    box(*[(H+'/mix.py',f'{H}/box/{O}/jobs.csv',D,f'{r}-all.pkl',o,k,W) for k in range(W)]); say(done,'of',len(J),'mixes, GB fetched %.2f, most held %.2f'%(got[0],peak[0]))
a={(m['lone'],m['host']):m for m in pickle.load(open(f'box/mixes-{r}.pkl','rb'))}; new={(m['lone'],m['host']):m for i in range(0,len(hosts),6) for k in range(W) for m in pickle.load(open(f'box/{O}/{i//6:02d}.{k}','rb'))}; assert not set(a)&set(new); a.update(new); out=[]
for j in A: m=dict(a[j['lone'],j['host']]); m.update(mix=j['mix'],group=j['group']); out.append(m)
pickle.dump(out,open(f'box/mixes2-{r}.pkl','wb')); hold([]); say(r,'done,',len(out),'mixes,',len(new),'new; measured before and not used',len(a)-len(out),'; GB fetched %.2f, most held %.2f, minutes %.0f'%(got[0],peak[0],(time.time()-t0)/60))

"""Own look at whole 11-minute recordings: 14-19 September 2016 (no whale by the author's 22 s finder), NA days as control, 8-12 September as positive. Downloads about 1.1 GB of sound, keeps none.
python3 -I review_listen.py finder.py names.json HEARD.csv 6 ESRF_stn5_SpermWhale_Presence.csv go"""
import sys, json, re, csv, importlib.util, datetime as dt
from concurrent.futures import ThreadPoolExecutor
import numpy as np
spec=importlib.util.spec_from_file_location('finder',sys.argv[1]); F=importlib.util.module_from_spec(spec); spec.loader.exec_module(F)
N={}
for n,s in json.load(open(sys.argv[2])):
    m=re.search(r'\.1\.(\d{8})T(\d{6})Z\.flac$',n)
    if m: N[m[1]+'T'+m[2]]=(n,s)
heard={r['start'].replace('-','').replace(':',''):int(r['whale']) for r in csv.DictReader(open(sys.argv[3]))}
rng=np.random.default_rng(5); step=int(sys.argv[4])
S=[]
for d in range(14,20):
    k=sorted(x for x in N if x.startswith(f'201609{d}')); S+= [('quiet',x) for x in k[int(rng.integers(0,step))::step]]
L=[r for r in csv.reader(open(sys.argv[5]))][1:]
na=[dt.datetime.strptime('20'+r[0],'%Y,%b,%d').strftime('%Y%m%d') for r in L if r[1]=='NA' and r[0]!='NA']
na=[d for d in na if d[:6] in('201511','201601','201602','201603','201612','201701','201702')]
for d in rng.choice(sorted(na),24,replace=False): k=sorted(x for x in N if x.startswith(d)); S.append(('NA day',k[int(rng.integers(len(k)))]))
for d in range(8,13): k=sorted(x for x in N if x.startswith(f'201609{d:02d}')); S+=[('before',x) for x in rng.choice(k,3,replace=False)]
print(len(S),'recordings,',round(sum(N[x][1] for _,x in S)/1e6),'MB',flush=True)
if len(sys.argv)>6:
    def one(z):
        x=F.sound(N[z[1]][0],None)
        if x is None: return z,None
        t,a,noise,dur=F.clicks(x); w=[F.heard(t,a,b)[0] for b in np.arange(0,dur-22,22)]
        return z,(np.array(w),round(dur),len(t),noise,t,a)
    out={}
    with ThreadPoolExecutor(4) as ex:
        for z,v in ex.map(one,S):
            if v is None: print('not read',z); continue
            print(z[0],z[1],'first 22 s in table',heard.get(z[1]),'windows with a row',int(v[0].sum()),'of',len(v[0]),'clicks',v[2],'noise',round(float(v[3]),1),flush=True); out[z[1]]=np.array([v[4],v[5]])

"""load recordings and check size, MD5 (all) and SHA-256 (where the page's table has it). usage: fetch.py list.csv shard nshard dir"""
import sys,os,hashlib,base64,urllib.request,urllib.parse,time; import pandas as pd
f,sh,ns,d=sys.argv[1:5]; os.makedirs(d,exist_ok=True); t=time.time(); n=0; L=open(f'{d}/../list/fetched-{sh}.csv','a'); D=pd.read_csv(f)
for rec in list(dict.fromkeys(D.recording))[int(sh)::int(ns)]:
    if os.path.exists(f'data/clk/{rec}.npz') or os.path.exists(f'{d}/{rec}.ok'): continue
    good=True
    for x in D[D.recording==rec].itertuples():
        p=f'{d}/{rec}.{x.channel}.flac'
        for k in range(5):
            try: b=urllib.request.urlopen('https://storage.googleapis.com/noaa-passive-bioacoustic/'+urllib.parse.quote(x.file),timeout=120).read(); break
            except Exception as e: err=e; time.sleep(5*(k+1))
        else: print('FAILED',x.file,err,flush=True); good=False; break
        m=base64.b64encode(hashlib.md5(b).digest()).decode(); s=hashlib.sha256(b).hexdigest(); has=isinstance(x.sha256,str)
        if m!=x.md5 or (has and (s!=x.sha256 or len(b)!=x.bytes)): print('CHECKSUM',x.file,flush=True); good=False; break
        open(p,'wb').write(b); L.write(f'{rec},{x.channel},{len(b)},{m},{s},{int(has)}\n'); L.flush()
    if good: open(f'{d}/{rec}.ok','w').close(); n+=1
print(sh,'recordings',n,f'{time.time()-t:.0f}s')

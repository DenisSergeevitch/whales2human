"""fetch recordings by the author's list and check them. usage: fetch.py list.csv shard nshard dir   (list: file,bytes,sha256)"""
import sys,os,hashlib,urllib.request,urllib.parse,time; import pandas as pd
f,sh,ns,d=sys.argv[1:5]; os.makedirs(d,exist_ok=True); t=time.time(); n=0
for x in list(pd.read_csv(f).itertuples())[int(sh)::int(ns)]:
    p=f'{d}/{x.file.split("/")[-1]}'
    if os.path.exists(p): continue
    for k in range(4):
        try: b=urllib.request.urlopen('https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/'+urllib.parse.quote(x.file),timeout=120).read(); break
        except Exception as e: err=e; time.sleep(5*(k+1))
    else: print('FAILED',x.file,err); continue
    if hashlib.sha256(b).hexdigest()!=x.sha256: print('CHECKSUM',x.file); continue
    open(p+'.part','wb').write(b); os.rename(p+'.part',p); n+=1
print(sh,'fetched',n,f'{time.time()-t:.0f}s')

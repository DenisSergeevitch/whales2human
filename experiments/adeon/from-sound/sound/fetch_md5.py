"""fetch recordings of list.csv (name,size,md5) and check them. usage: fetch_md5.py list.csv shard nshard dir"""
import sys,os,hashlib,base64,urllib.request,urllib.parse,time; import pandas as pd
f,sh,ns,d=sys.argv[1:5]; os.makedirs(d,exist_ok=True); t=time.time(); n=0
for x in list(pd.read_csv(f).itertuples())[int(sh)::int(ns)]:
    p=f'{d}/{x.name.split("/")[-1]}'
    if os.path.exists(p): continue
    for k in range(4):
        try: b=urllib.request.urlopen('https://storage.googleapis.com/noaa-passive-bioacoustic/'+urllib.parse.quote(x.name),timeout=120).read(); break
        except Exception as e: err=e; time.sleep(5*(k+1))
    else: print('FAILED',x.name,err); continue
    if base64.b64encode(hashlib.md5(b).digest()).decode()!=x.md5: print('CHECKSUM',x.name); continue
    open(p+'.part','wb').write(b); os.rename(p+'.part',p); n+=1
print(sh,'fetched',n,f'{time.time()-t:.0f}s')

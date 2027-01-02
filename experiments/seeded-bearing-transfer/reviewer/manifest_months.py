"""Equivalent metadata-only full selected manifest verification by disjoint month prefix; avoids serial full-bucket pagination latency."""
import os,csv,gzip,hashlib,json,re,urllib.request,urllib.parse,concurrent.futures,collections,time
from pathlib import Path
P=Path(os.environ['WHALE_TRANSFER_REVIEW_DIR']).resolve(); P.mkdir(parents=True,exist_ok=True); S=Path(os.environ['WHALE_TRANSFER_WORK']).resolve()/'source'
config={r['recorder']:r for r in csv.DictReader(open(S/'inputs.csv'))}; recs=['BLE2019-705','CHB2019-706']; groups=collections.defaultdict(set)
for r,k in [l.split() for l in gzip.open(S/'inputs-recordings.txt.gz','rt')]:
 if r in recs: groups[(r,k[:14])].add(k) # AMAR705.202002, exact month

def query(item):
 (r,month),wanted=item; p=config[r]['folder']+month; out=[]; tok=None; n=0
 while True:
  q=dict(prefix=p,maxResults='1000',fields='nextPageToken,items(name,md5Hash,size,generation,crc32c)')
  if tok:q['pageToken']=tok
  u='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'+urllib.parse.urlencode(q)
  for attempt in range(2):
   try:
    with urllib.request.urlopen(u,timeout=45) as f:d=json.load(f)
    break
   except OSError:
    if attempt: raise
  n+=1
  for i in d.get('items',[]):
   key=Path(i['name']).name.rsplit('.',1)[0]
   if key in wanted:out.append(i|{'key':key})
  tok=d.get('nextPageToken')
  if not tok:break
 assert {i['key'] for i in out}==wanted, (r,month,len(out),len(wanted))
 print(r,month,len(out),n,flush=True);return r,out

all=collections.defaultdict(list)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
 for r,v in ex.map(query,sorted(groups.items())):all[r].extend(v)
for r,v in all.items():
 v.sort(key=lambda i:(i['name'],i['md5Hash'],int(i['size'])))
 digest=hashlib.sha256('\n'.join(f"{i['name']} {i['md5Hash']} {i['size']}" for i in v).encode()).hexdigest()
 assert digest==config[r]['sha256_of_name_md5_size'] and len(v)==int(config[r]['files']) and sum(int(i['size']) for i in v)==int(config[r]['bytes'])
 (P/(r+'.metadata.json')).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n')
 print('verified',r,len(v),digest,flush=True)

import json,csv,gzip,hashlib,urllib.request,urllib.parse,collections,re
from pathlib import Path
D=Path(__file__).parent;src=D/'source'; P=D/'pins';
records=collections.defaultdict(list)
for line in gzip.open(src/'inputs-recordings.txt.gz','rt'):
 r,f=line.split();records[r].append(f)
rows={r['recorder']:r for r in csv.DictReader(open(src/'inputs.csv'))}
selection=[]
for rec in ('BLE2019-705','CHB2019-706'):
 row=rows[rec];page='';listing=collections.defaultdict(list)
 while page is not None:
  q=dict(prefix=row['folder'],fields='nextPageToken,items(name,md5Hash,size,generation,crc32c)',maxResults=1000,**({'pageToken':page}if page else{}))
  url='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'+urllib.parse.urlencode(q)
  raw=json.load(urllib.request.urlopen(url,timeout=120))
  for x in raw.get('items',[]):
   f=re.match(r'(AMAR\d+)\..*?(\d{8}T\d{6}Z)',x['name'].split('/')[-1]);
   if f:listing['.'.join(f.groups())].append(x)
  page=raw.get('nextPageToken')
 allrows=sorted((x for f in records[rec] for x in listing[f]),key=lambda x:x['name'])
 digest=hashlib.sha256('\n'.join(f"{x['name']} {x['md5Hash']} {x['size']}" for x in allrows).encode()).hexdigest()
 assert len(allrows)==int(row['files']) and sum(int(x['size']) for x in allrows)==int(row['bytes']) and digest==row['sha256_of_name_md5_size'],(rec,digest)
 (P/(rec+'-manifest.json')).write_text(json.dumps(allrows,indent=2,sort_keys=True)+'\n')
 dates=sorted({x.split('.')[1][:8] for x in records[rec]});
 for i in [len(dates)//4,len(dates)//2,3*len(dates)//4]:
  f=min(f for f in records[rec] if f.split('.')[1][:8]==dates[i]);l=listing[f];assert len(l)==1 and l[0]['name'].endswith('.flac')
  selection.append({'rec':rec,'unit':f,'date':dates[i],'date_rank':i,'date_count':len(dates),**l[0]})
 print(rec,len(allrows),digest,flush=True)
(P/'selected.json').write_text(json.dumps(selection,indent=2,sort_keys=True)+'\n')

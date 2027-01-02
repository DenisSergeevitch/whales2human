"""Entry: python replay.py NEW_PRIVATE_SCRATCH [--prepare-only]; never put scratch beneath a checkout. Network is only used for credited, pinned data and reviewed upstream code. No raw file is bundled."""
import argparse,pathlib,subprocess,sys,os,shutil,csv,json,hashlib,urllib.request,urllib.parse,concurrent.futures,gzip,collections,re
E=pathlib.Path(__file__).resolve().parent
P=argparse.ArgumentParser(description=__doc__);P.add_argument('scratch',type=pathlib.Path);P.add_argument('--prepare-only',action='store_true');P.add_argument('--jobs',type=int,default=2);args=P.parse_args();D=args.scratch.resolve()
repo=next((x for x in E.parents if (x/'.git').exists()),E); assert not D.exists() and D!=repo and repo not in D.parents and 1<=args.jobs<=4, 'use NEW private scratch outside checkout and 1..4 jobs'
for p in ('raw','source','pins','obs','truth','state','agg'): (D/p).mkdir(parents=True,exist_ok=True)
U='https://raw.githubusercontent.com/DenisSergeevitch/whales2human/'; BASE='9929470a7f0d18a3eb11a462065125112b5bfb1c';H='397bea1269df0d10a012982872ae87bdf084018d'; files={'lander.py':'experiments/adeon/lander.py',**{k:'experiments/whale-minutes/'+k for k in ('listen.py','recorders.csv','moved.csv')},**{k:'experiments/start-stop/'+k for k in ('inputs.csv','inputs.py','inputs-recordings.txt.gz')}}
def fetch(url,sha,target):
 with urllib.request.urlopen(url,timeout=120) as r:b=r.read()
 assert hashlib.sha256(b).hexdigest()==sha,(target,'hash differs');target.write_bytes(b)
for row in (E/'source.sha256').read_text().splitlines():
 sha,p=row.split();fetch(U+BASE+'/'+files[pathlib.Path(p).name],sha,D/p)
fetch(U+H+'/experiments/seeded-bearing-transfer/transfer.py','62ef7c1214f880d6bf67bec0434b23f79a9b57685c32adc0c287575577f886ee',D/'transfer.py')
for name in ('acquire.py','assign.py','measure.py','test_assignment.py'): shutil.copyfile(E/name,D/name)
# Repin metadata-only exact filename/time, deployment digest, size, generation and MD5. No broad audio crawl.
records=collections.defaultdict(list)
for line in gzip.open(D/'source/inputs-recordings.txt.gz','rt'):
 r,f=line.split();records[r].append(f)
rows={r['recorder']:r for r in csv.DictReader(open(D/'source/inputs.csv'))}; selected=json.loads((E/'selected.json').read_text()); rebuilt=[]
for rec in sorted({m['rec'] for m in selected}):
 row=rows[rec];page='';catalog=collections.defaultdict(list)
 while page is not None:
  q=dict(prefix=row['folder'],fields='nextPageToken,items(name,md5Hash,size,generation,crc32c)',maxResults=1000,**({'pageToken':page}if page else{}));u='https://storage.googleapis.com/storage/v1/b/noaa-passive-bioacoustic/o?'+urllib.parse.urlencode(q)
  raw=json.load(urllib.request.urlopen(u,timeout=120));
  for x in raw.get('items',[]):
   f=re.match(r'(AMAR\d+)\..*?(\d{8}T\d{6}Z)',x['name'].split('/')[-1]);
   if f:catalog['.'.join(f.groups())].append(x)
  page=raw.get('nextPageToken')
 allrows=sorted((x for f in records[rec] for x in catalog[f]),key=lambda x:x['name']);digest=hashlib.sha256('\n'.join(f"{a['name']} {a['md5Hash']} {a['size']}" for a in allrows).encode()).hexdigest();assert digest==row['sha256_of_name_md5_size'] and len(allrows)==int(row['files']) and sum(int(x['size']) for x in allrows)==int(row['bytes']); dates=sorted({x.split('.')[1][:8] for x in records[rec]});
 for n in (len(dates)//5,4*len(dates)//5):
  ident=min(f for f in records[rec] if f.split('.')[1][:8]==dates[n]);matches=catalog[ident];assert len(matches)==1; x=matches[0]; a=dict(rec=rec,unit=ident.removesuffix('Z'),date=dates[n],date_rank=n,date_count=len(dates),deployment_manifest_sha256=digest,**x);rebuilt.append(a)
assert rebuilt==selected,'held source has changed: stop, do not replace';shutil.copyfile(E/'selected.json',D/'pins/selected.json')
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1',NUMEXPR_NUM_THREADS='1');run=lambda *args:subprocess.run([sys.executable,*args],cwd=D,env=env,check=True)
run('test_assignment.py')
if args.prepare_only:print('Source manifests, code pins and synthetic unit checks passed. No audio read.');sys.exit(0)
with concurrent.futures.ThreadPoolExecutor(max_workers=args.jobs) as pool:list(pool.map(lambda i:run('acquire.py',str(i)),range(4)))
run('measure.py');actual=json.loads((D/'agg/results.json').read_text());expected=json.loads((E/'aggregate.json').read_text());assert actual==expected,'Exact aggregate differs; inspect only in private scratch';print('All 64 unique scenes regenerated and aggregate matches. Private measurements left in:',D)

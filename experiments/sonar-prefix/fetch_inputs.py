"""Optional downloader for three specified published inputs. Store them outside the checkout; verify before a replace."""
from pathlib import Path
import urllib.request,sys,hashlib,os
root=Path(sys.argv[1]).resolve();root.mkdir(exist_ok=True,parents=True)
zbase='https://zenodo.org/api/records/3981161/files/'
rbase='https://raw.githubusercontent.com/Project-CETI/Database-for-ship-noise/3c0fe9dc49c08c315995ae92e4de9045e07f2b82/'
for line in Path(__file__).with_name('inputs.sha256').read_text().splitlines():
 h,n=line.split();p=root/n
 if p.exists():
  with p.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,f'unexpected preexisting {n}'
  continue
 u=rbase+n if n.endswith('.xlsx')else zbase+n+'/content';tmp=root/(n+'.part')
 with urllib.request.urlopen(u,timeout=75)as req,tmp.open('xb')as f:
  for _ in range(500):
   b=req.read(32768)
   if not b:break
   f.write(b)
 with tmp.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==h,f'source changed or incomplete: {n}'
 os.replace(tmp,p)

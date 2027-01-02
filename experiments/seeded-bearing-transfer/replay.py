"""Recreate frozen source pins and six-host experiment in scratch; never write the repository."""
import sys, shutil, pathlib, hashlib, subprocess, urllib.request, os, concurrent.futures
E=pathlib.Path(__file__).resolve().parent
D=pathlib.Path(sys.argv[1]).resolve(); assert D!=E and E not in D.parents and not D.exists(), 'choose new scratch destination outside the experiment checkout'
D.mkdir(parents=True);(D/'source').mkdir();(D/'pins').mkdir();(D/'raw').mkdir();(D/'output').mkdir()
base='https://raw.githubusercontent.com/DenisSergeevitch/whales2human/9929470a7f0d18a3eb11a462065125112b5bfb1c/'
paths={'lander.py':'experiments/adeon/lander.py',**{k:'experiments/whale-minutes/'+k for k in ('listen.py','recorders.csv','moved.csv')},**{k:'experiments/start-stop/'+k for k in ('inputs.csv','inputs.py','inputs-recordings.txt.gz')}}
for row in (E/'pins/source.sha256').read_text().splitlines():
 sha,p=row.split();name=pathlib.Path(p).name; data=urllib.request.urlopen(base+paths[name],timeout=120).read();assert hashlib.sha256(data).hexdigest()==sha,(name,'SOURCE CHANGED');(D/p).write_bytes(data)
for name in ['pin.py','transfer.py','summarize.py','aggregate.py']:shutil.copyfile(E/name,D/name)
env=dict(os.environ,OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MKL_NUM_THREADS='1')
def run(*args):subprocess.run([sys.executable,*args],cwd=D,env=env,check=True)
run('pin.py');assert (D/'pins/selected.json').read_bytes()==(E/'pins/selected.json').read_bytes(),'selection metadata differs; do not score newer sources'
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(lambda i:run('transfer.py',str(i)),range(6)))
run('summarize.py')
run('aggregate.py')
# Event/alarm tables, per-host measurements and checksum manifest stay in scratch.
import json
actual=json.loads((D/'aggregate.json').read_text());expected=json.loads((E/'results/aggregate.json').read_text())
for key in sorted(expected):
 print(key,'identical' if actual[key]==expected[key] else 'DIFF (inspect only local scratch)')
assert actual==expected,'aggregate or scratch output digest differs; investigate locally'

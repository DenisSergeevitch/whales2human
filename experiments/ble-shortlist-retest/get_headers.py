"""Fetch only FLAC metadata, outside git. Python 3.12 and curl."""
import csv, subprocess, sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
root=Path(sys.argv[1])
folder=root/'headers'
folder.mkdir(exist_ok=True)
files=sorted({(n,r[key]) for r in csv.DictReader((root/'windows.csv').open()) for n,key in [('384','A'),('705','B')]})
def get(arg):
    n,stamp=arg
    name=f'AMAR{n}.{stamp}.flac'
    target=folder/(name+'.head')
    if target.exists() and target.stat().st_size==42:return
    url='https://storage.googleapis.com/noaa-passive-bioacoustic/adeon/audio/ble/'+f'adeon_ble_amar{n}.1-2-3-4.16/audio/'+name
    cmd=['curl','--max-time','30','--retry','3','-fsSL','--range','0-41','--max-filesize','42',url]
    p=subprocess.run(cmd,capture_output=True)
    if p.returncode or len(p.stdout)!=42 or p.stdout[:4]!=b'fLaC':
        print(name,'unavailable',p.returncode,flush=True)
        return
    target.write_bytes(p.stdout)
if __name__=='__main__':
    with ThreadPoolExecutor(6) as pool:list(pool.map(get,files))
    print(len(files),'expected headers',len(list(folder.glob('*.head'))),'present')

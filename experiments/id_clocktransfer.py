"""Frozen transfer to disjoint date codes within S429C."""
from datetime import date,timedelta
from hashlib import sha256
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv
import re
import runpy
import subprocess
import sys
import tempfile
import numpy as np

HERE = Path(__file__).parent.resolve()
flex = runpy.run_path(str(HERE/'id_clockflex.py'))


def calendar(tag):
    year = 2000+int(tag[2:4])
    day = date(year,1,1)+timedelta(days=int(tag[5:8])-1)
    return day if day.year==year else None


def load(root):
    old,api,_ = flex['loss']['load'](root)
    blocked = {calendar(t)+timedelta(days=d)
               for t in old.DAYS+['sw03_253','sw14_119'] for d in (-1,0,1)}
    records = {}
    with (root/'clall.txt').open('rb') as f:
        next(f)
        for line in f:
            _,v,t,_ = line.split()
            tag = t.strip(b'"').decode()
            records.setdefault(tag,[]).append(float(v))
    days = {}
    for tag in sorted(records):
        if not re.fullmatch(r'(pm|sw)[0-9]{2}_[0-9]{3}[a-z]',tag):
            continue
        day = calendar(tag)
        if not day or day in blocked or day in days:
            continue
        stamps = np.unique(records[tag])
        if len(stamps)>=3000:
            days[day] = tag,stamps
    selected = []
    last = date.min
    for day in sorted(days):
        if (day-last).days>1:
            selected.append(days[day])
            last = day
    selected.sort(key=lambda t:sha256(t[0].encode('ascii')).digest())
    pairs = [(x,y,a,b) for (a,x),(b,y) in zip(selected[::2],selected[1::2])]
    return old,api,pairs


def evaluate(i,pair):
    x,y,a,b = pair
    plant = api.plant(old,x,y,363990+i,minimum=3)
    cases = dict(blank=y,original=None,joint=None,two=None,endpoint=None)
    if plant is not None:
        lag,_,cases['original'],starts,copies = plant
        source = x[np.array(starts)[:,None]+np.arange(8)]
        changed = copies + .0005*(source-source[:,:1])
        cases['two'] = np.union1d(y,copies[:2])
        for k,name in [(3,'joint'),(0,'endpoint')]:
            cases[name] = np.union1d(y,np.delete(changed,[k,8+k]))
    rows = []
    for arm,z in cases.items():
        if z is None:
            rows.append((i,a,b,arm,'','',0,0))
            continue
        scan = flex['scan']
        hits = scan(exe,old.windows(x,8),z)
        hits.update((q,p) for p,q in scan(exe,old.windows(z,8),x))
        n,edge = api.peak(hits,x,z)
        wrong = n>=3 and arm not in ('blank','two') and abs(edge-lag)>2
        rows.append((i,a,b,arm,len(hits),n,int(n>=3 and not wrong),int(wrong)))
    return rows


if __name__ == '__main__':
    old,api,pairs = load(Path(sys.argv[1]))
    print(len(pairs),'pairs',flush=True)
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp)/'scan'
        subprocess.run(['c++','-std=c++17','-O3','-DCAP',HERE/'id_clockflex.cpp','-o',exe],check=True)
        with ThreadPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(evaluate,i,pair) for i,pair in enumerate(pairs)]
            data = [r for job in jobs for r in job.result()]
    with (HERE/'id-clocktransfer.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('pair tag_x tag_y condition origins minutes hit wrong'.split())
        out.writerows(data)

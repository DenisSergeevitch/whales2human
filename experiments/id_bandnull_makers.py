"""Static file and timestamp comparison. No source study code imported."""
from collections import defaultdict
import csv
from datetime import datetime
from decimal import Decimal as D
from hashlib import sha256
from pathlib import Path
import subprocess
import sys


def parse(data):
    return list(csv.DictReader(data.decode().splitlines()))


def read(name, digest, index=1):
    raw = (Path(sys.argv[index])/name).read_bytes().rstrip()+b'\n'
    assert sha256(raw).hexdigest()==digest
    return parse(raw)


def archive(rev,name):
    return parse(subprocess.check_output(['git','show',rev+':experiments/id-'+name+'.csv']))


def stamp(name):
    return int((datetime.strptime(name,'%Y%m%dT%H%M%SZ')-datetime(1970,1,1)).total_seconds())


sounds = read('sound.csv','aa13e8c2bb69347f9e09271f6a767b76461f9b705675bd673bc3ce2b50f88e61')
sets = read('sets.csv','1bf53d4d07587fdc5e275683dddae7ee37c5c11bd38c5f2c36ec63f05e73e79c')
master = read('adeon-wideband-ipi-days.csv','75c667f90c3c72f8a68d13a6bec133b0756dcc0d15e2c3202ddf202943671a76',2)
files = {Path(r['file']).name:r for r in sounds}
dates = {(r['recorder'],r['recording'][:8]) for r in sounds}
marks = defaultdict(set)
utc = defaultdict(set)
for r in sets:
    rec,t = r['recorder'],r['recording']
    file = 'AMAR'+rec[-3:]+'.'+t+'.flac'
    assert file in files
    times = set(map(D,r['times'].split()))
    marks[file].update(times)
    utc[rec].update(stamp(t)+x for x in times)

report = []
coverage = {r['day']:r['recorder'] for r in parse(Path(__file__).with_name(
    'id-bandnull-lagrival-coverage.csv').read_bytes())}
for n,rev,name in [(2225,'9fd607ff2','ipilink'),(2227,'1ae506a00','ipiprospect')]:
    dec = [r for r in archive(rev,name+'-decisions') if r['panel']=='nondev']
    roles = [('bef' if n==2225 else 'aft',{r['day'] for r in dec})]
    roles.append(('aft',roles[0][1]) if n==2225 else
                 ('bef',{k for r in dec for k in r['candidates'].split()}))
    for role,keys in roles:
        counts = defaultdict(int)
        for r in master:
            if r['station_day'] not in keys:
                continue
            rec = coverage[r['station_day']]
            obj = Path(r[role+'_obj']).name
            t = obj.split('.')[-2]
            start = stamp(t)
            end = start+D(r[role+'_dur_s'])
            counts['date'] += (rec,t[:8]) in dates
            counts['primary'] += r['primary_recording'] in files
            if r['primary_recording'] in files:
                print(n,role,r['primary_recording'],obj)
            counts['file'] += obj in files
            counts['time'] += any(start<=v<end for v in utc[rec])
        report.append(dict(study=n,role=role,objects=len(keys),**counts))

pairs = {r['first'].split('.')[1]:r for r in archive('9544140db','twoarrays')}
splits = {}
endpoints = defaultdict(set)
for r in archive('9544140db','dualanchor-intervals'):
    if (r['gate'],r['channel'])!=('10','2'):
        continue
    for side,key in [('a','first'),('b','second')]:
        f = pairs[r['stamp']][key]
        endpoints[f].update(D(r[side+i+'_raw'])/16000 for i in '01')
seen = set()
for t,r in pairs.items():
    splits[t] = 'screen' if t[:8] not in seen else 'transfer'
    seen.add(t[:8])
for split in ('screen','transfer'):
    for side,rec in [('first','BLE2018-384'),('second','BLE2019-705')]:
        names = {r[side]:r[side+'_sha256'] for t,r in pairs.items() if splits[t]==split}
        for f,h in names.items():
            if f in files:
                assert files[f]['sha256']==h
                gap = min(abs(x-y) for x in endpoints[f] for y in marks[f])
                print(f,split,len(endpoints[f]),len(marks[f]),'nearest ms',1000*gap)
        report.append(dict(study=2214,role=split+'_'+side,objects=len(names),
            date=sum((rec,f.split('.')[1][:8]) in dates for f in names),primary='',
            file=len(names.keys() & files.keys()),time=sum(
                any(abs(x-y)<=D('.001') for x in endpoints[f] for y in marks[f]) for f in names)))
with Path(__file__).with_name('id-bandnull-makers.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=report[0],lineterminator='\n')
    w.writeheader()
    w.writerows(report)

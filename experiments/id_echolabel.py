"""Audit Pacific echo provenance and coverage. Print aggregate counts only."""
import csv
from collections import defaultdict
from datetime import datetime, timedelta
from decimal import Decimal as D
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import sys

here = Path(__file__).resolve().parent


def read(name, digest):
    path = here/(name+'.csv')
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(path)
    with path.open() as f:
        return list(csv.DictReader(f))


def index(rows):
    by_key = {(r['deployment'],r['file'],D(r['start'])):r for r in rows}
    assert len(by_key)==len(rows)
    return by_key


def delay(r):
    # who-calls-next/place.table uses gulf-fast-start/score.py.
    if r['clutter'] in ('','None') or D(r['clutter'])>-24:
        return None
    if D(r['loud'])>=max(4,D('.8')*D(r['clicks'])):
        return D(r['loud_ms'])
    if D(r['open'])>=D('.5') and r['ms'] not in ('','None') and D(r['rise'])>=5 and D(r['db'])>=D(r['clutter'])+4:
        return D(r['ms'])
    return None


pacific = read('distil-echoes/pacific_calls','358acdbbbbc770c446aaf3022154d958dcfecf1871a34082934a74e55448c2a8')
files = read('distil-echoes/recordings','82e74fec1ba25b5905f733122373ab6d13ea934a9c521c357cd776d7603350ef')
old = index(read('deep-callers/whole','1bcbe55d1454cc1f5c84b1e0051a23259c6234305754e15e704b950b6917aa63'))
calls = index(read('who-calls-next/calls','264fa5e337be54bb1bc4ebf029538adb3d685436a1f326aa075805020932e45f'))
new = index(read('who-calls-next/echoes','ca79f6ba685a4e02e615aabbb85f1833c31e7ea7b3f2b3e5c34b5d8b98d5b68b'))
manifest = read('who-calls-next/recordings','510502e300b8ce95e945e9b624b06260904c63ab99c4ba5886a18e8bb8cee98d')
digests = {Path(r['file']).stem:r['sha256'] for r in files if r['sea']=='Pacific islands'}
shared = {f for f,h in digests.items() if h in {r['sha256'] for r in manifest}}
assert len(set(digests.values()))==len(digests)==122 and old.keys().isdisjoint(new)
tracks = defaultdict(list)
ticks,days,est = {},{},{}
for i,r in enumerate(pacific,2):
    stamp = '20'+r['file'][-15:-2]
    start = D(r['start'])
    key = r['deployment'],stamp,start
    assert key in calls and key in old and key not in new and r['file'] in digests
    gaps = list(map(D,r['gaps'].split()))
    for table in (old,calls):
        assert gaps==list(map(D,table[key]['gaps'].split()))
    ts = [start*1000]
    for g in gaps:
        ts.append(ts[-1]+g)
    tracks[r['deployment'],r['file']].append(i)
    ticks[i] = ts
    days[i] = (datetime.strptime(stamp,'%Y%m%d_%H%M%S')+timedelta(microseconds=int(start*1000000))).date()
    est[i] = delay(old[key])

pairs = []
for (dep,file),group in tracks.items():
    ordered = sorted(group,key=lambda i:(ticks[i][0],i))
    for a,b in combinations(ordered,2):
        if ticks[b][0]-ticks[a][0]>=500:
            continue
        diff = [ticks[b][j]-ticks[a][j] for j in range(3)]
        lag = sorted(diff)[1]
        passed = max(abs(v-lag) for v in diff)<=D('.75')
        donors = [i for i in group if est[i] is not None and 3000<=ticks[a][0]-ticks[i][-1]<=10000]
        prior = max(donors,key=lambda i:(ticks[i][-1],-i),default=None)
        pairs.append((dep,file,a,b,passed,prior,lag))


def summarize(scope,rows):
    ids = {i for d,f,a,b,*_ in rows for i in (a,b)}
    endpoints = [int(est[a] is not None)+int(est[b] is not None) for d,f,a,b,*_ in rows]
    donors = [(f,a,p) for d,f,a,b,s,p,m in rows if p is not None]
    return dict(scope=scope,pairs=len(rows),files=len({r[1] for r in rows}),
                days=len({days[r[2]] for r in rows}),calls=len(ids),
                files_in_3086=len({r[1] for r in rows}&shared),
                calls_with_delay=sum(est[i] is not None for i in ids),
                either=sum(n>0 for n in endpoints),both=endpoints.count(2),
                three_later_each=sum(min(len(ticks[a]),len(ticks[b]))>=7 for d,f,a,b,*_ in rows),
                prior=len(donors),donors=len({p for f,a,p in donors}),
                prior_files=len({f for f,a,p in donors}),prior_days=len({days[a] for f,a,p in donors}),
                prior_within_2ms=sum(abs(est[p]-m)<=2 for d,f,a,b,s,p,m in rows if p is not None)
                if scope=='passed' else '')


rows = [summarize('near',pairs),summarize('passed',[r for r in pairs if r[4]])]
assert [r['pairs'] for r in rows]==[38,16]
print('catalogue calls, files, shared files, calls with delay:',len(pacific),len(tracks),len(shared),
      sum(v is not None for v in est.values()),file=sys.stderr)
writer = csv.DictWriter(sys.stdout,fieldnames=rows[0],lineterminator='\n')
writer.writeheader()
writer.writerows(rows)

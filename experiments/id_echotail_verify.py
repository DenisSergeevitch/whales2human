"""Recount all start-selected pairs in integer 0.1 ms ticks, without raw exports."""
from collections import Counter, defaultdict
from datetime import datetime, timedelta
from decimal import Decimal
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import csv
import sys

folder = Path(__file__).with_name('distil-echoes')


def read(name, digest):
    path = folder/name
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open() as f:
        return list(csv.DictReader(f))


def ticks(s, scale):
    x = Decimal(s)*scale
    assert x==int(x)
    return int(x)


def date(name, start):
    stamp = datetime.strptime('20'+name[-15:-2],'%Y%m%d_%H%M%S')
    return (stamp+timedelta(microseconds=start*100)).date().isoformat()


calls = read('pacific_calls.csv','358acdbbbbc770c446aaf3022154d958dcfecf1871a34082934a74e55448c2a8')
files = read('recordings.csv','82e74fec1ba25b5905f733122373ab6d13ea934a9c521c357cd776d7603350ef')
pacific = [r for r in files if r['sea']=='Pacific islands']
groups = defaultdict(list)
for i,r in enumerate(calls,2):
    groups[r['deployment'],r['file']].append((ticks(r['start'],10000),i))
assert {name for d,name in groups}=={Path(r['file']).stem for r in pacific}
assert len(groups)==len(pacific)==len({r['sha256'] for r in pacific})==122
selected = {}
for (deployment,name),group in groups.items():
    for (a,i),(b,j) in combinations(sorted(group),2):
        band = 'near' if b-a<5000 else 'control' if 10000<=b-a<30000 else None
        if band:
            selected[i,j] = deployment,name,date(name,a),band

times = {}
marks = Counter()
for i,r in enumerate(calls,2):
    t = [ticks(r['start'],10000)]
    for gap in r['gaps'].split():
        t.append(t[-1]+ticks(gap,10))
    assert 5<=len(t)<=9 and all(b>a for a,b in zip(t,t[1:]))
    times[i] = t
    marks.update((r['file'],x) for x in t)
print('Rows, distinct starts, days, repeated mark ticks:',len(calls),
      sum(len({v for v,i in g}) for g in groups.values()),
      len({date(r['file'],times[i][0]) for i,r in enumerate(calls,2)}),
      sum(n-1 for n in marks.values()))

expected = {}
counts = defaultdict(Counter)
used = defaultdict(Counter)
for (i,j),key in selected.items():
    a,b = times[i],times[j]
    lags = [b[k]-a[k] for k in range(3)]
    m = sorted(lags)[1]
    passed = int(all(2*abs(v-m)<=15 for v in lags))
    fourth = int(2*abs(b[3]-a[3]-m)<=15)
    future = int(min(a[3],b[3])>max(a[2],b[2]))
    expected[i,j] = (*key,m,passed,fourth,future)
    band = key[-1]
    used[band].update((i,j))
    counts[band].update(pairs=1,prefix=passed,joint=passed*fourth,
                        future=future,future_prefix=future*passed,future_joint=future*passed*fourth,
                        shared_ticks=int(bool(set(a)&set(b))))
    shared = sum(abs(v-w)<=10 for v in a for w in b)
    if shared:
        print('Post hoc shared marks within 1 ms, prefix, fourth:',shared,passed,fourth)
print('All reconstructed marks, calls in both bands:',sum(marks.values()),len(set(used['near']) & set(used['control'])))
for band in counts:
    print(band,counts[band],'distinct calls',len(used[band]))
if len(sys.argv)>1:
    with Path(sys.argv[1]).open() as f:
        for r in csv.DictReader(f):
            observed = (r['deployment'],r['file'],r['date'],r['band'],ticks(r['lag_ms'],10),
                        int(r['prefix']),int(r['fourth']),int(r['future']))
            assert expected.pop((int(r['a']),int(r['b'])))==observed
    assert not expected
    print('All pair decisions verified.')

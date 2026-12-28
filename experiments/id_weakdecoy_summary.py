"""Count decoys by query, file, recording date and reused event."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
from statistics import mean

HERE = Path(__file__).resolve().parent
with (HERE/'id-weakdecoy-scores.csv').open() as f:
    rows = list(csv.DictReader(f))


def report(label,data):
    groups = {'all':data}
    for kind in ('pooled','peak','blank'):
        groups[kind] = [r for r in data if r['kind']==kind]
    for col in ('strict','linked','overlap','original'):
        groups[col] = [r for r in data if r[col]=='1']
    for group,part in groups.items():
        queries, files, days = defaultdict(list), defaultdict(list), defaultdict(list)
        counts = {k:Counter() for k in ('pooled','dense')}
        for r in part:
            queries[r['file'],r['query']].append(int(r['passed']))
            if int(r['passed']):
                for k,c in counts.items():
                    c.update((r['file'],t) for t in r[k].split())
        for (file,_),values in queries.items():
            files[file].append(mean(values))
        for file,values in files.items():
            days[file[8:16]].append(mean(values))
        print(label,group,sum(map(sum,queries.values())),len(part),sum(map(any,queries.values())),len(queries),
              len(files),len(days),round(mean(map(mean,days.values())),6) if days else '-',
              *('/'.join(map(str,(sum(c.values()),len(c),sum(n>1 for n in c.values())))) for c in counts.values()))


print('sample stratum passes trials queries_with_pass queries files days balanced pooled_refs/unique/reused dense_refs/unique/reused')
for panel in ('transfer','interior'):
    data = [r for r in rows if r['panel']==panel]
    report(panel,data)
    days = {r['day'] for r in data}
    if panel=='interior':
        days.add('20191106')
    for day in sorted(days):
        report(day,[r for r in data if r['day']==day])
    for file in sorted({r['file'] for r in data}):
        report(file,[r for r in data if r['file']==file])
    for shift in sorted({r['shift'] for r in data},key=int):
        report(panel+'_'+shift,[r for r in data if r['shift']==shift])

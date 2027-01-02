"""Summarize calls and per-file conditional discrimination."""
import csv
from pathlib import Path
from statistics import mean

with Path(__file__).with_name('id-weakangle-decisions.csv').open() as f:
    data = list(csv.DictReader(f))


def discrimination(calls,m,kind):
    values = []
    for file in sorted({r['file'] for r in calls}):
        good = [float(r[m]) for r in calls if r['file']==file and int(r['hit'])]
        bad = [float(r[m]) for r in calls if r['file']==file and r['kind']==kind]
        if good and bad:
            values.append(mean((x>y)+.5*(x==y) for x in good for y in bad))
    return f'{len(values)}/{mean(values):.5f}' if values else '0/-'


def report(name, rows):
    calls = [r for r in rows if int(r['called'])]
    for method in ('called','angle','integer','winner','timing'):
        key = 'called' if method=='called' else 'keep_'+method
        selected = [r for r in calls if int(r[key])]
        natural = [r for r in selected if r['kind']!='mask']
        masked = [r for r in selected if r['kind']=='mask']
        hits = sum(int(r['hit']) for r in natural)
        outside = sum(r['kind']=='outside' for r in natural)
        print(name,method,len(natural),hits,len(natural)-hits-outside,outside,len(masked),
              sum(int(r['hit']) for r in rows)-hits,
              *(len({(r['file'],r['event']) for r in v}) for v in (natural,masked)),
              *(discrimination(calls,method,k) for k in ('outside','mask')))


print('sample method kept hits wrong outsider mask lost_hits distinct_natural distinct_mask file_count/auc_out file_count/auc_mask')
for panel in ('transfer','interior'):
    rows = [r for r in data if r['panel']==panel]
    report(panel,rows)
    days = {r['day'] for r in rows}
    if panel=='interior':
        days.add('20191106')
    for day in sorted(days):
        report(day,[r for r in rows if r['day']==day])
        report('-'+day,[r for r in rows if r['day']!=day])
    for file in sorted({r['file'] for r in rows}):
        report(file,[r for r in rows if r['file']==file])

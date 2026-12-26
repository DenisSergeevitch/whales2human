"""Audit matched-volume BLE decisions from published tables only."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
DATA = Path(sys.argv[1])


def checked(p, expected):
    if sha256(p.read_bytes()).hexdigest()!=expected:
        raise ValueError(p)
    return p


def check(panel, name, digest):
    table = checked(DATA/f'id-{name}-calls.csv',digest)
    with table.open() as f:
        scores = list(csv.DictReader(f))
    lookup = {(r['file'],int(r['block']),int(r['sample']),int(r['target'])):r for r in scores}
    if len(lookup)!=len(scores):
        raise ValueError('duplicate scores')
    rows = []
    for w in windows:
        if w['sample']!=panel:
            continue
        pool = {round(t*16000) for _, times in w['receiver'] for t in times}
        seeds = w['seeds']
        for idx,(t,label,pick,inside,dist) in enumerate(w['queries']):
            sample = round(t*16000)
            key = (w['first'],w['block'],sample+320000*w['block'],label)
            saved = lookup.pop(key)
            j = min(range(len(dist)),key=dist.__getitem__)
            if (pick,inside)!=(seeds[j][0],int(dist[j]<=seeds[j][4])):
                raise ValueError('veto')
            ranks = sorted((min(abs(u-sample-16*s[2]) for u in pool),s[0]) for s in seeds)
            winner = ranks[0][1] if ranks[0][0]<=160<ranks[1][0] else None
            outside = int(all(s[0]!=label for s in seeds))
            if (saved['call'],int(saved['outsider']),int(saved['hit']))!=('' if winner is None else str(winner),outside,int(winner==label)):
                raise ValueError(key)
            if winner is not None and abs(float(saved['timing'])-(ranks[1][0]-ranks[0][0])/16000)>1e-10:
                raise ValueError('gap')
            rows.append(dict(panel=panel,file=w['first'],day=w['first'][8:16],sample=key[2],index=idx,
                             called=int(winner is not None),outside=outside,hit=int(winner==label),
                             spectral=int(winner==pick and inside),wave=0,gap=0,
                             winner=saved['winner'],timing=saved['timing']))
    if lookup:
        raise ValueError('unused scores')
    for file in sorted({r['file'] for r in rows}):
        calls = [r for r in rows if r['file']==file and r['called']]
        n = sum(r['spectral'] for r in calls)
        for method,k in [('wave','winner'),('gap','timing')]:
            for r in sorted(calls,key=lambda r:(-float(r[k]),r['sample'],r['index']))[:n]:
                r[method] = 1
    return rows


def tally(calls):
    hits = sum(r['hit'] for r in calls)
    out = sum(r['outside'] for r in calls)
    return '/'.join(map(str,(len(calls),hits,len(calls)-hits-out,out)))


def report(label, rows):
    calls = [r for r in rows if r['called']]
    out = sum(r['outside'] for r in rows)
    print(label,len(rows)-out,out,tally(calls),
          *(tally([r for r in calls if r[k]]) for k in ('spectral','wave','gap')),
          *(tally([r for r in calls if (r['spectral'],r['wave'])==v])
            for v in [(1,1),(1,0),(0,1),(0,0)]))


source = checked(HERE/'id-lagtag-windows.jsonl','972e061035e0fc9bd910ef6cd1e7d6546caa556be00b2ca6f50d79ed67a8a6d0')
windows = [json.loads(l) for l in source.read_text().splitlines()]
collection = []
for panel,name,digest,expected in [
    ('transfer','weakrecover','b4f18eef5a038a332b36cce3156164405de5cbe66f97595d4bf2601699707dff',(408,244,'122/120/0/2')),
    ('interior','weakmask','dc66b0458a9ad34c65296d49b572f278ec2009b6f636f9fa0feb3ab81709032f',(124,78,'39/39/0/0'))
]:
    rows = check(panel,name,digest)
    if (len(rows),sum(r['called'] for r in rows),tally([r for r in rows if r['spectral']]))!=expected:
        raise ValueError(panel)
    collection.extend(rows)
    print('sample known outside timing spectral wave gap both spectral_only wave_only neither [n/hit/wrong/outside]')
    report(panel,rows)
    days = {r['day'] for r in rows}
    if panel=='interior':
        days.add('20191106')
    for day in sorted(days):
        report(day,[r for r in rows if r['day']==day])
        report('-'+day,[r for r in rows if r['day']!=day])
    for f in sorted({r['file'] for r in rows}):
        report(f,[r for r in rows if r['file']==f])
with (HERE/'id-weakspectrum-decisions.csv').open('w') as f:
    writer = csv.DictWriter(f, fieldnames=collection[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(collection)

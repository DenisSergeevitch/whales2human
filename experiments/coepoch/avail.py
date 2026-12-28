"""Deployment, time and pre-alignment coverage on #3130 matches."""
from collections import Counter, defaultdict
from pathlib import Path
import csv
import gzip
import io
import runpy

HERE = Path(__file__).resolve().parent
REV = 'a22abeee7232d81ccc30833fad54fabc93708b8d'
P = runpy.run_path(str(HERE.parent/'recheck-company-identity/score.py'))
ORDER = ['device','span','missing','ambiguous','fit','other','covered']


def read(name):
    key = f'{REV}:experiments/whale-minutes/{name}'
    data = P['git']('show',key)
    assert P['git']('hash-object','--stdin',data=data)==P['git']('rev-parse',key)
    if name.endswith('.gz'):
        data = gzip.decompress(data)
    return csv.DictReader(io.StringIO(data.decode('utf-8-sig')))


def catalogue():
    days = {}
    for r in read('days.csv'):
        key = r['recorder'],r['day']
        assert key not in days
        days[key] = r['kind']
    spans, matches, timestamps = defaultdict(list), defaultdict(list), defaultdict(set)
    for r in read('recorders.csv'):
        device, rec = r['amar'], r['recorder']
        stamps = []
        for v in read(f'recordings/{rec}.csv.gz'):
            stamp = v['recording']
            stamps.append(stamp)
            timestamps[stamp].add(rec)
            matches[device,stamp].append((float(v['fit'] or 'nan'),days.get((rec,stamp[:8])),int(v['whales'])))
        spans[device].append((min(stamps),max(stamps)))

    def check(file):
        device,stamp = file.split('.')
        options = matches.get((device,stamp),[])
        windows = spans.get(device,[])
        reused = len(windows)>1
        daymatch = len(timestamps[stamp])>1
        fit,kind,n = options[0] if len(options)==1 else (None,None,0)
        if not windows:
            status = 'device'
        elif not any(a<=stamp<=b for a,b in windows):
            status = 'span'
        elif not options:
            status = 'missing'
        elif len(options)>1:
            status = 'ambiguous'
        elif not fit>=70:
            status = 'fit'
        elif kind=='other':
            status = 'other'
        else:
            status = 'covered'
        return ORDER.index(status),reused,daymatch,not kind,n
    return check


def audit(group,unit,rows,check):
    counts = Counter()
    for alternatives in rows:
        states = []
        for files in alternatives:
            checks = [check(f) for f in files]
            status = max(v[0] for v in checks)
            ok = status==ORDER.index('covered')
            enough = checks[0][4] >= (2 if unit in ('case','pair') else 1)
            if len(files)==2:
                enough &= checks[1][4]==1
            states.append((status,not enough,any(v[3] for v in checks)))
        status = min(s[0] for s in states)
        counts[ORDER[status]] += 1
        counts['total'] += 1
        if ORDER[status]=='covered':
            counts['unknown'] += all(s[2] for s in states if s[0]==status)
            counts['tracks'] += any(not s[1] for s in states if s[0]==status)
        for k,label in [(1,'reused_device'),(2,'shared_stamp')]:
            counts[label] += any(check(f)[k] for files in alternatives for f in files)
    return dict(group=group,unit=unit,**{k:counts[k] for k in
                ['total',*ORDER,'unknown','tracks','reused_device','shared_stamp']})


def main():
    check = catalogue()
    panels = defaultdict(list)
    for g,station,prefix in P['GROUPS']:
        edges,_,cases,*_ = P['audit'](g,station,prefix)
        pairs = defaultdict(list)
        for a,b,lone in cases:
            pairs[a.recording,tuple(sorted([a.whale,b.whale]))].append((a.recording,lone.recording))
        batch = dict(file=[[(f,)] for f in {t.recording for e in edges for t in e}],
                     link=[[(a.recording,b.recording)] for a,b in edges],
                     case=[[(a.recording,l.recording)] for a,b,l in cases],
                     pair=list(pairs.values()))
        for unit,items in batch.items():
            panels[g,unit].extend(items)
            panels['development' if g=='2022' else 'test',unit].extend(items)
    for unit in ('file','case_file'):
        if unit=='case_file':
            for (g,k),items in list(panels.items()):
                if k=='case':
                    panels[g,unit] = [[(f,)] for f in {f for row in items for files in row for f in files}]
        for panel in ('test','development'):
            assert len(panels[panel,unit]) == len({row[0] for row in panels[panel,unit]})
    results = [audit(g,k,v,check) for (g,k),v in panels.items()]
    with (HERE/'avail.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=results[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(results)


if __name__ == '__main__':
    main()

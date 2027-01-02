"""Recompute #3251 Judge outcomes and stress-test reference removal."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
from tempfile import TemporaryDirectory
from types import SimpleNamespace
import numpy as np

HERE = Path(__file__).resolve().parent
D = HERE/'measured-whales'
PINS = {
    'count.py':'8145b7c3544ba9c51a43982c55d0dde5a71d751a528e08c7da16d78f7555be85',
    'places.csv':'52219381716d4f9fe43971fa382b254b993897e1f3c34cd3bb52e05ee9f3c79d',
    'arrivals.csv':'cda7bb64bab9e1803733be236fdae178766690b0aec417649d7e8c4f3623a72a',
    'minutes.csv':'c7550d9313eb377a3089932bba13cda1164304cc1e3c157ab22abfd98934db6f',
    'whales.csv':'7e66592afc28a97c6b256915169aa7915c0dc352632136f8c0fcc06b8afa240f',
    'clicks.csv':'a8388d72a1ea7700f2a5f833f737450e39b0558aef168b6a496694581fea4d49',
    'every_whale.csv':'5e6f7455a5dd12596c9879ce361682bd19b033b58c6935df7a491f2b33739dc6',
}


def repaired(c):
    rows = []
    for r in c.table(D/'places.csv'):
        if r['whale']=='2' or (r['whale']=='1' and 300<float(r['s'])<600):
            continue
        if r['whale']=='4':
            r['whale']='1'
        rows.append(r)
    with TemporaryDirectory() as tmp:
        folder = Path(tmp)
        (folder/'arrivals.csv').symlink_to(D/'arrivals.csv')
        c.write(folder/'places.csv',sorted(rows,key=lambda r:(int(r['whale']),float(r['s']))))
        return c.Judge(folder,c.TEST)


def key(r):
    return r['microphone'],r['whale']


def scores(c, judge, m, rows):
    s, echo, copy = [np.array([float(r[k]) for r in rows]) for k in ('s','echo','copy')]
    depth = c.TEST[m][4]
    estimates = dict(both=c.both(echo,copy,depth,4.5)[0], surface=c.guess(echo,depth,700))
    result = {name:set() for name in estimates}
    for track in judge.P:
        truth, _, ok = judge.far(track,m,s)
        if ok.sum() >= 2:
            for name, estimate in estimates.items():
                if np.median(abs(estimate[ok]/truth[ok]-1)) <= .20:
                    result[name].add(track)
    return result


def unique(passing):
    return next(iter(passing)) if len(passing)==1 else None


def summary(name, method, data):
    full, hidden = [], []
    for _, ref, p in data:
        full.append(unique(p))
        hidden.append(unique(p-{ref}))
    return dict(panel=name, method=method, n=len(data), pairs=len({(m,r) for m,r,p in data}),
                correct=sum(p=={ref} for m,ref,p in data),
                wrong=sum(len(p)==1 and ref not in p for m,ref,p in data),
                zero=sum(not p for m,ref,p in data), multiple=sum(len(p)>1 for m,ref,p in data),
                ref4=sum(r==4 for _,r,_ in data), pass4=sum(4 in p for _,r,p in data),
                issue4=full.count(4), absent=sum(v is not None for v in hidden),
                absent4=hidden.count(4), absent1=hidden.count(1),
                absent_zero=sum(not p-{ref} for m,ref,p in data),
                absent_multiple=sum(len(p-{ref})>1 for m,ref,p in data))


def main():
    for name,pin in PINS.items():
        assert sha256((D/name).read_bytes()).hexdigest()==pin
    c = SimpleNamespace(**runpy.run_path(str(D/'count.py')))
    judges = [c.Judge(D,c.TEST),repaired(c)]
    minutes, clicks, original = [c.table(D/name) for name in ('minutes.csv','clicks.csv','every_whale.csv')]
    base = {key(r):r for r in original}
    panels = {k:[] for k in ['original','fixed','new','revised']}
    known = [0,0]
    changes = [0,0]
    for w in c.table(D/'whales.csv'):
        m = w['microphone']
        lines = [r for r in minutes if key(r)==key(w)]
        times = [float(r['s']) for r in clicks if key(r)==key(w)]
        passed = [scores(c,j,m,lines) for j in judges]
        orig, fix = [c.one(w,j,c.TEST,lines,times) for j in judges]
        assert all(str(orig[k])==base[key(w)][k] for k in ('likest','known','counts','placed','support','next'))
        for i,row in enumerate((orig,fix)):
            known[i] += row['known']
        if orig['counts']:
            ref = orig['likest']
            mapped = {2:0,4:1}.get(ref,ref)
            panels['original'].append((m,ref,passed[0]))
            panels['fixed'].append((m,mapped,passed[1]))
            changes[0] += mapped != fix['likest']
            changes[1] += not fix['counts']
        if fix['counts']:
            panels['revised'].append((m,fix['likest'],passed[1]))
            if not orig['counts']:
                panels['new'].append((m,fix['likest'],passed[1]))
    print('known', known, 'mapped disagreement, lost eligibility', changes)
    assert known == [10,13] and changes == [0,0]
    output = []
    transitions = []
    for method in ('both','surface'):
        data = {k:[(m,r,p[method]) for m,r,p in rows] for k,rows in panels.items()}
        for name,rows in data.items():
            output.append(summary(name,method,rows))
        paired = [(m,r,p-({1,4}-{r}) if r in (1,4) else p) for m,r,p in data['original']]
        output.append(summary('drop_sibling',method,paired))
        for label, sample in [('original',data['original']),('drop_sibling',paired),('fixed',data['fixed'])]:
            output.append(summary('ref4_'+label,method,[r for r,o in zip(sample,data['original']) if o[1]==4]))
        for mode in ('full','hidden'):
            flags = [[],[]]
            for i,k in enumerate(('original','fixed')):
                for m,r,p in data[k]:
                    flags[i].append(unique(p-{r}) is not None if mode=='hidden' else p=={r})
            transitions.append([method,mode,*[sum((a,b)==case for a,b in zip(*flags))
                                             for case in [(1,1),(1,0),(0,1),(0,0)]]])
    with (HERE/'id-rangedouble-changes.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow(['method','event','both','lost','gained','neither'])
        out.writerows(transitions)
    with (HERE/'id-rangedouble.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=output[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(output)


if __name__ == '__main__':
    main()

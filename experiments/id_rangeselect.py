"""Competing Bahamas ranges using only the public summaries of T-3251."""
import csv
from hashlib import sha256
from pathlib import Path
import runpy
import numpy as np

HERE = Path(__file__).resolve().parent
SRC = HERE/'measured-whales'


def verify():
    for line in (HERE/'id-rangeselect.sha256').read_text().splitlines():
        digest,name = line.split()
        assert sha256((HERE.parent/name).read_bytes()).hexdigest()==digest


def unique(ids):
    return ids[0] if len(ids)==1 else None


def decide(options,method):
    if method in ('both','surface'):
        return unique([k for k,r in options.items() if r[method]<=.20])
    losses = {k:r['both'] if method=='nearest' else -r['support'] for k,r in options.items()}
    return unique([k for k,v in losses.items() if v==min(losses.values())])


def write(name,data):
    with (HERE/f'id-range{name}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f,fieldnames=list(data[0]),lineterminator='\n')
        out.writeheader()
        out.writerows(data)


def run():
    verify()
    c = runpy.run_path(str(SRC/'count.py'))
    judge = c['Judge'](SRC,c['TEST'])
    minutes = c['table'](SRC/'minutes.csv')
    scores,decisions = [],[]
    digest = sha256()
    for row in c['table'](SRC/'every_whale.csv'):
        mic,seq = row['microphone'],row['whale']
        subset = [r for r in minutes if (r['microphone'],r['whale'])==(mic,seq)]
        assert len(subset)==int(row['minutes'])
        eligible = len(subset)>=4 and float(row['score'])>=4
        times,echo,copy = (np.array([float(r[k]) for r in subset]) for k in ('s','echo','copy'))
        depth = c['TEST'][mic][4]
        both = c['both'](echo,copy,depth)[0]
        surface = c['guess'](echo,depth,700)
        options = {}
        for track in sorted(judge.P):
            far,_,ok = judge.far(track,mic,times)
            item = dict(mic=mic,sequence=seq,track=track,support=int(ok.sum()),
                        both=c['off'](both[ok],far[ok]) if ok.any() else None,
                        surface=c['off'](surface[ok],far[ok]) if ok.any() else None)
            scores.append(item)
            if eligible and ok.sum()>=2:
                options[track] = item
        passing = [''.join(str(k) for k,v in options.items() if v[m]<=.2) for m in ('both','surface')]
        digest.update((','.join([mic,seq,*passing])+'\n').encode())
        choices = {m:decide(options,m) for m in ('both','surface','nearest','support')}
        ref = int(row['likest']) if int(row['counts']) else None
        if ref is not None:
            assert round(float(options[ref]['both']),3)==float(row['wrong'])
        other = {k:r for k,r in options.items() if k!=ref}
        for method,pick in choices.items():
            decisions.append(dict(mic=mic,sequence=seq,eligible=int(eligible),method=method,
                             candidates=len(options),pick=pick,reference=ref,
                             absent_pick=decide(other,method) if ref is not None else None))
    print(digest.hexdigest())
    write('candidates',scores)
    write('decisions',decisions)
    totals = []
    for method in choices:
        tested = [r for r in decisions if r['method']==method and r['reference'] is not None]
        for field in ('all','mic','reference'):
            for drop in (['none'] if field=='all' else sorted({r[field] for r in tested})):
                s = [r for r in tested if field=='all' or r[field]!=drop]
                totals.append(dict(method=method,omit=field,value=drop,n=len(s),
                    units=len({(r['mic'],r['reference']) for r in s}),
                    competing=sum(r['candidates']>=2 for r in s),
                    correct=sum(r['pick']==r['reference'] for r in s),
                    wrong=sum(r['pick'] not in (None,r['reference']) for r in s),
                    abstain=sum(r['pick'] is None for r in s),
                    absent=sum(r['absent_pick'] is not None for r in s)))
    write('select',totals)


if __name__=='__main__':
    run()

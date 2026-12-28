"""Independent nearly periodic streams. No B click is copied from A."""
import csv
from pathlib import Path
from random import Random
import runpy
from statistics import median
import sys

HERE = Path(__file__).resolve().parent
P = 800000


def train(seed, period, jitter, end):
    rng = Random(seed)
    t = rng.randrange(period)
    clicks = []
    while t < end:
        clicks.append(t)
        t += period + rng.randint(-jitter,jitter)
    return clicks


def panel(score, seconds, period, jitter):
    end = seconds*1000000
    records = []
    for i in range(24):
        a,b = [train(81400+2*i+side,p,jitter,end) for side,p in enumerate((P,period))]
        early = [sum(2*t<end for t in s) for s in (a,b)]
        late = [len(s)-n for s,n in zip((a,b),early)]
        assert min(*early,*late) >= 20
        trial = score(a,b,end)
        row = {}
        for rule in ('old','new'):
            v = trial[rule]
            gate = 2*v['train_hits']>=min(early) and 2*v['held_hits']>=min(late)
            assert v['flag']==(gate and v['held_hits']>v['max_rotation'])
            row[rule] = gate,bool(v['flag']),v['held_hits']/min(late)
        if jitter==0:
            row['multiple'] = sum(abs(b[0]-a[0]+k*P)<=1000000 for k in range(-3,4))>=2
        records.append(row)
    summary = dict(seconds=seconds,period_b_us=period,jitter_us=jitter,trials=len(records),
                   multiple=sum(r['multiple'] for r in records) if jitter==0 else '')
    for rule in ('old','new'):
        gate,flags,held = zip(*(r[rule] for r in records))
        summary[rule+'_both'] = sum(gate)
        summary[rule+'_veto'] = sum(gate)-sum(flags)
        summary[rule+'_flags'] = sum(flags)
        summary[rule+'_median_held'] = f'{median(held):.6f}'
    summary['old_only'] = sum(r['old'][1] and not r['new'][1] for r in records)
    summary['new_only'] = sum(r['new'][1] and not r['old'][1] for r in records)
    return summary


if __name__ == '__main__':
    source = (Path(sys.argv[1]) if len(sys.argv)>1 else HERE).resolve()
    sys.path.insert(0,str(source))
    score = runpy.run_path(str(source/'tie.py'))['score']
    cases = [(101,P,0),(96,P,0)]+[(101,p,j) for p in (P,P+400) for j in (500,5000)]
    rows = [panel(score,*args) for args in cases]
    with (HERE/'tiefoil.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

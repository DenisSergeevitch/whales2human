"""Post-score decomposition with exact date weights. Python standard library."""
from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import csv

HERE = Path(__file__).resolve().parent
CHOICES = ['neither','first','second','agree','conflict']


def read(name):
    with (HERE/name).open(newline='') as f:
        return list(csv.DictReader(f))


def paired():
    for row,out in zip(read('predictions.csv'), read('outcomes.csv'), strict=True):
        if any(row[k]!=out[k] for k in ['file_date','target','anchor']):
            raise ValueError('Check keys')
        if row['state']=='unpaired':
            continue
        t = int(out['detected']) if out['state']=='valid' else None
        hits = {m:int(t is not None and abs(t-int(row[m]))<=64)
                for m in ['first','second','both','median']}
        yield row,t,hits


def contribution(trials,baseline):
    sizes=Counter(r['group'] for r,_,_ in trials)
    parts=[]
    for mode in CHOICES:
        rows = [(r,h) for r,t,h in trials if r['policy']==mode]
        wins = sum(h['both']>h[baseline] for r,h in rows)
        losses = sum(h['both']<h[baseline] for r,h in rows)
        term=sum(F(h['both']-h[baseline],sizes[r['group']]*len(sizes)) for r,h in rows)
        print(mode,len(rows),'wins / losses / change (points)',wins,losses,f'{100*float(term):+.6f}')
        parts.append(term)
    check=sum(F(sum(h['both']-h[baseline] for r,t,h in trials if r['group']==d),n)
              for d,n in sizes.items())/len(sizes)
    if check!=sum(parts):
        raise ValueError('Decomposition')
    print('over',baseline,check,f'{100*float(check):+.6f}')


def timing(trials):
    counts=Counter()
    for r,t,h in trials:
        if not h['both']:
            continue
        if r['policy'] in ('neither','conflict'):
            counts['fallback']+=1
            continue
        marks = [int(r[k]) for k in ('next1','next2') if r[k]]
        counts['two' if len(marks)==2 else 'one']+=1
        distance=t-max(marks)
        for subset in ['all']+(['won'] if not h['median'] else []):
            counts[subset]+=1
            counts[subset+'_earlier']+=int(distance>0)
            counts[subset+'_lead']+=int(distance>=72)
    return [counts[k] for k in ['fallback','one','two','all','all_earlier','all_lead',
                                'won','won_earlier','won_lead']]


def main():
    rows=list(paired())
    for baseline in ['second','first']:
        print('Decomposition versus',baseline)
        contribution(rows,baseline)
    print('hits, fallback / one / two / transfers / all earlier / 72+ samples / '
          'won vs median / earlier wins / 72+ wins')
    for d in sorted({r['group'] for r,_,_ in rows}):
        print(d,*timing([z for z in rows if z[0]['group']==d]))
    print('total',*timing(rows))
    for r,t,h in sorted(rows,key=lambda z:(z[0]['file_date'],z[0]['target'],int(z[0]['anchor']))):
        if r['policy']=='conflict' and not h['both'] and (h['first'] or h['second']):
            print('first lost hit, date target anchor first second fallback observed')
            print(*(r[k] for k in ('file_date','target','anchor','first','second','both')),t)
            break


if __name__=='__main__':
    main()

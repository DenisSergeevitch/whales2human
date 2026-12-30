"""The separate coda application. Positive D means more filling on the forward side."""
from argparse import ArgumentParser
from collections import Counter
import csv
import gzip
from pathlib import Path

import numpy as np
from scipy.stats import t

HERE = Path(__file__).resolve().parent
NAMES = 'core wide ahead behind left right D normal'.split()


def panels(folder):
    with (folder/'call-flags.csv').open(newline='') as f:
        rows = list(csv.DictReader(f))
    with gzip.open(folder/'moves.csv.gz','rt',newline='') as f:
        summaries = list(csv.DictReader(f))
    days = sorted({r['encounter'] for r in rows+summaries})
    days0 = sorted({r['encounter'] for r in rows})
    if len(rows)!=402 or len(days0)!=17:
        raise ValueError('Missing directions')
    if len({(r['line'],r['slot']) for r in rows})!=len(rows):
        raise ValueError('Repeated direction')
    for label in ('full','omit'):
        ids = [r for r in rows if label=='full' or r['held']=='0']
        cells = np.zeros((1000,len(days),9),dtype=np.int64)
        for r in summaries:
            if r['sample']!=label:
                continue
            j,k = int(r['move']),days.index(r['encounter'])
            if j<0 or j>999 or cells[j,k,0]:
                raise ValueError('Unexpected entry')
            cells[j,k] = [int(r[t]) for t in ['n']+NAMES]
        actual = np.zeros_like(cells[0])
        for r in ids:
            v = [int(r[t]) for t in NAMES]
            if v[6]!=v[0]*(v[3]-v[2]) or v[7]!=v[0]*(v[5]-v[4]):
                raise ValueError('Bad signed count')
            actual[days.index(r['encounter'])] += [1]+v
        np.testing.assert_array_equal(cells[0],actual)
        if not cells[:,:,0].sum(1).min()>0:
            raise ValueError('Empty placement')
        yield label,ids,cells


def contrast(s,n):
    control = n[1:].sum(0)
    base = np.full(len(control),s[1:].sum()/n[1:].sum())
    np.divide(s[1:].sum(0),control,out=base,where=control>0)
    centered = s-base*n
    scores = centered.sum(1)/n.sum(1)
    active = n[0]>0
    e = int(active.sum())
    left = (centered[0].sum()-centered[0,active])/(n[0].sum()-n[0,active])
    half = t.ppf(.975,e-1)*max(scores[1:].std(),np.sqrt(e-1)*left.std())
    all_moves = s.sum(0)/np.maximum(1,n.sum(0))
    ranks = np.abs((s-n*all_moves).sum(1)/n.sum(1))
    return (n[0]@base/n[0].sum(),scores[0], scores[0]-half,scores[0]+half,
            np.mean(ranks>=ranks[0]-1e-12),min(left),max(left))


def report(folder):
    for label,rows,cells in panels(folder):
        n = cells[:,:,0]
        print(label,'cases, encounters, moved cases, zero trends',
              n[0].sum(),(n[0]>0).sum(),n[1:].sum(),sum(int(r['zero_slope']) for r in rows))
        print('flag / sum at calls and moves / usual / excess / lower / upper / two-sided rank / omissions')
        for j,name in enumerate(NAMES,1):
            s = cells[:,:,j]
            ref,x,lo,hi,p,a,b = contrast(s,n)
            if label=='full' and name in ('core','wide'):
                expected = {'core':(72,'0.0122','0.523'),'wide':(39,'0.0028','0.848')}
                if (s[0].sum(),f'{x:.4f}',f'{p:.3f}')!=expected[name]:
                    raise ValueError('Check original shift results')
            print(name,s[0].sum(),s[1:].sum(),*(f'{v:+.7f}' for v in (ref,x,lo,hi)),
                  f'{p:.3f}',f'{a:+.7f}',f'{b:+.7f}')
        ct = Counter(''.join(r[k] for k in NAMES[:4]) for r in rows)
        print('flags core/wide/ahead/behind, count',*sorted(ct.items()))
        print('lost on widening',sum(r['core']=='1' and r['wide']=='0' for r in rows),
              'added',sum(r['core']=='0' and r['wide']=='1' for r in rows))
        print('encounter n core wide forward-only fills backward-only fills both individually')
        for day in sorted({r['encounter'] for r in rows}):
            part = [r for r in rows if r['encounter']==day]
            lost = [r for r in part if r['core']=='1' and r['wide']=='0']
            print(day,len(part),sum(int(r['core']) for r in part),sum(int(r['wide']) for r in part),
                  *(sum(r['ahead']+r['behind']==v for r in lost) for v in ['01','10','00']))


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',nargs='?',type=Path,default=HERE)
    report(p.parse_args().folder)

"""Recompute sparse delays and all multi-seed scores from public derived marks."""
from collections import defaultdict
from pathlib import Path
import gzip
import json
import numpy as np


def delays(seeds, stream):
    lags = np.arange(-2000,2001)
    result = {}
    early = np.sort([t for t in stream if t < 10])
    for key, times in seeds.items():
        pred = np.asarray(times)[:,None]+lags/1000
        left = np.searchsorted(early,pred-.0025000001)
        right = np.searchsorted(early,pred+.0025000001,side='right')
        hits = (left<right).sum(0)
        best = hits.max()
        lag = min(lags[hits==best],key=lambda t:(abs(t),t))
        if best>=4 and best*10>=7*len(times) and best>=2+hits[abs(lags-lag)>20].max():
            result[key] = int(lag)
    return result


def score(row):
    anchors = defaultdict(list)
    targets = []
    for t,k in row['marks']:
        if 2<=t<7:
            anchors[k].append(t)
        if 12.02<=t<16:
            targets.append([t,k])
    assert targets==[v[:2] for v in row['picks']]
    seeds = {k:v for k,v in anchors.items() if len(v)>=5}
    assert len(seeds)>=2
    for name in ('sparse','pooled'):
        stream = np.array(row[name])
        lag = delays(seeds,stream)
        if name=='sparse':
            assert lag=={int(k):v for k,v in row['lag_ms'].items()}
        for time,true,order in row['picks']:
            assert set(k for k,_ in order)==set(seeds)
            known = true in seeds
            for mask in ([False,True] if known else [False]):
                valid = [k for k in seeds if not mask or k!=true]
                pick,inside = next((k,b) for k,b in order if k in valid)

                def unique(t):
                    links = [k for k in valid if k in lag and
                             np.any(abs(stream-(t+lag[k]/1000))<=.0100000001)]
                    return links[0] if len(links)==1 else None
                call = unique(time)
                choices = {'delay':call,'agree':pick if call==pick else None,
                           'both':pick if inside and call==pick else None,
                           'shift':pick if inside and unique(time+.5)==pick else None}
                if name=='sparse':
                    choices['local'] = pick if inside else None
                for rule,y in choices.items():
                    yield ('local' if rule=='local' else name+'_'+rule),np.array(
                        [known and not mask,not known,not mask and y is not None,
                         not mask and y==true,not known and y is not None,mask and y is not None],int)


if __name__ == '__main__':
    totals = defaultdict(lambda:np.zeros(6,int))
    here = Path(__file__).parent
    with gzip.open(here/'id-oneanchor-blocks.jsonl.gz','rt') as f:
        for line in f:
            row = json.loads(line)
            for method,c in score(row):
                for date in (row['file'].split('.')[1][:8],'all'):
                    totals[row['split'],date,method] += c
    print('sample date method known outside calls correct outsider_calls masked')
    for split,suffix in [('transfer','counts'),('interior','repeat')]:
        for line in (here/f'id-oneanchor-{suffix}.txt').read_text().splitlines():
            fields = line.split()
            if fields[:2]!=[split,'multi'] or fields[2].startswith('-') or fields[3].endswith('seeds'):
                continue
            key = split,fields[2],fields[3]
            expected = list(map(int,fields[-6:]))
            assert totals[key].tolist()==expected, (key,totals[key],expected)
            print(*key,*totals[key])

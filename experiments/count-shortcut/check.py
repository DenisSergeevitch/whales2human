"""Does a peak threshold diagnose multiplicity, even with both files held out?"""
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys


def verified(path, digest):
    data = path.read_bytes()
    if sha256(data).hexdigest() != digest:
        raise ValueError(path.name)
    return json.loads(data)


def design(key):
    data = verified(key,'f66aa5e0fac40cea919590460547afadd8ed4b8f1cfc05bf7122842d566d45b3')
    return 'id,panel,a,b\n'+''.join(','.join([i,v['panel'],*v['files']])+'\n'
                                  for i,v in sorted(data.items()))


def cutoff(rows):
    def score(k):
        return sum((r['peaks']>=k)==(r['panel']=='echo') for r in rows)
    return max(range(max(r['peaks'] for r in rows)+2),key=lambda k:(score(k),k))


def evaluate(path):
    pred = verified(path,'07323ad31c124719c4f9afd17eac3fd953a3d4454860e38d907b5e33fd90c0c2')
    with Path(__file__).with_name('design.csv').open() as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==273 and set(pred)=={r['id'] for r in rows}
    for r in rows:
        p = pred[r['id']]
        r.update(pair={r['a'],r['b']},peaks=len(p['keep']),
                 spans=sum(s is not None for s in p['filtered']),truth=1+int(r['panel']!='single'))
    primary = [r for r in rows if r['panel']!='clean']
    for r in rows:
        train = [s for s in primary if s['pair'].isdisjoint(r['pair'])]
        assert Counter(s['panel'] for s in train)==dict(single=66,echo=66)
        r['k'] = cutoff(train)
        r['guess'] = 1+int(r['peaks']>=r['k'])
        r['delta'] = int(r['guess']==r['truth'])-int(r['spans']==r['truth'])
    print('threshold, scenes, peak correct, span correct')
    for k in sorted(set(r['k'] for r in primary)):
        z = [r for r in primary if r['k']==k]
        print(k,len(z),*[sum(r[h]==r['truth'] for r in z) for h in ['guess','spans']])
    for name in ['single','echo','clean']:
        group = [r for r in rows if r['panel']==name]
        for h in ['guess','spans']:
            print(name,h,'0,1,2',*[sum(r[h]==j for r in group) for j in range(3)])
            print('errors',' '.join(r['id'] for r in group if r[h]!=r['truth']))
    print('primary hits',*[sum(r[h]==r['truth'] for r in primary) for h in ['guess','spans']])
    print('loss tie gain',*[sum(r['delta']==j for r in primary) for j in [-1,0,1]])
    for clip in sorted(set.union(*(r['pair'] for r in primary))):
        print('omit',clip,'net',sum(r['delta'] for r in primary if clip not in r['pair']))
    total = Counter()
    for k in sorted({r['peaks'] for r in primary}):
        g = [r for r in primary if r['peaks']==k]
        c = Counter(a['spans']-b['spans'] for a in g for b in g
                    if a['panel']=='echo' and b['panel']=='single' and a['pair'].isdisjoint(b['pair']))
        if c:
            print('same peaks',k,'span differences',dict(c))
        total.update(c)
    n = sum(total.values())
    print('equal count comparisons',n,'rank points',
          sum(v for k,v in total.items() if k>0)+total[0]/2,'vs',n/2)


if __name__=='__main__':
    if sys.argv[1]=='design':
        print(design(Path(sys.argv[2])),end='')
    else:
        evaluate(Path(sys.argv[1]))

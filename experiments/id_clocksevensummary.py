"""Compare scans with checks and count declarations including negative arms."""
from pathlib import Path
import csv


def read(suffix):
    with Path(__file__).with_name(f'id-clockseven{suffix}.csv').open() as f:
        return list(csv.DictReader(f))


rows = read('')
data = {(r['arm'],r['method'],int(r['pair'])):r for r in rows}
assert len(rows)==len(data)
for r in read('check'):
    a = data[r['condition'],'seven',int(r['pair'])]
    assert all(r[k]==a[k] for k in ('origins','minutes','veto','hit','wrong'))
pairs = sorted(i for arm,m,i in data if arm=='blank' and m=='cap')
assert len(pairs)==38
paths = {(r['arm'],int(r['pair'])):r for r in read('path-pairs')}
print('arm method available raw veto hit wrong leave-one-hit-min/max')
for arm in ('first','last','interior','random','blank','two','rival'):
    for method in ('cap','seven','union'):
        s = {i:data[arm,method,i] for i in pairs if (arm,method,i) in data}
        flags = [int(s[i]['hit']) if i in s else 0 for i in pairs]
        hits = sum(flags)
        print(arm,method,len(s),sum(int(r['minutes'])>=3 for r in s.values()),
              sum(int(r['veto']) for r in s.values()),hits,
              sum(int(r['wrong']) for r in s.values()),hits-max(flags),hits-min(flags))
        if (arm,0) in paths:
            field = ('interior' if method=='cap' else method)+'_hit'
            diff = [i for i,f in zip(pairs,flags) if f!=int(paths[arm,i][field])]
            if diff:
                print('differs from intended starts',diff)
        if arm=='rival':
            print('rival declarations',[i for i in s if int(s[i]['hit'])])

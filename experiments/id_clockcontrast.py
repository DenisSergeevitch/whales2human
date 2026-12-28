"""Regenerate contrasts and leave-one-date ranges for both searches."""
import csv
from hashlib import sha256
from pathlib import Path

here = Path(__file__).parent


def read(name):
    with (here/f'id-clock{name}.csv').open() as f:
        return list(csv.DictReader(f))


def scores(name):
    table = read(name)
    keyed = {(int(r['pair']),r['condition']):r for r in table}
    assert len(keyed)==len(table)==200
    return keyed


roster = read('dates-pairs')
tags = [row[k] for row in roster for k in ('x','y')]
assert len(set(tags))==80
print('roster',sha256('\n'.join(tags).encode()).hexdigest())
cap,base = scores('transfer'),scores('baseout')
for (i,arm),r in cap.items():
    assert (r['tag_x'],r['tag_y'])==tuple(tags[2*i:2*i+2])
    assert bool(r['minutes'])==bool(base[i,arm]['minutes'])
for r in read('wins-pairs'):
    i = int(r['pair'])
    if r['supported']!=cap[i,r['arm']]['hit']:
        print('additional or competing evidence',i,r['arm'])
print('omitted arm n scored cap base gains losses wrong_cap wrong_base leave-one-cap leave-one-base')
for excluded in ([],[27],[27,37]):
    for arm in ('blank','original','joint','two','endpoint'):
        keys = [(i,arm) for i in range(40) if i not in excluded]
        def counts(table,col):
            return [int(table[k][col]) for k in keys]
        def loo(v):
            return (sum(v)-max(v),sum(v)-min(v))
        a,b = counts(cap,'hit'),counts(base,'hit')
        print(excluded,arm,len(a),sum(bool(cap[k]['minutes']) for k in keys),sum(a),sum(b),
              sum(x>y for x,y in zip(a,b)),sum(x<y for x,y in zip(a,b)),
              sum(counts(cap,'wrong')),sum(counts(base,'wrong')),loo(a),loo(b))

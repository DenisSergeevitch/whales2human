"""Reproduce selected #3534 controls using the reviewed independent checker."""
import csv
from hashlib import sha256
from pathlib import Path
import sys


def load(root):
    source = (root/'check.py').read_bytes()
    if sha256(source).hexdigest() != '681250218b20debf8f5540bc1387cca3b0ece9efa3971236632f96e8bd5475ad':
        raise ValueError('Expected #3534 check.py at 428d7b2b1f')
    # Stop before the external batch loops. Expose a second version of plant
    # returning its intermediate arrays to avoid recovering them by subtraction.
    prefix = source.decode().split('for a,b in [("sw14_119a"')[0]
    instrumented = prefix[prefix.index('def plant('):prefix.index('def counts(')]
    instrumented = instrumented.replace('def plant(', 'def details(').replace(
        'return shift, np.union1d', 'return shift, selected, jittered, np.union1d')
    env = {}
    argv = sys.argv
    try:
        sys.argv = ['check.py', str(root/'clall.txt')]
        exec(compile(prefix+instrumented, 'check.py', 'exec'), env)
    finally:
        sys.argv = argv
    return env


def run(api, i):
    np = api['np']
    x,y = (api['times'][name] for name in api['controls'][i])
    offset, _, addition = api['plant'](x,y,i,3)
    lag, starts, copies, _, mix = api['details'](x,y,i,3)
    assert offset == lag
    np.testing.assert_array_equal(addition,mix)
    source = np.stack([x[s:s+8] for s in starts])
    variants = {'blank': y, 'original': mix}
    for k in (2,4):
        variants[f'omit{k}'] = np.union1d(y,np.delete(copies,[8*h+3 for h in range(k)]))
    for r in (-1,-.5,.5,1):
        skew = (source-source[:,[0]])*(r/1000)
        variants[f'rate{r:+.1f}'] = np.union1d(y,copies+skew)
    for name, background in variants.items():
        scores = api['compare'](x,background)[1:]
        checks = [int(n>=3 and (name=='blank' or abs(edge-offset)<=2)) for n,edge in scores]
        yield [i,name,*(n for n,_ in scores),*checks]


if __name__ == '__main__':
    api = load(Path(sys.argv[1]))
    rows = []
    for i in (0,7,14,21,27):
        rows.extend(run(api,i))
        print('checked pair',i,flush=True)
    with Path(__file__).with_name('id-clockcheck.csv').open('w',newline='') as f:
        out = csv.writer(f,lineterminator='\n')
        out.writerow('pair condition base_minutes extended_minutes base_hit extended_hit'.split())
        out.writerows(rows)

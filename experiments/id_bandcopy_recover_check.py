"""Reapply the frozen history rules to the new derived measurements offline."""
from collections import Counter
import csv
from decimal import Decimal as D
from pathlib import Path

base = Path(__file__).parent
read = lambda name: list(csv.DictReader((base/f'id-bandcopy-recover-{name}.csv').read_text().splitlines()))
features = {int(r['row']):r for r in read('features')}
files = read('files')
assert len(files)==19 and sum(int(r['bytes_charged']) for r in files)<=160000000
assert len(features)==sum(int(r['measured']) for r in files)
script = base/'id_bandcopy_history.py'
code = script.read_text()
history = {'__file__': str(script)}
exec(code[:code.index('def summarize')],history)
original = history['pulse']
targets = [r for r in history['rows'] if r['label']=='outside']
assert len(targets)==12
assert set(features)<=set(r[k] for r in targets for k in ('recent','rival','query'))
for i,r in features.items():
    if i in original:
        assert all(original[i][k]==v for k,v in r.items())
    else:
        original[i] = r
out = []
for r in targets:
    pair = r['recent'],r['rival']
    row = {k:r[k] for k in ('field','query','recent','rival')}
    for key,limit in [('direct',D('.1')),('centre',D('.2'))]:
        state = history['decide'](pair,r['query'],limit)
        row[key] = state
        row[key+'_false'] = int(state in ('stay','switch'))
        # Independent arithmetic in thousandths of a millisecond.
        t = (*pair,r['query'])
        if not all(i in original for i in t):
            check = 'missing'
        else:
            def triple(k):
                return [int(D(original[i][k])*1000) for i in t]
            a,b,q = triple('spacing_ms')
            if min(triple('quality'))<1200:
                check = 'quality'
            elif max(abs(x-y) for x,y in zip(triple('front_ms'),triple('rear_ms')))>int(1000*limit):
                check = 'ends'
            elif abs(a-b)<100:
                check = 'alike'
            elif abs(q-a)==abs(q-b):
                check = 'tie'
            else:
                check = 'stay' if abs(q-a)<abs(q-b) else 'switch'
        assert state==check
    out.append(row)
for key in ('direct','centre'):
    print(key,Counter(r[key] for r in out))
with (base/'id-bandcopy-recover-decisions.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(out)

# Post-score localization of the failed quality gate within complete triples.
print('query low, any reference low',Counter(
    (D(original[r['query']]['quality'])<D('1.2'),
     min(D(original[r[k]]['quality']) for k in ('recent','rival'))<D('1.2'))
    for r in out if r['direct']=='quality'))

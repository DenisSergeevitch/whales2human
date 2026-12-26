"""Count support after deleting the matching direction, with fixed histories."""
import csv
from collections import Counter
from decimal import Decimal as D
from pathlib import Path


def read(path):
    return (Path(__file__).parent/path).read_text()


code = read('id_bandcopy_history.py')
env = {'__file__': __file__}
exec(code[:code.index('rows = []')],env)
runs,pulse = env['runs'],env['pulse']
delay,gallery,label = env['delay'],env['gallery'],env['label']
history = list(csv.DictReader(read('id-bandcopy-history-queries.csv').splitlines()))
archived = set(pulse)
for row in csv.DictReader(read('id-bandcopy-recover-features.csv').splitlines()):
    i = int(row['row'])
    if i in archived:
        assert all(pulse[i][k]==v for k,v in row.items())
    else:
        pulse[i] = row


def gate(pair,q,tolerance):
    if pair is None:
        return 'no_pair'
    if label(pair,q)!='outside':
        return 'intermediate'
    if any(i not in pulse for i in (*pair,q)):
        return 'missing'
    records = [pulse[i] for i in (*pair,q)]
    if min(D(r['quality']) for r in records)<D('1.2'):
        return 'quality'
    if max(abs(D(r['front_ms'])-D(r['rear_ms'])) for r in records)>tolerance:
        return 'ends'
    a,b,t = [D(r['spacing_ms']) for r in records]
    if abs(a-b)<D('.100'):
        return 'alike'
    return 'tie' if abs(a-t)==abs(b-t) else 'offer'


rows = []
for r in history:
    if r['label'] not in ('stay','switch','outside'):
        continue
    q = int(r['query'])
    t = D(runs[q]['start'])
    indices = env['groups'][runs[q]['encounter']]
    old = gallery(indices,t)
    assert old==(int(r['recent']),int(r['rival'])) and label(old,q)==r['label']
    panel = 'natural' if r['label']=='outside' else 'masked'
    if panel=='masked':
        prior = [i for i in indices if D(runs[i]['end'])<t and D(runs[i]['start'])>=t-60]
        remaining = [i for i in prior if delay(i,q)>D('.300')]
        pair = gallery(remaining,t)
        # Reconstruct the frozen pair by reverse scan over the surviving past.
        order = sorted(remaining,key=lambda i:(D(runs[i]['start']),i),reverse=True)
        assert order and len(order)<len(prior)
        assert pair==next(((order[0],j) for j in order if delay(order[0],j)>=1),None)
    else:
        pair = old
    row = dict(panel=panel,field=r['field'],query=q,original=r['label'],
               recent=pair[0] if pair else '',rival=pair[1] if pair else '',
               status=label(pair,q),extra=int(bool(pair and set((*pair,q))-archived)))
    for k,tol in [('direct',D('.1')),('centre',D('.2'))]:
        row[k] = gate(pair,q,tol)
        row[k+'_prior_offer'] = int(r[k] in ('stay','switch'))
    rows.append(row)

out = []
for panel,total in [('masked',101),('natural',12)]:
    sample = [r for r in rows if r['panel']==panel]
    assert len(sample)==total
    for field in ['all']+sorted(set(r['field'] for r in sample)):
        x = [r for r in sample if field=='all' or r['field']==field]
        outside = [r for r in x if r['status']=='outside']
        for k in ('direct','centre'):
            counts = Counter(r[k] for r in x)
            y = [r for r in outside if r[k]=='offer']
            def distinct(group):
                return len({(r['recent'],r['rival']) for r in group})
            out.append(dict(panel=panel,field=field,rule=k,n=len(x),
                            **{state:counts[state] for state in
                               ('no_pair','intermediate','missing','quality','ends','alike','tie','offer')},
                            outside=len(outside),pairs=distinct(outside),offer_pairs=distinct(y),
                            recovered_used=sum(r['extra'] for r in outside),
                            prior_offers=sum(r[k+'_prior_offer'] for r in x),
                            prior_outside=sum(r[k+'_prior_offer'] for r in outside),
                            both_offered=sum(r[k+'_prior_offer'] for r in y)))
            print(*out[-1].values())
for key,records in [('queries',rows),('counts',out)]:
    with Path(__file__).with_name(f'id-bandcopy-mask-{key}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)

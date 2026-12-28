"""Compare direction assignment on two references fixed entirely from prior runs."""
import csv
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from hashlib import sha256

# Files from 134c8a46e5189ab56f957459d065f6b47d9ef5fd.
pinned = {
    'hawaii-codas.csv': '04df1e8bec4fb3bce690b22d05907c230fab2968a7a2e4c9f48d2c12a0f99ba0',
    'hawaii-codas-encounters.csv': '5967a39e721ffb9d7ab20a0d706ecfa26fd75d4eb28d6e7bb45540c433f7ea66',
    'who-clicks/codas-voices.csv': '879389406673e17bd6e079bd2721025f433a3f36cd6bd66ad8345a7f4e9d59dc',
}
TEST = {'1706-41','1706-77','1706-121','1706-168','1705-97','1706-285','1705-264'}


def read(name):
    raw = (Path(__file__).parent / name).read_bytes()
    if sha256(raw).hexdigest() != pinned[name]:
        raise ValueError(f'Input differs from 134c8a46e: {name}')
    data = raw.decode('utf-8')
    return list(csv.DictReader(data.splitlines()))


def write(key,rows):
    with Path(__file__).with_name(f'id-bandcopy-history-{key}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)


field = {r['encounter']:r['field_encounter'] for r in read('hawaii-codas-encounters.csv')}
runs = read('hawaii-codas.csv')
pulse = {int(r['row']):r for r in read('who-clicks/codas-voices.csv')}
groups = defaultdict(list)
for i,r in enumerate(runs):
    if field[r['encounter']]!='1706-58' and not {'endfire','double'}.intersection(r['flags'].split()):
        groups[r['encounter']].append(i)


def delay(i,j):
    return abs(D(runs[i]['delay_ms'])-D(runs[j]['delay_ms']))


def gallery(indices,start):
    prior = sorted((D(runs[i]['start']),i) for i in indices
                   if D(runs[i]['end'])<start and D(runs[i]['start'])>=start-60)
    if not prior:
        return None
    a = prior[-1][1]
    for _,b in reversed(prior):
        if delay(a,b)>=1:
            return a,b
    return None


def decide(pair,j,limit):
    if pair is None:
        return 'no_pair'
    triple = (*pair,j)
    if any(i not in pulse for i in triple):
        return 'missing'
    if any(D(pulse[i]['quality'])<D('1.2') for i in triple):
        return 'quality'
    if any(abs(D(pulse[i]['front_ms'])-D(pulse[i]['rear_ms']))>limit for i in triple):
        return 'ends'
    a,b,q = [D(pulse[i]['spacing_ms']) for i in triple]
    if abs(a-b)<D('.100'):
        return 'alike'
    if abs(q-a)==abs(q-b):
        return 'tie'
    return 'stay' if abs(q-a)<abs(q-b) else 'switch'


def label(pair,j):
    if pair is None:
        return 'none'
    a,b = [delay(i,j) for i in pair]
    if min(a,b)>=1:
        return 'outside'
    if min(a,b)<=D('.300') and max(a,b)>=1:
        return 'stay' if a<b else 'switch'
    return 'intermediate'


rows = []
actions = ('stay','switch')
for enc,indices in groups.items():
    for j in indices:
        if D(runs[j]['likely'])<D('.5'):
            continue
        pair = gallery(indices,D(runs[j]['start']))
        direct = decide(pair,j,D('.100'))
        centre = decide(pair,j,D('.200'))
        assert direct not in actions or direct==centre
        rows.append(dict(field=field[enc],query=j,recent=pair[0] if pair else '',
                         rival=pair[1] if pair else '',direct=direct,centre=centre,
                         label=label(pair,j),query_feature=int(j in pulse)))


def summarize(subset,scope,unit):
    for category in ['all','none','stay','switch','outside','intermediate']:
        x = [r for r in subset if category=='all' or r['label']==category]
        for rule in ('direct','centre','added'):
            if rule=='added':
                x = [r for r in x if r['direct'] not in actions and r['centre'] in actions]
            key = 'centre' if rule=='added' else rule
            counts = Counter(r[key] for r in x)
            issued = [r for r in x if r[key] in actions]
            scored = [r for r in issued if r['label']!='intermediate']
            correct = sum(r[key]==r['label'] for r in scored)
            last = sum(r['label']=='stay' for r in scored)
            yield dict(scope=scope,field=unit,label=category,rule=rule,n=len(x),
                       queries_with_feature=sum(r['query_feature'] for r in x),
                       **{k:counts[k] for k in ('no_pair','missing','quality','ends','alike','tie')},
                       offers=len(issued),holds=len(x)-len(issued),correct=correct,
                       errors=len(scored)-correct,unjudged=len(issued)-len(scored),
                       recent_correct=last,recent_errors=len(scored)-last)


out = list(summarize(rows,'overall',''))
out.extend(summarize([r for r in rows if r['field'] in TEST],'test',''))
for unit in sorted({r['field'] for r in rows}|TEST):
    for scope in ('field','omit'):
        out.extend(summarize([r for r in rows if (r['field']==unit)==(scope=='field')],scope,unit))
assert len(rows)==439 and out[0]['offers']==19 and out[0]['no_pair']==298
assert sum(r['direct'] in actions and r['label']=='switch' for r in rows)==4
write('queries',rows)
write('results',out)

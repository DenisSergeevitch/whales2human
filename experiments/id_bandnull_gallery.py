"""Count exact historical controls. Do not select alternative galleries."""
from decimal import Decimal as D
from pathlib import Path
import csv


def table(name):
    data = (Path(__file__).parent/(name+'.csv')).read_text()
    return list(csv.DictReader(data.splitlines()))


history = table('id-bandcopy-history-queries')
runs = table('hawaii-codas')
voice = {int(r['row']):r for r in table('who-clicks/codas-voices')}
for r in table('id-bandcopy-recover-features'):
    i = int(r['row'])
    if i in voice:
        assert all(r[k]==voice[i][k] for k in r)
    voice[i] = r


def pair(r):
    return int(r['recent']),int(r['rival'])


def query(r):
    return int(r['query'])


def complete(r):
    return all(i in voice for i in (*pair(r),query(r)))


def passes(i):
    return D(voice[i]['quality'])>=D('1.2')


def start(i):
    return D(runs[i]['start'])


outside = [r for r in history if r['label']=='outside']
assert {query(r):pair(r) for r in outside}=={
    query(r):pair(r) for r in table('id-bandcopy-recover-decisions')}
targets = [r for r in outside if complete(r)]
known = [r for r in history if r['label'] in ('stay','switch')]
assert len(outside)==12 and len(targets)==11 and all(map(complete,known))
# Verify the history from run times and direction labels, independently of quality.
eligible = [i for i,r in enumerate(runs) if not {'double','endfire'} & set(r['flags'].split())]
for r in outside+known:
    i = query(r)
    assert i in eligible
    pool = [(start(j),j) for j in eligible if runs[j]['encounter']==runs[i]['encounter']
            and D(runs[j]['end'])<start(i)<=start(j)+60]
    a = max(pool)[1]
    b = max((t,j) for t,j in pool if abs(D(runs[j]['delay_ms'])-D(runs[a]['delay_ms']))>=1)[1]
    assert (a,b)==pair(r)
audit = []
for r in targets:
    i = query(r)
    a,b = pair(r)
    end = D(runs[i]['end'])
    assert start(a)<start(i) and start(b)<start(i)
    # Once i ends, both old references are older than i. If either is still
    # within the lookback then i is too, forcing a different latest member.
    matches = [z for z in known if pair(z)==(a,b)]
    assert all(start(query(z))<=end for z in matches)
    overlap = [z for z in known if set(pair(z)) & {a,b}]
    audit.append(dict(field=r['field'],query=i,recent=a,rival=b,
                      references_pass=int(passes(a) and passes(b)),query_pass=int(passes(i)),
                      matched_before=sum(start(query(z))<start(i) for z in matches),
                      matched_concurrent=sum(start(query(z))>=start(i) for z in matches),
                      same_both=len(matches),same_one=len(overlap)-len(matches),
                      matched_quality=sum(all(passes(j) for j in (a,b,i,query(z))) for z in matches)))


def summary(rs,category,field):
    return dict(category=category,field=field,queries=len(rs),
                galleries=len({pair(r) for r in rs}),
                refs_pass=sum(all(map(passes,pair(r))) for r in rs),
                query_pass=sum(passes(query(r)) for r in rs),
                all_pass=sum(all(map(passes,(*pair(r),query(r)))) for r in rs))


groups = []
for field in ['all','common']+sorted({r['field'] for r in targets}):
    for category,rs in [('outside',targets),('matched',known)]:
        fields = {r['field'] for r in targets} if field=='common' else {field}
        groups.append(summary([r for r in rs if field=='all' or r['field'] in fields],category,field))
for key,rows in [('pairs',audit),('quality',groups)]:
    path = Path(__file__).with_name(f'id-bandnull-gallery-{key}.csv')
    with path.open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)

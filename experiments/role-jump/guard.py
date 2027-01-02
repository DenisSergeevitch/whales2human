"""Rebuild transfer groups and check deployment, link and literal overlap."""
from collections import Counter, defaultdict, namedtuple
import csv
from datetime import datetime
from decimal import Decimal as D, InvalidOperation
from hashlib import sha256
from itertools import pairwise
from math import log
from pathlib import Path
import sys

Event = namedtuple('Event','t role i j tag ici')
TAGS = {tag:datetime.strptime(str(year)+tag[2:5],'%Y%j').date().isoformat()
        for year,tags in [(2014,'sw106a sw114b sw119a'),(2015,'sw061b sw078a sw085a sw090a sw091a sw097a sw100a'),
                          (2016,'sw103a sw115b sw133a sw134a')] for tag in tags.split()}


def read(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig',newline='') as f:
        return {i:{k:v.strip() for k,v in row.items()} for i,row in enumerate(csv.DictReader(f),2)}


def num(s):
    try:
        v = D(s)
        if v.is_finite():
            return v
    except InvalidOperation:
        pass


def unique(table):
    idx = defaultdict(list)
    for i,r in table.items():
        s = r['Date'].replace('/','-').replace('מרץ','03').replace('אפר','04').replace('מאי','05')
        try:
            date = datetime.strptime(s,'%d-%m-%Y').date().isoformat()
        except ValueError:
            continue
        key = num(r['codaNUM2018'])
        if key and key>0 and key==int(key):
            idx[date,key].append(i)
    return {k:x[0] for k,x in idx.items() if len(x)==1}


def unit(day):
    return '2015-03-31' if day=='2015-04-01' else day


def run(rpath,cpath):
    r = read(rpath,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
    c = read(cpath,'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
    pairs = read(Path(__file__).resolve().parents[2]/'tools/coda-pairs.csv',
                 '61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
    edges,ban = defaultdict(list),defaultdict(set)
    for link in pairs.values():
        k = link['table']
        edge = int(link['line']),int(link['other_line'])
        edges[k].append(edge)
        if link['part']=='1':
            ban[k].update(edge)
        if link['click_twice']:
            ban[k].add(int(link['click_twice']))
    a,b = unique(r),unique(c)
    groups = defaultdict(list)
    for key in a.keys() & b.keys():
        i,j = a[key],b[key]
        x,y = r[i],c[j]
        tag,t,role,n = x['Tag'],num(x['TsTo']),num(x['Focal']),num(y['nClicks'])
        if TAGS.get(tag)!=key[0] or t is None or role not in (0,1):
            continue
        if i in ban['S19A'] or j in ban['DominicaCodas'] or n not in range(3,11) or num(x['nClicks'])!=n:
            continue
        cell = key[0],y['Unit'],y['CodaType'],int(n)
        if any(s.upper() in ('','NA','#N/A','NAN','NONE') for s in cell[1:3]):
            continue
        p,q = [tuple(num(row[f'ICI{k}']) for k in range(1,int(n))) for row in (x,y)]
        if all(v and w and min(v,w)>0 and abs(v-w)<=D('.00101') for v,w in zip(p,q)):
            groups[cell].append(Event(t,role,i,j,tag,q))
    print('linked cells',sum(map(len,groups.values())),len(groups))
    eligible = {}
    for k,g in groups.items():
        if len(g)<10 or len({e.role for e in g})<2 or len({e.t for e in g})!=len(g):
            continue
        z = [log(float(sum(e.ici))) for e in g]
        if sum((v-sum(z)/len(z))**2 for v in z)>1e-18:
            eligible[k] = sorted(g)
    winners = {}
    for k in sorted(eligible,key=lambda k:(-len(eligible[k]),k)):
        winners.setdefault(k[0],k)
    extra = sorted(set(eligible)-set(winners.values()))
    events = [e for g in eligible.values() for e in g]
    blocked = set()
    for name,table,attr in [('S19A',r,'i'),('DominicaCodas',c,'j')]:
        ids = {getattr(e,attr):e for e in events}
        assert len(ids)==len(events)
        internal = [(i,j) for i,j in edges[name] if i in ids and j in ids]
        blocked.update(ids[v] for edge in internal for v in edge)
        print(name,'links',len(internal),'duplicate rows',len(ids)-len({tuple(table[i].values()) for i in ids}))
    print('events, eligible, extra, repeated tag-time-intervals, repeated intervals',len(events),
          len(eligible),len(extra),len(events)-len({(e.tag,e.t,e.ici) for e in events}),len(events)-len({e.ici for e in events}))
    totals = defaultdict(Counter)
    for k in extra:
        day = k[0]
        train = [j for d,j in winners.items() if unit(d)!=unit(day)]
        pool = {e for j in train for e in eligible[j]}
        known = k[2] in {j[2] for j in train}
        g = eligible[k]
        retained = [(x,y) for x,y in pairwise(g) if not blocked.intersection((x,y))]
        used = {e for p in retained for e in p}
        assert not {e.tag for e in used} & {e.tag for e in pool}
        seen = {e.ici for e in pool}
        counts = Counter(groups=1,events=len(g),used=len(used),pairs=len(retained),
                         switches=sum(x.role!=y.role for x,y in retained),ici_overlap=sum(e.ici in seen for e in used))
        for scope in (day,'total','seen' if known else 'unseen'):
            totals[scope].update(counts)
    print('extra dates tags units types',len({k[0] for k in extra}),len({eligible[k][0].tag for k in extra}),
          len({unit(k[0]) for k in extra}),len({k[2] for k in extra}))
    for scope in sorted(totals):
        print(scope,dict(totals[scope]))


if __name__ == '__main__':
    run(*map(Path,sys.argv[1:]))

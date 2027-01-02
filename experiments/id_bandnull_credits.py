"""Fixed-row linkage audit. No rewriting source measurements or rerunning decisions."""
import csv
from collections import Counter, defaultdict
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
root, ledger = map(Path,sys.argv[1:])
pinned = {'pulse_portability.py': '6103bd0803efbabf09cc2bc8ec9099e52b3e11047cd8ff545b9f47c948129f04', 'id-offerstable-queries.csv': 'c4859878e435ef8f389be4e15e67be034dc8e43b22db98334488d73ffdf1ed39'}


def verified(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest
    with path.open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))


def archived(name):
    raw = (here/name).read_bytes()
    assert sha256(raw).hexdigest() == pinned[name]
    return raw.decode()


pairs = verified(ledger,'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b')
sfile = root/'S19A/retagged.csv'
s = verified(sfile,'17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856')
d = verified(root/'S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
table = {'S19A':s,'DominicaCodas':d}
tag = {r['codaNUM2018']:r for r in s}
cat = {r['codaNUM2018']:r for r in d}
assert len(tag)==len(s) and len(cat)==len(d)


def date(r):
    return datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date().isoformat()


def key(r):
    n = int(r['nClicks'])
    return date(r),tuple(round(float(r[f'ICI{k}'] or 0),4) for k in range(1,n)) if 3<=n<=10 else ()


copies = Counter(map(key,d))
allrows = {}
for i,r in cat.items():
    day,g = key(r)
    u,k,w = r['Unit'],r['CodaType'].upper(),r['IDN']
    if (g and min(g)>0 and round(float(r['Duration']),4)>0 and copies[day,g]==1 and
        len(u)==1 and u.isalpha() and k and 'NOISE' not in k and len(w)==4 and w.isdigit() and int(w)>0):
        allrows[i] = day,u,k,len(g)+1,w
archive = csv.DictReader(archived('id-offerstable-queries.csv').splitlines())
assert Counter(allrows.values())==Counter((r['day'],r['unit'],r['kind'],int(r['n']),r['name']) for r in archive)
panels = dict(offers=set(allrows),late5={i for i,(day,u,k,n,w) in allrows.items()
                                      if day>'2010-12-31' and k=='5R1' and n==5},
              J={i for i,(day,u,k,n,w) in allrows.items() if day>'2010-12-31' and
                 u=='J' and k=='1+1+3' and n==5 and w in {'5981','5987'}},
              April={i for i,(day,u,k,n,w) in allrows.items() if day=='2014-04-16' and
                     w in {'5719','5720'} and (u,k,n) in {x[1:4] for x in allrows.values() if x[0]=='2015-03-02'}},
              March={i for i,v in allrows.items() if v[0]=='2015-03-02'})
print({k:len(v) for k,v in panels.items()})
assert list(map(len,panels.values()))==[2676,200,67,47,333]

# Reuse pinned prior linkage only.
pp = {'__name__':'prior'}
exec(archived('pulse_portability.py'),pp)
sys.argv = [sys.argv[0],str(sfile)]
old = [(a.line,b.line) for x,y in pp['load']()[0] for a,b in pp['linked'](x,y)[1]]
assert len(old)==305


def graph(name,edges):
    links = defaultdict(set)
    for a,b in edges:
        ra,rb = table[name][a-2],table[name][b-2]
        i,j = ra['codaNUM2018'],rb['codaNUM2018']
        links[i].add(j)
        links[j].add(i)
    groups = {}
    for i in links.keys()|panels['offers']:
        if i in groups:
            continue
        pending,group = [i],{i}
        while pending:
            for j in links[pending.pop()]-group:
                pending.append(j)
                group.add(j)
        for j in group:
            groups[j] = frozenset(group)
    return groups


graphs = {'prior':graph('S19A',old)}
for name in table:
    for mode in ('whole','all'):
        edges = [(int(r['line']),int(r['other_line'])) for r in pairs if r['table']==name
                 and (mode=='all' or r['part']=='0')]
        graphs[name+'_'+mode] = graph(name,edges)


def focal(i):
    return tag.get(i,{}).get('Focal','')


def credit(component):
    return sum(focal(i)=='1.0' for i in component)>1


records = []
for name,groups in graphs.items():
    for label,panel in panels.items():
        seen = {groups[i] for i in panel}
        dates = [{date(cat[i] if i in cat else tag[i]) for i in g} for g in seen]
        linked = {i for i in panel if len(groups[i])>1}
        disputed = {i for i in panel if focal(i)=='1.0' and credit(groups[i])}
        base = {i for i in panel if focal(i)=='1.0' and credit(graphs['prior'][i])}
        records.append(dict(graph=name,panel=label,n=len(panel),linked=len(linked),components=len(seen),
                        multiple=sum(len(g&panel)>1 for g in seen),
                        different_names=sum(len({cat[i]['IDN'] for i in g&panel})>1 for g in seen),
                        cross_date=sum(len(days)>1 for days in dates),dual_rows=len(disputed),
                        gained=len(disputed-base),lost=len(base-disputed),
                        unknown_other=sum(any(not focal(j) for j in groups[i]-{i}) for i in linked),
                        changed=sum(groups[i]!=graphs['prior'][i] for i in panel)))
all_ids = panels['offers']
new = graphs['S19A_whole']
for name,graph_ in graphs.items():
    if name!='prior':
        assert all(graph_[i]&all_ids==new[i]&all_ids for i in all_ids)
added = {new[i] for i in all_ids if credit(new[i]) and not credit(graphs['prior'][i])}
print('new dual components',Counter(tuple(sorted(allrows[j] for j in c&all_ids)) for c in added))
print('changed J',Counter(allrows[i] for i in panels['J'] if new[i]!=graphs['prior'][i]))
with (here/'id-bandnull-credits.csv').open('w',newline='') as f:
    out = csv.DictWriter(f,fieldnames=records[0],lineterminator='\n')
    out.writeheader()
    out.writerows(records)

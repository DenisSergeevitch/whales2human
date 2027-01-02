"""Independent T-3183 S01 exact expectations with T-3074 event provenance."""
from collections import Counter, defaultdict
import csv
from datetime import datetime
from decimal import Decimal as D, ROUND_HALF_UP
from fractions import Fraction as F
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import sys


def read(path,sha,normalize=False):
    data = Path(path).read_bytes()
    if normalize:
        data = data.replace(b'\r\n',b'\n').rstrip()+b'\n'
    assert sha256(data).hexdigest()==sha
    return list(csv.DictReader(data.decode('utf-8-sig').splitlines()))


raw = read(sys.argv[1],'53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45')
ledger = read(sys.argv[2],'61ef598949fd2ba1bf3dacbc674aa67f7cd0dfe9d4046959bfd87bea0fb45c8b',True)
bad = {'','na','#n/a','noise','-noise'}
data = {}
for i,row in enumerate(raw,2):
    date = row['Date'].strip()
    day = datetime.strptime(date.replace('-','/'),'%d/%m/%Y').date().isoformat()
    clan,kind,unit,name = [row[k].strip() for k in ('Clan','CodaType','Unit','IDN')]
    n = D(row['nClicks'])
    if not (3<=n<=10 and int(n)==n) or {clan.lower(),kind.lower()} & bad:
        continue
    gaps = tuple(D(row['ICI'+str(j)]) for j in range(1,int(n)))
    if not all(x.is_finite() and x>=D('.015') for x in gaps):
        continue
    bin10 = int((sum(gaps)*100).to_integral_value(rounding=ROUND_HALF_UP))
    data[i] = (day,'/' in date,(clan,kind,int(n),bin10,unit,name),gaps)
assert len(data)==8670
direct,drop = set(),set()
roots = {i:i for i in range(2,len(raw)+2)}


def root(i):
    while roots[i]!=i:
        i = roots[i]
    return i


for r in ledger:
    if r['table']!='DominicaCodas':
        continue
    a,b = sorted((int(r['line']),int(r['other_line'])))
    assert r['part']=='0' and raw[a-2]['Date'].replace('-','/')==raw[b-2]['Date'].replace('-','/')
    assert (a,b) not in direct and (not r['click_twice'] or int(r['click_twice']) in (a,b))
    direct.add((a,b))
    drop.add(int(r['click_twice'] or b))
    roots[root(b)] = root(a)
assert len(direct)==448
assert {root(i) for i in roots if i not in drop}=={root(i) for i in roots}
assert len({root(i) for i in roots})==len(roots)-len(drop)
print('direct, removed, admitted removed',len(direct),len(drop),len(drop & data.keys()))


def named(x):
    return x not in ('','0')


def partition(a,b):
    if not named(a) and not named(b):
        return 'zero'
    if not named(a) or not named(b):
        return 'mixed'
    return 'same_nonzero' if a==b else 'different_nonzero'


def calculate(level,scope,removed):
    groups = defaultdict(list)
    for i,(day,slash,key,vec) in data.items():
        name = key[-1]
        if removed and i in drop:
            continue
        if level>=5 and key[4].lower() in bad or level==6 and not name:
            continue
        if scope=='slash' and not slash or scope=='nonzero' and not named(name):
            continue
        if scope=='zero' and named(name):
            continue
        if scope=='single' and not (len(name)==4 and name.isdigit() and name not in ('0000','9999')):
            continue
        groups[key[:level]].append(i)
    slots = {}
    retained = []
    for group in groups.values():
        sizes = Counter(data[i][0] for i in group)
        if len(sizes)<2 or max(sizes.values())<2:
            continue
        retained.append(len(group))
        near = set()
        same = []
        for i,j in combinations(group,2):
            if data[i][0]==data[j][0]:
                same.append((i,j))
            if all(abs(a-b)<=D('.002') for a,b in zip(data[i][3],data[j][3])):
                near.add((i,j))
        prob = F(len(near),comb(len(group),2))
        assert len(same)==sum(comb(n,2) for n in sizes.values())
        for k in same:
            slots[k] = (int(k in near),prob)
    return slots,retained


def summary(slots,keys):
    n = len(keys)
    hits = sum(slots[k][0] for k in keys)
    exp = sum((slots[k][1] for k in keys),F())
    return dict(pairs=n,hits=hits,expected=exp,
                direct=sum(k in direct for k in keys),
                direct_hits=sum(slots[k][0] for k in keys if k in direct),
                event_hits=sum(slots[i,j][0] for i,j in keys if root(i)==root(j)),
                hit_events=len({root(i) for i,j in keys if root(i)==root(j) and slots[i,j][0]}))


totals,detail,losses = [],[],[]
checks = {('slash',4):(5516,307,86,12876,108),('all',4):(7280,358,95,22150,492),
          ('all',5):(5729,583,93,18052,262),('all',6):(4271,577,91,9574,122)}
for scope in ('slash','all','nonzero','zero','single'):
    for level in ([4] if scope=='slash' else [4,5,6] if scope=='all' else [4,6]):
        desc = dict(scope=scope,panel={4:'base',5:'unit',6:'unit_idn'}[level])
        old,sizes = calculate(level,scope,False)
        new,smaller = calculate(level,scope,True)
        assert new.keys()<=old.keys() and all(old[k][0]==v[0] for k,v in new.items())
        frozen = {k:v for k,v in old.items() if root(k[0])!=root(k[1])}
        matched = {k:old[k] for k in new}
        assert matched.keys()==new.keys() and matched.keys()<=frozen.keys()
        for stage,slots,counts in [('original',old,sizes),('fixed_slots',frozen,sizes),
                                   ('same_slots',matched,sizes),('one_row',new,smaller)]:
            parts = defaultdict(list)
            days = set()
            for i,j in slots:
                day = data[i][0]
                days.add(day)
                if scope=='all':
                    label = partition(data[i][2][-1],data[j][2][-1])
                    for d,s in [(day,label),(day,'all'),('all',label)]:
                        parts[d,s].append((i,j))
            for (day,label),keys in sorted(parts.items()):
                detail.append(dict(**desc,stage=stage,date=day,idn=label,**summary(slots,keys)))
            stat = summary(slots,slots.keys())
            n = stat['pairs']
            if stage=='original' and (scope,level) in checks:
                assert (sum(counts),len(counts),len(days),n,stat['hits'])==checks[scope,level],(desc,stat,len(days))
            if stage=='original' and (scope,level) in checks:
                expected_pct = {('slash',4):0.327,('all',4):0.478,('all',5):0.925,('all',6):0.884}
                assert round(100*float(stat['expected'])/n,3)==expected_pct[scope,level]
            assert len(days)>=5
            totals.append(dict(**desc,stage=stage,panel_rows=sum(counts),panels=len(counts),
                dates=len(days),**stat,observed_pct=F(100*stat['hits'],n),null_pct=100*stat['expected']/n,
                excess_pp=100*(stat['hits']-stat['expected'])/n))
        categories = defaultdict(list)
        for k in old:
            label = ('retained' if k in new else 'direct' if k in direct else
                     'other_removed_endpoint' if set(k)&drop else 'unsupported_panel')
            categories[label].append(k)
        for label,keys in sorted(categories.items()):
            losses.append(dict(**desc,category=label,**summary(old,keys)))
for stem,rows in [('summary',totals),('days',detail),('losses',losses)]:
    with Path(__file__).with_name('id-bandnull-coincide-'+stem+'.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(float(v),10) if isinstance(v,F) else v for k,v in row.items()})

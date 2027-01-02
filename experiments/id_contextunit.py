"""Aggregate recorded-unit evidence for S24G calls with no individual label."""
from collections import Counter, defaultdict
import csv
from datetime import date, datetime, timedelta
from hashlib import sha256
from pathlib import Path
import sys

import openpyxl

root = Path(sys.argv[1])
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here/'unit-drift'))
from association import rows, SHA

data = rows(root/'S24G/gero2016_identity_cues_ici.xlsx',
            '832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc')
path = root/'S01/DominicaCodas.csv'
assert sha256(path.read_bytes()).hexdigest()=='53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45'


def key(r, workbook=True):
    d = (date(1899,12,30)+timedelta(days=int(r['Date'])) if workbook else
         datetime.strptime(r['Date'].replace('-','/'),'%d/%m/%Y').date())
    return (d, int(r['nClicks']), round(float(r['Length' if workbook else 'Duration']),4),
            tuple(round(float(r[f'ICI{i}'] or 0),4) for i in range(1,10)))


lookup = defaultdict(list)
with path.open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        if r['Date'][-4:]<='2010':
            lookup[key(r,False)].append(r)
keys = Counter(map(key,data))
unknown = Counter()
named = Counter()
units = defaultdict(set)
letters = defaultdict(set)
checks = Counter()
extra = Counter()
codes = defaultdict(set)
for r in data:
    k = key(r)
    d,u = k[0],int(r['Unit'])
    units[d].add(u)
    s = str(r['WhaleID'])
    if s=='0':
        unknown[d,u]+=1
    elif len(s)==4 and s.isdigit():
        named[d,u]+=1
    if keys[k]!=1 or len(lookup[k])!=1:
        checks['ambiguous']+=1
        checks['ambiguous_unknown']+=int(s=='0')
        continue
    a = lookup[k][0]
    checks['linked']+=1
    checks['numeric_disagreement']+=int(u!=int(a['UnitNum']))
    letters[u].add(a['Unit'])
    codes[u].add(int(a['UnitNum']))
    if s=='0':
        extra[d,u,a['IDN']]+=1
        checks['unknown_linked']+=1
        checks['unknown_S01_name']+=int(a['IDN'] not in ('','0'))
print('S01',dict(checks),sorted((u,sorted(v)) for u,v in letters.items()))
assert unknown.total()==2415 and all(len(v)==1 for v in letters.values())
letter = {u:next(iter(v)) for u,v in letters.items()}
assert len(set(letter.values()))==len(letter)
directory = root/'independentset'
roster = defaultdict(set)
for r in rows(directory/'units.xlsx',SHA[1]):
    if r['Social Unit'] not in (None,'None'):
        roster[str(r['Individual'])].add(r['Social Unit'])
print('S24G to S01 number', sorted((u,sorted(v)) for u,v in codes.items()))
print('additional S01 labels, post hoc roster audit')
totals = Counter()
for (d,u,s),n in extra.items():
    if s=='0':
        continue
    status = ('qualified' if not (s.isdigit() and len(s)==4) else
              'unmapped' if len(roster[s])!=1 else
              'agree' if letter[u] in roster[s] else 'different')
    totals[status]+=n
print(dict(totals))
photos = defaultdict(set)
clusters = defaultdict(set)
pix = Counter()
for r in rows(directory/'photo.xlsx',SHA[0]):
    d = r['DateTime'].date()
    s = str(r['IDN'])
    if d not in units or r['Class']=='M' or not s.isdigit() or int(s)<=0:
        continue
    pix['eligible']+=1
    if len(roster[s])!=1:
        pix['unmapped']+=1
        continue
    v = next(iter(roster[s]))
    photos[d].add(v)
    c = str(r['Cluster'])
    if c.isdigit() and int(c)>0:
        clusters[d,c].add(v)
print('Pix on panel dates',dict(pix))
out = []
for merge in (False,True):
    def group(u):
        return 'F' if merge and u=='U' else u

    multi = Counter(d for (d,c),v in clusters.items() if len(set(map(group,v)))>1)
    summary = defaultdict(list)
    for (d,u),n in sorted(unknown.items()):
        focus = group(letter[u])
        seen = set(map(group,photos[d]))
        status = ('none' if not seen else 'other_only' if focus not in seen else
                  'same_only' if len(seen)==1 else 'both')
        flags = dict(mixed=len({group(letter[x]) for x in units[d]})>1,
                     no_named_peer=not any(named[d,x] for x in units[d] if group(letter[x])==focus),
                     mixed_cluster=multi[d]>0,other_in_photo=bool(seen-{focus}))
        for label in ['all',status,letter[u]]+[k for k,v in flags.items() if v]:
            summary[label].append((d,u))
        out.append(dict(merge_FU=int(merge),day=d,unit=letter[u],unknown=n,
                        photos=status,**{k:int(v) for k,v in flags.items()}))
    print('merge FU',merge,'multi clusters on unknown days',sum(multi[d] for d in {d for d,u in unknown}))
    print('panel rows days units original_unit_days')
    for label,items in sorted(summary.items()):
        print(label,sum(unknown[k] for k in items),len({d for d,u in items}),
              len({group(letter[u]) for d,u in items}),len(items))
with (here/'id-contextunit-days.csv').open('w',newline='') as f:
    w = csv.DictWriter(f,fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)

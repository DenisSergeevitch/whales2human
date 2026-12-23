"""Audit event and wearer linkage across versions. No acoustic scoring."""
from collections import defaultdict, Counter
import csv
from datetime import datetime,date
from hashlib import sha256
from pathlib import Path
import sys

here = Path(__file__).resolve().parent
base = Path(sys.argv[1])
def check(p,h):
    f = base/p
    if sha256(f.read_bytes()).hexdigest()!=h:
        raise ValueError(f)
    return f

def read(p,h,k):
    with check(p,h).open(encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    out = {r[k]:r for r in rows}
    assert len(out)==len(rows)
    return out

tag = read('S19A/retagged.csv','17b37605e56a21fb96bff301a2d43c4139693f7def23d4e3801d046026069856','codaNUM2018')
s = read('S01/DominicaCodas.csv','53dd44fbfb0040da93656aa44883954f3abe18dd6539e90c625af86a96db6b45','codaNUM2018')
md = read('S58B/codamd.csv','e3fc6b402eeafa94a168ed215255255ed3d3acbeef2d65abe54312526b42a899','codanum')
sp = read('S58B/codasp.csv','770af6f8057d6b88ccbf18b815015955795cbd7b20ae65733153d28cf117cb5b','codanum')
print('tables and keys',len(tag),len(s),len(md),len(sp),len(md.keys()-tag.keys()),len(md.keys()-s.keys()))
print('spectral tables disagreement',len(md.keys()^sp.keys()),{k:sum(md[i][k]!=sp[i][k] for i in md.keys()&sp.keys()) for k in ('whale','focal','codatype','handv')})
def day(r):
    return datetime.strptime(r['Date'].replace('מרץ','03').replace('מאי','05').replace('/','-'),'%d-%m-%Y').date().isoformat()
def focal(r):
    return r['Focal']=='1.0' and r['Whale']=='1'
def named(r):
    return focal(r) and r['IDN'] not in ('','0','9999') and r['Name'] not in ('','UNID')
def match(i,r):
    return (i in md and i in sp and md[i]['focal']==sp[i]['focal']=='True'
            and md[i]['whale']==sp[i]['whale']==r['Name']
            and abs(float(md[i]['Duration'])-float(r['Duration']))<=.001 and named(r))
def cat(i,r):
    return (i in s and s[i]['IDN']==r['IDN'] and day(s[i])==day(r)
           and s[i]['nClicks']==r['nClicks'] and abs(float(s[i]['Duration'])-float(r['Duration']))<=.001)
dial = check('S01/sperm-whale-dialogues.csv','1856c8bf915cc5ae6f928aaa2036cbbc6ad8840bb6e4f6a96aaeb96953215da2')
with dial.open() as f:
    dialogues = list(csv.DictReader(f))
dates = defaultdict(set)
for r in tag.values():
    dates[r['REC']].add(day(r))
assert all(len(v)==1 for v in dates.values())
print('dialogue',len(dialogues),'without REC day',sum(r['REC'] not in dates for r in dialogues))
def feat(r):
    n = int(r['nClicks'])
    return (n, tuple([float(r['Duration'])]+[float(r[f'ICI{j}']) for j in range(1,n)]))
pool = defaultdict(list)
for r in dialogues:
    n,v = feat(r)
    pool[n].append((v,(r['REC'],float(r['TsTo'])),r['Whale']))
out = []
for i in md:
    n,u = feat(s[i])
    global_hits = [(k,role) for v,k,role in pool[n] if all(abs(a-b)<=.001 for a,b in zip(u,v))]
    hits = [(k,role) for k,role in global_hits if day(s[i]) in dates.get(k[0],set())]
    unique = {k for k,role in hits}
    roles = {role for k,role in hits}
    agreed = ''
    if i in tag and len(unique)==1:
        rec,ts = next(iter(unique))
        agreed = int(rec==tag[i]['REC'] and abs(ts-float(tag[i]['TsTo']))<=.001)
    group = 'unlinked' if i not in tag else 'blank' if not md[i]['whale'] else 'control'
    out.append(dict(codanum=i,group=group,blank=int(not md[i]['whale']),idn=s[i]['IDN'],day=day(s[i]),
                    clicks=n,all_matches=len({k for k,role in global_hits}),matched=len(unique),rows=len(hits),
                    role='|'.join(sorted(roles)),same_event=agreed,
                    rec=next(iter(unique))[0] if len(unique)==1 else ''))
for g in ['control','blank','unlinked']:
    a = [r for r in out if r['group']==g]
    print(g,len(a),'any date',Counter(min(2,r['all_matches']) for r in a),
          'same day',Counter(min(2,r['matched']) for r in a),'agreement',
          Counter((r['same_event'],r['role']) for r in a if r['matched']==1))
    if g=='blank':
        print(Counter((r['idn'],min(2,r['matched']),r['same_event']) for r in a))
print('missing keys',[(r['codanum'],r['idn'],r['clicks'],r['blank'],r['matched']) for r in out if r['group']=='unlinked'])
for expand in [False,True]:
    history = defaultdict(set)
    for r in out:
        i = r['codanum']
        if (i in tag and match(i,tag[i]) and cat(i,tag[i])) or (expand and r['idn'] not in ('0','9999')):
            history[r['idn']].add(r['day'])
    print('expanded',expand,len(history),sorted((n,len(t)) for n,t in history.items() if len(t)>1))
with (here/'id-sourceconflict-links.csv').open('w',newline='') as f:
    w = csv.DictWriter(f, fieldnames=out[0],lineterminator='\n')
    w.writeheader()
    w.writerows(out)
# Post hoc diagnostic. Never use wearer ID as independent evidence.
prefix_day = defaultdict(set)
index = defaultdict(set)
for i,r in tag.items():
    prefix_day[r['Tag']].add(day(r))
    if named(r):
        index[r['Tag'],r['IDN']].add(i)
assert all(len(v)==1 for v in prefix_day.values())
assert all(r['REC'][:6] in prefix_day for r in dialogues)
for r in out:
    i = r['codanum']
    n,u = feat(s[i])
    matched = [(k,role) for v,k,role in pool[n] if r['day'] in prefix_day[k[0][:6]]
               and all(abs(a-b)<=.001 for a,b in zip(u,v))]
    linked = {k for k,role in matched if index[k[0][:6],r['idn']]-{i}}
    agree = ''
    if i in tag and len(linked)==1:
        rec,ts = next(iter(linked))
        same = abs(ts-float(tag[i]['TsTo']))<=.001
        agree = 'exact' if same and rec==tag[i]['REC'] else 'prefix' if same and rec[:6]==tag[i]['Tag'] else 'other'
    r.update(prefix=len({k for k,role in matched}),conditioned=len(linked),check=agree,
             conditional_role='|'.join(sorted({role for k,role in matched if k in linked})),
             conditional_rec=next(iter(linked))[0] if len(linked)==1 else '')
for g in ['control','blank','unlinked']:
    a = [r for r in out if r['group']==g]
    print('post',g,'prefix',Counter(min(2,r['prefix']) for r in a),
          'with ID',Counter(min(2,r['conditioned']) for r in a),
          'unique',Counter((r['check'],r['conditional_role']) for r in a if r['conditioned']==1))
print('missing',[(r['codanum'],r['conditional_rec'],r['conditional_role']) for r in out if r['group']=='unlinked'])
with (here/'id-sourceconflict-tag.csv').open('w',newline='') as f:
    fields = ['codanum','group','prefix','conditioned','check','conditional_role','conditional_rec']
    w = csv.DictWriter(f, fieldnames=fields,lineterminator='\n',extrasaction='ignore')
    w.writeheader()
    w.writerows(out)

"""Audit event and wearer linkage across versions. No acoustic scoring."""
from collections import defaultdict, Counter
import csv
from datetime import datetime
from statistics import median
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
    out.append(dict(codanum=i,group=group,idn=s[i]['IDN'],day=day(s[i]),
                    all_matches=len({k for k,role in global_hits}),matched=len(unique),
                    role='|'.join(sorted(roles)),same_event=agreed,
                    timing=unique,possible=global_hits))
for g in ['control','blank','unlinked']:
    a = [r for r in out if r['group']==g]
    print(g,len(a),'any date',Counter(min(2,r['all_matches']) for r in a),
          'same day',Counter(min(2,r['matched']) for r in a),'agreement',
          Counter((r['same_event'],r['role']) for r in a if r['matched']==1))
    if g=='blank':
        print(Counter((r['idn'],min(2,r['matched']),r['same_event']) for r in a))
for expand in [False,True]:
    history = defaultdict(set)
    for r in out:
        i = r['codanum']
        if (i in tag and match(i,tag[i]) and cat(i,tag[i])) or (expand and r['idn'] not in ('0','9999')):
            history[r['idn']].add(r['day'])
    print('expanded',expand,len(history),sorted((n,len(t)) for n,t in history.items() if len(t)>1))
# Post hoc diagnostic. Never use wearer ID as independent evidence.
prefix_day = defaultdict(set)
index = defaultdict(set)
for i,r in tag.items():
    prefix_day[r['Tag']].add(day(r))
    if named(r):
        index[r['Tag'],r['IDN']].add(i)
assert all(len(v)==1 for v in prefix_day.values())
assert all(r['REC'][:6] in prefix_day for r in dialogues)
included = Counter()
for r in out:
    i = r['codanum']
    matched = [(k,role) for k,role in r.pop('possible') if r['day'] in prefix_day[k[0][:6]]]
    linked = {k for k,role in matched if index[k[0][:6],r['idn']]-{i}}
    if r['group']=='control':
        loose = {k for k,role in matched if index[k[0][:6],r['idn']]}
        if len(loose)==1:
            rec,ts = next(iter(loose))
            included['unique'] += 1
            included['exact'] += int(rec==tag[i]['REC'] and abs(ts-float(tag[i]['TsTo']))<=.001)
    agree = ''
    if i in tag and len(linked)==1:
        rec,ts = next(iter(linked))
        same = abs(ts-float(tag[i]['TsTo']))<=.001
        agree = 'exact' if same and rec==tag[i]['REC'] else 'prefix' if same and rec[:6]==tag[i]['Tag'] else 'other'
    r.update(prefix=len({k for k,role in matched}),conditioned=len(linked),check=agree,
             conditional_role='|'.join(sorted({role for k,role in matched if k in linked})),
             conditional=linked)
for g in ['control','blank','unlinked']:
    a = [r for r in out if r['group']==g]
    print('post',g,'prefix',Counter(min(2,r['prefix']) for r in a),
          'with ID',Counter(min(2,r['conditioned']) for r in a),
          'unique',Counter((r['check'],r['conditional_role']) for r in a if r['conditioned']==1))
print('including current key',dict(included))

# Clock comparison only after the two candidate sets are frozen.
def check_clock(delta,rec,t):
    if abs(delta)>.001:
        return 'offset'
    if rec==t['REC']:
        return 'same_REC'
    return 'same_tag' if rec[:6]==t['Tag'] else 'other_tag'


shift = 7446.3355
deltas = defaultdict(list)
prefix_only = Counter()
partner = set()
aggregate = Counter()
for r in out:
    i = r['codanum']
    n,u = feat(s[i])
    for mode in ('timing','conditional'):
        hits = r[mode]
        category = ('none','one','multiple')[min(2,len(hits))]
        raw = corrected = 'unverified'
        if len(hits)==1 and i in tag:
            rec,ts = next(iter(hits))
            t = tag[i]
            dt = ts-float(t['TsTo'])
            raw = check_clock(dt,rec,t)
            corrected = check_clock(dt - (shift if t['Tag']=='sw133a' else 0),rec,t)
            if r['group']=='control':
                if raw=='same_tag':
                    prefix_only[t['Tag']] += 1
                if rec==t['REC']:
                    deltas[mode,t['Tag']].append(dt)
                if corrected=='offset':
                    assert mode=='timing' and i=='7644'
                    assert t['Tag']=='sw091b' and rec[:6]=='sw091a' and r['role']=='2'
                    partner = {j for j,z in tag.items() if z['REC']==rec and
                               abs(float(z['TsTo'])-ts)<=.001}
                    assert len(partner)==1
                    gaps = feat(t)[1][1:]
                    keyed = [z for z in dialogues if z['REC']==t['REC']
                             and abs(float(z['TsTo'])-float(t['TsTo']))<=.001]
                    assert len(keyed)==1 and feat(keyed[0])==feat(t)
                    print('partner A-B seconds',round(dt,6),'residual vs 2000.202',round(dt-2000.202,6),
                          'click counts keyed/catalogue',len(gaps)+1,n,'shortest gap ms',min(gaps)*1000)
                    assert gaps[:2]+gaps[3:]==u[1:]
                    corrected = 'partner_unresolved'
        aggregate[mode,r['group'],category,raw,corrected] += 1
print('prefix only',dict(prefix_only))
for mode in ('timing','conditional'):
    v = deltas[mode,'sw133a']
    print(mode,'sw133a N/min/median/max',len(v),*[round(f(v),7) for f in (min,median,max)],
          'within 1 ms raw/corrected',sum(abs(x)<=.001 for x in v),sum(abs(x-shift)<=.001 for x in v))
    others = [x for (m,t),a in deltas.items() if m==mode and t!='sw133a' for x in a]
    print(mode,'other same-REC N/max absolute lag',len(others),round(max(map(abs,others)),7))
assert partner
def anchors(name):
    return [r for i,r in tag.items() if r['Tag']==name and i!='7644' and i not in partner
            and int(r['nClicks'])>=4]
links = [(a,b) for a in anchors('sw091a') for b in anchors('sw091b')
         if a['nClicks']==b['nClicks'] and
         all(abs(x-y)<=.002 for x,y in zip(feat(a)[1][1:],feat(b)[1][1:]))]
left,right = [Counter(pair[k]['codaNUM2018'] for pair in links) for k in (0,1)]
lags = [float(a['TsTo'])-float(b['TsTo']) for a,b in links
        if left[a['codaNUM2018']]==right[b['codaNUM2018']]==1]
print('091 held-pair-out A-B N/min/median/max',len(lags),*[round(f(lags),7) for f in (min,median,max)])
with (here/'id-sourceconflict-counts.csv').open('w',newline='') as f:
    w = csv.writer(f,lineterminator='\n')
    w.writerow(['lookup','group','candidates','raw','corrected','count'])
    for keys,count in sorted(aggregate.items()):
        w.writerow([*keys,count])

# Additional coverage check, ordered within REC and role, no onset threshold.
by_key, by_dialogue = defaultdict(list), defaultdict(list)
for r in tag.values():
    if r['Tag']=='sw133a':
        by_key[r['REC'], r['Whale']].append(r)
for r in dialogues:
    if r['REC'].startswith('sw133a'):
        by_dialogue[r['REC'], r['Whale']].append(r)
assert by_key.keys()==by_dialogue.keys()
ordered = []
shapes = Counter()
max_delta = 0.
for k,batch in by_key.items():
    onset = lambda r: float(r['TsTo'])
    for a,b in zip(sorted(batch,key=onset),sorted(by_dialogue[k],key=onset),strict=True):
        assert a['nClicks']==b['nClicks']
        shapes[feat(a)==feat(b), a['nClicks']==b['nClicks']] += 1
        max_delta = max(max_delta, max(abs(x-y) for x,y in zip(feat(a)[1],feat(b)[1])))
        ordered.append(onset(b)-onset(a))
print('sw133a all roles REC/order N/min/median/max',len(ordered),
      *[round(f(ordered),7) for f in (min,median,max)])
print('ordered equality (features,count)',dict(shapes),'max timing difference s',round(max_delta,9))

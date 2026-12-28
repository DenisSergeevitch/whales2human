"""Audit event and wearer linkage across versions. No acoustic scoring."""
from collections import defaultdict, Counter
import csv
from datetime import datetime,date
from hashlib import sha256
from pathlib import Path
import sys
import openpyxl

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
photo = check('independentset/photo.xlsx','10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f')
w = openpyxl.load_workbook(photo,read_only=True,data_only=True)
it = w['Pix'].values
header = next(it)
calendar,alt = defaultdict(set),defaultdict(set)
photo_mismatch = Counter()
for row in it:
    r = dict(zip(header,row))
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        if date(r['Year'],r['Month'],r['Day']) != r['DateTime'].date():
            photo_mismatch['kept'] += 1
            photo_mismatch['reviewed_ID_NO_PICS'] += int(int(r['IDN'])==5133 and r['Part']=='NO PICS')
        calendar[date(r['Year'],r['Month'],r['Day']).isoformat()].add(str(int(r['IDN'])))
        alt[r['DateTime'].date().isoformat()].add(str(int(r['IDN'])))
print('photo range',min(calendar),max(calendar))
print('flags',Counter((r['Focal'],r['Whale']=='1',r['IDN']!='0') for r in tag.values()))
print('spectral named/focal',Counter((r['focal'],bool(r['whale'])) for r in md.values()))
print('catalogue',Counter((r['IDN']==s[i]['IDN'],day(r)==day(s[i]),cat(i,r)) for i,r in tag.items() if i in s))
print('md_join',Counter((named(tag[i]),md[i]['whale']==tag[i]['Name'],match(i,tag[i]),cat(i,tag[i])) for i in md if i in tag))
rec = defaultdict(set)
sessions = defaultdict(dict)
names,reverse = defaultdict(set),defaultdict(set)
for i,r in tag.items():
    rec[r['REC']].add(r['Tag'])
    sessions[r['Tag']][i] = r
    if named(r):
        names[r['IDN']].add(r['Name'])
        reverse[r['Name']].add(r['IDN'])
print('REC',len(rec),'ambiguous',sum(len(v)>1 for v in rec.values()))
print('named IDs',len(names),'aliases',[(k,v) for k,v in names.items() if len(v)>1],[(k,v) for k,v in reverse.items() if len(v)>1])
results = []
for k,batch in sorted(sessions.items()):
    d, = {day(r) for r in batch.values()}
    name, = {r['Name'] for r in batch.values()}
    start, = {r['TagOnTime'] for r in batch.values()}
    ids = {r['IDN'] for r in batch.values() if named(r)}
    assert len(ids)<=1
    n = next(iter(ids),'')
    results.append(dict(tag=k,date=d,start_known=int(bool(start)),name=name,idn=n,
       rec=len({r['REC'] for r in batch.values()}),events=len(batch),
       named=sum(named(r) for r in batch.values()),spectral=sum(i in md for i in batch),
       aligned=sum(match(i,r) for i,r in batch.items()),catalogue=sum(match(i,r) and cat(i,r) for i,r in batch.items()),
       pix_day=int(d in calendar),pix_id=int(n in calendar.get(d,set())),pix_time=int(n in alt.get(d,set()))))
with (here/'id-sourceledger-sessions.csv').open('w',newline='') as f:
    flds = csv.DictWriter(f, fieldnames=results[0],lineterminator='\n')
    flds.writeheader()
    flds.writerows(results)
for k in ('named','aligned','catalogue','pix_id'):
    keyed = defaultdict(set)
    for r in results:
        if r[k]:
            keyed[r['idn']].add(r['date'])
    print(k,sum(r[k] for r in results),len(keyed),{n:len(v) for n,v in keyed.items() if len(v)>1})

print('spectral unjoined',Counter((md[i]['codatype'],s[i]['IDN'],md[i]['whale']) for i in sorted(md.keys()-tag.keys())))
print('spectral missing names',Counter(tag[i]['Tag'] for i in md if i in tag and not md[i]['whale']))
print('catalogue missing',Counter(r['Tag'] for i,r in tag.items() if i not in s))
print('catalogue disagreements',Counter((s[i]['nClicks']==r['nClicks'],abs(float(s[i]['Duration'])-float(r['Duration']))<=.001)
      for i,r in tag.items() if i in s and not cat(i,r)))
print('days',len({r['date'] for r in results}),'same date clocks',
      len({(r['Tag'],day(r),r['TagOnTime']) for r in tag.values()}),
      'multiple tag days',sum(n>1 for n in Counter(r['date'] for r in results).values()))
repeat = {r['idn'] for r in results if r['catalogue'] and
          sum(t['idn']==r['idn'] and bool(t['catalogue']) for t in results)>1}
pairs = []
for r in results:
    if r['idn'] in repeat:
        roster = calendar[r['date']]&repeat
        pairs.append(dict(tag=r['tag'],date=r['date'],idn=r['idn'],catalogue=r['catalogue'],
                          photographed_candidates=len(roster),prior_dates=sum(t['idn']==r['idn'] and
                          t['date']<r['date'] and bool(t['catalogue']) for t in results)))
with (here/'id-sourceledger-repeats.csv').open('w',newline='') as f:
    writer = csv.DictWriter(f, fieldnames=pairs[0],lineterminator='\n')
    writer.writeheader()
    writer.writerows(pairs)
print('repeat sessions',len(pairs),'dates',len({r['date'] for r in pairs}),'events',sum(r['catalogue'] for r in pairs),
      'later sessions',sum(bool(r['prior_dates']) for r in pairs),
      'later events',sum(r['catalogue'] for r in pairs if r['prior_dates']))
print('photo calendar vs DateTime',dict(photo_mismatch),
      'named presence changes',sum(r['pix_id']!=r['pix_time'] for r in results))
print('named deployments/dates',sum(bool(r['named']) for r in results),
      len({r['date'] for r in results if r['named']}))
print('repeated before catalogue filter',sum(r['aligned'] for r in results if r['idn'] in repeat))
print('name/focal pass without duration',sum(
    named(tag[i]) and md[i]['focal']==sp[i]['focal']=='True'
    and md[i]['whale']==sp[i]['whale']==tag[i]['Name'] for i in md if i in tag))

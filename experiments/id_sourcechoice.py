"""Audit deployment metadata without acoustic observations as features."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
base,ledger = map(Path,sys.argv[1:])
def write(tag,rows):
    with (here/f'id-sourcechoice-{tag}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def check(path,h):
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError(path)
check(ledger,'0fc30b4a84691db3a32da20c1462c7affb83ef487e707706e47fffb4b18de094')
with ledger.open() as f:
    sessions = list(csv.DictReader(f))
book = base/'independentset/photo.xlsx'
check(book,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f')
sheet = openpyxl.load_workbook(book,read_only=True,data_only=True)['Pix']
it = sheet.values
header = next(it)
calendar,alt = defaultdict(set),defaultdict(set)
for row in it:
    r = dict(zip(header,row))
    if str(r['IDN']).isdigit() and int(r['IDN']) and r['Class']!='M':
        calendar[date(r['Year'],r['Month'],r['Day']).isoformat()].add(str(int(r['IDN'])))
        alt[r['DateTime'].date().isoformat()].add(str(int(r['IDN'])))
def singleton(s):
    return next(iter(s)) if len(s)==1 else ''
def mode(s,f):
    return singleton({i for i in s if f[i]==max(f[k] for k in s)})

print('unscorable',[(r['tag'],r['date'] in calendar) for r in sessions if not r['idn']])
decisions,stress = [],[]
for panel in ('catalogue','named'):
    data = [r for r in sessions if int(r[panel])>0]
    repeats = {r['idn'] for r in data if len({s['date'] for s in data if s['idn']==r['idn']})>1}
    for r in sorted(data,key=lambda x:x['date']):
        d,n = r['date'],r['idn']
        old = [s for s in data if s['date']<d]
        prev = max((s['date'] for s in old),default='')
        survey = max((v for v in calendar if v<d),default='')
        current = calendar.get(d,set())
        for schedule in ('past','other_dates','repeat_oracle'):
            hist = old if schedule=='past' else [s for s in data if s['date']!=d]
            f = Counter({(s['date'],s['idn']) for s in hist})
            freq = Counter(k for t,k in f)
            available = set(freq) if schedule!='repeat_oracle' else repeats
            same = current & available
            candidates = {'roster':available,'photo':same,'alternate':alt.get(d,set())&available}
            if schedule=='past':
                candidates.update(latest={s['idn'] for s in old if s['date']==prev},
                                  previous=calendar.get(survey,set())&available,
                                  hidden=same-{n})
                for hide in sorted(same):
                    remaining = same-{hide}
                    call = singleton(remaining)
                    stress.append(dict(panel=panel,tag=r['tag'],day=d,enrolled=int(n in available),
                         hide_actual=int(hide==n),count=len(remaining),issued=int(bool(call)),correct=int(call==n)))
            for method,group in candidates.items():
                answer = singleton(group)
                decisions.append(dict(panel=panel,schedule=schedule,tag=r['tag'],day=d,actual=n,
                    method=method,enrolled=int(n in available),gallery=len(available),
                    day_present=int(d in calendar),photographed=int(n in current),size=len(group),
                    actual_in=int(n in group),expected=float(n in group)/len(group) if group else 0,
                    answer=answer,mode=mode(group,freq) if schedule=='past' and method in ('roster','photo') else ''))
write('decisions',decisions)
write('stress',stress)
groups = defaultdict(list)
for r in decisions:
    groups[r['panel'],r['schedule'],r['method'],r['enrolled']].append(r)
stats = []
for k,a in sorted(groups.items()):
    for drop in ['']+sorted({r['day'] for r in a}):
        rows = [r for r in a if r['day']!=drop]
        z = dict(panel=k[0],schedule=k[1],method=k[2],enrolled=k[3],drop=drop,n=len(rows),
            empty=sum(r['size']==0 for r in rows),one=sum(r['size']==1 for r in rows),
            many=sum(r['size']>1 for r in rows),retained=sum(r['actual_in'] for r in rows),
            expected=sum(r['expected'] for r in rows),correct=sum(r['actual']==r['answer'] for r in rows),
            mode_calls=sum(bool(r['mode']) for r in rows),mode_hits=sum(r['actual']==r['mode'] for r in rows))
        stats.append(z)
        if not drop and k[0]=='catalogue':
            print(*z.values())
write('summary',stats)


"""Replay frozen #1441 IPI matching against strictly earlier sessions."""
from collections import Counter, defaultdict
from datetime import date
from hashlib import sha256
from pathlib import Path
import csv
import sys
import openpyxl

here = Path(__file__).resolve().parent
base,distances = map(Path,sys.argv[1:3])
def write(tag,rows):
    with (here/f'id-sourcetime-{tag}.csv').open('w',newline='') as f:
        out = csv.DictWriter(f, fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)

def check(path,h):
    if sha256(path.read_bytes()).hexdigest()!=h:
        raise ValueError(path)
book = base/'independentset/photo.xlsx'
check(book,'10b03068bc973250912de0b312e4845053d4be6cf3f2c62ac65d247fe7d1a30f')
sheet = openpyxl.load_workbook(book,read_only=True,data_only=True)['Pix']
it = sheet.values
header = next(it)
from datetime import datetime,time,timedelta
from decimal import Decimal
from itertools import combinations
sys.path.insert(0,str(here))
from shortlist import select
source = Path(sys.argv[3])
check(source,'fe711e12eefca3b232ce5afd952b56a7653aeffa2a69d11f668e6fa33fd93a4b')
check(distances,'3bb3931e3af8849d4e31767d6bd50b0d1089ae0e2456c74c2213318e5f2291e4')
with source.open() as f:
    rows = [r for r in csv.DictReader(f) if r['method']=='original']
with distances.open() as f:
    refs = defaultdict(dict)
    for r in csv.DictReader(f):
        if r['mode']=='full' and r['batch']=='original':
            refs[r['tag']][r['target']] = Decimal(r['distance'])
queries = [r for r in rows if r['mode']=='full']
days = {r['date'] for r in queries}
photos = defaultdict(lambda:defaultdict(set))
issues = Counter()
for x in it:
    r = dict(zip(header,x))
    d = date(r['Year'],r['Month'],r['Day'])
    if d.isoformat() not in days or not str(r['IDN']).isdigit() or not int(r['IDN']) or r['Class']=='M':
        continue
    t = r['DateTime']
    issues['rows'] += 1
    issues['date_disagreement'] += (t.date()!=d or date(1899,12,30)+timedelta(days=r['Date'])!=d)
    issues['clock_disagreement'] += t.time()!=r['TrueTime']
    components = [r[k] for k in ('Hour','Min','Sec')]
    if None in components:
        issues['missing_components'] += 1
    else:
        issues['different_components'] += components!=[t.hour,t.minute,t.second]
    issues['fraction'] += bool(t.microsecond)
    issues['timezone'] += t.tzinfo is not None
    photos[d.isoformat()][t].add(str(int(r['IDN'])))
print(issues)
_,tracks,sources,_ = select(base)
with (base/'S19A/retagged.csv').open() as f:
    lines = dict(enumerate(csv.DictReader(f),2))
def state(s,n):
    if not s:
        return 'empty'
    if len(s)>1:
        return 'multi'
    return 'hit' if n in s else 'wrong'

output=[]
for q in queries:
    tag,d,n = q['tag'],q['date'],q['label']
    calls=[r for r in lines.values() if r['Tag']==tag]
    clocks={r['TagOnTime'] for r in calls}
    assert len(clocks)==1
    clock = clocks.pop()
    if clock:
        assert time.fromisoformat(clock).tzinfo is None
    assert {datetime.strptime(r['Date'].replace('מרץ','03'),'%d-%m-%Y').date().isoformat()
            for r in calls}=={d}
    used = {i for i,j,rec in sources[tag][:16]}
    assert len(tracks[tag])==int(q['valid']) and all(lines[i]['Tag']==tag for i in used)
    onset,i = min((Decimal(lines[i]['TsTo']),i) for i in used)
    p = photos[d]
    possible = {k for k,v in refs[tag].items() if v<=Decimal('.10')}
    prefix = {'empty'}
    active=set()
    for t in sorted(p):
        active |= p[t]&possible
        prefix.add(state(active,n))
    anyorder={state(s,n) for count in range(len(active)+1) for s in combinations(active,count)}
    assert prefix<=anyorder
    old=next(r for r in rows if r['mode']=='photo' and r['tag']==tag)
    assert int(old['size'])==len(active) and int(old['hit'])==(n in active)
    assert onset>=0 and i in used
    output.append(dict(valid=q['valid'],status=q['status'],clock=bool(clock),end=state(active,n),
                       prefix='|'.join(sorted(prefix)),anyorder='|'.join(sorted(anyorder))))
summary=[]
for cut in (128,16):
    for mode in ('prefix','anyorder'):
        for status in ('all','return','first','lost'):
            z=[set(r[mode].split('|')) for r in output if int(r['valid'])>=cut and
               (status=='all' or status==r['status'])]
            subset = [r for r in output if int(r['valid'])>=cut and
                      (status=='all' or status==r['status'])]
            summary.append(dict(cut=cut,mode=mode,status=status,n=len(z),
                clock_known=sum(r['clock'] for r in subset),
                **{outcome+'_'+stat:sum((v=={outcome} if stat=='min' else outcome in v) for v in z)
                   for outcome in ('hit','wrong','multi','empty') for stat in ('min','max')}))
write('bounds',summary)

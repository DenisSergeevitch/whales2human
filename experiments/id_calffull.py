"""Replay historical gallery on verified pooled S24G links."""
import csv
import runpy
import sys
from collections import Counter, defaultdict
from datetime import datetime
from fractions import Fraction
from math import dist
from pathlib import Path

here = Path(__file__).resolve().parent
base = Path(sys.argv[1])
ref = runpy.run_path(str(here / 'caller-by-type/run.py'))
_, named, _ = ref['read'](base / 'S01/DominicaCodas.csv')
pair = {'6070', '6068'}
adult = set('5722 5560 5561 5130 5563 5978 5979 5981 5987 5562 6058 5151'.split())
rows = []
copies = Counter()
with (base / 'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    for line, r in enumerate(csv.DictReader(f), 2):
        day = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date()
        if day.year not in (2005, 2007, 2008, 2009, 2010):
            continue
        n = int(r['nClicks'])
        gaps = tuple(float(r[f'ICI{i}']) for i in range(1, n))
        c = ref['Call'](line, day.isoformat(), r['Unit'], r['IDN'], gaps)
        copies[c.day, gaps] += 1
        rows.append((c, r['CodaType'], n, float(r['Duration'])))
assert all(not pair.intersection(c.name for c in v) for v in named.values())


def gallery(day, k, n):
    train = [c for c in named[k,n] if c.day < day]
    ids = ref['roster'](train)
    daily = defaultdict(list)
    for c in train:
        if c.name in ids:
            daily[c.name,c.day].append(ref['features'](c)[0])
    centers = {i: ref['mean']([ref['mean'](v) for (a,d),v in daily.items() if a==i])
               for i in ids}
    return centers, Counter(c.name for c in train if c.name in ids)


def score(c, k, n, duration):
    centers, freq = gallery(c.day,k,n)
    out = dict(day=c.day, kind=k, clicks=n, gallery='|'.join(sorted(centers)))
    good = (len(c.unit)==1 and c.unit.isalpha() and k and 'NOISE' not in k and
            3 <= n <= 10 and min(c.gaps)>0 and duration>0 and copies[c.day,c.gaps]==1)
    rhythm = majority = ()
    if good and len(centers)>=2:
        x = ref['features'](c)[0]
        rhythm = ref['pick']({i:dist(x,v) for i,v in centers.items()})
        majority = ref['pick']({i:-v for i,v in freq.items()})
    out.update(eligible=int(bool(good)), issued=int(bool(rhythm)))
    for mode, pred in [('rhythm',rhythm), ('majority',majority)]:
        out[mode] = '|'.join(pred)
        out[mode+'_adult_error'] = Fraction(len((set(pred)&adult)-{c.name}),len(pred) or 1)
    assert not pair.intersection(rhythm + majority)
    return out


def write(label, records):
    with (here/f'id-calffull-{label}.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f, fieldnames=records[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(records)


from datetime import date, timedelta
from hashlib import sha256
import openpyxl

path = base/'S24G/gero2016_identity_cues_ici.xlsx'
assert sha256(path.read_bytes()).hexdigest() == '832718e7a5802bfcd050b1146c04efff6baa59dd752018847f8c37b57d6ad6bc'
book = openpyxl.load_workbook(path,read_only=True,data_only=True)
sheet = iter(book.active.values)
header = next(sheet)


def key(day, r, length):
    cols = [length] + [f'ICI{i}' for i in range(1,10)]
    return (day, int(r['nClicks']), *(round(float(r[x]),4) for x in cols))


index = defaultdict(list)
with (base/'S01/DominicaCodas.csv').open(encoding='utf-8-sig') as f:
    for line,r in enumerate(csv.DictReader(f),2):
        day = datetime.strptime(r['Date'].replace('-', '/'), '%d/%m/%Y').date()
        if day.year <= 2010:
            index[key(day,r,'Duration')].append(line)
links = {}
capacity = Counter()
for values in sheet:
    r = dict(zip(header,values))
    day = date(1899,12,30)+timedelta(days=int(r['Date']))
    match = key(day,r,'Length')
    capacity[match] += 1
    assert capacity[match] <= len(index[match])
    if r['WhaleID'] == '6070/6068':
        line, = index[match]  # Verified singleton for every pooled query
        assert line not in links and r['Unit']==3
        links[line] = r['CodaName']
assert len(links)==160
book.close()

pooled = []
for c,k,n,d in rows:
    if c.line in links:
        assert c.unit=='F' and c.name in ('6070/6068','0')
        panel = 'linked' if c.name=='0' else 'visible'
        pooled.append(dict(panel=panel, workbook_noise=int(links[c.line]=='NOISE'),
                           **score(c,k,n,d)))
linked = [r for r in pooled if r['panel']=='linked']
assert len(linked)==146 and len(pooled)==160
print('Noise (workbook, S01)',Counter((r['workbook_noise'], 'NOISE' in r['kind']) for r in linked))


def cell(r):
    return r['day'],r['kind'],r['clicks']


cells = {cell(r) for r in linked}
controls = [score(c,k,n,d) for c,k,n,d in rows
            if (c.day,k,n) in cells and c in named[k,n]]


def counts(v):
    return dict(n=len(v), **{key:sum(r[key] for r in v) for key in
                ('eligible','issued','rhythm_adult_error','majority_adult_error')})


details = []
matched = []
for day,k,n in sorted(cells):
    a,b = [[r for r in group if cell(r)==(day,k,n)] for group in (linked,controls)]
    for label,v in [('linked',a),('named',b)]:
        details.append(dict(day=day,kind=k,clicks=n,panel=label,**counts(v)))
    if counts(a)['issued'] and counts(b)['issued']:
        matched.append((counts(a),counts(b)))
write('cells',details)
summary = []
for panel in ('visible','linked'):
    v = [r for r in pooled if r['panel']==panel]
    for day in [''] + sorted({r['day'] for r in v}):
        day_only = [r for r in v if not day or r['day']==day]
        rest = [r for r in v if r['day']!=day]
        diff = sum(r['rhythm_adult_error']-r['majority_adult_error'] for r in rest)
        summary.append(dict(panel=panel,day=day,**counts(day_only),difference_without_day=diff))
write('days',summary)
print('Shared cells',len(matched))
for i in [0,1]:
    print('Issued and standardized errors', sum(p[i]['issued'] for p in matched),
          *[sum(p[i][m]*p[0]['issued']/p[i]['issued'] for p in matched)
            for m in ['rhythm_adult_error','majority_adult_error']])
print('Name tallies', *(Counter(r[m] for r in linked) for m in ['rhythm','majority']))

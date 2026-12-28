"""Audit receiver exposure, then account for the gate contrast on frozen marks."""
from collections import defaultdict
import csv
from fractions import Fraction as F
from hashlib import sha256
from pathlib import Path
import subprocess
import sys


def load(file,digest):
    text = (Path(sys.argv[1])/file).read_text().strip()
    assert sha256(text.encode()).hexdigest()==digest
    return list(csv.DictReader(text.splitlines()))


def published(name,rev='9544140dbedf3a4aa47b080d0901be3af796cff0'):
    data = subprocess.check_output(['git','show',rev+':experiments/id-'+name+'.csv'])
    return list(csv.DictReader(data.decode().splitlines()))


def write(suffix,rows):
    with Path(__file__).with_name('id-bandnull-anchor-'+suffix+'.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        for row in rows:
            writer.writerow({k:round(float(v),6) if isinstance(v,F) else v for k,v in row.items()})


days = load('days.csv','7a40706aeb37d98f87a3e8e8b6aeeac22936ba91e91339caa9192aa2c6b5ab99')
periods = load('verticals.csv','6bbe944358b67fd80d9b2f38a9ba76e91b0a967792a0403e7534f393cfbfc7cb')
bad = {(r['recorder'],r['day']) for r in days if r['kind']=='other'}
manifest = []
epoch = {}
for study,rows in [(2214,published('twoarrays')),
                   (1657,published('asymmetric','8a2cbab252dcde12a1c8cdcafd7b01bacc4ab6d5'))]:
    for r in rows:
        rec = dict(study=study)
        for key,station in [('first','BLE2018-384'),('second','BLE2019-705')]:
            unit,stamp,_ = r[key].split('.')
            assert unit=='AMAR'+station[-3:]
            p = max((x for x in periods if x['table']=='native-mast' and x['recorder']==station
                     and x['start']<=stamp[:8]),key=lambda x:x['start'])
            rec.update({key:stamp,key+'_start':p['start'],key+'_height':p['height_bad'],
                        key+'_bearing':p['bearing_bad'],key+'_other':int((station,stamp[:8]) in bad)})
        if study==2214:
            epoch[rec['first']] = rec['first_start']
        manifest.append(rec)
write('exposure',manifest)

links = [r for r in published('dualanchor-links') if r['split']=='transfer']
assert [sum(int(r[k]) for r in links) for k in ('eligible','matched','shifted')]==[530,296,5]
gates = {'10':{},'5':{}}
for r in published('dualanchor-intervals'):
    if r['split']!='transfer' or r['channel']!='2':
        continue
    key = tuple(r[k] for k in ('day','stamp','block','a','b','pos','partner'))
    assert key not in gates[r['gate']]
    gates[r['gate']][key] = r


def loss(r,m):
    def length(x):
        return int(r[x+'1_'+m])-int(r[x+'0_'+m])
    return abs(length('a')-length('b'))*F(125,2)


def weight(rows):
    children = defaultdict(set)
    for k in rows:
        levels = (k[0],k[1],k[2],k[3:5],k[5:])
        for i,x in enumerate(levels):
            children[levels[:i]].add(x)
    w = {}
    for k in rows:
        levels = (k[0],k[1],k[2],k[3:5],k[5:])
        w[k] = F(1)
        for i in range(len(levels)):
            w[k] /= len(children[levels[:i]])
    assert sum(w.values())==1
    return w


results = []
for era in ['all',*sorted(set(epoch.values()))]:
    a,b = [{k:r for k,r in rows.items() if era=='all' or epoch[k[1]]==era}
           for rows in gates.values()]
    common = a.keys() & b.keys()
    for k in common:
        assert all(v==b[k][j] for j,v in a[k].items() if j!='gate')
    x,y = weight(a),weight(b)
    def delta(k):
        r = a.get(k) or b[k]
        return loss(r,'abs')-loss(r,'env')
    def term(keys,w):
        return sum((w[k]*delta(k) for k in keys),F())
    r = dict(era=era,common=len(common),common_dates=len({k[0] for k in common}),
             lost=len(a)-len(common),added=len(b)-len(common),
             loss_term=-term(a.keys()-common,x),add_term=term(b.keys()-common,y),
             weight_term=term(common,y)-term(common,x))
    for label,rows,w in [('wide',a,x),('tight',b,y)]:
        for m in ['env','abs']:
            r[label+'_'+m] = sum(w[k]*loss(rows[k],m) for k in rows)
        r[label+'_delta'] = term(rows,w)
    assert r['tight_delta']-r['wide_delta']==r['loss_term']+r['add_term']+r['weight_term']
    if era=='all':
        assert [round(float(r[k]),4) for k in ('wide_env','wide_abs','tight_env','tight_abs')]==[
            1840.5938,1863.5296,972.0526,945.2111]
    results.append(r)
write('gates',results)

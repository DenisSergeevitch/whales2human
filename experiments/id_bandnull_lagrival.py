"""Reproduce #2246 then replay the station-day and geometry screens of #3162."""
from contextlib import redirect_stdout
import csv
from fractions import Fraction as F
from hashlib import sha256
import io
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory


def published(name):
    return subprocess.check_output(['git','show','f8700716b0d1777b971e70259405f4d22f0632da:experiments/'+name])


with TemporaryDirectory() as folder:
    main = Path(folder)/'id_lagrival.py'
    check = Path(folder)/'id_lagrival_check.py'
    for script in (main,check):
        script.write_bytes(published(script.name))
    with redirect_stdout(io.StringIO()) as log:
        source = runpy.run_path(str(main))
    assert log.getvalue().encode()==published('id-lagrival-results.txt')
    for key in ('decisions','summary'):
        path = Path(folder)/f'id-lagrival-{key}.csv'
        assert path.read_bytes()==published(path.name)
    subprocess.run([sys.executable,'-IB',str(check),sys.argv[1]],check=True)
print('Original results, decisions and summaries match byte for byte.')


def load(file, digest):
    text = (Path(sys.argv[2])/file).read_text().strip()
    assert sha256(text.encode()).hexdigest() == digest
    return list(csv.DictReader(text.splitlines()))


days = load('days.csv','7a40706aeb37d98f87a3e8e8b6aeeac22936ba91e91339caa9192aa2c6b5ab99')
periods = load('verticals.csv','6bbe944358b67fd80d9b2f38a9ba76e91b0a967792a0403e7534f393cfbfc7cb')
bad = {(r['recorder'],r['day']) for r in days if r['kind']=='other'}
assert len(bad)==18
scans = {'2017-2018':'season','2018-2019':'first','2019-2020':'vertical'}
flags = {}
for r in source['tab']:
    key = r['station_day']
    assert key not in flags
    unit,stamp,_ = r['primary_recording'].split('.')
    assert unit==r['amar'] and stamp[:8]==key[3:]
    table = 'adeon/'+scans[r['season']]+'-minutes.csv'
    matches = [p for p in periods if p['table']==table and p['recorder'].startswith(r['site'].upper())
               and p['recorder'].endswith('-'+unit[-3:]) and p['start']<=stamp[:8]]
    assert len({p['recorder'] for p in matches})==1,(table,key,unit)
    row = max(matches,key=lambda p:p['start'])
    rec = row['recorder']
    states = [row[k+'_status'] for k in ('depth_m','range_ratio','bearing_deg')]
    flags[key] = dict(season=r['season'],split=r['split'],day=key,recorder=rec,
                      other=int((rec,stamp[:8]) in bad),wrong=int('wrong' in states),
                      depth=states[0],distance=states[1],bearing=states[2],
                      offdate=' '.join(k for k in ('bef_obj','aft_obj') if r[k] and
                                         source['stamp'](r[k]).strftime('%Y%m%d')!=stamp[:8]))


def write(name,data):
    with Path(__file__).with_name('id-bandnull-lagrival-'+name+'.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=data[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)


for r in source['tab']:
    m = flags[r['station_day']]
    for col in m['offdate'].split():
        assert (m['recorder'],source['stamp'](r[col]).strftime('%Y%m%d')) not in bad


def verify(pool,panel,rows):
    data = {x['station_day']:x for x in pool
            if x['split']=='BLIND_UNTOUCHED' or (panel=='nondev' and x['split']=='BLIND_PEEKED')}
    assert {k for k,x in data.items() if F(x['aft_z_joint_h'] or '0')>=F(9,2)}=={r['day'] for r in rows}
    for r in rows:
        x = data[r['day']]
        candidates = sorted((abs(F(y['bef_ipi_ms'])-F(x['aft_ipi_ms'])),d)
            for d,y in data.items() if y['season']==x['season'] and y['site']==x['site']
            and y['amar']==x['amar'] and F(y['bef_z_joint_h'] or '0')>=F(9,2)
            and y['bef_obj'].split('.')[-2]<x['aft_obj'].split('.')[-2])
        pick = ''
        if candidates and candidates[0][0]<=F(1,4) and (len(candidates)==1 or candidates[1][0]>candidates[0][0]):
            pick = candidates[0][1]
        assert pick==r['near'] and len(candidates)==r['n']
        good = bool(pick and x['aft_lg_nonharm_ms'] and F(x['aft_lg_nonharm_ms'])!=F(x['aft_ipi_ms']))
        assert good==r['rankable']
        if good:
            peers = [z for z in rows if z['rankable'] and
                     (z['site'],z['amar'],z['season'])==(r['site'],r['amar'],r['season'])]
            for m in ['rival','distance','height']:
                sign = -1 if m=='height' else 1
                before = sum(z[m]*sign<r[m]*sign for z in peers)
                ties = sum(z[m]==r[m] for z in peers)
                assert r[m+'_weight']==max(0,min(1,(F(len(peers),2)-before)/ties))


write('coverage',list(flags.values()))
summary, shifts = [],[]
for mask,keys in [('days',['other']),('directions',['wrong']),('both',['other','wrong'])]:
    removed = {day for day,meta in flags.items() if any(meta[k] for k in keys)}
    if not removed:
        continue
    pool = [r for r in source['tab'] if r['station_day'] not in removed]
    for panel in ('nondev','untouched'):
        prev = {r['day']:r for r in source['results'] if r['panel']==panel}
        rows = list(source['decisions'](pool,panel))
        source['allocate'](rows)
        verify(pool,panel,rows)
        updated = {r['day']:r for r in rows}
        assert set(updated)==set(prev)-removed
        with redirect_stdout(io.StringIO()):
            summary.extend(dict(mask=mask,**r) for r in source['summaries'](panel,rows))
        for day,r in prev.items():
            new = updated.get(day,{})
            lost = sorted(set(r['candidates'].split()) & removed)
            if new:
                assert new['candidates'].split()==[d for d in r['candidates'].split() if d not in removed]
                assert new['present']==r['present']
                if not lost:
                    assert new['near']==r['near']
            a = dict(mask=mask,panel=panel,season=r['season'],day=day,
                     dropped=int(not new),lost_candidates=' '.join(lost))
            for k in ('near','outcome','rankable',*[m+'_weight' for m in source['methods']]):
                a['old_'+k],a['new_'+k] = r[k],new.get(k,'')
            shifts.append(a)
write('changes',shifts)
write('summary',summary)

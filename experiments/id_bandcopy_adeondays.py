"""Refit the original T-1570 scorers after fixed deployment-date deletions."""
import contextlib
import csv
import hashlib
import io
from pathlib import Path
import subprocess
import sys
import tempfile

import numpy as np

HERE = Path(__file__).resolve().parent
BASE = '134c8a46e5189ab56f957459d065f6b47d9ef5fd'
REC = dict(amar384='BLE2018-384', amar705='BLE2019-705',
           amar509='SAV2018-509', amar679='SAV2019-679')


def load_flags():
    raw = (HERE/'id-bandcopy-adeondays-flags.csv').read_bytes()
    assert hashlib.sha256(raw).hexdigest() == 'd7546c48d5d3fec57cfcfde49422153d4a1d47b18aa54992cf31ff38e8db6c09'
    rows = list(csv.DictReader(raw.decode().splitlines()))
    other = {(r['recorder'], r['day']) for r in rows if r['kind'] == 'other'}
    assert len(other) == 18
    periods = [r for r in rows if r['kind'] != 'other']
    return other, periods


def scorer(folder):
    files = ['adeon_listener.py', 'adeon_attribution.py', 'adeon-onsets/files.csv']
    files += ['id_adeonline'+s+'.py' for s in ('', '_extract', '_ble', '_check', '_repeat', '_neither', '_roll')]
    for name in files:
        p = folder/name
        p.parent.mkdir(exist_ok=True)
        p.write_bytes(subprocess.check_output(['git', 'show', BASE+':experiments/'+name], cwd=HERE))
    sys.path.insert(0, str(folder))
    import id_adeonline_repeat as repeat
    import id_adeonline_check as check
    return repeat, check


def write(name, rows):
    with (HERE/f'id-bandcopy-adeondays-{name}.csv').open('w') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def datasets(repeat, check, root):
    other, periods = load_flags()
    with contextlib.redirect_stdout(io.StringIO()):
        check.audit(root/'adeonline-data')
    inventory, cache, data = [], [], {}
    for panel, manifest in [('main', repeat.al.HOLDOUT_MANIFEST), ('extra', repeat.manifest())]:
        groups = {}
        for sp in manifest:
            name = sp.date_utc if panel == 'main' else Path(sp.filename).stem
            path = root/('adeonline-data' if panel == 'main' else 'ble-rep')/(name+'.npz')
            r = repeat.read(path)
            assert str(r['site']) == sp.site and str(r['recorder']) == sp.amar
            assert np.isfinite(r['x']).all()
            groups.setdefault(sp.date_utc, []).append(r)
            cache.append(dict(panel=panel, name=name, sha256=hashlib.sha256(path.read_bytes()).hexdigest()))
        for day, files in groups.items():
            assert len(files) == (1 if panel == 'main' else 3)
            assert len({str(f['recorder']) for f in files}) == 1
            r = files[0] if panel == 'main' else repeat.join(files)
            assert day not in data
            data[day] = r
            rec = REC[str(files[0]['recorder'])]
            date = day.replace('-', '')
            prior = [(p['day'], p['kind']) for p in periods if p['recorder'] == rec and p['day'] <= date]
            period, status = max(prior, default=('', 'unknown'))
            a, b, neither = map(int, np.bincount(r['y'], minlength=3))
            inventory.append(dict(panel=panel, day=day, site=str(files[0]['site']), recorder=rec,
                                  tracks=sum(int(f['tracks']) for f in files), marks=sum(len(f['times']) for f in files),
                                  recent=a, older=b, neither=neither, eligible=int(min(a,b)>=20),
                                  other=int((rec,date) in other), period=period, geometry=status))
    return inventory, cache, data


def aggregate(mode, panel, group, v):
    scores, disjoint, gates = map(np.array, zip(*[x[1] for x in v]))
    gain = scores[:,3]-scores[:,2]
    omit = (gain.sum()-gain)/(len(gain)-1) if len(gain)>1 else []
    correct, wrong, hold, outside, withheld = gates.sum(axis=0)
    return dict(mode=mode, panel=panel, group=group, days=len(v), positive=int(sum(gain>0)),
                TA=scores[:,2].mean(), TAS=scores[:,3].mean(), gain=gain.mean(), swapped=scores[:,5].mean(),
                omit_min=min(omit, default=''), omit_max=max(omit, default=''),
                disjoint_days=int(np.isfinite(disjoint[:,2]).sum()),
                disjoint_TA=np.nanmean(disjoint[:,2]), disjoint_TAS=np.nanmean(disjoint[:,3]),
                correct=correct, wrong=wrong, hold=hold, outside=outside, outside_hold=withheld)


def run(root, folder):
    repeat, check = scorer(folder)
    inventory, cache, data = datasets(repeat, check, root)
    base = [r for r in inventory if r['panel']=='main']
    assert len(base)==26 and len(cache)==62
    assert sum(r['tracks'] for r in base)==96 and sum(r['marks'] for r in base)==36690
    daily, totals = [], []
    for mode in ('full', 'days', 'geometry', 'both'):
        keep = [r for r in inventory if r['eligible']
                and not (mode in ('days','both') and r['other'])
                and not (mode in ('geometry','both') and r['geometry']=='flag')]
        results = []
        for site in ('BLE', 'SAV'):
            train = [data[r['day']] for r in keep if r['panel']=='main' and r['site'] != site]
            assert len(train)>=2
            models = {k:repeat.study.fit(train, cols) for k, cols in repeat.study.columns.items()}
            for r in keep:
                if r['site'] != site:
                    continue
                a,n,b,g = repeat.study.evaluate(data[r['day']], models)
                results.append((r, (a,b,g)))
                daily.append(dict(mode=mode, panel=r['panel'], day=r['day'], training_days=len(train),
                                  TA=a[2], TAS=a[3], gain=a[3]-a[2], swapped=a[5],
                                  disjoint_recent=n[0], disjoint_older=n[1], disjoint_outside=n[2]))
        for panel in ('main', 'extra'):
            v = [x for x in results if x[0]['panel']==panel]
            key = 'site' if panel=='main' else 'recorder'
            groups = sorted({r[key] for r,_ in v})
            if mode=='full':
                target = aggregate(mode,panel,'all',v)
                rounded = tuple(round(100*target[k],2) for k in ('TA','TAS'))
                print(panel, len(v), rounded, flush=True)
                if panel=='main':
                    assert len(v)==16 and rounded==(85.05,91.80)
                    assert [target[k] for k in ('correct','wrong','hold','outside','outside_hold')]==[2806,5,10021,141,9341]
                else:
                    assert len(v)==4 and rounded==(79.00,86.13)
            for group in ['all'] + groups:
                subset = [x for x in v if group=='all' or x[0][key]==group]
                totals.append(aggregate(mode,panel,group,subset))
    write('inventory', inventory)
    write('cache', cache)
    write('daily', daily)
    write('summary', totals)


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as tmp:
        run(Path(sys.argv[1]), Path(tmp))

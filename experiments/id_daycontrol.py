"""One-step control with frozen day-gate thresholds and a verified block subset."""
import csv
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def scored(source, root):
    digest = sha256((source/'id_many.py').read_bytes()).hexdigest()
    assert digest == '6ecd4cde6a62b619a800c081c4bb78571a2b5804fdfcd0bb48936020ada9d018'
    sys.path.insert(0, str(source.resolve()))
    import id_many as many

    data = many.read(root/'many')
    absent = read(root/'daygate-absent.csv')
    cut, model = {}, {}
    for site in ('BLE', 'SAV'):
        scores = sorted((float(r['score']) for r in absent if r['training'] == site), reverse=True)
        assert len(scores) == {'BLE': 194, 'SAV': 133}[site]
        cut[site] = scores[len(scores)//50]
        model[site] = many.fit(list(data[site].values()), 20, 'weight')

    blocks = {}
    for r in read(root/'daygate-blocks.csv'):
        name = Path(r['filename']).stem if r['site'] == 'repeat' else r['date']
        blocks[name, int(r['start'])] = tuple(int(r[k][0]) for k in ('truth', 'baseline', 'calibrated'))
    assert len(blocks) == 2292
    table = HERE/'id-bandcopy-adeondays-cache.csv'
    assert sha256(table.read_bytes()).hexdigest() == 'b53e635e18e32a9e8f66bad2667fc6f1c1b4b4c2216c908b2a6bcb5df7358583'
    hashes = {r['name']: r['sha256'] for r in read(table)}
    samples = defaultdict(list)
    for path in sorted((root/'many').glob('*.npz')):
        with np.load(path, allow_pickle=False) as f:
            site = 'repeat' if f['repeat'].item() else f['site'].item()
            day = f['day'].item()
            two = f['k'] == 2
            y = f['y'][two]
            test = dict(x=f['x'][two], k=f['k'][two])
        cache = root/('ble-rep' if site == 'repeat' else 'adeonline-data')/path.name
        assert sha256(cache.read_bytes()).hexdigest() == hashes[path.stem]
        with np.load(cache, allow_pickle=False) as f:
            starts = f['q'][two, -1]
            assert np.array_equal(np.minimum(2, y), f['y'][two])
        if not len(y):
            continue
        training = 'BLE' if site == 'SAV' else 'SAV'
        p = model[training](test)[:, :2]
        best, choice = p.max(axis=1), p.argmax(axis=1)
        baseline = np.where(best >= .95, choice, 6)
        calibrated = np.where(best > cut[training], choice, 6)
        for start, *values in zip(starts, y, baseline, calibrated, strict=True):
            samples['static', site, day].append(values)
            key = path.stem, int(start)
            if key in blocks:
                assert tuple(values) == blocks.pop(key)
                samples['first', site, day].append(values)
    assert not blocks
    return samples


def ratio(a, b):
    return f'{a/b:.6f}' if b else ''


def summary(samples):
    for sample in ('static', 'first'):
        for panel in ('BLE', 'SAV', 'original', 'repeat'):
            groups = {day: rows for (kind, site, day), rows in samples.items()
                      if sample == kind and (panel == site or panel == 'original' and site != 'repeat')}
            for day in ['all'] + (sorted(groups) if panel != 'original' else []):
                rows = [r for g in groups.values() for r in g] if day == 'all' else groups[day]
                y, baseline, calibrated = np.array(rows).T
                n, absent = len(y), int((y == 6).sum())
                for gate, p in [('baseline', baseline), ('calibrated', calibrated)]:
                    issued = int((p != 6).sum())
                    hits = int(((p == y) & (y != 6)).sum())
                    errors = int(((y == 6) & (p != 6)).sum())
                    yield dict(sample=sample, panel=panel, day=day, gate=gate, rows=n,
                               absent=absent, false=errors, issued=issued, hits=hits,
                               false_rate=ratio(errors, absent), precision=ratio(hits, issued),
                               coverage=ratio(issued, n))


if __name__ == '__main__':
    output = list(summary(scored(*map(Path, sys.argv[1:]))))
    with (HERE/'id-daycontrol.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=output[0], lineterminator='\n')
        w.writeheader()
        w.writerows(output)

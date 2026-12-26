"""Fixed prediction exclusions and separate calibration-score omissions."""
import csv
from hashlib import sha256
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent


def read(path):
    with path.open(newline='') as f:
        return list(csv.DictReader(f))


def write(name, rows):
    rows = list(rows)
    with (HERE/f'id-dayomit-{name}.csv').open('w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def sensitivity(rows, roster):
    for r in rows:
        assert roster[r['held']] == r['training'] != 'repeat'
        assert 0 <= float(r['score']) <= 1
    for site in ('BLE', 'SAV'):
        dates = sorted(d for d, s in roster.items() if s == site)
        pool = [(r['held'], float(r['score'])) for r in rows if r['training'] == site]
        for omit in ['none'] + dates:
            left = sorted((s for d, s in pool if d != omit), reverse=True)
            excluded = [s for d, s in pool if d == omit]
            n = len(left)
            cut = left[n//50] if n else 1.
            if omit == 'none':
                base = cut
            yield dict(training=site, omit=omit, absent=n, rank=n//50+1 if n else '',
                       cutoff=f'{cut:.12f}', delta=f'{cut-base:.12f}',
                       above=sum(s > cut for s in left), equal=left.count(cut),
                       omitted=len(excluded), omitted_above=sum(s > cut for s in excluded))


def metrics(panel, subset, sample):
    out = dict(panel=panel, subset=subset, dates=len({r['date'] for r in sample}),
               files=len({r['filename'] for r in sample}), blocks=len(sample))
    for arm in ('baseline', 'calibrated'):
        pairs = [(y, p) for r in sample for y, p in zip(r['truth'], r[arm])]
        out['unseeded'] = sum(y == '6' for y, p in pairs)
        out[arm+'_hits'] = sum(y == p != '6' for y, p in pairs)
        out[arm+'_issues'] = sum(p != '6' for y, p in pairs)
        out[arm+'_false'] = sum(y == '6' != p for y, p in pairs)
        out[arm+'_exact'] = sum(r['truth'] == r[arm] for r in sample)
    out['gain'] = sum(r['baseline'] != r['truth'] == r['calibrated'] for r in sample)
    out['loss'] = sum(r['baseline'] == r['truth'] != r['calibrated'] for r in sample)
    out['passes'] = int(out['gain'] > out['loss'] and out['unseeded'] > 0
                        and out['calibrated_false'] <= out['baseline_false']
                        and 50*out['calibrated_false'] <= out['unseeded']
                        and 20*out['calibrated_hits'] >= 19*out['calibrated_issues'] > 0)
    return out


def evaluate(rows, roster, flagged):
    assert len({(r['filename'], r['start']) for r in rows}) == len(rows) == 2292
    assert {r['date'] for r in rows} == set(roster)
    for r in rows:
        assert roster[r['date']] == r['site'] and r['k'] == '2'
        for key in ('baseline', 'calibrated', 'truth'):
            assert len(r[key]) == 5 and set(r[key]) <= set('016')
    for panel in ('BLE', 'SAV', 'original', 'repeat'):
        pool = [r for r in rows if r['site'] == panel or
                (panel == 'original' and r['site'] != 'repeat')]
        yield metrics(panel, 'all', pool)
        for day in sorted(flagged & {r['date'] for r in pool}):
            yield metrics(panel, 'drop-'+day, [r for r in pool if r['date'] == day])
        kept = [r for r in pool if r['date'] not in flagged]
        yield metrics(panel, 'retained', kept)
        for day in sorted({r['date'] for r in kept}):
            yield metrics(panel, 'retained-omit-'+day, [r for r in kept if r['date'] != day])


def main(root):
    path = HERE/'id-bandcopy-adeondays-inventory.csv'
    assert sha256(path.read_bytes()).hexdigest() == '71297d5906f1af86cb84c261df96d4dabd4036456280e6963fc426fc68a8dea2'
    inventory = [r for r in read(path) if r['eligible'] == '1']
    roster = {r['day']: ('repeat' if r['panel'] == 'extra' else r['site']) for r in inventory}
    assert len(roster) == len(inventory) == 20
    flagged = {r['day'] for r in inventory if r['other'] == '1' or r['geometry'] == 'flag'}
    write('cuts', sensitivity(read(root/'daygate-absent.csv'), roster))
    write('blocks', evaluate(read(root/'daygate-blocks.csv'), roster, flagged))


if __name__ == '__main__':
    main(Path(sys.argv[1]))
